# Build Guidelines

1. Every build attempt increments the application version by 0.01, whether it succeeds or fails.
2. Keep the displayed application version and artifact version aligned.
3. Build Windows executables only on GitHub Actions Windows runners.
4. Do not include SSH private keys, passwords, or other credentials in the repository or executable.
5. Keep the EXE standalone; use the user's existing Windows OpenSSH key at %USERPROFILE%\.ssh\id_ed25519.
6. Confirm the Actions run and artifact before reporting a successful build.
