"""Small, append-only measurement helpers for the voice-agent demo."""

from __future__ import annotations

import csv
import time
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from pipecat.frames.frames import TTSAudioRawFrame, VADUserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def append_csv_row(path: str | Path, headers: Sequence[str], values: Sequence[object]) -> None:
    """Append one CSV record and write the header for a new file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    write_header = not target.exists() or target.stat().st_size == 0
    with target.open("a", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        if write_header:
            writer.writerow(headers)
        writer.writerow(values)


class FirstAudioChunkObserver(BaseObserver):
    """Measure server-side VAD-stop to the first TTS audio chunk.

    This records when the TTS service emits audio. It does not include browser
    playback or the network trip to the browser, so it is not an end-to-end
    client TTFAB measurement.
    """

    def __init__(self) -> None:
        super().__init__(observe_every_push=False)
        self._user_finished_at: float | None = None

    async def on_push_frame(self, data: FramePushed) -> None:
        frame = data.frame
        if isinstance(frame, VADUserStoppedSpeakingFrame):
            self._user_finished_at = time.perf_counter()
            return

        if self._user_finished_at is not None and isinstance(frame, TTSAudioRawFrame):
            if not frame.audio:
                return
            elapsed_ms = (time.perf_counter() - self._user_finished_at) * 1000
            append_csv_row(
                "first_audio_chunk.csv",
                ("timestamp_utc", "server_vad_stop_to_first_tts_chunk_ms"),
                (utc_now(), f"{elapsed_ms:.1f}"),
            )
            print(f"FIRST TTS CHUNK: {elapsed_ms:.0f} ms after VAD stop (server-side)")
            self._user_finished_at = None
