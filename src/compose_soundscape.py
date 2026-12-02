"""
Compose an original 68-second stereo Pacific Northwest Ambient Film Score
(D Dorian / F Major warm bowed strings, soft felt-piano harmonics, stereo hall reverb,
and gentle Pacific tide texture) using pure Python stdlib + macOS afconvert.
"""

from __future__ import annotations

import array
import math
import random
import subprocess
import wave
from pathlib import Path


SAMPLE_RATE = 44100
DURATION_SEC = 68.5


def _midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def build_ambient_score() -> Path:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "video" / "short_film" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    wav_path = out_dir / "ambient_score.wav"
    m4a_path = out_dir / "ambient_score.m4a"

    n_samples = int(SAMPLE_RATE * DURATION_SEC)
    left = [0.0] * n_samples
    right = [0.0] * n_samples

    # 8-shot emotional chord progression (start_sec, dur_sec, midi_notes, gain)
    chords = [
        (0.0,  9.5, [38, 45, 53, 57, 64], 0.22),  # Shot 1: Dm9 — timeless coastal dawn
        (8.5,  9.5, [43, 50, 58, 62, 65], 0.20),  # Shot 2: Gm9 — quiet gravity of extraction
        (17.0, 9.5, [41, 48, 57, 64, 67], 0.23),  # Shot 3: Fmaj9 — living waters / Aluna
        (25.5, 9.5, [36, 43, 52, 57, 62], 0.23),  # Shot 4: C6/9 — warm council fire & dignity
        (34.0, 9.5, [38, 45, 53, 60, 64], 0.24),  # Shot 5: Dm9 — sovereign local motion
        (42.5, 9.5, [34, 46, 53, 57, 62], 0.25),  # Shot 6: Bbmaj9 — flourishing Care Commons
        (51.0, 9.5, [45, 52, 55, 60, 64], 0.22),  # Shot 7: Am7 — calm poise in the storm
        (59.0, 9.5, [38, 45, 50, 57, 64], 0.24),  # Shot 8: D5(add9) — luminous open resolution
    ]

    # 1. Render lush warm bowed string pads with slow breathing envelopes & stereo spread
    two_pi = 2.0 * math.pi
    for start_s, dur_s, notes, base_gain in chords:
        i0 = max(0, int(start_s * SAMPLE_RATE))
        i1 = min(n_samples, int((start_s + dur_s) * SAMPLE_RATE))
        span = max(1, i1 - i0)
        per_note_gain = base_gain / len(notes)

        for n_idx, midi in enumerate(notes):
            freq = _midi_to_hz(midi)
            # Subtle stereo placement per voice
            pan = -0.35 + (0.70 * n_idx / max(1, len(notes) - 1))
            g_l = per_note_gain * math.cos((pan + 1.0) * math.pi * 0.25)
            g_r = per_note_gain * math.sin((pan + 1.0) * math.pi * 0.25)
            phase_off = n_idx * 1.13
            detune = 1.0 + (0.0012 if n_idx % 2 == 0 else -0.0011)
            f1 = freq
            f2 = freq * 2.0 * detune
            f3 = freq * 3.0

            for idx in range(i0, i1):
                t = (idx - i0) / float(SAMPLE_RATE)
                u = (idx - i0) / float(span)
                # Smooth raised-cosine swell (no clicks, organic breath)
                env = math.sin(math.pi * u) ** 1.45
                vib = 1.0 + 0.0022 * math.sin(two_pi * 4.2 * t + phase_off)
                w = two_pi * t * vib
                val = (
                    0.72 * math.sin(f1 * w + phase_off)
                    + 0.21 * math.sin(f2 * w)
                    + 0.07 * math.sin(f3 * w)
                ) * env
                left[idx] += val * g_l
                right[idx] += val * g_r

    # 2. Render delicate warm felt-piano / cedar-marimba melodic motifs (D Dorian pentatonic)
    melody = [
        # (time_sec, midi, duration_sec, velocity, pan)
        (1.8,  69, 3.2, 0.14, -0.30),  # A4
        (4.0,  72, 3.2, 0.12,  0.25),  # C5
        (6.0,  64, 3.6, 0.13, -0.15),  # E4
        (10.2, 65, 3.5, 0.12,  0.30),  # F4
        (12.8, 62, 3.8, 0.13, -0.25),  # D4
        (18.4, 69, 3.4, 0.14,  0.20),  # A4
        (20.6, 72, 3.2, 0.13, -0.30),  # C5
        (22.6, 76, 4.0, 0.14,  0.35),  # E5
        (27.0, 74, 3.5, 0.14, -0.20),  # D5
        (29.8, 69, 3.6, 0.13,  0.25),  # A4
        (35.2, 69, 3.0, 0.14, -0.30),  # A4
        (37.2, 72, 3.0, 0.14,  0.30),  # C5
        (39.4, 74, 3.6, 0.15, -0.15),  # D5
        (43.8, 76, 3.4, 0.15,  0.35),  # E5
        (46.0, 74, 3.4, 0.14, -0.25),  # D5
        (48.2, 69, 4.0, 0.15,  0.15),  # A4
        (52.8, 72, 3.8, 0.13, -0.30),  # C5
        (55.4, 69, 4.0, 0.12,  0.25),  # A4
        (60.2, 69, 4.2, 0.14, -0.20),  # A4
        (62.2, 74, 4.8, 0.15,  0.10),  # D5
        (64.2, 76, 4.2, 0.13,  0.30),  # E5
    ]

    for t0, midi, dur_s, vel, pan in melody:
        freq = _midi_to_hz(midi)
        i0 = max(0, int(t0 * SAMPLE_RATE))
        i1 = min(n_samples, int((t0 + dur_s) * SAMPLE_RATE))
        g_l = vel * math.cos((pan + 1.0) * math.pi * 0.25)
        g_r = vel * math.sin((pan + 1.0) * math.pi * 0.25)
        for idx in range(i0, i1):
            t = (idx - i0) / float(SAMPLE_RATE)
            attack = min(1.0, t / 0.045)
            decay = math.exp(-t * 1.15)
            env = attack * decay
            # Warm felt-hammer timbre (soft fundamental + subtle 2nd harmonic)
            w = two_pi * freq * t
            val = (0.82 * math.sin(w) + 0.15 * math.sin(2.0 * w) * math.exp(-t * 2.5) + 0.03 * math.sin(3.0 * w) * math.exp(-t * 4.0)) * env
            left[idx] += val * g_l
            right[idx] += val * g_r

    # 3. Gentle low-pass filtered Pacific ocean surf / cedar breeze texture (-26 dB)
    rng = random.Random(42)
    lp_l = 0.0
    lp_r = 0.0
    alpha = 0.018  # Warm soft low-pass cutoff (~130 Hz surf hush)
    for idx in range(n_samples):
        t = idx / float(SAMPLE_RATE)
        wave_swell = 0.55 + 0.45 * math.sin(two_pi * 0.11 * t)
        lp_l += alpha * (rng.uniform(-1.0, 1.0) - lp_l)
        lp_r += alpha * (rng.uniform(-1.0, 1.0) - lp_r)
        left[idx] += lp_l * 0.055 * wave_swell
        right[idx] += lp_r * 0.055 * (1.0 - 0.3 * wave_swell)

    # 4. Warm multi-tap stereo acoustic hall reverb
    taps_l = [(int(0.13 * SAMPLE_RATE), 0.28), (int(0.27 * SAMPLE_RATE), 0.19), (int(0.43 * SAMPLE_RATE), 0.12)]
    taps_r = [(int(0.17 * SAMPLE_RATE), 0.27), (int(0.31 * SAMPLE_RATE), 0.18), (int(0.49 * SAMPLE_RATE), 0.11)]
    wet_l = list(left)
    wet_r = list(right)
    for delay, gain in taps_l:
        for i in range(delay, n_samples):
            wet_l[i] += right[i - delay] * gain
    for delay, gain in taps_r:
        for i in range(delay, n_samples):
            wet_r[i] += left[i - delay] * gain

    # 5. Master fade-in (1.8s), fade-out (3.2s), and gentle soft-clip limiter
    fade_in = int(1.8 * SAMPLE_RATE)
    fade_out = int(3.2 * SAMPLE_RATE)
    peak = max(max(abs(x) for x in wet_l), max(abs(x) for x in wet_r), 1e-6)
    norm = 0.82 / peak

    pcm = array.array("h")
    for i in range(n_samples):
        env = 1.0
        if i < fade_in:
            env = i / float(fade_in)
        elif i > n_samples - fade_out:
            env = max(0.0, (n_samples - i) / float(fade_out))
        sl = math.tanh(wet_l[i] * norm * env)
        sr = math.tanh(wet_r[i] * norm * env)
        pcm.append(int(sl * 32767.0))
        pcm.append(int(sr * 32767.0))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        ["afconvert", "-f", "m4af", "-d", "aac", "-b", "192000", str(wav_path), str(m4a_path)],
        check=True,
    )
    wav_path.unlink(missing_ok=True)
    print(f"Composed 68.5s stereo Pacific Northwest ambient score -> {m4a_path}")
    return m4a_path


if __name__ == "__main__":
    build_ambient_score()
