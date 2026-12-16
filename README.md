# Zorin Machine Manager

Windows GUI for checking, waking, and shutting down the Zorin host.

- Version: 0.01
- Host: 192.168.0.102
- SSH user: ryoo
- LAN MAC: BC:5F:F4:E2:F0:4C
- WOL broadcast: 192.168.0.255:9

## Requirements on the Windows PC
- Windows OpenSSH Client (the `ssh` command)
- Existing SSH key at `%USERPROFILE%\.ssh\id_ed25519`
- Zorin-side passwordless sudo permission for `/usr/sbin/poweroff`

The EXE does not contain or request the SSH private key. It uses the key already stored in the Windows user profile.

## Build
GitHub Actions builds a standalone Windows EXE on every push to main and on manual workflow dispatch. Download it from Actions → latest run → Artifacts.
