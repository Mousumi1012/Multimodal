"""Low-rate webcam sampling and bounded image context for Pipecat."""

from __future__ import annotations

import os
import time
from collections import deque

from loguru import logger
from PIL import Image, ImageChops, ImageStat
from pipecat.frames.frames import InputImageRawFrame, LLMContextFrame
from pipecat.processors.frame_processor import FrameProcessor

from metrics import append_csv_row, utc_now


class Camera:
    """Shared, per-session state between the camera sampler and context hook."""

    def __init__(self) -> None:
        self.sample_interval_s = max(0.1, float(os.getenv("VISION_SAMPLE_SECONDS", "0.5")))
        self.max_keyframes = max(1, int(os.getenv("VISION_MAX_KEYFRAMES", "1")))
        self.change_threshold = max(0.0, float(os.getenv("VISION_CHANGE_THRESHOLD", "12")))
        self.image_size = max(128, int(os.getenv("VISION_IMAGE_SIZE", "336")))
        self.latest: InputImageRawFrame | None = None
        self.keyframes: deque[tuple[float, Image.Image]] = deque(maxlen=self.max_keyframes)
        self.last_check = 0.0
        self.last_small: Image.Image | None = None
        self.frames_received = 0
        self.frames_sampled = 0
        self.keyframes_added = 0
        self.last_change = 0.0


def _frame_image(frame: InputImageRawFrame) -> Image.Image:
    image = Image.frombytes(frame.format or "RGB", frame.size, frame.image)
    return image.convert("RGB")


def _small_gray(image: Image.Image) -> Image.Image:
    return image.convert("L").resize((64, 64))


def _change_mean(current: Image.Image, previous: Image.Image | None) -> float:
    if previous is None:
        return 255.0
    return float(ImageStat.Stat(ImageChops.difference(current, previous)).mean[0])


class WatchCamera(FrameProcessor):
    """Observe all incoming frames, but inspect video at a bounded rate."""

    def __init__(self, camera: Camera) -> None:
        super().__init__()
        self.camera = camera

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if not isinstance(frame, InputImageRawFrame):
            await self.push_frame(frame, direction)
            return

        camera = self.camera
        camera.latest = frame
        camera.frames_received += 1
        now = time.monotonic()
        if now - camera.last_check < camera.sample_interval_s:
            return
        camera.last_check = now

        try:
            image = _frame_image(frame)
            small = _small_gray(image)
        except (OSError, TypeError, ValueError) as exc:
            logger.debug("Skipping an unsupported camera frame: {}", exc)
            return

        camera.frames_sampled += 1
        change = _change_mean(small, camera.last_small)
        camera.last_change = change
        if change >= camera.change_threshold:
            image.thumbnail((camera.image_size, camera.image_size))
            camera.keyframes.append((now, image.copy()))
            camera.last_small = small
            camera.keyframes_added += 1


def _has_image(message) -> bool:
    if not isinstance(message, dict):
        return False
    content = message.get("content")
    if not isinstance(content, list):
        return False
    return any(
        isinstance(part, dict) and part.get("type") in {"image_url", "input_image", "image"}
        for part in content
    )


def _same_view(left: Image.Image, right: Image.Image) -> bool:
    left_small = _small_gray(left)
    right_small = _small_gray(right)
    return _change_mean(left_small, right_small) < 2.0


class AttachImages(FrameProcessor):
    """Replace prior camera images with recent keyframes plus the live view."""

    def __init__(self, camera: Camera) -> None:
        super().__init__()
        self.camera = camera

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        camera = self.camera

        if isinstance(frame, LLMContextFrame) and camera.latest is not None:
            context = frame.context
            # Keep conversation text while bounding the number of old images.
            context.set_messages([m for m in context.get_messages() if not _has_image(m)])

            try:
                current = _frame_image(camera.latest)
            except (OSError, TypeError, ValueError) as exc:
                logger.warning("Could not attach the current camera frame: {}", exc)
                await self.push_frame(frame, direction)
                return

            current.thumbnail((camera.image_size, camera.image_size))
            keyframes = list(camera.keyframes)
            if keyframes and _same_view(keyframes[-1][1], current):
                keyframes = keyframes[:-1]

            views = [
                ("Earlier camera view", image) for _, image in keyframes[-camera.max_keyframes :]
            ]
            views.append(("Current camera view", current))

            for label, image in views:
                image = image.convert("RGB")
                await context.add_image_frame_message(
                    format="RGB",
                    size=image.size,
                    image=image.tobytes(),
                    text=label,
                )

            sampling_ratio = (
                camera.frames_sampled / camera.frames_received if camera.frames_received else 0.0
            )
            append_csv_row(
                "vision_metrics.csv",
                (
                    "timestamp_utc",
                    "frames_received",
                    "frames_sampled",
                    "sampling_ratio",
                    "keyframes_added",
                    "keyframes_retained",
                    "images_attached",
                    "last_sample_change_mean",
                ),
                (
                    utc_now(),
                    camera.frames_received,
                    camera.frames_sampled,
                    f"{sampling_ratio:.4f}",
                    camera.keyframes_added,
                    len(keyframes),
                    len(views),
                    f"{camera.last_change:.2f}",
                ),
            )

        await self.push_frame(frame, direction)
