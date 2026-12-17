# Operator guide

## Requirements and diagnostics

Start with a four-core machine, 8 GB of RAM and at least 2 GB free as a practical starting point for rendering. Model requirements are additional. On Debian-based Linux use bash install.sh. On other Linux distributions install Python, venv, SDL2, Mesa EGL/GL, DejaVu Sans, FFmpeg and ffprobe with Flite, libass, loudnorm, libx264 and AAC support. Create a virtual environment and install requirements.txt. Direct Python requirements are pinned. Native packages and transitive dependencies vary by distribution.

For Windows try Python 3.12 x64 with the py launcher, PowerShell, winget and a compatibility OpenGL driver. Run `.\install.ps1` then `.\.venv\Scripts\python.exe run.py --doctor`. FFmpeg builds differ. If Flite is unavailable, use an Ubuntu installation or WSL with Mesa. Windows, hardware GPU, clean package installs, agent hosts, real Ollama responses and live OAuth were not verified in this environment.

```sh
python run.py --doctor
python -m unittest discover -s tests -v
python run.py --generate --device cpu
python run.py --resume
python run.py --inspect JOB
```

Replace JOB with the printed ID. On Linux CPU mode requests software Mesa. Auto accepts the selected driver. GPU mode rejects known software renderers. When offscreen initialization fails on a workstation try SDL_VIDEODRIVER=x11 with a running X server. The renderer uses compatibility OpenGL display lists. Balanced encoding requests four x264 threads. Use the preview preset to reduce pixel cost.

## Data flow

1. run.py merges JSON overrides with config/default.json. studio/story.py selects unused examples or asks the local model for several candidates, validates them and ranks hook length, questions, cast novelty and length. The last twelve endings and optional local feedback inform generation. Match detection compares text in this checkout only.
2. SQLite reserves a job before production. A story has title, place, two cast keys and alternating lines. Add an actor to config/cast.json as an array of personality, Flite voice (slt/rms/awb), pitch ratio, skin, hair and coat RGB hex strings, hairstyle index 0–3, size and gesture energy. Avoid extreme ratios. Change IDs for redesigns to preserve history.
3. studio/audio.py measures each synthesized phrase, writes mono PCM, generates music, impacts and captions, and stores a 50 Hz envelope in board.json. Adjust pitch/speed by mood in speak. The timeline starts with a short lead-in. Punctuation controls most expression. Check ambiguous pronunciations by ear.
4. studio/scene.py builds the set and a hierarchy of torso, limb and face transforms. Edit places and stage together. Several of the 13 presets share indoor or outdoor geometry. The walking area is kept clear by layout. No general collision solver, IK, detailed hand grasp, physical cloth, true optical depth of field or phoneme recognizer is present. Actions include turn, wave, jump, walk, run, sit and idle. The automatic director uses a subset. Customize action and shot selection in produce. The same two actors remain on stage.
5. studio/render.py streams raw RGB to FFmpeg without a frame directory. studio/quality.py decodes the movie and measures frame differences, brightness, durations, waveform correlation, stream properties and caption source timing. It checks registry values against the board. It cannot detect every bad pose, occlusion, visible subtitle issue, broken texture or copied idea. Scores use action and shot diversity, script form, mood variety and other proxies. Review output visually and audibly.
6. Only passing drafts become final.mp4. Keep metadata.json, story.json, board.json, edit.ass, mix.wav and quality.json with the master. The examples omit mouth sample arrays from shots.json for readability.

## Maintenance and recovery

Use one worker per checkout. Stop automation with Ctrl+C. The interval is seconds between batches. maxSeconds limits the render subprocess per attempt. reserveMB checks free disk before each attempt. Watch output/events.jsonl for failure and stopped events. There is no remote notification service. Archive finished jobs to reclaim disk and keep output/studio.sqlite for duplicate checks.

