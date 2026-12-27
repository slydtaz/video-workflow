#!/usr/bin/env python3
"""video_qa_frames.py — extrai frames uniformes + folha de contato com timecode para QA visual barato.

Uso:
  python video_qa_frames.py VIDEO.mp4 --out out/qa_review [--n 16] [--cols 4] [--width 360]

Gera:
  out/qa_review/frame_00_000.0s.jpg ... (n frames)
  out/qa_review/contact.jpg  (grade cols x ceil(n/cols), cada celula com timecode)
  out/qa_review/manifest.json {video, duration, frames:[{file,time}]}
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys


def probe_duration(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True)
    return float(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=16)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--width", type=int, default=360)
    ap.add_argument("--times", default=None, help="lista de segundos separada por virgula (em vez de uniforme)")
    args = ap.parse_args()

    dur = probe_duration(args.video)
    os.makedirs(args.out, exist_ok=True)
    if args.times:
        times = [float(x) for x in args.times.split(",") if x.strip()]
    else:
        n = args.n
        times = [round((i + 0.5) * dur / n, 2) for i in range(n)]

    frames = []
    for i, t in enumerate(times):
        fn = f"frame_{i:02d}_{t:06.1f}s.jpg"
        path = os.path.join(args.out, fn)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(t), "-i", args.video, "-frames:v", "1", "-q:v", "3", path], check=True)
        frames.append({"file": fn, "time": t})
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"video": os.path.abspath(args.video), "duration": dur, "frames": frames}, f, ensure_ascii=False, indent=1)

    # folha de contato com timecode (grade)
    h = int(round(args.width * 16 / 9))
    if abs(dur) > 0:
        step = dur / len(times)
    else:
        step = 1
    rows = math.ceil(len(times) / args.cols)
    font = "C\\:/Windows/Fonts/segoeuib.ttf"
    vf = (
        f"fps=1/{step},scale={args.width}:{h},"
        f"drawtext=fontfile='{font}':text='%{{pts\\:hms}}':x=10:y=10:fontsize=20:fontcolor=yellow:borderw=3:bordercolor=black,"
        f"tile={args.cols}x{rows}"
    )
    contact = os.path.join(args.out, "contact.jpg")
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.video, "-vf", vf, "-frames:v", "1", "-q:v", "3", contact], capture_output=True, text=True)
    if r.returncode != 0:
        print("WARN contact sheet failed:", r.stderr[-300:], file=sys.stderr)
        contact = None
    print(json.dumps({"video": os.path.abspath(args.video), "duration": dur, "frames": len(frames), "contact": contact, "out": os.path.abspath(args.out)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
