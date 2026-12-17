import concurrent.futures
import ipaddress
import re
import socket
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

APP_VERSION = "0.07"
USER = "ryoo"
MAC = "BC:5F:F4:E2:F0:4C"
SSH_KEY = Path.home() / ".ssh" / "id_ed25519"
TRANSPARENT = "#ff00ff"
BG = "#101923"
GREEN = "#27d17f"
RED = "#ff626c"
MUTED = "#aab7c4"


def hidden_run(args, timeout=3):
    return subprocess.run(
        args, capture_output=True, text=True, timeout=timeout,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
    )


def local_ipv4():
    candidates = []
    try:
        out = hidden_run(["ipconfig"], timeout=5).stdout
        found = re.findall(r"(?:IPv4 Address|IPv4 주소)[^:]*:\s*([0-9.]+)", out, re.I)
        masks = re.findall(r"(?:Subnet Mask|서브넷 마스크)[^:]*:\s*([0-9.]+)", out, re.I)
        for ip, mask in zip(found, masks):
            if ip.startswith(("127.", "169.254.")):
                continue
            try:
                net = ipaddress.IPv4Network(f"{ip}/{mask}", strict=False)
                if net.is_private and net.num_addresses <= 1024:
                    candidates.append((ip, str(net)))
            except ValueError:
                pass
    except Exception:
        pass
    if candidates:
        return candidates[0]
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.0.2.1", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip and not ip.startswith("169.254."):
            net = ipaddress.IPv4Network(f"{ip}/24", strict=False)
            return ip, str(net)
    except OSError:
        pass
    return None, None


def find_host_ip():
    local_ip, network = local_ipv4()
    if not network:
        return None
    net = ipaddress.ip_network(network)
    addresses = [str(ip) for ip in net.hosts() if str(ip) != local_ip]
    def probe(ip):
        try:
            hidden_run(["ping", "-n", "1", "-w", "250", ip], timeout=2)
        except Exception:
            pass
    with concurrent.futures.ThreadPoolExecutor(max_workers=48) as pool:
        list(pool.map(probe, addresses))
    try:
        arp = hidden_run(["arp", "-a"], timeout=5).stdout
    except Exception:
        return None
    wanted = MAC.lower().replace(":", "-")
    for line in arp.splitlines():
        match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-f]{2}(?:-[0-9a-f]{2}){5})", line, re.I)
        if match and match.group(2).lower() == wanted:
            return match.group(1)
    return None


