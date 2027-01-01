#!/usr/bin/env python3
"""Titi and Friends - 1080x1920 short video, Bangla voice, English on-screen text."""

import asyncio
import json
import math
import os
import subprocess
import sys
import time
import urllib.parse

import requests
import edge_tts

BOT_TOKEN = (os.environ.get("BOT_TOKEN") or "").strip()
CHAT_ID = (os.environ.get("CHAT_ID") or "").strip()

W, H, FPS = 1080, 1920, 30
OUT = "build"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TITLE = "TITI LEARNS TO SHARE"
SUBTITLE = "Sharing Makes Us Shine"

JOB_ID = (os.environ.get("JOB_ID") or "").strip() or ("titi-" + str(int(time.time())))

SHOTS = [
    ("cute baby elephant cartoon character with big friendly eyes and a small school bag, standing in front of a tiny village school, warm morning light, children storybook illustration, bright colors, no text",
     "Titi loved her little red ball"),
    ("cute baby elephant holding a bright red ball in its trunk, smiling, village school playground, children storybook illustration, bright colors, no text",
     "Her friend Mitu wanted to play"),
    ("cute baby elephant looking thoughtful and a little sad, standing alone in a village school yard, children storybook illustration, soft colors, no text",
     "Titi did not want to share"),
    ("two cute baby elephants playing happily together with a red ball, village school, joyful, children storybook illustration, bright colors, no text",
     "Sharing makes everyone happy"),
]

NARRATION = (
    "একটা ছোট্ট হাতি, নাম টিটি। "
    "টিটি স্কুলে যেত, আর তার ব্যাগে থাকত একটা লাল বল। "
    "সেদিন স্কুলে বন্ধু মিতু বলল, টিটি, আমাকে বলটা দিবি? "
    "টিটি প্রথমে বলল, না। "
    "মিতু মন খারাপ করে চলে গেল। "
    "তখন টিটি ভাবল, একা খেলার চেয়ে দুজনে খেলা অনেক মজার। "
    "টিটি বলটা মিতুর হাতে দিল। "
    "দুজনে মিলে খেলল, আর দুজনেই হাসল। "
    "ভাগ করে নিলে আমরা সবাই খুশি থাকি।"
)


def log(m):
    print("[titi] " + str(m), flush=True)


def run(cmd):
    log("ffmpeg: " + " ".join(cmd[:8]) + " ...")
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode != 0:
        print(p.stdout[-4000:], flush=True)
        raise RuntimeError("ffmpeg failed, exit code " + str(p.returncode))
    return p.stdout


def _free_image_urls(seed):
    # Free, no API key, no billing. Only 2 quick tries before the PIL fallback.
    return [
        "https://loremflickr.com/%d/%d/elephant,cartoon,school?lock=%d" % (W, H, seed),
        "https://loremflickr.com/%d/%d/baby,elephant?lock=%d" % (W, H, seed + 7),
    ]

def _download_image(url, path):
    r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (titi-video-agent)"})
    if r.status_code == 200 and len(r.content) > 15000:
        with open(path, "wb") as f:
            f.write(r.content)
        return True, "ok %d bytes" % len(r.content)
    return False, "HTTP %s / %s bytes" % (r.status_code, len(r.content))

