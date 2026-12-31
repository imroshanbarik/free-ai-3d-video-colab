#!/usr/bin/env python3
"""
Render 7 crisp, modern 1920x1080 dark-studio tutorial slides for:
"How to Validate & Go Live — Free AI 3D Video Studio (Google Colab T4)"
using headless Chromium via Playwright.
"""
import os
from playwright.sync_api import sync_playwright

OUT = "/home/antigravity/free-ai-3d-video-colab/guide/slides"
os.makedirs(OUT, exist_ok=True)

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 1920px; height: 1080px; overflow: hidden;
  font-family: "Noto Sans", "DejaVu Sans", system-ui, -apple-system, sans-serif;
  background: radial-gradient(circle at 18% 12%, #1e293b 0%, #0f172a 48%, #090d16 100%);
  color: #f8fafc;
  position: relative;
}
.glow-a {
  position: absolute; width: 680px; height: 680px; border-radius: 50%;
  background: radial-gradient(circle, rgba(56,189,248,0.18), transparent 68%);
  top: -180px; right: -120px;
}
.glow-b {
  position: absolute; width: 620px; height: 620px; border-radius: 50%;
  background: radial-gradient(circle, rgba(245,158,11,0.16), transparent 68%);
  bottom: -200px; left: -120px;
}
.grid-bg {
  position: absolute; inset: 0;
  background-image: linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
  background-size: 64px 64px;
}
.shell {
  position: relative; z-index: 2;
  width: 100%; height: 100%;
  padding: 58px 82px 84px 82px;
  display: flex; flex-direction: column;
}
.topbar {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 34px;
}
.brand {
  display: flex; align-items: center; gap: 14px;
  background: rgba(255,255,255,0.07);
  border: 1px solid rgba(255,255,255,0.14);
  padding: 10px 22px; border-radius: 999px;
  font-size: 22px; font-weight: 700; color: #e2e8f0;
}
.dot-g { width: 12px; height: 12px; border-radius: 50%; background: #22c55e; box-shadow: 0 0 12px #22c55e; }
.step-pill {
  font-size: 22px; font-weight: 800; color: #0f172a;
  background: linear-gradient(135deg, #fbbf24, #f97316);
  padding: 10px 26px; border-radius: 999px;
  letter-spacing: 0.4px;
}
h1 {
  font-size: 62px; font-weight: 800; line-height: 1.12;
  letter-spacing: -0.8px;
}
h2 {
  font-size: 50px; font-weight: 800; line-height: 1.14; margin-bottom: 10px;
}
.accent {
  background: linear-gradient(90deg, #38bdf8, #818cf8, #f472b6);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.gold {
  background: linear-gradient(90deg, #fde047, #fb923c);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.subtitle { font-size: 28px; color: #94a3b8; line-height: 1.4; margin-top: 8px; }
.content {
  flex: 1; display: flex; gap: 36px; align-items: center; margin-top: 26px;
}
.card {
  background: rgba(15, 23, 42, 0.78);
  border: 1.5px solid rgba(148, 163, 184, 0.24);
  border-radius: 26px;
  padding: 34px 38px;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
}
.card-hi {
  border-color: rgba(56, 189, 248, 0.55);
  box-shadow: 0 20px 55px rgba(56, 189, 248, 0.16);
}
.code-box {
  background: #060911;
  border: 1.5px solid rgba(148, 163, 184, 0.25);
  border-radius: 18px;
  padding: 22px 26px;
  font-family: "DejaVu Sans Mono", "Noto Sans Mono", monospace;
  font-size: 23px; line-height: 1.62; color: #cbd5e1;
}
.c-green { color: #4ade80; }
.c-blue { color: #38bdf8; }
.c-amber { color: #fbbf24; }
.c-pink { color: #f472b6; }
.c-dim { color: #64748b; }
.row-item {
  display: flex; align-items: flex-start; gap: 18px;
  margin-bottom: 22px; font-size: 26px; line-height: 1.38; color: #e2e8f0;
}
.badge-num {
  min-width: 46px; height: 46px; border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  font-size: 24px; font-weight: 800; color: #0f172a;
  background: linear-gradient(135deg, #38bdf8, #6366f1);
  color: #fff;
}
.badge-ok {
  min-width: 42px; height: 42px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  background: rgba(34, 197, 94, 0.18); border: 2px solid #22c55e;
  color: #4ade80; font-size: 24px; font-weight: 800;
}
.progress {
  position: absolute; left: 82px; right: 82px; bottom: 32px;
  display: flex; align-items: center; gap: 14px;
}
.p-seg {
  flex: 1; height: 8px; border-radius: 999px;
  background: rgba(255,255,255,0.12);
}
.p-seg.done { background: linear-gradient(90deg, #38bdf8, #22c55e); }
.p-seg.curr { background: linear-gradient(90deg, #fbbf24, #f97316); box-shadow: 0 0 14px rgba(251,191,36,0.6); }
"""

def wrap(step_idx, step_label, body_html):
    segs = "".join(
        f'<div class="p-seg {"done" if i < step_idx else ("curr" if i == step_idx else "")}"></div>'
        for i in range(7)
    )
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head>
<body>
  <div class="glow-a"></div><div class="glow-b"></div><div class="grid-bg"></div>
  <div class="shell">
    <div class="topbar">
      <div class="brand"><span class="dot-g"></span><span>Free AI 3D Video Studio • Google Colab T4</span></div>
      <div class="step-pill">{step_label}</div>
    </div>
    {body_html}
  </div>
  <div class="progress">{segs}</div>
</body></html>"""

SLIDES = [
    ("s0_intro", 0, "GUIDE OVERVIEW", """
      <div class="content" style="flex-direction:column;justify-content:center;align-items:flex-start;gap:28px;margin-top:0;">
        <div style="background:rgba(56,189,248,0.14);border:1.5px solid #38bdf8;color:#7dd3fc;font-size:24px;font-weight:700;padding:10px 24px;border-radius:999px;">
          100% Free • NVIDIA T4 (16 GB VRAM) • Zero Paid APIs
        </div>
        <h1 style="font-size:80px;max-width:1420px;">How to <span class="gold">Validate</span> &amp;<br/><span class="accent">Go Live</span> With AI 3D Video</h1>
        <p class="subtitle" style="font-size:32px;max-width:1300px;">
          Step-by-step walkthrough for <b>Wan 2.1</b>, <b>LTX-Video</b>, and <b>Kokoro / Odia Voice</b> inside Google Colab — from first click to published MP4.
        </p>
        <div style="display:flex;gap:18px;margin-top:14px;flex-wrap:wrap;">
          <div class="card" style="padding:18px 28px;border-radius:18px;font-size:24px;font-weight:700;">1. Enable T4 GPU</div>
          <div class="card" style="padding:18px 28px;border-radius:18px;font-size:24px;font-weight:700;">2. Validate Setup</div>
          <div class="card" style="padding:18px 28px;border-radius:18px;font-size:24px;font-weight:700;">3. Generate Video</div>
          <div class="card" style="padding:18px 28px;border-radius:18px;font-size:24px;font-weight:700;">4. Add Voice &amp; Merge</div>
          <div class="card" style="padding:18px 28px;border-radius:18px;font-size:24px;font-weight:700;border-color:#22c55e;">5. Go Live!</div>
        </div>
        <div style="font-size:23px;color:#94a3b8;margin-top:10px;font-family:'DejaVu Sans Mono',monospace;">
          github.com/imroshanbarik/free-ai-3d-video-colab
        </div>
      </div>
    """),

    ("s1_gpu", 1, "STEP 1 OF 6", """
      <h2>Open Notebook &amp; Enable <span class="gold">Free T4 GPU</span></h2>
      <p class="subtitle">Always select the GPU runtime <b>before</b> running any cells.</p>
      <div class="content">
        <div class="card card-hi" style="flex:1.15;">
          <div style="font-size:24px;font-weight:800;color:#7dd3fc;margin-bottom:22px;">GOOGLE COLAB MENU PATH</div>
          <div style="display:flex;align-items:center;gap:14px;font-size:27px;font-weight:700;margin-bottom:30px;flex-wrap:wrap;">
            <span style="background:#1e293b;padding:12px 22px;border-radius:12px;border:1px solid #475569;">Runtime</span>
            <span style="color:#fbbf24;">→</span>
            <span style="background:#1e293b;padding:12px 22px;border-radius:12px;border:1px solid #475569;">Change runtime type</span>
            <span style="color:#fbbf24;">→</span>
            <span style="background:linear-gradient(135deg,#0284c7,#2563eb);padding:12px 24px;border-radius:12px;border:2px solid #7dd3fc;">T4 GPU</span>
            <span style="color:#fbbf24;">→</span>
            <span style="background:#16a34a;padding:12px 22px;border-radius:12px;">Save</span>
          </div>
          <div class="code-box">
            <div class="c-dim"># Click this badge in the GitHub README:</div>
            <div class="c-amber">Open in Colab</div>
            <div style="font-size:19px;margin-top:8px;color:#94a3b8;">
              colab.research.google.com/github/<br/>
              <span class="c-blue">imroshanbarik/free-ai-3d-video-colab</span><br/>
              /blob/main/Free_AI_3D_Video_Studio_T4.ipynb
            </div>
          </div>
        </div>
        <div class="card" style="flex:0.85;">
          <div style="font-size:24px;font-weight:800;color:#fbbf24;margin-bottom:22px;">WHY THIS MATTERS</div>
          <div class="row-item"><div class="badge-ok">✓</div><div>Free <b>16 GB VRAM</b> (~15 GB usable) unlocks real AI video models.</div></div>
          <div class="row-item"><div class="badge-ok">✓</div><div>No credit card or paid Google Cloud billing needed.</div></div>
          <div class="row-item"><div class="badge-ok">✓</div><div>Notebook uses <b>float16</b> (Turing T4-safe — avoids crashes).</div></div>
        </div>
      </div>
    """),

    ("s2_validate", 2, "STEP 2 OF 6", """
      <h2>Run Cell 1: <span class="accent">Validate GPU &amp; Drive</span></h2>
      <p class="subtitle">Check hardware output before downloading any large model weights.</p>
      <div class="content">
        <div class="card" style="flex:1.15;">
          <div style="font-size:22px;font-weight:800;color:#94a3b8;margin-bottom:16px;">CELL 1 — EXPECTED VALIDATION OUTPUT</div>
          <div class="code-box" style="font-size:22px;">
            <div><span class="c-dim">$</span> nvidia-smi --query-gpu=name,memory.total</div>
            <div style="margin-top:10px;"><span class="c-green">name, memory.total [MiB]</span></div>
            <div style="color:#f8fafc;font-weight:700;">Tesla T4, 15360 MiB</div>
            <div style="margin-top:20px;"><span class="c-dim">Mounted at /content/drive</span></div>
            <div><span class="c-blue">Outputs will be saved to:</span></div>
            <div class="c-amber">/content/drive/MyDrive/AI_3D_Videos</div>
          </div>
        </div>
        <div class="card card-hi" style="flex:0.85;">
          <div style="font-size:24px;font-weight:800;color:#4ade80;margin-bottom:22px;">VALIDATION CHECKLIST</div>
          <div class="row-item"><div class="badge-ok">✓</div><div><b>Tesla T4</b> appears with <b>~15 GB</b> VRAM</div></div>
          <div class="row-item"><div class="badge-ok">✓</div><div>No <i>“No GPU detected”</i> assertion error</div></div>
          <div class="row-item"><div class="badge-ok">✓</div><div><b>SAVE_TO_DRIVE = True</b> enabled so idle timeouts never wipe your clips</div></div>
          <div class="row-item"><div class="badge-ok">✓</div><div>Green checkmark next to Cell 1</div></div>
        </div>
      </div>
    """),

    ("s3_models", 3, "STEP 3 OF 6", """
      <h2>Install &amp; Pick <span class="gold">ONE Video Model</span></h2>
      <p class="subtitle">Run Cell 2 once (~2 min), then choose either Cell 3A or Cell 3B.</p>
      <div class="content">
        <div class="card card-hi" style="flex:1;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;">
            <span style="font-size:28px;font-weight:800;">Cell 3A — Wan 2.1 (1.3B)</span>
            <span style="background:#16a34a;padding:6px 18px;border-radius:999px;font-size:19px;font-weight:800;">RECOMMENDED</span>
          </div>
          <div class="row-item"><div class="badge-num">★</div><div>Best realism for <b>humans, birds, trees, water &amp; Pixar scenes</b></div></div>
          <div class="row-item"><div class="badge-num">💾</div><div><b>enable_model_cpu_offload()</b> keeps peak VRAM around <b>10.7 GB</b></div></div>
          <div class="code-box" style="font-size:20px;margin-top:8px;">
            <span class="c-blue">model_id</span> = <span class="c-amber">"Wan-AI/Wan2.1-T2V-1.3B-Diffusers"</span><br/>
            <span class="c-green">WIDTH</span>=832, <span class="c-green">HEIGHT</span>=480, <span class="c-green">NUM_FRAMES</span>=49
          </div>
        </div>
        <div class="card" style="flex:1;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;">
            <span style="font-size:28px;font-weight:800;">Cell 3B — LTX-Video</span>
            <span style="background:#0284c7;padding:6px 18px;border-radius:999px;font-size:19px;font-weight:800;">FASTEST</span>
          </div>
          <div class="row-item"><div class="badge-num">⚡</div><div>Quick clip iteration &amp; prompt testing on free T4</div></div>
          <div class="row-item"><div class="badge-num">🔄</div><div><b>Rule:</b> Run <b>3A OR 3B</b> per session — restart runtime before switching!</div></div>
          <div class="code-box" style="font-size:20px;margin-top:8px;">
            <span class="c-blue">pipe</span> = LTXPipeline.from_pretrained(<span class="c-amber">"Lightricks/LTX-Video"</span>)<br/>
            <span class="c-dim">export:</span> <span class="c-pink">HF_HUB_DISABLE_XET=1</span> <span class="c-dim">(in Cell 2)</span>
          </div>
        </div>
      </div>
    """),

    ("s4_voice_merge", 4, "STEP 4 OF 6", """
      <h2>Add <span class="accent">Natural Human Voice</span> &amp; Merge MP4</h2>
      <p class="subtitle">Cell 4 creates studio-quality speech; Cell 5 merges and previews inline.</p>
      <div class="content">
        <div class="card" style="flex:1;">
          <div style="font-size:26px;font-weight:800;color:#7dd3fc;margin-bottom:20px;">CELL 4 — FREE VOICE ENGINE</div>
          <div class="row-item"><div class="badge-num">EN</div><div><b>English:</b> <code>kokoro-onnx</code> (<code>af_heart</code>, <code>am_adam</code>) — ultra-natural Apache 2.0 voice</div></div>
          <div class="row-item"><div class="badge-num">OR</div><div><b>Odia:</b> <code>indic-tiny-tts-odia</code> — fast offline Odia voice (female / male)</div></div>
          <div class="code-box" style="font-size:20px;margin-top:10px;">
            <span class="c-green">Saved narration:</span> .../narration.wav<br/>
            <span class="c-dim">▶ Embedded audio player right inside Colab</span>
          </div>
        </div>
        <div class="card card-hi" style="flex:1;">
          <div style="font-size:26px;font-weight:800;color:#4ade80;margin-bottom:20px;">CELL 5 — FINAL MP4 BUILD</div>
          <div class="row-item"><div class="badge-ok">✓</div><div>Smoothly loops video if narration is slightly longer</div></div>
          <div class="row-item"><div class="badge-ok">✓</div><div>Normalizes volume (<b>loudnorm -15 LUFS</b>) + H.264 720p AAC stereo</div></div>
          <div class="code-box" style="font-size:20px;margin-top:10px;">
            <span class="c-amber">DONE!</span> .../meadow_wan_scene_<span class="c-green">final.mp4</span><br/>
            <span class="c-dim">▶ Video preview plays inline in Colab!</span>
          </div>
        </div>
      </div>
    """),

    ("s5_troubleshoot", 5, "STEP 5 OF 6", """
      <h2>Validate Quality &amp; <span class="gold">Quick Fixes</span></h2>
      <p class="subtitle">Run these 3 checks before publishing your video anywhere.</p>
      <div class="content">
        <div class="card" style="flex:1;">
          <div style="font-size:25px;font-weight:800;color:#4ade80;margin-bottom:22px;">FINAL QUALITY CHECKS</div>
          <div class="row-item"><div class="badge-ok">1</div><div><b>Playability &amp; Codec:</b> MP4 &gt; 0 MB, opens cleanly (H.264 <code>yuv420p</code> + AAC stereo)</div></div>
          <div class="row-item"><div class="badge-ok">2</div><div><b>Motion &amp; Framing:</b> Check start, middle &amp; end frames — smooth, no jitter or black screen</div></div>
          <div class="row-item"><div class="badge-ok">3</div><div><b>Voice Clarity:</b> Audible speech, zero clipping, natural pauses</div></div>
        </div>
        <div class="card" style="flex:1;border-color:rgba(251,191,36,0.45);">
          <div style="font-size:25px;font-weight:800;color:#fbbf24;margin-bottom:22px;">COMMON FIXES ON FREE T4</div>
          <div class="row-item"><div class="badge-num" style="background:#ef4444;">!</div><div><b>CUDA Out of Memory?</b> Drop <code>NUM_FRAMES=33</code> or <code>HEIGHT=384</code>, then restart runtime.</div></div>
          <div class="row-item"><div class="badge-num" style="background:#f59e0b;">!</div><div><b>Download Stuck?</b> Verify <code>HF_HUB_DISABLE_XET=1</code> is set in Cell 2.</div></div>
          <div class="row-item"><div class="badge-num" style="background:#0ea5e9;">!</div><div><b>Colab Disconnected?</b> Your finished clips remain safe in Google Drive!</div></div>
        </div>
      </div>
    """),

    ("s6_golive", 6, "STEP 6 OF 6 • GO LIVE", """
      <div class="content" style="flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:30px;margin-top:0;">
        <h1 style="font-size:74px;">You Are Ready to <span class="gold">Go Live!</span></h1>
        <p class="subtitle" style="font-size:30px;max-width:1280px;">From free Google Colab T4 straight to your audience in 3 quick moves.</p>
        <div style="display:flex;gap:30px;width:100%;margin-top:10px;">
          <div class="card" style="flex:1;text-align:left;">
            <div style="font-size:46px;margin-bottom:14px;">☁️</div>
            <div style="font-size:28px;font-weight:800;margin-bottom:10px;color:#7dd3fc;">1. Google Drive</div>
            <div style="font-size:23px;color:#cbd5e1;line-height:1.45;">Auto-saved safely in<br/><code style="color:#fbbf24;">/MyDrive/AI_3D_Videos/</code><br/>Download anytime.</div>
          </div>
          <div class="card card-hi" style="flex:1;text-align:left;">
            <div style="font-size:46px;margin-bottom:14px;">🐙</div>
            <div style="font-size:28px;font-weight:800;margin-bottom:10px;color:#4ade80;">2. GitHub Repo</div>
            <div style="font-size:23px;color:#cbd5e1;line-height:1.45;">Push your final <code>.mp4</code> for a<br/>direct shareable download link<br/>&amp; reproducible notebook.</div>
          </div>
          <div class="card" style="flex:1;text-align:left;border-color:rgba(244,114,182,0.5);">
            <div style="font-size:46px;margin-bottom:14px;">▶️</div>
            <div style="font-size:28px;font-weight:800;margin-bottom:10px;color:#f472b6;">3. YouTube / Shorts</div>
            <div style="font-size:23px;color:#cbd5e1;line-height:1.45;">Upload straight to YouTube Kids<br/>or stitch clips in any editor<br/>with crisp English / Odia voice!</div>
          </div>
        </div>
        <div style="background:rgba(255,255,255,0.08);border:1.5px solid rgba(255,255,255,0.2);padding:16px 38px;border-radius:999px;font-size:26px;font-weight:700;font-family:'DejaVu Sans Mono',monospace;color:#fde047;margin-top:8px;">
          github.com/imroshanbarik/free-ai-3d-video-colab
        </div>
      </div>
    """),
]

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for key, idx, label, html_body in SLIDES:
            full = wrap(idx, label, html_body)
            page.set_content(full, wait_until="load")
            out = os.path.join(OUT, f"{key}.png")
            page.screenshot(path=out)
            print("Saved", out, os.path.getsize(out))
        browser.close()

if __name__ == "__main__":
    main()
