# SUPERMAN setup for Speaches (speech-to-text)

Manual one-time steps on SUPERMAN (Windows 11, RTX 4060). I cannot run these from the Pi, and nothing here has been tested on SUPERMAN: check each step as you go. Requirements: `docs/stt-prd.md`. After this, everything else is `make` from the control machine.

## Quick path: run everything on SUPERMAN from WSL2 (recommended)

Check this repo out **inside the Ubuntu WSL2 distro**, on its own filesystem (`~/Projects/pi-patch`, not under `/mnt/c`), and run `make` there. Do not use a Windows shell: there is no `make`, bash or Ansible there, and the Makefile is bash-based. The only Windows-side step is one admin PowerShell script, because firewall and `.wslconfig` live on Windows.

1. Admin PowerShell: `wsl --install -d Ubuntu-24.04`, reboot if asked, launch it once and create your Linux user.
2. In Ubuntu: `git clone git@github.com:<owner>/pi-patch.git ~/Projects/pi-patch` (the repo is private, so first set up a GitHub SSH key or `gh auth login` in the distro), then `cd ~/Projects/pi-patch/cluster`.
3. Admin PowerShell (Windows side, outside WSL; this step is manual): run `make stt-windows-setup` in WSL to print the path, then run `scripts\superman-windows-setup.ps1` from there. It writes `.wslconfig` (mirrored networking), the LAN-only firewall rules and the boot-time keepalive task. Then `wsl --shutdown` and reopen Ubuntu.
4. In Ubuntu: `make stt-wsl-setup`. It installs Docker, the NVIDIA toolkit and Ansible and checks the GPU. If it changes `/etc/wsl.conf` it stops and asks for another `wsl --shutdown`; re-run it afterwards.
5. `make stt-api-key && make deploy-stt && make stt-model && make stt-lock`. The Makefile detects WSL and deploys locally (`inventory/gpu-local.yml`, no SSH needed). From the control machine, `make deploy-stt` still works over SSH (steps 2.5 and 3 below).
6. Add the same key on your clients. Copy `~/.config/pi-patch/stt.env` values to wherever they are used; the Pi-hole record and Uptime Kuma monitor come from the control machine (`make pihole-local-dns`).

The detailed manual steps follow for reference.

## 1. Windows: WSL2 with mirrored networking
Admin PowerShell:
```powershell
wsl --install -d Ubuntu-24.04
```
Create `%UserProfile%\.wslconfig`:
```ini
[wsl2]
networkingMode=mirrored

[experimental]
hostAddressLoopback=true
```
Then `wsl --shutdown` and reopen the distro. Keep the distro dedicated to this job. Do not install Docker Desktop.

## 2. Inside Ubuntu
1. `/etc/wsl.conf`:
   ```ini
   [boot]
   systemd=true
   [automount]
   enabled=false
   [interop]
   enabled=false
   appendWindowsPath=false
   ```
   (Stops the distro reading your Windows drives and running Windows programs.) Run `wsl --shutdown` again.
2. Docker Engine from Docker's apt repo, then `sudo usermod -aG docker $USER`.
3. NVIDIA Container Toolkit, then `sudo nvidia-ctk runtime configure --runtime=docker && sudo systemctl restart docker`.
4. Check the GPU: `nvidia-smi` (inside WSL) and `docker run --rm --gpus all ubuntu nvidia-smi`. If either fails, update the NVIDIA driver on Windows first.
5. SSH for Ansible: `sudo apt install openssh-server`, set `Port <SSH_PORT>`, `PasswordAuthentication no`, `AllowUsers <your user>` in `/etc/ssh/sshd_config`, put the control machine's public key (`~/.ssh/id_ed25519.pub`) in `~/.ssh/authorized_keys`, `sudo systemctl enable --now ssh`.
6. The WSL user must match `ansible_user` in `inventory/gpu.yml` (default `<your user>`).

## 3. Windows firewall
Allow inbound TCP <SSH_PORT> (ssh) and 8000 (Speaches) from `<LAN_SUBNET>` only, Private profile. In mirrored mode WSL traffic is also filtered by the Hyper-V firewall, which has its own inbound rules (admin PowerShell):
```powershell
New-NetFirewallHyperVRule -Name 'STT' -DisplayName 'STT and WSL ssh' -Direction Inbound -VMCreatorId '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -Protocol TCP -LocalPorts <SSH_PORT>,8000 -RemoteAddresses <LAN_SUBNET>
```
Verify from the control machine that `nc -zv superman <SSH_PORT>` works and that the same test from outside the LAN does not.

## 3a. Survive a reboot
`superman-windows-setup.ps1` also registers a scheduled task, **WSL STT keepalive**, that starts the distro at Windows startup (no login needed) and keeps it running, and sets `vmIdleTimeout=-1` in `.wslconfig`. Docker then starts through systemd and the container's `restart: unless-stopped` brings Speaches back. Re-run the script if you set SUPERMAN up before this was added (it is idempotent).

Test it once: reboot SUPERMAN without logging in, then from the control machine run `curl -s -o /dev/null -w "%{http_code}\n" http://<SERVER_IP>:8000/health`. A 403 means it is up. If it is down, check Task Scheduler for the task's last result and `systemctl is-enabled docker` inside WSL. The task and the `vmIdleTimeout` setting are untested on SUPERMAN.

## 4. Deploy (from the control machine)
```
make stt-api-key          # once; key in ~/.config/pi-patch/stt.env
make deploy-stt           # online deploy
make stt-model            # pulls the English model
make stt-lock             # redeploy with HF_HUB_OFFLINE=1
make pihole-local-dns     # adds stt.pi-patch.lan and superman.pi-patch.lan
make stt-status
make stt-test AUDIO=sample.wav            # should return text
make stt-test AUDIO=sample.wav NOKEY=1    # should be refused (401/403)
```
Uptime Kuma: `ansible-playbook playbooks/uptime-kuma-monitors.yml` adds the monitor.

## 5. Clients
Point each existing open-source client at `http://stt.pi-patch.lan:8000/v1`, the API key, and model `Systran/faster-distil-whisper-large-v3`. Remote devices need WARP on. Android keyboards may refuse plain HTTP: if so the fix is a TLS proxy in front of Speaches (PRD risk 1).

## Troubleshooting (from the first deployment)
- `403 Not authenticated` on any route: the API key is missing or is the wrong one. The container uses the key of the machine that ran `make deploy-stt`.
- Health check fails against `localhost:8000`: the port is published on `<SERVER_IP>` only. Use that address.
- Name `stt.pi-patch.lan` does not resolve: run `make pihole-local-dns` from the control machine, and make sure the device uses Pi-hole for DNS (or use the IP).
- Client says "request failed": check the endpoint ends in `/v1`, the model ID is exactly `Systran/faster-distil-whisper-large-v3`, the key has no stray spaces, and the app allows plain `http://`.
- Container won't start: `docker ps -a` and `docker logs stt` on SUPERMAN.

## Known unverified points
- The container hardening (`read_only`, `cap_drop: ALL`) works with the current image (container starts and transcribes). Anything beyond transcription (for example other model downloads) is untested.
- Whether the model chosen benchmarks best (PRD A4).
