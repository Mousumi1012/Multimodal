# Real-Time Multimodal Voice Agent

A local Pipecat voice assistant with streaming microphone input, camera-frame filtering, visual follow-up context, streamed speech output, barge-in timing, and reproducible CSV measurements.

## What it does

- Uses SmallWebRTC for browser microphone, speaker, and webcam streams.
- Uses Deepgram STT, OpenAI Responses with `gpt-4.1-mini`, and Cartesia streaming TTS.
- Samples video at most twice per second, compares 64×64 grayscale thumbnails, and retains one changed keyframe plus the current view. Attached images are capped at 336 px.
- Replaces old image messages before each model turn while preserving conversational text history.
- Uses Silero VAD with a 100 ms start threshold. Pipecat's normal interruption path cancels generation and playback; an observer records stop time after VAD detects an interruption.
- Writes server-side latency, first TTS chunk, barge-in, and vision-filtering measurements to CSV files.

## Requirements

- Python 3.12 (the project supports Python 3.11–3.14)
- `uv`
- A webcam and microphone
- API keys for Deepgram, OpenAI, and Cartesia
- Headphones for testing

The local SmallWebRTC transport does not require a Daily account. The generated Pipecat Cloud files are optional; this project does not deploy or start paid cloud services.

## Run locally

1. Copy `server/.env.example` to `server/.env` and enter your Deepgram, OpenAI, and Cartesia keys locally. Never commit `.env`.
2. In a terminal, change to `server` and run `uv sync`.
3. Run `uv run bot.py`, or use `run.ps1` on Windows and `run.sh` on macOS/Linux.
4. Open `http://localhost:7860/client`, connect, and allow microphone and camera access. Use headphones.
5. Ask a voice question, enable the camera for visual questions, then ask a follow-up about an earlier view.

The default model is `gpt-4.1-mini`; set `OPENAI_MODEL` in `.env` to compare models. Keep credentials in `.env` or environment variables only.

## Pipeline

```mermaid
flowchart LR
    A[Browser microphone + webcam] --> B[SmallWebRTC]
    B --> C[WatchCamera: sample and filter frames]
    C --> D[Deepgram streaming STT]
    D --> E[Conversation context + Silero VAD]
    E --> F[Attach bounded recent images]
    F --> G[OpenAI Responses vision + language]
    G --> H[Cartesia streaming TTS]
    H --> I[WebRTC audio playback]
    E -. barge-in .-> J[Cancel generation and playback]
    K[Latency / vision / barge-in observers] -.-> E
    K -.-> H
```

## Measurements

The server writes these files in `server/` while the bot is running:

| File | Meaning |
| --- | --- |
| `latency.csv` | Pipecat `UserBotLatencyObserver` user-to-bot speech latency |
| `first_audio_chunk.csv` | VAD-stop to first TTS audio chunk, measured on the server |
| `bargein.csv` | VAD detection to bot-speech stop; this excludes the time before VAD detects speech |
| `vision_metrics.csv` | Frames received/sampled, retained keyframes, and images attached per model turn |

These server measurements do **not** include browser playback or the client↔server network trip, so they are not end-to-end client TTFAB. The sub-500 ms challenge target must be measured from the browser side as well before claiming it was met. The configured 100 ms VAD start threshold is a setting, not a measured detection delay.

Run `uv run stats.py` from `server` to report p50 and p95 for the recorded latency and interruption samples. For a meaningful benchmark, clear old CSVs, use the same 50 spoken prompts for each configuration, record client-side first-audio time separately, and report p50/p95 over multiple runs. Test 20–30 visual prompts (object, color, count, text, before/after) and ten interruptions; mark visual answers correct/incorrect and note false VAD triggers from coughs or keyboard noise.

## Results and limitations

No live measurements are included yet. The Deepgram key is configured in the ignored local `.env`; OpenAI and Cartesia keys are still missing. The managed Windows command sandbox hangs when Python attempts to create its local socket pair, preventing the local asyncio/WebRTC server from starting here. The code and benchmark instrumentation are ready for a normal desktop run; do not report a sub-500 ms result until the client-side measurement is captured.

The Lesson 7 run matrix and fixed prompts are in [`benchmark-plan.md`](benchmark-plan.md). The one-keyframe/336-pixel configuration has passed local helper tests, but visual answer accuracy and its effect on latency are unverified until the live webcam/model pipeline runs.

See [`report.md`](report.md) for the challenge report and [`demo-checklist.md`](demo-checklist.md) for a 3–5 minute demo recording sequence.
