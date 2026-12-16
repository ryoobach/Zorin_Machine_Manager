# Zorin Machine Manager

Windows GUI for checking, waking, and shutting down the Zorin host.

- Version: 0.03
- Host identity: MAC address `BC:5F:F4:E2:F0:4C`
- SSH user: `ryoo`
- Network address: discovered automatically on the local subnet

## Features
- Compact 210px circular, borderless power-control window with a centered clickable power icon.
- Removes the Korean title and displays “켜져 있습니다.” or “꺼져 있습니다.” beneath the centered power control.
- Finds the current IP by matching the configured MAC address in the local ARP table after probing the local subnet.
- Uses Wake-on-LAN magic packets to wake the machine.
- Uses SSH and passwordless sudo to shut it down.

## Requirements on the Windows PC
- Windows OpenSSH Client (the `ssh` command)
- Existing SSH key at `%USERPROFILE%\.ssh\id_ed25519`
- Zorin-side passwordless sudo permission for `/usr/sbin/poweroff`
- Windows PC and Zorin host on the same local subnet.

The EXE does not contain or request the SSH private key. It uses the key already stored in the Windows user profile.

## Build
GitHub Actions builds a standalone Windows EXE on every push to main and on manual workflow dispatch. Download it from Actions → latest run → Artifacts.
