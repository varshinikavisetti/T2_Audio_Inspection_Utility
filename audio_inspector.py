"""
audio_inspector.py

Audio Inspection Utility
-------------------------
Task ID   : T2
Module    : Speech & Audio Processing Pipeline
Author    : Varshini Kavisetti

Reads a .wav file and reports its core digital-audio properties
(sample rate, channel count, duration, bit depth), then generates
and saves a waveform plot and a spectrogram plot for visual inspection.

Usage:
    python audio_inspector.py path/to/file.wav
    python audio_inspector.py path/to/file.wav --output-dir output
"""

import argparse
import json
import os
import sys

import numpy as np
import soundfile as sf
import librosa
import librosa.display
import matplotlib

matplotlib.use("Agg")  # non-interactive backend, safe for headless/script use
import matplotlib.pyplot as plt


# soundfile reports the underlying encoding as a "subtype" string rather
# than a plain bit-depth integer. This maps the common subtypes to bits.
SUBTYPE_BIT_DEPTH = {
    "PCM_S8": 8,
    "PCM_U8": 8,
    "PCM_16": 16,
    "PCM_24": 24,
    "PCM_32": 32,
    "FLOAT": 32,
    "DOUBLE": 64,
}


def get_bit_depth(subtype: str):
    """Translate a soundfile subtype code into a bit-depth integer."""
    return SUBTYPE_BIT_DEPTH.get(subtype, None)


def inspect_audio(file_path: str, output_dir: str = "output"):
    """
    Reads metadata from a .wav file and generates waveform + spectrogram images.

    Returns:
        metadata (dict): {"sample_rate", "channels", "duration_sec", "bit_depth"}
        waveform_path (str): path to saved waveform PNG
        spectrogram_path (str): path to saved spectrogram PNG
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    if not file_path.lower().endswith(".wav"):
        raise ValueError("This utility currently expects a .wav file.")

    # ---------------------------------------------------------------
    # 1. Read metadata directly from the file header (fast, no decode)
    # ---------------------------------------------------------------
    info = sf.info(file_path)
    sample_rate = info.samplerate
    channels = info.channels
    duration_sec = round(info.frames / float(sample_rate), 2)
    bit_depth = get_bit_depth(info.subtype)

    metadata = {
        "sample_rate": sample_rate,
        "channels": channels,
        "duration_sec": duration_sec,
        "bit_depth": bit_depth if bit_depth is not None else "unknown",
    }

    # ---------------------------------------------------------------
    # 2. Load actual audio samples for plotting
    #    sr=None preserves the file's native sample rate (no resampling)
    #    mono=False preserves channel layout for the waveform plot
    # ---------------------------------------------------------------
    y, sr = librosa.load(file_path, sr=None, mono=False)

    # Most STT pipelines downmix to mono before further processing,
    # so the spectrogram is always computed on a mono version.
    y_mono = librosa.to_mono(y) if y.ndim > 1 else y

    os.makedirs(output_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(file_path))[0]

    # ---------------------------------------------------------------
    # 3. Waveform plot (amplitude vs. time)
    # ---------------------------------------------------------------
    plt.figure(figsize=(12, 4))
    if y.ndim > 1:
        time_axis = np.linspace(0, duration_sec, y.shape[1])
        for ch in range(y.shape[0]):
            plt.plot(time_axis, y[ch], label=f"Channel {ch + 1}", alpha=0.7, linewidth=0.8)
        plt.legend(loc="upper right")
    else:
        time_axis = np.linspace(0, duration_sec, len(y))
        plt.plot(time_axis, y, color="steelblue", linewidth=0.8)

    plt.title(f"Waveform — {base_name}")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.tight_layout()
    waveform_path = os.path.join(output_dir, f"{base_name}_waveform.png")
    plt.savefig(waveform_path, dpi=150)
    plt.close()

    # ---------------------------------------------------------------
    # 4. Spectrogram plot (frequency vs. time, color = intensity in dB)
    #    This is the key visual difference from a waveform: a waveform
    #    shows amplitude over time; a spectrogram shows which
    #    frequencies are present at each moment in time.
    # ---------------------------------------------------------------
    stft_result = librosa.stft(y_mono)
    spectrogram_db = librosa.amplitude_to_db(np.abs(stft_result), ref=np.max)

    plt.figure(figsize=(12, 4))
    librosa.display.specshow(spectrogram_db, sr=sr, x_axis="time", y_axis="hz", cmap="magma")
    plt.colorbar(format="%+2.0f dB")
    plt.title(f"Spectrogram — {base_name}")
    plt.tight_layout()
    spectrogram_path = os.path.join(output_dir, f"{base_name}_spectrogram.png")
    plt.savefig(spectrogram_path, dpi=150)
    plt.close()

    return metadata, waveform_path, spectrogram_path


def main():
    parser = argparse.ArgumentParser(
        description="Audio Inspection Utility — prints .wav metadata and saves waveform/spectrogram images."
    )
    parser.add_argument("file_path", help="Path to the input .wav file")
    parser.add_argument(
        "-o", "--output-dir",
        default="output",
        help="Directory to save the waveform and spectrogram images (default: 'output')",
    )
    args = parser.parse_args()

    try:
        metadata, waveform_path, spectrogram_path = inspect_audio(args.file_path, args.output_dir)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)

    print(json.dumps(metadata, indent=2))
    print(f"Waveform image saved to:    {waveform_path}")
    print(f"Spectrogram image saved to: {spectrogram_path}")


if __name__ == "__main__":
    main()
