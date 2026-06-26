# T2 — Audio Inspection Utility

**Module:** Speech & Audio Processing Pipeline
**Assigned to:** Varshini Kavisetti
**Difficulty:** Easy | **Duration:** 3–4 Days

---

## 1. Problem Statement

Every later task in the Speech & Audio Processing pipeline (preprocessing,
diarization, noise detection) assumes a working understanding of how audio
is digitally represented. This utility is the foundation layer: given a
`.wav` file, it must report the file's core digital-audio properties —
**sample rate, channel count, duration, and bit depth** — and produce two
visual representations of the signal: a **waveform** and a **spectrogram**.

This README also documents the conceptual background (the "What to Learn"
section of the task) so the reasoning behind the implementation is explicit,
not just the code.

---

## 2. Core Concepts

**Analog vs. Digital Audio & Sampling**
Sound in the real world is a continuous (analog) pressure wave. To store it
digitally, we measure ("sample") the wave's amplitude at regular intervals.
- **Sample rate** — how many samples are taken per second, in Hz. Higher
  sample rate = more accurate reproduction of high frequencies.
- **Bit depth** — how many bits are used to represent each sample's
  amplitude value. Higher bit depth = finer amplitude resolution = lower
  quantization noise (e.g., 16-bit gives 65,536 possible amplitude levels).

**Common Sample Rates**
| Rate | Typical Use | Why |
|---|---|---|
| 8 kHz | Telephone audio | Human speech intelligibility needs only ~4kHz bandwidth (Nyquist) |
| 16 kHz | Speech/STT models (Whisper, wav2vec2, etc.) | Captures full speech frequency range without the overhead of higher rates |
| 44.1 kHz | Music (CD quality) | Covers the full human hearing range (~20kHz) per the Nyquist theorem |

Most STT models are trained on 16kHz audio because human speech energy is
concentrated below 8kHz, and 16kHz comfortably captures that range (Nyquist:
sample rate must be ≥ 2× the highest frequency of interest) without the
extra compute cost of processing 44.1kHz audio for no real accuracy gain.

**Mono vs. Stereo**
Mono = 1 channel, Stereo = 2 (left/right) channels. STT pipelines almost
always convert audio to mono before feature extraction because spoken
content is identical (or near-identical) across channels, and models are
trained on a single channel — keeping stereo only doubles compute with no
benefit to transcription accuracy.

**Waveform vs. Spectrogram**
- A **waveform** plots amplitude vs. time — it shows *how loud* the signal
  is at each moment, but not *what frequencies* make it up.
- A **spectrogram** plots frequency vs. time, with color representing
  intensity (dB) — it's computed via the Short-Time Fourier Transform
  (STFT), which breaks the signal into short overlapping windows and
  computes the frequency content of each. This reveals patterns (like
  speech formants, pitch, or background noise) that are invisible in a
  raw waveform.

**Libraries for Reading Audio Metadata**
- `soundfile` — fast, reads header metadata (sample rate, channels,
  frames, encoding subtype) without decoding the full file. Used here for
  metadata extraction.
- `librosa` — built for audio analysis/ML; used here to load sample data
  for plotting and to compute the STFT for the spectrogram.
- `wave` (Python stdlib) — basic built-in option, works only with PCM
  `.wav` files, no compressed format support.

---

## 3. Project Structure

```
T2_Audio_Inspection_Utility/
├── audio_inspector.py        # Main utility — run this
├── generate_test_audio.py    # Creates 2 sample .wav files for testing
├── requirements.txt
└── README.md
```

---

## 4. Installation Guide

**Requirements:** Python 3.8+

```bash
# 1. (Recommended) create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
```

`requirements.txt` contains:
```
librosa>=0.10.0
soundfile>=0.12.0
matplotlib>=3.7.0
numpy>=1.24.0
```

---

## 5. Usage

### Step 1 — (Optional) Generate test audio files
If you don't already have `.wav` files handy, generate two synthetic ones:

```bash
python generate_test_audio.py
```
This creates:
- `sample_mono_16k.wav` — 16kHz, mono, 16-bit, 5s
- `sample_stereo_44k.wav` — 44.1kHz, stereo, 16-bit, 3s

### Step 2 — Run the inspector
```bash
python audio_inspector.py sample_mono_16k.wav
```

Optionally specify a custom output folder for the images:
```bash
python audio_inspector.py sample_mono_16k.wav --output-dir output
```

### Step 3 — Check the results
The script prints the metadata as JSON and saves two PNG images
(`<filename>_waveform.png` and `<filename>_spectrogram.png`) to the output
directory (`output/` by default).

---

## 6. Sample Output

Running on `sample_mono_16k.wav`:
```json
{
  "sample_rate": 16000,
  "channels": 1,
  "duration_sec": 5.0,
  "bit_depth": 16
}
Waveform image saved to:    output/sample_mono_16k_waveform.png
Spectrogram image saved to: output/sample_mono_16k_spectrogram.png
```

Running on `sample_stereo_44k.wav`:
```json
{
  "sample_rate": 44100,
  "channels": 2,
  "duration_sec": 3.0,
  "bit_depth": 16
}
Waveform image saved to:    output/sample_stereo_44k_waveform.png
Spectrogram image saved to: output/sample_stereo_44k_spectrogram.png
```

> Note: the synthetic test files are pure sine tones, so their waveform and
> spectrogram images look very uniform (a solid block / flat frequency
> band). Real speech or music recordings will show much richer variation
> over time — this is expected and not a bug.

---

## 7. Acceptance Criteria Checklist

- [x] Script accepts a `.wav` file path via command line argument
- [x] Prints sample rate, channel count, duration, and bit depth as JSON
- [x] Output format matches: `{"sample_rate", "channels", "duration_sec", "bit_depth"}`
- [x] Saves a waveform plot image (`*_waveform.png`)
- [x] Saves a spectrogram plot image (`*_spectrogram.png`)
- [x] Verified working on 2 different `.wav` files (different sample rate,
      channel count, and duration — see Section 6 above)

---

## 8. Pushing to GitHub

```bash
git init
git add .
git commit -m "T2: Audio Inspection Utility"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

(Place this folder as a top-level directory named `T2` — or
`T2_Audio_Inspection_Utility` — inside the team's shared repository, per the
"one folder per task, named by Task ID" convention.)