Resume selects pending jobs first, then failed jobs. Automation reclaims pending jobs before new work and stops after three consecutive failed cycles with a model. A render failure keeps hash-verified board, mix and captions. A missing or incompatible checkpoint rebuilds them. Use the same profile and device when resuming. Repeated failures require intervention. For a long script shorten lines, for a failed hook reduce the first phrase, and for a broken GL driver switch devices. Use a new script for editorial changes. No automatic semantic rewrite is guaranteed. No automatic frame-level recovery. A ready job can be checked again using --inspect.

## Agent setup

From the root run one of the following commands, then reload the host and verify discovery. The installer copies skills into the chosen project directory. It refuses to replace differing files.

```sh
python agents.py codex
python agents.py antigravity
python agents.py gemini
python agents.py claude
```

Codex and Antigravity use .agents/skills, Gemini uses .gemini/skills and Claude uses .claude/skills. These are instruction packs that use a shared CLI. Ask master-orchestrator to create one episode, check its artifacts and stop for review. See [Agent Skills](https://agentskills.io/specification), [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/), [Claude Code](https://code.claude.com/docs/en/skills), [Antigravity](https://antigravity.google/docs/skills/) and [Codex](https://developers.openai.com/codex/skills/).

## YouTube opt-in

1. Enable YouTube Data API v3 in your own Google project. Configure desktop OAuth consent and download a desktop client JSON outside this checkout. Set STUDIO_CLIENT and STUDIO_OAUTH in the shell to absolute private paths. The second path must be a new file. No automatic .env loading.
2. Install with `python -m pip install -r requirements-youtube.txt`. Run `python authorize.py` on a trusted computer. Protect the authorized refresh token and revoke it when no longer needed.
3. In local.json set channel to the expected channel ID. Choose the IANA timezone and slots in HH:MM format. Default slots are 05:00, 07:00 and 09:00 in Asia/Kolkata. The first unreserved slot more than 30 minutes ahead wins. Only local reservations are consulted. Confirm the channel calendar first.
4. Inspect the full video, title, description, licensing, audience, disclosure requirements and the intended slot. Set madeForKids and synthetic to accurate booleans for this upload. Enable publish only after authorization. Run `python run.py --config local.json --publish JOB --approve SHA256` using the reviewed report hash. Each upload needs its own approval. Normal generation never uploads.
5. The client verifies the authenticated channel, rechecks the MP4, reserves its hash and slot and requests private scheduled publication. Verify the returned status in YouTube Studio. Unverified projects may be restricted to private uploads. If upload state is uncertain, reconcile the reservation against Studio before any further attempt. Never delete the ledger just to retry. Use `python run.py --config local.json --analytics` to retrieve available video statistics for up to 20 tracked uploads. These are basic counts, with no retention or revenue data.

Respect quotas, rights, spam rules and [YouTube API policies](https://developers.google.com/youtube/terms/developer-policies). Review [status fields](https://developers.google.com/youtube/v3/docs/videos#status) before enabling this experimental integration.

## Stage contract

Read the stage-specific brief above the handoff in each skill. Work from the checkout root with config/default.json and optional local.json. Require a passing doctor before rendering. Treat model responses as data and validate with studio.story.check. Return the stage name, job ID when assigned, artifact path or inline result, evidence, failed checks and next owner. Reuse existing artifacts only through validated checkpoints. On failure preserve the job, report the exact check to error-recovery and stop downstream work. Only the publisher may schedule a separately authorized master.

For an optional fallback set `"offlineFallback": true` in local.json. On model connection errors without an explicit idea the planner may use an unused example. It stops once the finite set runs out. Use an Ollama version supporting JSON Schema output. Review the license for the installed model separately.

## Linux user service

For a checkout at ~/roblox with a working model in local.json, run these commands after testing generation. Adjust the two paths in the unit for a different checkout.

```sh
mkdir -p ~/.config/systemd/user
cp deploy/blockstage.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now blockstage
journalctl --user -u blockstage -n 30
systemctl --user disable --now blockstage
```

The last command stops and disables the service. Stop it before manual recovery. Run `python run.py --config local.json --resume` to retry a failed job. Check free disk and events.jsonl first. The service generates only. A user manager must remain active for unattended operation.
