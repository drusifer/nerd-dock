# PRD: Self-hosted speech-to-text (Speaches on SUPERMAN)

| | |
|---|---|
| Owner | Cypher (PM); implementation Tank (DevOps) |
| Status | v4. Deployed and working on SUPERMAN (first transcription verified 2026-11-12 with `make stt-test`; a dictation client confirmed working). Remaining items are in section 8. |
| Scope | Unrelated to the T3 pod. |
| Note | `agents/templates` has no PRD template and the repo has no `docs/PRD.md`, so this uses a standard PRD layout. Say if you want a different structure. |

## 1. Problem and goal
Dictation by voice, using only free, open-source models that run on hardware the user owns. No cloud transcription service and no per-use cost. It must work at home and away from home.

## 2. Users and use cases
One user (the operator), on several devices.
- U1. At home on a laptop or PC, including SUPERMAN, where the model runs.
- U2. Away from home, on a laptop and on Android, through the existing Cloudflare WARP setup.
- U3. Android at home, on the LAN.

## 3. Requirements

### Functional
- F1. Speaches (open source, faster-whisper) serves transcription from SUPERMAN's GPU, in a WSL2 container.
- F2. OpenAI-compatible endpoint (`/v1/audio/transcriptions`), so off-the-shelf dictation clients work.
- F3. One stable address for every client, local or remote: a Pi-hole name (for example `stt.pi-patch.lan`) pointing at SUPERMAN's LAN IP.
- F4. Remote clients reach it through WARP and the existing tunnel connector, which already routes <LAN_SUBNET> (`terraform/tunnel.tf`, `warp_profile.tf`). No Terraform change expected.

### Non-functional
- N1. Offline and free: models are pre-pulled, then the container runs with `HF_HUB_OFFLINE=1` or no outbound network. No cloud fallback.
- N2. Accuracy first, then latency: the largest Whisper model that fits 8 GB VRAM (English only, confirmed 2026-11-12; candidates include distil-large-v3 and large-v3-turbo; benchmark before committing).
- N3. Authentication with the Speaches `API_KEY` (32+ random chars), created by a make target and never committed.
- N4. LAN only: Windows firewall scoped to <LAN_SUBNET> on the Private profile. No public exposure.
- N5. Hardened container in a dedicated WSL distro (no Docker Desktop). Exact flags are proposals until tested.
- N6. Managed like the rest of the repo: Ansible group and playbook, make targets, Pi-hole and Uptime Kuma entries, docs, `make lint`.

### Clients (confirmed 2026-11-12)
- C1. Android is in scope.
- C2. Existing open-source clients on every device. No custom app or client is written. Candidates: Whispering (desktop); Android keyboards such as Voice Keyboard, Polished Recognition, whisper-to-input (maintenance unchecked). A client must accept a custom OpenAI-compatible endpoint and an API key.

### Out of scope (not selected by the user)
Writing any client; multilingual support, live streaming transcripts, calls from cluster services, a cloud or cluster fallback.

## 4. Environment: SUPERMAN (captured 2026-11-12)
| Item | Value |
|---|---|
| OS | Windows 11 Pro |
| CPU / RAM | 16 cores / 32 threads, 64 GB |
| GPU | NVIDIA GeForce RTX 4060 (8 GB) |
| LAN IP | `<SERVER_IP>` (reserved on the router) |
| Virtualization | A hypervisor is present, so WSL2 is expected to work |

The address is reserved on the router (confirmed 2026-11-12), and the name `superman.lan` resolves from the control machine. Use the name `superman` as the Ansible host and for the Pi-hole record, so the IP is not hard-coded.

## 4a. Deployment
Ansible runs from the control machine (where `make` is run). SUPERMAN is a new `gpu_hosts` inventory group, reached over SSH into the WSL distro. Confirmed 2026-11-12.

## 5. Acceptance criteria
Status as of the first deployment:
- A1. Transcription from SUPERMAN and from a client app on the LAN: **verified** (`make stt-test` returned the test sentence; a dictation client works). Not yet verified from a laptop or Android on WARP away from home.
- A2. Request without the API key refused: **verified** (`/health` and `/v1/models` return 403 "Not authenticated"). Not yet verified from outside <LAN_SUBNET>.
- A3. Works with the container's network blocked: **not done** (run `make stt-lock`, then re-test).
- A4. Benchmark of the chosen model on a real recording (word error rate and latency): **not done**.
- A5. `make lint` passes: **verified**. `deploy-stt` idempotent: re-run and confirm.

## 6. Risks
1. Plain HTTP puts the API key in cleartext on the LAN. Android clients may refuse cleartext. Fallback: a TLS proxy (Caddy) in front. Still open for Android.
2. Remote use depends on the tunnel and the WARP connector. Behaviour for clients already on the LAN is unverified.
3. ~~WSL mirrored mode may need a Hyper-V firewall inbound rule.~~ Reachable from the LAN after setup (verified from the control machine on port 8000).
4. ~~GPU passthrough into WSL.~~ Container starts and transcribes; GPU use not separately measured.

## 7. Lessons from the first deployment
- Speaches requires the API key on **every** route, including `/health` (403 without it). Health checks must send the key; Uptime Kuma accepts 403 as "up".
- The container is published on the LAN IP only, so `localhost:8000` does not answer. Local health checks use `<SERVER_IP>`.
- Ansible `vars_files` outrank inventory variables, so per-inventory overrides must not also be defined in `vars/stt.yml`.
- Each machine that runs `make stt-api-key` creates its own key. The container uses the key of the machine that deployed it; copy that `stt.env` to any other machine that runs the make targets (mode 600, never in git).
- `stt.pi-patch.lan` and `superman.pi-patch.lan` resolve only for devices that use Pi-hole (LAN clients pointed at it, and WARP). The control machine and any device on router DNS must use `<SERVER_IP>`.
- The client needs the model ID `Systran/faster-distil-whisper-large-v3` entered exactly, and the endpoint `http://<host>:8000/v1`.

## 8. Remaining
- `make stt-lock` (offline), then re-run `make stt-test`.
- Test from a laptop and Android on WARP away from home; decide on TLS if Android refuses `http://`.
- Add the Uptime Kuma monitor (`ansible-playbook playbooks/uptime-kuma-monitors.yml`).
- Benchmark the model against a real recording (A4).
- Confirm the setup scripts ran cleanly on SUPERMAN and fold any manual fixes back into `scripts/`.
