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
    F --> G[Google Gemini vision/language]
    G --> H[Cartesia streaming TTS]
    H --> I[Browser audio playback]
    E -. user interruption .-> J[Pipecat cancellation]
    J -. stop playback .-> I
    K[Latency, frame, and barge-in observers] -.-> E
    K -.-> H
```

# What I built in each phase

## Phase 1: Streaming ingestion and VAD

Configured the Pipecat SmallWebRTC browser transport for audio and video with Deepgram streaming STT and Silero VAD using `start_secs=0.1` and `stop_secs=0.15`. These thresholds are configurable with `VAD_START_SECS` and `VAD_STOP_SECS`.

## Phase 2: Dynamic visual buffering and token optimization

Added a camera processor that inspects frames no more than twice per second. It compares 64×64 grayscale thumbnails, keeps a configurable number of changed keyframes (default one), scales images to at most 336 pixels, and attaches them with the current view. Before each model turn it removes older image messages while preserving text conversation history.

## Phase 3: Pipelined inference and speech

Uses the hosted Deepgram → Google Gemini → Cartesia pipeline. Gemini receives filtered webcam views, and the system instruction requests one short spoken sentence. API calls require active provider credentials and available quota.

## Phase 4: Barge-in and optimization

Pipecat's normal VAD interruption path handles cancellation. A `BargeInTimer` observer records time from `VADUserStartedSpeakingFrame` to `BotStoppedSpeakingFrame`; the configured VAD start threshold is recorded separately. This timing does not include the initial voice-detection delay.

# How I measured

- `latency.csv`: Pipecat `UserBotLatencyObserver` latency on the server.
- `first_audio_chunk.csv`: time from VAD's user-stop frame to the first TTS audio frame on the server.
- `bargein.csv`: time from VAD detection to bot stop.
- `vision_metrics.csv`: frames received and sampled, keyframes retained, and images attached.
- `stats.py`: p50/p95 summaries from the CSV outputs.
- Six local unit tests cover thumbnail reduction, scene differences, image-message filtering, camera limits, and percentile calculation.

The observer metrics are server-side and do not measure the complete client-side time from the end of the user's utterance to audio arriving for playback. A browser-side timer is still needed to measure the challenge's end-to-end TTFAB.

# Results

| Metric | Result |
| --- | --- |
| End-to-end client TTFAB p50 / p95 | Unmeasured; browser playback and client/server transit are excluded from server observers |
| Server user-to-bot speech | n=86; p50=2,904.8 ms; p95=10,736.1 ms |
| Server VAD-stop to first TTS chunk | n=86; p50=2,747.9 ms; p95=10,581.1 ms |
| Visual question accuracy | Unmeasured; no manually scored answer tally was recorded |
| Barge-in stop after VAD detection | n=1; 3.4 ms; insufficient samples for a reliable percentile |
| Frame sampling | 1,012 of 1,388 frames sampled (72.91%); latest logged request attached 2 images |

The server-side speech timings are well above 500 ms, so this run does not meet the latency target. End-to-end TTFAB remains unverified. Image attachment metrics confirm that camera frames reached the model context, but they do not establish visual answer accuracy.

## Lesson 7: one-change-at-a-time log

Use the hosted providers for every row, keep the Gemini model and spoken prompts constant, and change one setting at a time. The current run used 8 keyframes and 336 px images, so it is not the planned 3-keyframe baseline. Controlled comparison trials remain unmeasured.

| Run | Configuration | Server speech p50 / p95 | Visual correct / tested | Status |
| --- | --- | --- | --- | --- |
| Current hosted run | Gemini cascade; 8 keyframes, 336 px, context limit 100 | 2,904.8 / 10,736.1 ms (n=86) | Unmeasured | Recorded; server-side only |
| 3-keyframe baseline | 3 keyframes, 448 px | Unmeasured | Unmeasured | Not run or scored |
| One-keyframe trial | 1 keyframe, 448 px | Unmeasured | Unmeasured | Not run or scored |
| Image-size trial | 1 keyframe, 336 px | Unmeasured | Unmeasured | Not run or scored |

# What did not work

The 500 ms latency target was not achieved in the latest run: server speech p50 was about 2.9 seconds and p95 about 10.7 seconds. End-to-end browser TTFAB and visual answer accuracy were not measured. Only one interruption was timed, so the 3.4 ms result is preliminary. An earlier local-model run was much slower and is separate from these hosted-provider measurements.

# Next improvements

1. Measure end-to-end first-audio time in the browser across repeated turns.
2. Score the already-tested webcam questions against written ground truth and report correct/total.
3. Run at least ten interruptions and report the sample count and timing distribution.
4. Compare controlled keyframe/image-size configurations if time permits, then record the 3–5 minute demo.
