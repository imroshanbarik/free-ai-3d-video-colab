# Free Photoreal 3D AI Video Studio (Google Colab T4 GPU)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/imroshanbarik/free-ai-3d-video-colab/blob/main/Free_AI_3D_Video_Studio_T4.ipynb)

Generate **photoreal & 3D Pixar-style AI videos** of **humans, birds, trees, places, and Odia kids’ learning scenes** — with **natural human voice (English & Odia)** — **100% free** on Google Colab’s **NVIDIA T4 (16 GB VRAM)** GPU.

## One-Click Launch & Guide Video
- **[Open Notebook Directly in Google Colab](https://colab.research.google.com/github/imroshanbarik/free-ai-3d-video-colab/blob/main/Free_AI_3D_Video_Studio_T4.ipynb)**
- **[Download 1080p Guide Video: How to Validate & Go Live (MP4)](https://github.com/imroshanbarik/free-ai-3d-video-colab/raw/main/guide_validate_and_go_live_1080p.mp4)**

![Guide Video Preview](guide_poster.jpg)

## What’s Inside
| Cell | Tool / Model | License | Purpose |
| --- | --- | --- | --- |
| **1** | `nvidia-smi` + Google Drive | — | Verifies T4 GPU & auto-saves videos to `/MyDrive/AI_3D_Videos/` |
| **2** | `diffusers`, `transformers`, `kokoro-onnx`, `ffmpeg` | Open Source | One-step install with `HF_HUB_DISABLE_XET=1` |
| **3A** | **[`Wan-AI/Wan2.1-T2V-1.3B-Diffusers`](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers)** | Apache 2.0 | Recommended realism (humans, birds, trees, water); **`enable_model_cpu_offload()`** keeps peak VRAM **~10.7 GB** on free T4 |
| **3B** | **[`Lightricks/LTX-Video`](https://huggingface.co/Lightricks/LTX-Video)** | Open Weights | Fastest video clips on T4 |
| **4** | **[`kokoro-onnx`](https://github.com/thewh1teagle/kokoro-onnx)** / **[`indic-tiny-tts-odia`](https://huggingface.co/sulabhkatiyar/indic-tiny-tts-odia)** | MIT / Apache 2.0 | Natural human voice in **English** (`af_heart`, `am_adam`, etc.) or **Odia** (`female` / `male`) |
| **5** | `ffmpeg` (`H.264`, `loudnorm`) | LGPL/GPL | Merges video + voice cleanly into a 720p shareable **MP4** and previews inline |

## Free T4 Tips
1. Select **Runtime → Change runtime type → T4 GPU → Save** before running Cell 1.
2. Run **either Cell 3A *or* Cell 3B** per session (restart runtime before switching models to keep VRAM clear).
3. All scripts stay in `torch.float16` (Turing T4 does not support native `bfloat16`/`FlashAttention-2`).
4. Outputs save directly to your **Google Drive** so idle disconnects never lose your video!
5. Need dual T4 GPUs (30 hrs/week free)? You can also import `Free_AI_3D_Video_Studio_T4.ipynb` into **Kaggle Notebooks**.
