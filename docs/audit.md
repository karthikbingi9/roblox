> Historical audit of the original reference project. For this upgrade use [the current audit](../ARCHITECTURE.md) and [benchmarks](../BENCHMARKS.md).

# Reference review

Inspected the [reference tree](https://github.com/pedrambuilds/youtube-agent-skill/tree/81ff0e012a2375c3edb882eb546e4f2f8bd9b289), including the two Claude plugin manifests, ignore rules, README, MIT notice, 12 skill definitions, helper programs, templates, JSON dictionaries and six input fixtures. The target initially had only a README heading. No upstream code, text prompts, footage or datasets were incorporated. The [upstream notice](upstream-license.txt) records provenance.

| Component | Mechanism and limitation | Design response |
|---|---|---|
| yt-ideas | outliers.py parses channel view counts and compares to within-channel median. Skips sparse groups. Age and sample bias remain. | Feed owned statistics back as weak evidence. Penalize recent casts. |
| yt-script, yt-hook | Agent-written hooks and voice/channel templates, informed by notes in the user home directory. No timed performance contract. | Enforce short alternating lines and measure the first utterance. |
| yt-human | humanizer.py uses words.json, phrase and Unicode checks, URL masking and readability heuristics. Mechanical edits may change meaning. | Keep a constrained script and derive speech and captions together. |
| yt-title, yt-seo | titlecheck.py uses titles.json and length, repetition and capitalization tests. seocheck.py inspects chapters, descriptions and tags. | Single short title, hook, description and thumbnail brief for each short. |
| yt-thumb | thumbs.py extracts frames with FFmpeg, renders browser layouts and probes files. Browser and codec availability affect output. | Deterministic example stills from rendered frames. Only thumbnail concepts are automated. |
| yt-shorts | shorts.py takes existing video and cue ranges, crops, retimes SRT and tries Chrome or subtitle filters. Can finish without burnt captions. | Start with actual geometry. Require libass and validate the ASS timeline before release. |
| yt-retention | retention.py matches curve drops to transcript intervals and appends notes. Correlation alone cannot explain abandonment. | Keep episode reports distinct from engagement signals. |
| yt-stats, yt-plan, yt-reply | Instructions for signed-in browser reads, scheduling advice and reply drafts. Session and interface dependent. | Explicit API channel checks, local slot reservations and no comment writes. |

The fixtures exercise titles, descriptions, tags, video-tabulated data, a transcript and a curve. The helpers mostly use Python standard libraries, command-line media tools and optional Chrome. There is no shared job database, render graph, dependency lock or transactional upload ledger. File checks and subprocess exit codes help local diagnosis but cannot resume a whole production. The new engine preserves small stage instructions, readable artifacts and explicit release control.

## Selection and costs

Linux validation used Python 3.12, NumPy 2.3.5, SDL2, Mesa llvmpipe and FFmpeg 7.1.6 with libass, libx264 and Flite. Three full-size jobs each took about 51–60 seconds on this shared CPU host, including verification. Allow at least 512 MB free per active job plus history, OS and model storage. No paid service was called. Compute, bandwidth, power and optional model hardware depend on deployment. No models or compiled dependencies are redistributed.

SDL2/OpenGL supports fast local rigid-part rendering. Blender 4.3.2 was present but full path tracing and authored armatures would add render cost. Roblox Studio would require a different client workflow. Piper and Kokoro require separate voice weights and rights review. Whisper and Rhubarb could improve word and phoneme alignment but require additional execution and verification. This build uses Flite and measured speech energy. SQLite ships with Python. Ollama and YouTube are optional. Review each distribution, voice, model, codec and font for your commercial context before redistribution.

Primary references include [Flite terms](https://github.com/festvox/flite/blob/master/COPYING), [FFmpeg legal](https://ffmpeg.org/legal.html), [SDL license](https://www.libsdl.org/license.php), [Ollama generation](https://docs.ollama.com/api/generate) and [YouTube insert](https://developers.google.com/youtube/v3/docs/videos/insert).
