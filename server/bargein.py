"""Measure how quickly Pipecat stops bot speech after VAD detects barge-in."""

from __future__ import annotations

import os
import time

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed

from metrics import append_csv_row, utc_now


class BargeInTimer(BaseObserver):
    """Record VAD-detection-to-playback-stop time for interruptions."""

    def __init__(self) -> None:
        # A frame crosses several processors. Count its first push only.
        super().__init__(observe_every_push=False)
        self.bot_talking = False
        self.detected_at: float | None = None

    async def on_push_frame(self, data: FramePushed) -> None:
        frame = data.frame

        if isinstance(frame, BotStartedSpeakingFrame):
            self.bot_talking = True
            return

        if isinstance(frame, VADUserStartedSpeakingFrame):
            if self.bot_talking and self.detected_at is None:
                self.detected_at = time.perf_counter()
            return

        if isinstance(frame, BotStoppedSpeakingFrame):
            if self.detected_at is not None:
                elapsed_ms = (time.perf_counter() - self.detected_at) * 1000
                append_csv_row(
                    "bargein.csv",
                    (
                        "timestamp_utc",
                        "vad_detection_to_bot_stop_ms",
                        "vad_start_secs_configured",
                    ),
                    (
                        utc_now(),
                        f"{elapsed_ms:.1f}",
                        os.getenv("VAD_START_SECS", "0.1"),
                    ),
                )
                print(f"BARGE-IN: stopped {elapsed_ms:.0f} ms after VAD detection")

            self.bot_talking = False
            self.detected_at = None
