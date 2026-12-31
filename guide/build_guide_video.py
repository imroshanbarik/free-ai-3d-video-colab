#!/usr/bin/env python3
"""
Assemble the 7 crisp 1920x1080 guide slides + kokoro-onnx natural human narration
+ ducked ambient pad + soft UI chimes into a polished 1080p H.264/AAC MP4
using ffmpeg zoompan (subtle live motion) + xfade crossfades + loudnorm.
"""
import json, math, os, subprocess, time
import numpy as np
from PIL import Image
import soundfile as sf

BASE = "/home/antigravity/free-ai-3d-video-colab/guide"
SLIDES_DIR = os.path.join(BASE, "slides")
AUDIO_DIR = os.path.join(BASE, "audio")
OUT_MP4 = "/home/antigravity/free-ai-3d-video-colab/guide_validate_and_go_live_1080p.mp4"
MIX_WAV = os.path.join(AUDIO_DIR, "final_guide_mix.wav")

ORDER = ["s0_intro", "s1_gpu", "s2_validate", "s3_models", "s4_voice_merge", "s5_troubleshoot", "s6_golive"]
SR = 24000
XFADE = 0.45
LEAD = 0.40
TAIL = 0.75

def main():
    t0 = time.time()
    durs = json.load(open(os.path.join(AUDIO_DIR, "durations.json")))

    # Build exact timeline
    timeline = []
    cur = 0.0
    for i, k in enumerate(ORDER):
        sd = durs[k]
        tail = TAIL + (0.8 if i == len(ORDER) - 1 else 0.0)
        dur = LEAD + sd + tail
        timeline.append({
            "key": k, "start": cur, "end": cur + dur, "dur": dur,
            "speech_start": cur + LEAD, "speech_dur": sd,
        })
        cur = cur + dur - (XFADE if i < len(ORDER) - 1 else 0.0)
    total_dur = timeline[-1]["end"]
    print(f"Guide timeline: {len(timeline)} slides, {total_dur:.2f}s total", flush=True)

    # Mix master audio with smooth BGM ducking & UI transition chimes
    n = int(math.ceil(total_dur * SR)) + SR // 4
    voice = np.zeros(n, dtype=np.float32)
    sfx = np.zeros(n, dtype=np.float32)
    env = np.zeros(n, dtype=np.float32)

    chime, _ = sf.read(os.path.join(AUDIO_DIR, "sfx_chime.wav"), dtype="float32")
    bgm, _ = sf.read(os.path.join(AUDIO_DIR, "bgm_pad.wav"), dtype="float32")

    def add(dst, src, ts, gain=1.0):
        i = max(0, int(ts * SR))
        m = min(len(dst) - i, len(src))
        if m > 0:
            dst[i:i+m] += src[:m] * gain

    for sc in timeline:
        w, _ = sf.read(os.path.join(AUDIO_DIR, f"{sc['key']}.wav"), dtype="float32")
        add(voice, w, sc["speech_start"], 1.05)
        add(sfx, chime, sc["start"] + 0.05, 0.55)
        i0 = max(0, int((sc["speech_start"] - 0.15) * SR))
        i1 = min(n, int((sc["speech_start"] + sc["speech_dur"] + 0.25) * SR))
        env[i0:i1] = 1.0

    # Smooth ducking
    k = int(SR * 0.4)
    duck = np.convolve(env, np.ones(k, dtype=np.float32) / k, mode="same")
    bgm_gain = 0.28 * (1.0 - duck) + 0.095 * duck
    bgm_fit = np.tile(bgm, int(math.ceil(n / len(bgm))))[:n]
    fi, fo = int(SR * 0.4), int(SR * 1.4)
    bgm_fit[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    bgm_fit[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)

    mix = (voice + sfx + bgm_fit * bgm_gain)[:int(total_dur * SR)]
    pk = np.max(np.abs(mix)) + 1e-8
    if pk > 0.94:
        mix *= 0.94 / pk
    sf.write(MIX_WAV, mix, SR)
    print(f"Saved {MIX_WAV} ({total_dur:.2f}s)")

    # Build QA contact sheet (4x2) + poster frame
    tw, th = 640, 360
    sheet = Image.new("RGB", (tw * 4, th * 2), (9, 13, 22))
    for i, k in enumerate(ORDER):
        im = Image.open(os.path.join(SLIDES_DIR, f"{k}.png")).convert("RGB")
        if i == 0:
            im.save("/home/antigravity/free-ai-3d-video-colab/guide_poster.jpg", quality=92)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 4) * tw, (i // 4) * th))
    sheet.save("/home/antigravity/free-ai-3d-video-colab/guide_qa_sheet.jpg", quality=90)

    # Render each slide clip quickly with subtle Ken Burns drift (1.00 -> 1.028) at 24 fps
    clips = []
    tmp_dir = os.path.join(BASE, "clips")
    os.makedirs(tmp_dir, exist_ok=True)
    fps = 24
    for sc in timeline:
        png = os.path.join(SLIDES_DIR, f"{sc['key']}.png")
        out_c = os.path.join(tmp_dir, f"{sc['key']}.mp4")
        frames = int(round(sc["dur"] * fps))
        vf = (
            f"zoompan=z='1+0.028*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s=1920x1080:fps={fps},format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-i", png,
            "-vf", vf,
            "-t", f"{sc['dur']:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
            "-pix_fmt", "yuv420p", out_c,
        ], check=True)
        clips.append(out_c)
        print(f"  Rendered clip {sc['key']} ({sc['dur']:.2f}s)", flush=True)

    # Chain xfade crossfades + mux final normalized stereo AAC audio
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    inputs += ["-i", MIX_WAV]

    f_parts = []
    prev = "[0:v]"
    offset = 0.0
    for i in range(1, len(clips)):
        offset += timeline[i - 1]["dur"] - XFADE
        lbl = f"[v{i}]" if i < len(clips) - 1 else "[vout_raw]"
        f_parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}{lbl}")
        prev = lbl
    # Gentle fade-out on last 0.8s
    f_parts.append(f"[vout_raw]fade=t=out:st={total_dur-0.8:.3f}:d=0.8,format=yuv420p[vout]")

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(f_parts),
        "-map", "[vout]", "-map", f"{len(clips)}:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    subprocess.run(cmd, check=True)
    sz = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"DONE! {OUT_MP4} ({sz:.2f} MB, {total_dur:.2f}s) in {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
