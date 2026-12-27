#!/usr/bin/env python3
"""Render a short test video with ffmpeg. Called by .github/workflows/titi-video.yml"""
import json
import os
import subprocess
from pathlib import Path

OUT = Path("out")
OUT.mkdir(exist_ok=True)

job_id = os.environ.get("JOB_ID", "manual")
category = os.environ.get("CATEGORY", "Titi and Friends")
target = OUT / f"titi-{job_id}.mp4"

title = f"{category}"
subtitle = f"job: {job_id}"

cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x101820:s=1280x720:d=6:r=30",
    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
    "-shortest",
    "-vf", (
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"text='{title}':fontcolor=white:fontsize=64:x=(w-text_w)/2:y=(h-text_h)/2-40,"
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:"
        f"text='{subtitle}':fontcolor=0x9fd0ff:fontsize=36:x=(w-text_w)/2:y=(h-text_h)/2+60"
    ),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
    "-c:a", "aac", "-b:a", "96k",
    str(target),
]

print("running:", " ".join(cmd))
subprocess.run(cmd, check=True)

size = target.stat().st_size
print(json.dumps({"ok": True, "file": str(target), "bytes": size, "job_id": job_id}))
