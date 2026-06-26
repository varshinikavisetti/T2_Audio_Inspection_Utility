"""
generate_test_audio.py

Helper script — NOT part of the deliverable pipeline itself.
Generates two synthetic .wav files so audio_inspector.py can be
tested end-to-end without needing real recordings on hand.

Creates:
  1. sample_mono_16k.wav   -> 16 kHz, mono,   16-bit, ~5s  (typical STT/speech input)
  2. sample_stereo_44k.wav -> 44.1 kHz, stereo, 16-bit, ~3s (typical music input)

Usage:
    python generate_test_audio.py
"""

import numpy as np
import soundfile as sf


def generate_sine_wave(freq, duration, sample_rate, channels=1):
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    wave = 0.5 * np.sin(2 * np.pi * freq * t)

    if channels == 2:
        # give the two channels slightly different tones so the
        # waveform plot visibly shows two distinct traces
        left = wave
        right = 0.5 * np.sin(2 * np.pi * (freq * 1.5) * t)
        wave = np.stack([left, right], axis=1)

    return wave.astype(np.float32)


def main():
    # File 1: mono, 16kHz, 16-bit — the format most STT models expect
    mono_audio = generate_sine_wave(freq=440, duration=5.0, sample_rate=16000, channels=1)
    sf.write("sample_mono_16k.wav", mono_audio, 16000, subtype="PCM_16")
    print("Created sample_mono_16k.wav   (16kHz, mono,   16-bit, 5.0s)")

    # File 2: stereo, 44.1kHz, 16-bit — typical music/consumer audio format
    stereo_audio = generate_sine_wave(freq=440, duration=3.0, sample_rate=44100, channels=2)
    sf.write("sample_stereo_44k.wav", stereo_audio, 44100, subtype="PCM_16")
    print("Created sample_stereo_44k.wav (44.1kHz, stereo, 16-bit, 3.0s)")


if __name__ == "__main__":
    main()