def draw_fallback(path, seed):
    """Draw a 1080x1920 village-school scene with PIL. Needs no network at all."""
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), (232, 246, 255))
    d = ImageDraw.Draw(img)
    horizon = 1240

    sky_top = (118, 196, 255)
    sky_bot = (238, 249, 255)
    for y in range(0, horizon):
        t = y / float(horizon)
        d.line([(0, y), (W, y)], fill=(
            int(sky_top[0] + (sky_bot[0] - sky_top[0]) * t),
            int(sky_top[1] + (sky_bot[1] - sky_top[1]) * t),
            int(sky_top[2] + (sky_bot[2] - sky_top[2]) * t)))

    d.ellipse([760, 150, 980, 370], fill=(255, 214, 102))
    for cx, cy, s in [(180, 300, 1.0), (520, 200, 0.8), (900, 470, 0.7)]:
        d.ellipse([cx - 90 * s, cy - 40 * s, cx + 90 * s, cy + 40 * s], fill=(255, 255, 255))
        d.ellipse([cx - 40 * s, cy - 75 * s, cx + 60 * s, cy + 30 * s], fill=(255, 255, 255))
        d.ellipse([cx + 20 * s, cy - 55 * s, cx + 120 * s, cy + 30 * s], fill=(255, 255, 255))

    d.ellipse([-260, 1020, 520, 1420], fill=(150, 205, 140))
    d.ellipse([560, 1060, 1340, 1440], fill=(134, 196, 126))

    d.rectangle([0, horizon, W, H], fill=(122, 196, 116))
    d.rectangle([0, horizon, W, horizon + 26], fill=(104, 178, 100))
    d.polygon([(430, H), (650, H), (600, horizon), (480, horizon)], fill=(226, 208, 170))

    d.rectangle([250, 830, 830, horizon], fill=(255, 240, 208))
    d.rectangle([250, 830, 830, 872], fill=(240, 222, 186))
    d.polygon([(200, 840), (540, 660), (880, 840)], fill=(214, 92, 80), outline=(178, 70, 60), width=8)

    d.rectangle([490, 1060, 590, horizon], fill=(150, 96, 60))
    d.ellipse([566, 1150, 584, 1168], fill=(255, 214, 102))
    for wx in (310, 660):
        d.rectangle([wx, 930, wx + 120, 1050], fill=(150, 210, 245))
        d.rectangle([wx, 930, wx + 120, 1050], outline=(120, 96, 70), width=8)
        d.line([(wx + 60, 930), (wx + 60, 1050)], fill=(120, 96, 70), width=6)
        d.line([(wx, 990), (wx + 120, 990)], fill=(120, 96, 70), width=6)

    d.line([(540, 660), (540, 520)], fill=(120, 96, 70), width=10)
    d.polygon([(540, 520), (700, 560), (540, 600)], fill=(240, 120, 90))

    d.rectangle([120, 1080, 176, horizon], fill=(140, 96, 62))
    for cx, cy, rr in [(148, 1040, 110), (78, 1100, 84), (218, 1100, 84)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(96, 176, 96))

    body = (168, 178, 190)
    dark = (140, 150, 164)
    d.ellipse([700, 1330, 1000, 1560], fill=body)
    for lx in (740, 820, 900, 950):
        d.rectangle([lx, 1500, lx + 46, 1620], fill=dark)
    d.ellipse([660, 1290, 860, 1470], fill=body)
    d.ellipse([618, 1290, 722, 1402], fill=dark)
    d.ellipse([788, 1290, 892, 1402], fill=dark)
    d.ellipse([700, 1400, 762, 1560], fill=body)
    d.ellipse([692, 1520, 770, 1584], fill=body)
    d.ellipse([712, 1340, 742, 1374], fill=(40, 40, 48))
    d.ellipse([719, 1347, 731, 1359], fill=(255, 255, 255))
    d.ellipse([960, 1560, 1060, 1660], fill=(226, 62, 62))
    d.ellipse([985, 1580, 1015, 1610], fill=(255, 150, 150))

    img.save(path, "JPEG", quality=92)
    return path


def fetch_image(prompt, seed, path):
    last = "no source tried"
    deadline = time.time() + 40
    for url in _free_image_urls(seed):
        if time.time() > deadline:
            last = "deadline reached"
            break
        try:
            log("image %s -> %s" % (path, url))
            ok, info = _download_image(url, path)
            if ok:
                return path
            last = info
        except Exception as e:
            last = str(e)
    log("free image sources failed (%s) - using PIL fallback" % last)
    try:
        return draw_fallback(path, seed)
    except Exception as e:
        log("PIL fallback failed: %s" % e)
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-f", "lavfi", "-i", "color=c=0x7AC470:s=%dx%d" % (W, H),
         "-frames:v", "1", path])
    return path

def _edge_tts(text, path):
    async def _go():
        comm = edge_tts.Communicate(text, "bn-BD-NabanitaNeural", rate="+0%")
        await comm.save(path)

    asyncio.run(_go())
    return os.path.exists(path) and os.path.getsize(path) > 2000


def _gtts(text, path):
    from gtts import gTTS

    gTTS(text=text, lang="bn", slow=False).save(path)
    return os.path.exists(path) and os.path.getsize(path) > 2000


def _silent_voice(path, seconds=28.0):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
         "-t", "%.2f" % seconds, path])
    return path


