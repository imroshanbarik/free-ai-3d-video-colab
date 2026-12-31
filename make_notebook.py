#!/usr/bin/env python3
"""Generate a clean, validated, T4-safe Google Colab notebook (nbformat 4)."""
import json, os

OUT_DIR = "/home/antigravity/free-ai-3d-video-colab"
os.makedirs(OUT_DIR, exist_ok=True)

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}

def code(src, title=None):
    lines = src.splitlines(keepends=True)
    meta = {}
    if title:
        meta["cellView"] = "form"
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": meta,
        "outputs": [],
        "source": lines,
    }

cells = [
    md("""# Free Photoreal 3D AI Video Studio (Google Colab T4 GPU)

Generate **photoreal / 3D animated videos** of **humans, birds, trees, places, and Pixar-style Odia kids' scenes** — plus **natural human voice (English & Odia)** — **100% free** on Google Colab's **NVIDIA T4 (16 GB VRAM)**!

### Quick Start
1. Go to **Runtime → Change runtime type → T4 GPU → Save**.
2. Run **Cell 1** to verify your GPU and optionally mount **Google Drive** (so videos auto-save safely).
3. Run **Cell 2** to install the free open-source libraries.
4. Pick **Option A (`Wan 2.1 T2V-1.3B` — best realism on free T4, ~10.7 GB VRAM)** *or* **Option B (`LTX-Video` — fastest clips on T4)**.
5. Run **Cell 5** to generate **natural human voice** (`kokoro-onnx` for English *or* `indic-tiny-tts-odia` for Odia).
6. Run **Cell 6** to merge video + voice into a final **MP4** and preview/download it!

> **Tip:** Never run Option A and Option B back-to-back without restarting the runtime (`Runtime → Restart session`) so your T4 VRAM stays clean.
"""),

    code("""#@title 1. Check Free GPU & Mount Google Drive
import os, subprocess
print(subprocess.getoutput("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv"))
assert "T4" in subprocess.getoutput("nvidia-smi") or "NVIDIA" in subprocess.getoutput("nvidia-smi"), (
    "No GPU detected! Go to Runtime -> Change runtime type -> T4 GPU -> Save."
)

SAVE_TO_DRIVE = True #@param {type:"boolean"}
if SAVE_TO_DRIVE:
    from google.colab import drive
    drive.mount("/content/drive")
    OUT_DIR = "/content/drive/MyDrive/AI_3D_Videos"
else:
    OUT_DIR = "/content/outputs"

os.makedirs(OUT_DIR, exist_ok=True)
print("Outputs will be saved to:", OUT_DIR)
""", title="1. Check GPU & Mount Drive"),

    code("""#@title 2. Install Free Open-Source Libraries (~2 min)
!pip install -q --upgrade diffusers transformers accelerate sentencepiece imageio imageio-ffmpeg ftfy soundfile huggingface_hub kokoro-onnx onnxruntime
!apt-get -qq install -y ffmpeg >/dev/null
import os
os.environ["HF_HUB_DISABLE_XET"] = "1"  # avoids xet stall on large weights
print("All dependencies installed cleanly!")
""", title="2. Install Libraries"),

    md("""## Choose ONE Video Model Below (T4-Safe with CPU Offload)
- **Cell 3A — `Wan-AI/Wan2.1-T2V-1.3B-Diffusers`** *(Recommended)*: Rich natural humans, birds, trees, water, Pixar characters; uses **`enable_model_cpu_offload()`** (~10.7 GB peak VRAM on T4).
- **Cell 3B — `Lightricks/LTX-Video`**: Faster generation for quick scene tests on T4.
"""),

    code("""#@title 3A. Generate Video — Wan 2.1 T2V 1.3B (T4-Safe, Best Quality)
import gc, torch
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.utils import export_to_video

PROMPT = "A joyful realistic golden morning in a lush green meadow. A young man in a blue jacket walks along a sunlit dirt path while waving, a bright blue songbird flies gracefully overhead with flapping wings, and tall leafy trees sway gently in the breeze beside a sparkling pond. Smooth cinematic tracking shot, warm volumetric sunlight, photoreal 3D film quality." #@param {type:"string"}
NEGATIVE_PROMPT = "blurry, distorted, extra limbs, static frame, low quality, watermark, text, glitch, ugly, deformed" #@param {type:"string"}
CLIP_NAME = "meadow_wan_scene" #@param {type:"string"}
WIDTH = 832 #@param [640, 720, 832] {type:"raw"}
HEIGHT = 480 #@param [384, 480] {type:"raw"}
NUM_FRAMES = 49 #@param [33, 49, 65, 81] {type:"raw"}
STEPS = 30 #@param {type:"slider", min:15, max:50, step:5}
SEED = 42 #@param {type:"integer"}

model_id = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
pipe = WanPipeline.from_pretrained(model_id, vae=vae, torch_dtype=torch.float16)
pipe.enable_model_cpu_offload()  # keeps peak VRAM ~10.7 GB on free T4!

gen = torch.Generator(device="cuda").manual_seed(int(SEED))
print(f"Generating {WIDTH}x{HEIGHT}, {NUM_FRAMES} frames ({STEPS} steps)...")
video_frames = pipe(
    prompt=PROMPT,
    negative_prompt=NEGATIVE_PROMPT,
    height=HEIGHT,
    width=WIDTH,
    num_frames=NUM_FRAMES,
    num_inference_steps=STEPS,
    guidance_scale=5.0,
    generator=gen,
).frames[0]

VIDEO_PATH = f"{OUT_DIR}/{CLIP_NAME}_raw.mp4"
export_to_video(video_frames, VIDEO_PATH, fps=16)
print("Saved raw video:", VIDEO_PATH)

del pipe, vae
gc.collect()
torch.cuda.empty_cache()
""", title="3A. Wan 2.1 Video"),

    code("""#@title 3B. (Alternative) Generate Video — LTX-Video (Fastest on T4)
import gc, torch
from diffusers import LTXPipeline
from diffusers.utils import export_to_video

PROMPT = "A cute 3D Pixar-style animated 5-year-old boy with brown hair, yellow t-shirt, and blue shorts smiling brightly, blinking naturally, and waving inside a sunlit colorful children's learning room while a friendly pastel-green baby python gently sways beside him. Smooth cinematic push-in, warm golden rays, crisp 3D animation." #@param {type:"string"}
NEGATIVE_PROMPT = "blurry, worst quality, inconsistent motion, jittery, distorted, watermark, text" #@param {type:"string"}
CLIP_NAME = "odia_kids_ltx_scene" #@param {type:"string"}
WIDTH = 704 #@param [512, 640, 704, 768] {type:"raw"}
HEIGHT = 480 #@param [384, 448, 480] {type:"raw"}
NUM_FRAMES = 65 #@param [49, 65, 81, 97] {type:"raw"}
STEPS = 35 #@param {type:"slider", min:20, max:50, step:5}
SEED = 7 #@param {type:"integer"}

pipe = LTXPipeline.from_pretrained("Lightricks/LTX-Video", torch_dtype=torch.float16)
pipe.enable_model_cpu_offload()

gen = torch.Generator(device="cuda").manual_seed(int(SEED))
print(f"Generating LTX clip {WIDTH}x{HEIGHT}, {NUM_FRAMES} frames...")
video_frames = pipe(
    prompt=PROMPT,
    negative_prompt=NEGATIVE_PROMPT,
    width=WIDTH,
    height=HEIGHT,
    num_frames=NUM_FRAMES,
    num_inference_steps=STEPS,
    generator=gen,
).frames[0]

VIDEO_PATH = f"{OUT_DIR}/{CLIP_NAME}_raw.mp4"
export_to_video(video_frames, VIDEO_PATH, fps=24)
print("Saved raw video:", VIDEO_PATH)

del pipe
gc.collect()
torch.cuda.empty_cache()
""", title="3B. LTX-Video Fast"),

    code("""#@title 4. Generate Free Natural Human Voice (English OR Odia)
import os, sys, glob, numpy as np, soundfile as sf

LANGUAGE = "English (Kokoro-82M)" #@param ["English (Kokoro-82M)", "Odia (indic-tiny-tts-odia)"]
NARRATION_TEXT = "Welcome to our free 3D world! Watch the blue bird soar over the swaying trees as our friend walks along the sunlit meadow." #@param {type:"string"}
KOKORO_VOICE = "af_heart" #@param ["af_heart", "af_bella", "af_nova", "af_sky", "am_adam", "am_michael"]
ODIA_GENDER = "female" #@param ["female", "male"]
SPEED = 0.95 #@param {type:"slider", min:0.75, max:1.25, step:0.05}

AUDIO_PATH = f"{OUT_DIR}/narration.wav"

if LANGUAGE.startswith("English"):
    os.makedirs("/content/kokoro_models", exist_ok=True)
    m_path = "/content/kokoro_models/kokoro-v1.0.int8.onnx"
    v_path = "/content/kokoro_models/voices-v1.0.bin"
    if not os.path.exists(m_path):
        !curl -fsSL "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx" -o "{m_path}"
    if not os.path.exists(v_path):
        !curl -fsSL "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin" -o "{v_path}"
    from kokoro_onnx import Kokoro
    k = Kokoro(m_path, v_path)
    wav, sr = k.create(NARRATION_TEXT, voice=KOKORO_VOICE, speed=SPEED, lang="en-us")
    sf.write(AUDIO_PATH, wav, sr)
else:
    from huggingface_hub import snapshot_download
    snap = snapshot_download("sulabhkatiyar/indic-tiny-tts-odia")
    if snap not in sys.path:
        sys.path.insert(0, snap)
    from indic_tiny_tts import TinyTTSOnnx
    tts = TinyTTSOnnx.from_pretrained(snap)
    wav = np.asarray(tts.synthesize(NARRATION_TEXT, voice=ODIA_GENDER, speed=SPEED, seed=42), dtype=np.float32)
    sr = 24000
    wav = wav / (np.max(np.abs(wav)) + 1e-8) * 0.92
    sf.write(AUDIO_PATH, wav, sr)

from IPython.display import Audio, display
print(f"Saved narration: {AUDIO_PATH} ({len(wav)/sr:.2f}s @ {sr} Hz)")
display(Audio(AUDIO_PATH))
""", title="4. Natural Human Voice"),

    code("""#@title 5. Merge Video + Voice into Final MP4 & Preview
import os, subprocess
from IPython.display import Video, display

assert "VIDEO_PATH" in globals() and os.path.exists(VIDEO_PATH), "Run Cell 3A or 3B first!"
assert "AUDIO_PATH" in globals() and os.path.exists(AUDIO_PATH), "Run Cell 4 first!"

FINAL_MP4 = VIDEO_PATH.replace("_raw.mp4", "_final.mp4")

cmd = [
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
    "-stream_loop", "-1", "-i", VIDEO_PATH,   # smoothly loops clip if narration is slightly longer
    "-i", AUDIO_PATH,
    "-map", "0:v:0", "-map", "1:a:0",
    "-vf", "scale=1280:-2:flags=lanczos",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    "-pix_fmt", "yuv420p",
    "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
    "-movflags", "+faststart",
    "-shortest",
    FINAL_MP4,
]
subprocess.run(cmd, check=True)
sz_mb = os.path.getsize(FINAL_MP4) / (1024 * 1024)
print(f"DONE! Saved final MP4: {FINAL_MP4} ({sz_mb:.2f} MB)")
display(Video(FINAL_MP4, embed=True, width=720))

# Uncomment to auto-download straight to your device:
# from google.colab import files
# files.download(FINAL_MP4)
""", title="5. Merge & Preview MP4"),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "colab": {
            "name": "Free_AI_3D_Video_Studio_T4.ipynb",
            "provenance": [],
            "gpuType": "T4",
        },
        "kernelspec": {
            "name": "python3",
            "display_name": "Python 3",
        },
        "language_info": {"name": "python"},
        "accelerator": "GPU",
    },
    "cells": cells,
}

out_path = os.path.join(OUT_DIR, "Free_AI_3D_Video_Studio_T4.ipynb")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=2, ensure_ascii=False)

# Validate JSON roundtrip
chk = json.load(open(out_path, encoding="utf-8"))
assert len(chk["cells"]) == len(cells)
print(f"Validated & saved {out_path} ({len(chk['cells'])} cells, {os.path.getsize(out_path)} bytes)")
