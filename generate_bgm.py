#!/usr/bin/env python3
"""Generate a gentle instrumental loop inspired by 慢慢喜欢你."""

from __future__ import annotations

import math
import struct
import subprocess
import wave
from pathlib import Path

SAMPLE_RATE = 44100
OUTPUT_WAV = Path("music/慢慢喜欢你.wav")
OUTPUT_MP3 = Path("music/慢慢喜欢你.mp3")

# Approximate opening melody (pitch, beats). C major feel, slow ballad tempo.
# Opening + chorus feel of 慢慢喜欢你 (instrumental approximation).
MELODY = [
    (523.25, 1.2),
    (587.33, 0.6),
    (659.25, 1.2),
    (587.33, 0.6),
    (523.25, 1.2),
    (493.88, 0.8),
    (523.25, 1.4),
    (587.33, 0.6),
    (659.25, 0.6),
    (698.46, 1.6),
    (659.25, 0.6),
    (587.33, 1.2),
    (523.25, 1.2),
    (493.88, 0.6),
    (440.0, 1.2),
    (493.88, 0.6),
    (523.25, 2.2),
    (587.33, 0.6),
    (659.25, 1.2),
    (698.46, 1.2),
    (784.0, 1.6),
    (698.46, 0.6),
    (659.25, 1.2),
    (587.33, 1.2),
    (523.25, 2.2),
    (659.25, 0.8),
    (698.46, 0.8),
    (784.0, 1.2),
    (880.0, 1.6),
    (784.0, 0.8),
    (698.46, 1.2),
    (659.25, 1.6),
    (587.33, 2.4),
]

BEAT_SECONDS = 0.62
PAD = [(261.63, 4.0), (329.63, 4.0), (392.0, 4.0)]


def note_sample(frequency: float, duration: float, volume: float = 0.22) -> list[float]:
    count = int(duration * SAMPLE_RATE)
    samples: list[float] = []
    for index in range(count):
        t = index / SAMPLE_RATE
        envelope = min(1.0, t * 8.0) * min(1.0, (duration - t) * 4.0)
        body = math.sin(2 * math.pi * frequency * t)
        harmonic = 0.18 * math.sin(2 * math.pi * frequency * 2 * t)
        samples.append((body + harmonic) * envelope * volume)
    return samples


def pad_sample(frequency: float, duration: float, volume: float = 0.05) -> list[float]:
    count = int(duration * SAMPLE_RATE)
    return [
        math.sin(2 * math.pi * frequency * (index / SAMPLE_RATE)) * volume
        for index in range(count)
    ]


def build_track() -> list[float]:
    track: list[float] = []
    for frequency, beats in PAD:
        track.extend(pad_sample(frequency, beats * BEAT_SECONDS))

    for frequency, beats in MELODY:
        track.extend(note_sample(frequency, beats * BEAT_SECONDS))

    # Repeat once for a longer loop.
    melody_only = track[len(track) // 3 :]
    track.extend(melody_only)
    return track


def write_wav(samples: list[float], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(abs(sample) for sample in samples) or 1.0
    normalized = [int(sample / peak * 28000) for sample in samples]

    with wave.open(str(path), "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        frames = b"".join(struct.pack("<h", sample) for sample in normalized)
        wav_file.writeframes(frames)


def write_mp3(wav_path: Path, mp3_path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(wav_path),
            "-codec:a",
            "libmp3lame",
            "-qscale:a",
            "4",
            str(mp3_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main() -> None:
    samples = build_track()
    write_wav(samples, OUTPUT_WAV)
    write_mp3(OUTPUT_WAV, OUTPUT_MP3)
    print(f"Wrote {OUTPUT_MP3} ({OUTPUT_MP3.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