def make_voice(text, path):
    for attempt in range(1, 4):
        try:
            log("edge-tts try %d -> %s" % (attempt, path))
            if _edge_tts(text, path):
                return path
            log("edge-tts try %d produced no audio" % attempt)
        except Exception as e:
            log("edge-tts try %d failed: %s" % (attempt, e))
        time.sleep(3 * attempt)

    log("edge-tts failed 3x - falling back to gTTS (bn)")
    try:
        if _gtts(text, path):
            return path
        log("gTTS produced no audio")
    except Exception as e:
        log("gTTS failed: %s" % e)

    log("all TTS failed - using a silent track so the video still renders")
    return _silent_voice(path)

def audio_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path],
        stdout=subprocess.PIPE, text=True,
    ).stdout.strip()
    return float(out or 0)


def build_video(images, voice, out_path):
    dur = audio_duration(voice)
    target = max(25.0, min(30.0, float(math.ceil(dur))))
    seg = target / len(images)
    frames = max(1, int(round(seg * FPS)))
    log("audio %.1fs -> target %.1fs, %d shots x %.1fs" % (dur, target, len(images), seg))

    # All on-screen text goes through textfile= so no colon, quote or comma
    # inside the text can ever break the ffmpeg filtergraph.
    title_file = os.path.join(OUT, "title.txt")
    sub_file = os.path.join(OUT, "subtitle.txt")
    with open(title_file, "w", encoding="utf-8") as f:
        f.write(TITLE)
    with open(sub_file, "w", encoding="utf-8") as f:
        f.write(SUBTITLE)

    line_files = []
    for i, (_, line) in enumerate(SHOTS):
        p = os.path.join(OUT, "line%d.txt" % i)
        with open(p, "w", encoding="utf-8") as f:
            f.write(line)
        line_files.append(p)

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for img in images:
        cmd += ["-i", img]
    cmd += ["-i", voice]

    parts = []
    for i in range(len(images)):
        parts.append(
            "[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,"
            "crop=%d:%d,setsar=1,"
            "zoompan=z='min(zoom+0.0012,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            ":d=%d:s=%dx%d:fps=%d,"
            "drawtext=fontfile=%s:textfile=%s:fontcolor=white:fontsize=46:"
            "borderw=3:bordercolor=black@0.75:x=(w-text_w)/2:y=h-320[v%d]"
            % (i, W, H, W, H, frames, W, H, FPS, FONT, line_files[i], i)
        )

    concat_in = "".join("[v%d]" % i for i in range(len(images)))
    parts.append(concat_in + "concat=n=%d:v=1:a=0[vc]" % len(images))
    parts.append(
        "[vc]drawtext=fontfile=%s:textfile=%s:fontcolor=white:fontsize=76:"
        "borderw=6:bordercolor=black@0.8:x=(w-text_w)/2:y=150,"
        "drawtext=fontfile=%s:textfile=%s:fontcolor=0xFFE066:fontsize=46:"
        "borderw=4:bordercolor=black@0.75:x=(w-text_w)/2:y=250[vo]"
        % (FONT, title_file, FONT, sub_file)
    )

    cmd += [
        "-filter_complex", ";".join(parts),
        "-map", "[vo]",
        "-map", "%d:a" % len(images),
        "-af", "apad",
        "-t", "%.2f" % target,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
        "-movflags", "+faststart",
        out_path,
    ]
    run(cmd)
    if not os.path.exists(out_path) or os.path.getsize(out_path) < 50000:
        raise RuntimeError("video not produced")
    return out_path


def _tg_post(method, data, files=None, timeout=300):
    url = "https://api.telegram.org/bot" + BOT_TOKEN + "/" + method
    r = requests.post(url, data=data, files=files, timeout=timeout)
    try:
        j = r.json()
    except Exception:
        j = {}
    return r.status_code, bool(j.get("ok")), r.text[:600]


def _shrink_video(src, dst):
    try:
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", src,
             "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
             "-maxrate", "1200k", "-bufsize", "2400k",
             "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "96k", "-ar", "44100",
             "-movflags", "+faststart",
             dst])
        if os.path.exists(dst) and os.path.getsize(dst) > 50000:
            log("shrunk to %.1f MB" % (os.path.getsize(dst) / 1048576.0))
            return dst
    except Exception as e:
        log("shrink failed: %s" % e)
    return None


