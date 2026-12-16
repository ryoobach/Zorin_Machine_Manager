import socket, subprocess, threading, tkinter as tk
from tkinter import messagebox
from pathlib import Path

APP_VERSION = "0.01"
HOST = "192.168.0.102"
USER = "ryoo"
MAC = "BC:5F:F4:E2:F0:4C"
BROADCAST = "192.168.0.255"
SSH_KEY = Path.home() / ".ssh" / "id_ed25519"

class Manager:
    def __init__(self, root):
        self.root=root
        root.title(f"졸린 머신 관리  v{APP_VERSION}")
        root.geometry("430x330")
        root.resizable(False,False)
        tk.Label(root,text="졸린 머신 전원 관리",font=("맑은 고딕",17,"bold")).pack(pady=(18,4))
        tk.Label(root,text=f"{HOST}   |   {USER}").pack()
        self.status=tk.Label(root,text="상태 확인 전",font=("맑은 고딕",11),fg="#555")
        self.status.pack(pady=14)
        row=tk.Frame(root); row.pack(pady=4)
        tk.Button(row,text="상태 확인",width=13,command=self.check).pack(side="left",padx=5)
        tk.Button(row,text="전원 켜기 (WOL)",width=16,command=self.wake).pack(side="left",padx=5)
        tk.Button(root,text="졸린 머신 종료",width=28,height=2,bg="#b83232",fg="white",command=self.shutdown).pack(pady=14)
        tk.Label(root,text="SSH 키: %USERPROFILE%\\.ssh\\id_ed25519",fg="#666").pack(pady=4)
        tk.Label(root,text="Ryoo Jaesang & 최피디",font=("맑은 고딕",9)).pack(side="bottom",pady=10)
    def set_status(self,text,color="#333"):
        self.root.after(0,lambda:self.status.config(text=text,fg=color))
    def check(self):
        self.status.config(text="확인 중…",fg="#555")
        def work():
            ping=subprocess.run(["ping","-n","1","-w","1200",HOST],capture_output=True,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            try:
                with socket.create_connection((HOST,22),timeout=2): ssh=True
            except OSError: ssh=False
            if ssh: self.set_status("온라인 · SSH 접속 가능","#16803c")
            elif ping.returncode==0: self.set_status("온라인 · SSH 응답 없음","#a66a00")
            else: self.set_status("오프라인 또는 네트워크 확인 필요","#b83232")
        threading.Thread(target=work,daemon=True).start()
    def wake(self):
        try:
            parts=[int(x,16) for x in MAC.replace("-",":").split(":")]
            if len(parts)!=6: raise ValueError()
            packet=bytes.fromhex("FF"*6)+bytes(parts*16)
            with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
                s.setsockopt(socket.SOL_SOCKET,socket.SO_BROADCAST,1)
                s.sendto(packet,(BROADCAST,9))
            messagebox.showinfo("WOL 전송","매직 패킷을 전송했습니다.\n부팅까지 잠시 기다린 뒤 상태 확인을 눌러주세요.")
        except Exception as e: messagebox.showerror("전송 오류",str(e))
    def shutdown(self):
        if not messagebox.askyesno("종료 확인","졸린 머신을 종료하시겠습니까?"): return
        if not SSH_KEY.exists():
            messagebox.showerror("SSH 키 없음",f"SSH 개인키를 찾을 수 없습니다.\n{SSH_KEY}")
            return
        self.status.config(text="종료 명령 전송 중…",fg="#555")
        def work():
            cmd=["ssh","-i",str(SSH_KEY),"-o","BatchMode=yes","-o","ConnectTimeout=5",f"{USER}@{HOST}","sudo","-n","/usr/sbin/poweroff"]
            p=subprocess.run(cmd,capture_output=True,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            if p.returncode==0 or "Connection to" in p.stderr:
                self.set_status("종료 명령을 전달했습니다.","#16803c")
            else:
                self.set_status("종료 명령 실패 · SSH/권한 확인","#b83232")
                self.root.after(0,lambda:messagebox.showerror("종료 실패",(p.stderr or p.stdout or "SSH 명령 실패").strip()))
        threading.Thread(target=work,daemon=True).start()

if __name__=="__main__":
    root=tk.Tk(); Manager(root); root.mainloop()
