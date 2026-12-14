# Goal

Build a real-time multimodal voice assistant that accepts streaming microphone and webcam input, keeps context between turns, streams speech output, and measures latency and interruptions.

# Architecture

```mermaid
flowchart LR
    A[Browser audio/video] --> B[SmallWebRTC transport]
    B --> C[Video sampler and keyframe buffer]
    C --> D[Deepgram streaming STT]
    D --> E[Conversation context and Silero VAD]
    E --> F[Attach current + recent views]
    F --> G[OpenAI Responses vision/language]
    G --> H[Cartesia streaming TTS]
    H --> I[Browser audio playback]
    E -. user interruption .-> J[Pipecat cancellation]
    J -. stop playback .-> I
    K[Latency, frame, and barge-in observers] -.-> E
    K -.-> H
```

# What I built in each phase

## Phase 1: Streaming ingestion and VAD

Used the Pipecat SmallWebRTC browser transport for audio and video. The pipeline uses Deepgram streaming STT and Silero VAD with `start_secs=0.1`. The setting is configurable with `VAD_START_SECS`.

## Phase 2: Dynamic visual buffering and token optimization

Added a camera processor that inspects frames no more than twice per second. It compares 64×64 grayscale thumbnails, keeps one changed keyframe, scales images to at most 336 pixels, and attaches it with the current view. Before each model turn it removes older image messages while preserving text conversation history.

## Phase 3: Pipelined inference and speech

Kept the scaffold's streaming Deepgram → OpenAI Responses → Cartesia pipeline and set the default OpenAI model to `gpt-4.1-mini`. The system instruction requests one short spoken sentence and uses camera views for grounded follow-ups.

## Phase 4: Barge-in and optimization

Pipecat's normal VAD interruption path handles cancellation. A `BargeInTimer` observer records time from `VADUserStartedSpeakingFrame` to `BotStoppedSpeakingFrame`; the configured VAD start threshold is recorded separately. This timing does not include the initial voice-detection delay.

# How I measured

- `latency.csv`: Pipecat `UserBotLatencyObserver` latency on the server.
- `first_audio_chunk.csv`: time from VAD's user-stop frame to the first TTS audio frame on the server.
- `bargein.csv`: time from VAD detection to bot stop.
- `vision_metrics.csv`: frames received and sampled, keyframes retained, and images attached.
- `stats.py`: p50/p95 summaries from the CSV outputs.
- Six local unit tests cover thumbnail reduction, scene differences, image-message filtering, camera limits, and percentile calculation.

The observer metrics exclude browser playback and the client/server trip. A client-side timer still needs to be recorded before evaluating the required end-to-end TTFAB target.

# Results

| Metric | Result |
| --- | --- |
| End-to-end client TTFAB p50 / p95 | Not measured yet |
| Server VAD-stop to first TTS chunk p50 / p95 | Not measured yet |
| Visual question accuracy | Not measured yet |
| Barge-in stop p50 / p95 | Not measured yet |
| Frame sampling ratio | Not measured yet |

No performance claim is made until live runs produce measurements.

## Lesson 7: one-change-at-a-time log

The short-answer instruction and `gpt-4.1-mini` were already configured before this optimization pass, so there is no comparable pre-change latency for those two changes. The webcam reductions below are applied, but live timing and answer accuracy are pending. Use the same ten recordings and camera setup in [`benchmark-plan.md`](benchmark-plan.md) for each row.

| Run | Single change from preceding configuration | TTFAB p50 / p95 | Visual correct / 10 | Status |
| --- | --- | --- | --- | --- |
| Baseline | Existing short-answer prompt, `gpt-4.1-mini`, 3 keyframes, 448 px | Not measured | Not measured | No live run |
| Keyframe trial | 3 → 1 keyframe; keep 448 px | Not measured | Not measured | Local unit test passed; live run blocked |
| Image-size trial | 448 → 336 px; keep 1 keyframe | Not measured | Not measured | Local unit test passed; live run blocked |

# What did not work

The live bot could not be run in the managed command sandbox: Python hangs while creating a Windows local socket pair for its asyncio event loop. A Deepgram key is in the ignored local `.env`, but OpenAI and Cartesia keys are still missing. The async cancellation lesson passed when run outside the restricted sandbox and printed only “Listening done.” Run the project on the normal desktop after adding the remaining keys to `server/.env`.

# Next improvements

1. Run the scripted 50-prompt voice benchmark and record end-to-end first-audio time in the browser.
2. Test 20–30 webcam scenarios with keyframe filtering on and off; calculate accuracy and image-reduction rates.
3. Run ten interruptions, capture VAD detection delay and stop time, and tune false-trigger behavior.
4. Record the 3–5 minute demo and fill in the measured results above.