def send_to_telegram(video_path, draft_info=None):
    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("BOT_TOKEN / CHAT_ID missing")

    keyboard = {
        "inline_keyboard": [[
            {"text": "✅ APPROVE", "callback_data": "approve:" + JOB_ID},
            {"text": "❌ REJECT", "callback_data": "reject:" + JOB_ID},
        ]]
    }
    caption = (
        "🎬 VIDEO READY — " + TITLE + "\n"
        "Job: " + JOB_ID + "\n"
        "Voice: Bangla | Screen: English | 1080x1920\n"
        "Blogger Draft ID: " + str((draft_info or {}).get("post_id", "missing")) + "\n"
        "Draft: " + str((draft_info or {}).get("draft_url", "not returned")) + "\n\n"
        "Approval required. No public publishing before APPROVE."
    )

    size_mb = os.path.getsize(video_path) / 1048576.0
    log("video %.1f MB, uploading to Telegram ..." % size_mb)

    path = video_path
    if size_mb > 45:
        small = _shrink_video(video_path, os.path.join(OUT, "titi_small.mp4"))
        if small:
            path = small

    problems = []
    for attempt in range(1, 4):
        try:
            with open(path, "rb") as fh:
                status, ok, text = _tg_post(
                    "sendVideo",
                    {
                        "chat_id": CHAT_ID,
                        "caption": caption,
                        "supports_streaming": "true",
                        "reply_markup": json.dumps(keyboard),
                    },
                    {"video": ("titi.mp4", fh, "video/mp4")},
                )
            log("sendVideo try %d: %s %s" % (attempt, status, text))
            if status == 200 and ok:
                return True
            problems.append("sendVideo %s %s" % (status, text))
            low = text.lower()
            if status == 413 or "too large" in low or "too big" in low:
                small = _shrink_video(video_path, os.path.join(OUT, "titi_small.mp4"))
                if small:
                    path = small
        except Exception as e:
            log("sendVideo try %d error: %s" % (attempt, e))
            problems.append(str(e))
        time.sleep(5 * attempt)

    # Fail closed: never deliver a video without its approval keyboard.

    raise RuntimeError("telegram delivery failed: " + " | ".join(problems)[:900])


def build():
    os.makedirs(OUT, exist_ok=True)
    images = []
    for i, (prompt, _) in enumerate(SHOTS):
        images.append(fetch_image(prompt, 1000 + i, os.path.join(OUT, "shot%d.jpg" % i)))
    voice = make_voice(NARRATION, os.path.join(OUT, "voice.mp3"))
    video = build_video(images, voice, os.path.join(OUT, "titi.mp4"))
    log("VIDEO_READY " + video + " (%.1f MB)" % (os.path.getsize(video) / 1048576.0))
    return video


def deliver():
    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("BOT_TOKEN / CHAT_ID missing")
    webhook = (os.environ.get("MAKE_WEBHOOK_URL") or "").strip()
    video_url = (os.environ.get("MP4_URL") or "").strip()
    if not webhook or not video_url:
        raise RuntimeError("MAKE_WEBHOOK_URL / MP4_URL missing")
    payload = {
        "job_id": JOB_ID,
        "title": TITLE,
        "script": NARRATION,
        "category": (os.environ.get("CATEGORY") or "Titi and Friends").strip(),
        "video_url": video_url,
    }
    log("Sending MP4 Release URL to Make; waiting for Blogger Draft response ...")
    response = requests.post(webhook, json=payload, timeout=180)
    response.raise_for_status()
    try:
        draft_info = response.json()
    except Exception:
        raise RuntimeError("Make did not return JSON after Blogger Draft creation")
    if str(draft_info.get("status", "")).lower() != "draft" or not draft_info.get("post_id"):
        raise RuntimeError("Blogger Draft was not confirmed by Make: " + response.text[:500])
    log("Blogger Draft confirmed: " + str(draft_info.get("post_id")))
    send_to_telegram(os.path.join(OUT, "titi.mp4"), draft_info)
    log("DONE — Blogger Draft created first; Telegram approval sent second")


def main():
    mode = (sys.argv[1] if len(sys.argv) > 1 else "build").strip().lower()
    if mode == "build":
        build()
    elif mode == "deliver":
        deliver()
    else:
        raise RuntimeError("Use: make_video.py build | deliver")


if __name__ == "__main__":
    main()
