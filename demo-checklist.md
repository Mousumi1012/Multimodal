# Demo recording checklist (3–5 minutes)

Before recording, add the three API keys to `server/.env`, run `uv sync`, and start the bot. Open `http://localhost:7860/client`, allow the microphone and camera, wear headphones, and keep the terminal visible beside the browser.

1. Ask a short voice-only question and show the bot's streamed spoken reply.
2. Enable the webcam and ask “What am I holding?”
3. Move the object away and ask “What was I holding before?” to demonstrate visual context across turns.
4. Ask for a long story and interrupt the bot twice; show the `BARGE-IN` timings in the terminal.
5. Ask two more questions and show `LATENCY` and `FIRST TTS CHUNK` lines.
6. Show `vision_metrics.csv` and `bargein.csv`; state that the server timing excludes browser/network delay and include a separate browser-side TTFAB measurement in the report.
