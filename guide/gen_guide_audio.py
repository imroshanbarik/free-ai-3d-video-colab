#!/usr/bin/env python3
"""
Generate natural human narration (kokoro-onnx, af_heart, 24 kHz) + gentle
modern tutorial background pad & soft UI transition chimes for the
"How to Validate & Go Live" Google Colab AI 3D Video guide.
"""
import json, os, time
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

BASE = "/home/antigravity/free-ai-3d-video-colab/guide"
AUDIO_DIR = os.path.join(BASE, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

MODEL = "/home/antigravity/3d_studio_demo/models/kokoro-v1.0.int8.onnx"
VOICES = "/home/antigravity/3d_studio_demo/models/voices-v1.0.bin"
SR = 24000

SLIDES = [
    ("s0_intro",
     "Here is how to validate, run, and go live with your free A I 3D Video Studio on Google Colab, using a free T4 GPU in just five steps."),
    ("s1_gpu",
     "Step one: open the notebook from GitHub using the Open in Colab button. Then click Runtime, Change runtime type, choose T4 GPU, and click Save."),
    ("s2_validate",
     "Step two: run Cell one to validate your setup. Confirm nvidia-smi shows a Tesla T4 GPU with about fifteen gigabytes of memory, and mount Google Drive so your videos save safely."),
    ("s3_models",
     "Step three: run Cell two to install libraries. Then pick one model: Cell three A uses Wan 2.1 for rich realism, or Cell three B uses LTX Video for faster clips. Always restart the runtime before switching."),
    ("s4_voice_merge",
     "Step four: run Cell four to generate natural human voice in English with Kokoro, or in Odia with indic tiny T T S. Then run Cell five to merge video and voice into a clean, loudness-normalized M P 4."),
    ("s5_troubleshoot",
     "Step five: validate your finished clip. Check that the file plays smoothly, audio is clear, and motion looks natural. If you run out of memory, lower frames to thirty three or resolution to four eighty P."),
    ("s6_golive",
     "Step six: go live! Your final M P 4 is already saved inside Google Drive. Download it, upload straight to YouTube or Shorts, or commit it to GitHub for a direct shareable download link."),
]

def normalize(wav, target_rms=0.16, peak_lim=0.92):
    wav = np.asarray(wav, dtype=np.float32)
    rms = np.sqrt(np.mean(wav ** 2)) + 1e-8
    wav *= target_rms / rms
    pk = np.max(np.abs(wav))
    if pk > peak_lim:
        wav *= peak_lim / pk
    f = int(SR * 0.02)
    if len(wav) > 2 * f:
        wav[:f] *= np.linspace(0, 1, f, dtype=np.float32)
        wav[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    return wav

def make_chime():
    d = 0.65
    t = np.linspace(0, d, int(SR * d), endpoint=False)
    out = np.zeros_like(t, dtype=np.float32)
    for freq, s, amp in [(523.25, 0.0, 0.11), (659.25, 0.06, 0.10), (783.99, 0.12, 0.09)]:
        m = t >= s
        dt = t[m] - s
        out[m] += (amp * np.sin(2 * np.pi * freq * dt) * (1 - np.exp(-dt * 240)) * np.exp(-dt * 5.8)).astype(np.float32)
    return out

def make_ambient_pad(total_dur=90.0):
    n = int(SR * total_dur)
    out = np.zeros(n, dtype=np.float32)
    chords = [
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [130.81, 196.00, 246.94, 329.63],  # Cmaj7
        [196.00, 246.94, 293.66, 392.00],  # G
    ]
    bar_s = 4.0
    for b in range(int(np.ceil(total_dur / bar_s))):
        freqs = chords[b % len(chords)]
        i0 = int(b * bar_s * SR)
        ln = min(n - i0, int((bar_s + 0.8) * SR))
        if ln <= 0:
            break
        dt = np.linspace(0, ln / SR, ln, endpoint=False)
        env = np.sin(np.pi * dt / (ln / SR)) ** 0.85
        sig = np.zeros(ln, dtype=np.float32)
        for f in freqs:
            sig += (np.sin(2 * np.pi * f * dt) + 0.15 * np.sin(2 * np.pi * 2 * f * dt))
        out[i0:i0+ln] += (0.045 * sig * env).astype(np.float32)
        # subtle warm pulse tick
        for beat in range(4):
            bi = i0 + int(beat * SR)
            tl = int(0.18 * SR)
            if bi + tl < n:
                td = np.linspace(0, 0.18, tl, endpoint=False)
                out[bi:bi+tl] += (0.025 * np.sin(2 * np.pi * freqs[0] * td) * np.exp(-td * 18.0)).astype(np.float32)
    pk = np.max(np.abs(out)) + 1e-8
    return (out / pk * 0.35).astype(np.float32)

def main():
    t0 = time.time()
    print("Loading kokoro-onnx...", flush=True)
    k = Kokoro(MODEL, VOICES)
    sf.write(os.path.join(AUDIO_DIR, "sfx_chime.wav"), make_chime(), SR)
    sf.write(os.path.join(AUDIO_DIR, "bgm_pad.wav"), make_ambient_pad(95.0), SR)

    durations = {}
    for key, text in SLIDES:
        wav, sr = k.create(text, voice="af_heart", speed=1.0, lang="en-us")
        wav = normalize(wav)
        sf.write(os.path.join(AUDIO_DIR, f"{key}.wav"), wav, sr)
        dur = len(wav) / float(sr)
        durations[key] = round(dur, 4)
        print(f"  [{key}] {dur:.2f}s", flush=True)

    json.dump(durations, open(os.path.join(AUDIO_DIR, "durations.json"), "w"), indent=2)
    print(f"Done in {time.time()-t0:.1f}s | total speech={sum(durations.values()):.2f}s")

if __name__ == "__main__":
    main()