class Manager:
    def __init__(self, root):
        self.root = root
        self.host_ip = None
        self.busy = False
        self.online = None
        root.title(f"Zorin Machine Manager v{APP_VERSION}")
        root.overrideredirect(True)
        root.geometry("210x210")
        root.configure(bg=TRANSPARENT)
        try:
            root.wm_attributes("-transparentcolor", TRANSPARENT)
        except tk.TclError:
            root.configure(bg=BG)
        self.canvas = tk.Canvas(root, width=210, height=210, bg=TRANSPARENT,
                                highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.draw()
        self.canvas.bind("<Button-1>", self.click)
        self.canvas.bind("<ButtonPress-1>", self.drag_start)
        self.canvas.bind("<B1-Motion>", self.drag_move)
        self.canvas.tag_bind("power", "<Button-1>", self.power_click)
        self.canvas.tag_bind("close", "<Button-1>", lambda e: root.destroy())
        self.canvas.tag_bind("refresh", "<Button-1>", lambda e: self.check_async())
        self.canvas.tag_bind("desktop", "<Button-1>", self.desktop_click)
        self.check_async()

    def draw(self):
        c = self.canvas
        c.delete("all")
        # Window, power control, and glyph share the exact same horizontal center.
        c.create_oval(4, 4, 206, 206, fill=BG, outline="#34485c", width=2)
        # Small monitor-only shortcut immediately beside the power control.
        c.create_rectangle(170, 94, 194, 112, outline="#8fc8ff",
                           fill="#173b5b", width=2, tags=("desktop",))
        c.create_line(182, 113, 182, 118, fill="#8fc8ff", width=2,
                      tags=("desktop",))
        c.create_line(176, 119, 188, 119, fill="#8fc8ff", width=2,
                      tags=("desktop",))
        color = GREEN if self.online else (RED if self.online is False else "#718096")
        c.create_oval(48, 48, 162, 162, fill="#172b39", outline=color,
                      width=3, tags=("power",))
        # Compact power glyph, optically centered in the circular window.
        c.create_arc(72, 73, 138, 139, start=43, extent=274, style="arc",
                     outline=color, width=9, tags=("power",))
        c.create_line(105, 58, 105, 105, fill=color, width=10,
                      capstyle=tk.ROUND, tags=("power",))
        status = "켜져 있습니다." if self.online else (
            "꺼져 있습니다." if self.online is False else "상태 확인 중…")
        c.create_text(105, 174, text=status, fill=color,
                      font=("맑은 고딕", 10, "bold"), tags=("status",))
        ip_text = self.host_ip if self.host_ip else "IP 자동 검색"
        c.create_text(105, 191, text=ip_text, fill=MUTED,
                      font=("맑은 고딕", 7), tags=("ip",))
        c.create_text(105, 29, text="Zorin Machine", fill=MUTED,
                      font=("Segoe UI", 8, "bold"), tags=("brand",))
        c.create_text(185, 20, text="×", fill=MUTED,
                      font=("맑은 고딕", 13, "bold"), tags=("close",))
        c.create_text(25, 20, text="↻", fill=MUTED,
                      font=("맑은 고딕", 12, "bold"), tags=("refresh",))

    def drag_start(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def drag_move(self, event):
        if "power" in self.canvas.gettags("current") or "close" in self.canvas.gettags("current") or "refresh" in self.canvas.gettags("current") or "desktop" in self.canvas.gettags("current"):
            return
        x = self.root.winfo_pointerx() - self._drag_x
        y = self.root.winfo_pointery() - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def click(self, event):
        pass

    def desktop_click(self, event):
        target = self.host_ip or "192.168.0.102"
        try:
            subprocess.Popen(["mstsc", f"/v:{target}:3389"])
        except Exception as e:
            messagebox.showerror("졸린데스크탑 연결 실패", str(e))

    def power_click(self, event):
        if self.busy:
            return
        if self.online:
            self.shutdown()
        else:
            self.wake()

    def set_status(self, online, ip=None):
        self.online = online
        if ip:
            self.host_ip = ip
        self.draw()

    def check_async(self):
        if self.busy:
            return
        self.busy = True
        self.online = None
        self.draw()
        def work():
            ip = find_host_ip()
            online = False
            if ip:
                try:
                    with socket.create_connection((ip, 22), timeout=2):
                        online = True
                except OSError:
                    try:
                        online = hidden_run(["ping", "-n", "1", "-w", "700", ip], timeout=2).returncode == 0
                    except Exception:
                        online = False
            self.root.after(0, lambda: self.finish_check(online, ip))
        threading.Thread(target=work, daemon=True).start()

    def finish_check(self, online, ip):
        self.busy = False
        self.set_status(online, ip)
        if not online:
            self.host_ip = None
            self.draw()

    def wake(self):
        self.busy = True
        self.online = False
        self.draw()
        try:
            parts = [int(x, 16) for x in MAC.split(":")]
            packet = bytes.fromhex("FF" * 6) + bytes(parts * 16)
            local_ip, network = local_ipv4()
            broadcast = str(ipaddress.ip_network(network).broadcast_address) if network else "255.255.255.255"
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                s.sendto(packet, (broadcast, 9))
            self.canvas.itemconfig("power", state="normal")
            self.online = False
            self.busy = False
            self.draw()
            messagebox.showinfo("전원 켜기", "깨우기 신호를 보냈습니다. 부팅 후 상태를 다시 확인합니다.")
            self.check_async()
        except Exception as e:
            self.busy = False
            self.draw()
            messagebox.showerror("전송 오류", str(e))

    def shutdown(self):
        if not self.host_ip:
            self.check_async()
            return
        if not messagebox.askyesno("종료 확인", "Zorin Machine을 종료하시겠습니까?"):
            return
        if not SSH_KEY.exists():
            messagebox.showerror("SSH 키 없음", f"SSH 개인키를 찾을 수 없습니다.\n{SSH_KEY}")
            return
        self.busy = True
        def work():
            cmd = ["ssh", "-i", str(SSH_KEY), "-o", "BatchMode=yes",
                   "-o", "ConnectTimeout=5", f"{USER}@{self.host_ip}",
                   "sudo", "-n", "/usr/sbin/poweroff"]
            try:
                p = hidden_run(cmd, timeout=12)
                ok = p.returncode == 0 or "Connection to" in p.stderr
                detail = p.stderr or p.stdout
            except Exception as e:
                ok, detail = False, str(e)
            def done():
                self.busy = False
                if ok:
                    self.online = False
                    self.draw()
                    self.canvas.itemconfig("power", state="normal")
                    self.canvas.itemconfig("status", text="종료 명령을 보냈습니다.")
                else:
                    messagebox.showerror("종료 실패", (detail or "SSH 명령 실패").strip())
                    self.check_async()
            self.root.after(0, done)
        threading.Thread(target=work, daemon=True).start()


if __name__ == "__main__":
    root = tk.Tk()
    Manager(root)
    root.mainloop()
