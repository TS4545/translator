#!/usr/bin/env python3
"""Realtime microphone listener.

Captures audio from the default input device, prints a live level meter,
and can optionally record to a WAV file.
"""

from __future__ import annotations

import argparse
import math
import queue
import sys
import time
import wave
from dataclasses import dataclass
from typing import Optional


@dataclass
class AudioLevels:
    rms: float
    peak: float


def compute_levels(frame_bytes: bytes, sample_width: int = 2) -> AudioLevels:
    """Compute RMS and peak levels for signed PCM bytes."""
    if sample_width != 2:
        raise ValueError("Only 16-bit PCM is supported.")

    if not frame_bytes:
        return AudioLevels(rms=0.0, peak=0.0)

    samples = memoryview(frame_bytes).cast("h")
    peak = max(abs(sample) for sample in samples)
    mean_square = sum(sample * sample for sample in samples) / len(samples)
    rms = math.sqrt(mean_square)
    scale = 32768.0
    return AudioLevels(rms=rms / scale, peak=peak / scale)


def render_meter(level: float, width: int = 40) -> str:
    filled = min(width, max(0, int(level * width * 1.8)))
    return "█" * filled + "░" * (width - filled)


def create_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Listen to live microphone audio.")
    parser.add_argument("--samplerate", type=int, default=16000, help="Sample rate (Hz).")
    parser.add_argument("--channels", type=int, default=1, help="Input channels.")
    parser.add_argument("--blocksize", type=int, default=1024, help="Frames per callback.")
    parser.add_argument("--duration", type=float, default=0.0, help="Stop after N seconds (0 = infinite).")
    parser.add_argument("--save", type=str, default="", help="Optional WAV path to save audio.")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = create_arg_parser()
    args = parser.parse_args(argv)

    try:
        import sounddevice as sd
    except Exception:
        print(
            "Missing dependency: sounddevice. Install with `pip install sounddevice`.",
            file=sys.stderr,
        )
        return 2

    q: "queue.Queue[bytes]" = queue.Queue()

    def callback(indata, frames, _time_info, status) -> None:
        if status:
            print(f"audio status: {status}", file=sys.stderr)
        q.put(bytes(indata))

    wave_file = None
    if args.save:
        wave_file = wave.open(args.save, "wb")
        wave_file.setnchannels(args.channels)
        wave_file.setsampwidth(2)
        wave_file.setframerate(args.samplerate)

    print("Listening... press Ctrl+C to stop")
    start = time.time()

    try:
        with sd.RawInputStream(
            samplerate=args.samplerate,
            channels=args.channels,
            dtype="int16",
            blocksize=args.blocksize,
            callback=callback,
        ):
            while True:
                frame_bytes = q.get()
                if wave_file:
                    wave_file.writeframes(frame_bytes)

                levels = compute_levels(frame_bytes)
                meter = render_meter(levels.rms)
                sys.stdout.write(
                    f"\rRMS {levels.rms:0.3f}  PEAK {levels.peak:0.3f} |{meter}|"
                )
                sys.stdout.flush()

                if args.duration > 0 and (time.time() - start) >= args.duration:
                    break
    except KeyboardInterrupt:
        pass
    finally:
        if wave_file:
            wave_file.close()
        print("\nStopped.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
