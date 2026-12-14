"""Summarize benchmark CSVs without assuming a fixed number of samples."""

from __future__ import annotations

import csv
from pathlib import Path


def values_from_csv(path: str, column: str) -> list[float]:
    file_path = Path(path)
    if not file_path.exists():
        return []
    with file_path.open(newline="", encoding="utf-8") as source:
        return [float(row[column]) for row in csv.DictReader(source) if row.get(column)]


def percentile(values: list[float], quantile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def report(path: str, column: str, label: str) -> None:
    values = values_from_csv(path, column)
    if not values:
        print(f"{label}: no measurements in {path}")
        return
    p50 = percentile(values, 0.50)
    p95 = percentile(values, 0.95)
    print(f"{label}: n={len(values)}, p50={p50:.1f} ms, p95={p95:.1f} ms")


if __name__ == "__main__":
    report("latency.csv", "server_user_to_bot_speech_ms", "Server user-to-bot speech")
    report(
        "first_audio_chunk.csv",
        "server_vad_stop_to_first_tts_chunk_ms",
        "Server VAD-stop to first TTS chunk",
    )
    report("bargein.csv", "vad_detection_to_bot_stop_ms", "Barge-in stop after VAD detection")
