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
from datetime import date

import requests
import edge_tts

BOT_TOKEN = (os.environ.get("BOT_TOKEN") or "").strip()
CHAT_ID = (os.environ.get("CHAT_ID") or "").strip()
JOB_ID = (os.environ.get("JOB_ID") or "manual").strip()

W, H, FPS = 1080, 1920, 30
OUT = "build"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_BN = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"

CONTENT_TYPE = (os.environ.get("CONTENT_TYPE") or "titi").strip().lower()

CONTENT_PACKS = {
    "islamic": {
        "title": "ISLAMIC REMINDER", "subtitle": "A Small Reminder for Today",
        "category": "Islamic",
        "narration": "আসসালামু আলাইকুম। জীবনের ব্যস্ততার মাঝেও আল্লাহকে স্মরণ করুন। প্রতিদিন একটু সময় নিয়ে নামাজ আদায় করুন, ভালো কথা বলুন এবং মানুষের উপকার করুন। মনে রাখবেন, ছোট একটি ভালো কাজও অনেক মূল্যবান। আল্লাহ আমাদের সবাইকে সঠিক পথে চলার তৌফিক দিন। আমিন।",
        "caption": "একটি ছোট ইসলামিক স্মরণিকা। ভালো লাগলে শেয়ার করুন।",
        "shots": [
            ("peaceful mosque at sunrise, Islamic architecture, warm golden light, respectful serene scene", "আল্লাহকে স্মরণ করুন"),
            ("prayer mat beside window with soft morning sunlight, peaceful spiritual atmosphere", "নামাজে প্রশান্তি"),
            ("hands raised in dua, soft natural light, respectful Islamic devotional scene", "দোয়া করতে ভুলবেন না"),
            ("sunrise over peaceful landscape, hopeful calm atmosphere", "ভালো কাজে এগিয়ে আসুন"),
        ],
    },
    "moto": {
        "title": "MOTO CLEAN PRODUCT CARE", "subtitle": "Care for Every Ride",
        "category": "Moto Clean",
        "narration": "আপনার গাড়ির যত্নে ব্যবহার করুন সঠিক অটো কেয়ার পণ্য। ভালো মানের কার শ্যাম্পু গাড়ি পরিষ্কার রাখতে সাহায্য করে। রেডিয়েটর কুল্যান্ট ইঞ্জিনের তাপমাত্রা নিয়ন্ত্রণে সহায়তা করে। নিয়মিত পরিচর্যা করুন, পণ্যের নির্দেশনা মেনে ব্যবহার করুন। বিস্তারিত জানতে Moto Clean-এর সঙ্গে যোগাযোগ করুন।",
        "caption": "গাড়ির সঠিক যত্নে Moto Clean অটো কেয়ার পণ্য। বিস্তারিত জানতে ইনবক্স করুন।",
        "shots": [
            ("premium car shampoo bottle beside freshly washed glossy car, automotive product photography", "কার শ্যাম্পু"),
            ("car radiator coolant bottle in clean automotive workshop, product commercial photo", "রেডিয়েটর কুল্যান্ট"),
            ("mechanic applying car polish to shiny vehicle, professional detailing studio", "কার পলিশ"),
            ("clean car in bright detailing bay, premium automotive care advertisement", "গাড়ির সঠিক যত্ন"),
        ],
    },
    "agro": {
        "title": "SMART AGRICULTURE TIPS", "subtitle": "Grow Better, Farm Smarter",
        "category": "K.K Agro",
        "narration": "কৃষিতে ভালো ফলনের জন্য জমির পরিচর্যা খুব গুরুত্বপূর্ণ। মাটির ধরন বুঝে ফসল নির্বাচন করুন। সময়মতো সেচ দিন, জমির আগাছা পরিষ্কার রাখুন এবং প্রয়োজন অনুযায়ী সুষম সার ব্যবহার করুন। রোগবালাই দেখা দিলে স্থানীয় কৃষি কর্মকর্তার পরামর্শ নিন। সচেতন কৃষি চর্চায় ফলন বাড়ুক, কৃষক ভালো থাকুন।",
        "caption": "কৃষকের জন্য সহজ কৃষি পরামর্শ। নিয়ম মেনে চাষ করুন, ভালো ফলন পান।",
        "shots": [
            ("lush green paddy field in Bangladesh countryside, agriculture photography", "ভালো ফসলের পরিকল্পনা"),
            ("farmer checking healthy rice seedlings in green field, Bangladesh", "চারা ও জমির যত্ন"),
            ("watering vegetable crops in fertile farm rows, agriculture scene", "সময়মতো সেচ"),
            ("farmer inspecting crop leaves in sunny field, healthy agriculture", "রোগবালাই দেখলে পরামর্শ নিন"),
        ],
    },
    "titi": {
        "title": "TITI AND FRIENDS", "subtitle": "A Happy Little Elephant Story",
        "category": "Titi",
        "narration": "ছোট্ট হাতি টিটি আজ তার বন্ধুদের সঙ্গে গ্রামের বাগানে গেল। সেখানে তারা রঙিন প্রজাপতি দেখল, ফুলে পানি দিল আর একসঙ্গে খেলল। টিটি বন্ধুকে সাহায্য করল, আর সবাই মিলে আনন্দে দিন কাটাল। বন্ধুত্ব, দয়া আর ভাগাভাগি আমাদের প্রতিদিনকে সুন্দর করে তোলে।",
        "caption": "টিটি আর বন্ধুদের নতুন মজার গল্প! ছোট্টদের সঙ্গে দেখে নিন।",
        "shots": [
            ("cute baby elephant cartoon character in colorful village garden, children's storybook illustration", "টিটি বাগানে গেল"),
            ("cute baby elephant cartoon watching colorful butterflies, kids animation style", "প্রজাপতির সঙ্গে দেখা"),
            ("two cute baby elephants watering flowers together, bright cartoon illustration", "বন্ধুকে সাহায্য"),
            ("happy baby elephants playing in village garden, adorable kids cartoon", "বন্ধুত্ব সবার আনন্দ"),
        ],
    },
    "business": {
        "title": "SMALL BUSINESS IDEA", "subtitle": "Start Small, Grow Steady",
        "category": "Business",
        "narration": "কম পুঁজিতে ব্যবসা শুরু করতে চাইলে আগে এলাকার চাহিদা বুঝুন। এমন পণ্য বা সেবা বেছে নিন যার নিয়মিত ক্রেতা আছে। শুরুতে অল্প স্টক রাখুন, প্রতিটি খরচ লিখে রাখুন এবং লাভের একটি অংশ ব্যবসায় ফিরিয়ে দিন। ক্রেতার সঙ্গে ভালো ব্যবহার ও সঠিক হিসাবই দীর্ঘমেয়াদি ব্যবসার ভিত্তি।",
        "caption": "ছোট ব্যবসার বাস্তবসম্মত আইডিয়া ও কাজের পরামর্শ।",
        "shots": [
            ("small local retail shop owner arranging products on shelves, Bangladesh small business", "এলাকার চাহিদা বুঝুন"),
            ("entrepreneur writing business expenses in notebook calculator, desk", "খরচের হিসাব রাখুন"),
            ("small business owner packing customer order, neat workspace", "ক্রেতার সেবা দিন"),
            ("growing small shop with organized products, hopeful business scene", "ধীরে ধীরে ব্যবসা বাড়ান"),
        ],
    },
}

if CONTENT_TYPE not in CONTENT_PACKS:
    raise ValueError("CONTENT_TYPE must be one of: islamic, moto, agro, titi, business")

PACK = CONTENT_PACKS[CONTENT_TYPE]
TITLE = PACK["title"]
SUBTITLE = PACK["subtitle"]
NARRATION = PACK["narration"]
CAPTION = PACK["caption"]
SHOTS = PACK["shots"]

# Titi episode generator: date-indexed combinations create a fresh plot every day.
# 12 x 12 x 12 x 12 combinations provide far more than a year's worth of episodes.
def make_daily_titi_story():
    day = date.today().timetuple().tm_yday - 1
    places = [
        ("village pond", "গ্রামের পুকুরপাড়ে"), ("bamboo garden", "বাঁশবাগানে"),
        ("school yard", "স্কুলের মাঠে"), ("mango orchard", "আমবাগানে"),
        ("rice field path", "ধানখেতের পথে"), ("village bridge", "ছোট সেতুর কাছে"),
        ("flower garden", "ফুলের বাগানে"), ("rainy village lane", "বৃষ্টিভেজা পথে"),
        ("market square", "গ্রামের বাজারে"), ("boat landing", "নৌকার ঘাটে"),
        ("vegetable patch", "সবজির ক্ষেতে"), ("forest edge", "বনের ধারে")
    ]
    problems = [
        ("a little duckling is stuck in soft mud", "একটি হাঁসের ছানা কাদায় আটকে গেল", "হাঁসের ছানাটিকে নিরাপদে বের করা"),
        ("the friends find a lost school bag", "একটি হারানো স্কুলব্যাগ পাওয়া গেল", "ব্যাগটি তার মালিকের কাছে ফিরিয়ে দেওয়া"),
        ("a tiny plant is bending in the hot sun", "রোদে ছোট্ট গাছটি নুয়ে পড়ল", "গাছটিকে পানি দিয়ে বাঁচানো"),
        ("a paper boat is trapped under a bridge", "কাগজের নৌকাটি সেতুর নিচে আটকে গেল", "নৌকাটি সাবধানে উদ্ধার করা"),
        ("the path is blocked by fallen branches", "পথে ডালপালা পড়ে রাস্তা বন্ধ হলো", "সবাই মিলে পথ পরিষ্কার করা"),
        ("a baby bird cannot find its nest", "পাখির ছানাটি বাসা খুঁজে পাচ্ছিল না", "ছানাটিকে বাসায় পৌঁছে দেওয়া"),
        ("the friends' picnic basket tips over", "পিকনিকের ঝুড়ি উল্টে গেল", "খাবার গুছিয়ে ভাগ করে নেওয়া"),
        ("a neighbour's water pot is too heavy", "প্রতিবেশীর পানির কলসিটি ভারী ছিল", "কলসিটি বহন করতে সাহায্য করা"),
        ("a kite is caught in a low tree", "ঘুড়িটি গাছের নিচু ডালে আটকাল", "নিরাপদে ঘুড়িটি নামানো"),
        ("the garden flowers are thirsty", "বাগানের ফুলগুলো পানির অভাবে শুকাচ্ছিল", "ফুলগুলোতে পানি দেওয়া"),
        ("a turtle is facing the wrong way", "কচ্ছপটি পথ হারিয়ে ফেলল", "কচ্ছপটিকে সঠিক পথে সাহায্য করা"),
        ("the friends hear a kitten meowing", "বন্ধুরা বিড়ালছানার ডাক শুনল", "বিড়ালছানাটিকে নিরাপদে সাহায্য করা")
    ]
    helpers = [
        ("Rini the white rabbit brings a small basket", "রিনি ছোট্ট ঝুড়ি নিয়ে এল"),
        ("Mitu the green parrot spots the solution from above", "মিতু ওপর থেকে উপায়টি খুঁজে পেল"),
        ("Kachhu the turtle shows a safe path", "কচ্ছপ বন্ধু নিরাপদ পথ দেখাল"),
        ("Rini and Mitu work together", "রিনি আর মিতু একসঙ্গে কাজ করল"),
        ("all the village friends join in", "গ্রামের বন্ধুরা সবাই এগিয়ে এল"),
        ("a kind farmer lends a helping hand", "একজন দয়ালু কৃষক সাহায্য করলেন"),
        ("Titi asks everyone to take turns", "টিটি সবাইকে পালা করে কাজ করতে বলল"),
        ("the friends make a simple plan", "বন্ধুরা মিলে সহজ পরিকল্পনা করল"),
        ("Mitu calls the nearby friends", "মিতু কাছের বন্ধুদের ডেকে আনল"),
        ("Rini finds a gentle solution", "রিনি বুদ্ধি করে সহজ সমাধান বের করল"),
        ("Kachhu patiently guides everyone", "কচ্ছপ বন্ধু ধীরে ধীরে পথ দেখাল"),
        ("Titi encourages the smallest friend", "টিটি ছোট্ট বন্ধুটিকে সাহস দিল")
    ]
    lessons = [
        ("kindness makes every day brighter", "সাহায্য করলে সবার মন ভালো হয়"),
        ("teamwork can solve big problems", "একসঙ্গে কাজ করলে কঠিন কাজও সহজ হয়"),
        ("we should care for nature", "প্রকৃতির যত্ন নেওয়া আমাদের দায়িত্ব"),
        ("sharing brings happiness", "ভাগ করে নিলে আনন্দ বাড়ে"),
        ("patience helps us find answers", "ধৈর্য ধরলে সমাধান পাওয়া যায়"),
        ("friends should never leave anyone behind", "বন্ধুকে কখনো একা ফেলে রাখা উচিত নয়"),
        ("small acts of help matter", "ছোট্ট সাহায্যও অনেক বড়"),
        ("we must keep our village clean", "আমাদের গ্রাম পরিষ্কার রাখা দরকার"),
        ("everyone deserves care and respect", "সবাই যত্ন আর সম্মান পাওয়ার যোগ্য"),
        ("being brave means helping safely", "সাহস মানে নিরাপদে সাহায্য করা"),
        ("listening to friends is important", "বন্ধুর কথা মন দিয়ে শোনা জরুরি"),
        ("working together makes us stronger", "একসঙ্গে থাকলে আমরা আরও শক্তিশালী")
    ]
    place, place_bn = places[day % 12]
    problem, problem_bn, resolve_bn = problems[(day // 12) % 12]
    helper, helper_bn = helpers[(day // 144) % 12]
    lesson, lesson_bn = lessons[(day // 1728) % 12]
    title = "TITI'S NEW VILLAGE ADVENTURE " + date.today().strftime("%Y-%m-%d")
    narration = (
        "ছোট্ট নীল হাতি টিটি আজ বন্ধু রিনি আর মিতুর সঙ্গে " + place_bn + " ঘুরতে গেল। "
        + problem_bn + "। টিটি ভয় না পেয়ে বন্ধুদের সঙ্গে কথা বলল। "
        + helper_bn + "। সবাই মিলে " + resolve_bn + "। "
        + "শেষে সবাই খুশি হয়ে বলল, " + lesson_bn + "। "
        + "বন্ধুরা একসঙ্গে হাসল আর খেলল। কাল আবার নতুন গল্প নিয়ে আসব।"
    )
    character = "cute baby light-blue elephant Titi wearing a bright green shirt, white rabbit Rini with pink bow, green parrot Mitu, consistent same characters"
    shots = [
        (character + " arriving at " + place + " in a beautiful Bangladeshi village, Pixar-like 3D kids animation", "টিটি বন্ধুদের নিয়ে ঘুরতে গেল"),
        (character + ", " + problem + ", expressive but gentle children's cartoon scene", problem_bn),
        (character + " helping together, " + helper + ", warm friendly teamwork scene", helper_bn),
        (character + " celebrating after solving the problem, joyful village scene, " + lesson, lesson_bn)
    ]
    return title, "A Brand-New Story Every Day", narration, "টিটি আর বন্ধুদের আজকের নতুন অভিযান।", shots

if CONTENT_TYPE == "titi":
    TITLE, SUBTITLE, NARRATION, CAPTION, SHOTS = make_daily_titi_story()


def log(m):
    print("[titi] " + str(m), flush=True)


def run(cmd):
    log("ffmpeg: " + " ".join(cmd[:8]) + " ...")
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode != 0:
        print(p.stdout[-4000:], flush=True)
        raise RuntimeError("ffmpeg failed, exit code " + str(p.returncode))
    return p.stdout


def _free_image_urls(seed, prompt):
    # Free image source; keywords are specific to the selected content_type.
    tags = urllib.parse.quote(",".join(prompt.lower().replace(",", " ").split()[:8]))
    return [
        "https://loremflickr.com/%d/%d/%s?lock=%d" % (W, H, tags, seed),
        "https://loremflickr.com/%d/%d/%s?lock=%d" % (W, H, tags, seed + 7),
    ]

def _download_image(url, path):
    r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (titi-video-agent)"})
    if r.status_code == 200 and len(r.content) > 15000:
        with open(path, "wb") as f:
            f.write(r.content)
        return True, "ok %d bytes" % len(r.content)
    return False, "HTTP %s / %s bytes" % (r.status_code, len(r.content))

def draw_fallback(path, seed):
    """Create a type-aware illustrated fallback; never show Titi art in other categories."""
    from PIL import Image, ImageDraw
    import random
    random.seed(seed)
    palettes = {
        "agro": ((190, 224, 248), (75, 155, 85), (90, 125, 55)),
        "moto": ((30, 38, 50), (205, 35, 45), (225, 225, 230)),
        "islamic": ((18, 72, 68), (205, 175, 105), (235, 225, 195)),
        "business": ((215, 230, 245), (45, 100, 155), (210, 165, 85)),
        "titi": ((150, 210, 255), (70, 175, 95), (255, 190, 100)),
    }
    sky, ground, accent = palettes[CONTENT_TYPE]
    img = Image.new("RGB", (W, H), sky)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1120, W, H), fill=ground)
    d.ellipse((760, 130, 980, 350), fill=(255, 220, 120))
    for x in range(-100, W + 200, 260):
        d.ellipse((x, 880, x + 420, 1330), fill=ground)
    if CONTENT_TYPE == "agro":
        # Rice rows, field plots and a farmer silhouette; no cartoon elephant.
        for y in range(1180, H, 105):
            d.line((0, y, W, y - 180), fill=(225, 235, 175), width=8)
        d.ellipse((440, 760, 620, 940), fill=(120, 78, 48))
        d.polygon([(390, 930), (680, 930), (730, 1450), (340, 1450)], fill=(185, 125, 65))
        d.arc((380, 720, 680, 1010), 180, 360, fill=(55, 75, 45), width=28)
        for x in range(80, 1000, 120):
            d.line((x, 1500, x - 35, 1260), fill=(30, 105, 45), width=12)
            d.ellipse((x - 75, 1260, x + 10, 1330), fill=(170, 195, 70))
    elif CONTENT_TYPE == "moto":
        d.rounded_rectangle((270, 700, 810, 1450), radius=75, fill=(235, 235, 230), outline=(25, 25, 30), width=18)
        d.rectangle((310, 780, 770, 1110), fill=(185, 25, 40))
        d.text((365, 900), "MOTO CLEAN", fill="white")
        d.text((390, 1000), "AUTO CARE", fill="white")
        d.ellipse((200, 1450, 880, 1580), fill=(20, 20, 25))
    elif CONTENT_TYPE == "islamic":
        d.rectangle((300, 820, 780, 1450), fill=(225, 210, 175))
        d.arc((250, 600, 830, 1120), 180, 360, fill=accent, width=35)
        d.rectangle((520, 520, 560, 840), fill=accent)
        d.ellipse((470, 460, 610, 600), fill=accent)
    elif CONTENT_TYPE == "business":
        d.rectangle((180, 900, 900, 1500), fill=(225, 205, 165), outline=(75, 65, 50), width=14)
        d.rectangle((260, 1030, 820, 1200), fill=accent)
        d.text((340, 1080), "SMALL BUSINESS", fill=(30, 45, 60))
        for x in (300, 480, 660):
            d.rectangle((x, 1240, x + 120, 1420), fill=(245, 245, 235), outline=(80, 80, 80), width=6)
    else:
        # Titi-only baby elephant silhouette.
        body = (115, 185, 245)
        d.ellipse((620, 1190, 1000, 1570), fill=body)
        d.ellipse((580, 1080, 850, 1370), fill=body)
        d.ellipse((560, 1090, 680, 1220), fill=(80, 145, 205))
        d.arc((730, 1210, 900, 1450), 260, 90, fill=(80, 145, 205), width=45)
        d.rounded_rectangle((690, 1330, 940, 1480), radius=35, fill=(45, 180, 85))
        d.ellipse((700, 1150, 750, 1200), fill="white")
        d.ellipse((720, 1165, 740, 1185), fill=(25, 35, 45))
    img.save(path, "JPEG", quality=92)
    return path

def fetch_image(prompt, seed, path):
    last = "no source tried"
    deadline = time.time() + 40
    for url in _free_image_urls(seed, prompt):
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

# Keep each content type on its own Bengali voice profile. Never use Titi's
# children's-story voice for agriculture, automotive, Islamic or business videos.
VOICE_PROFILES = {
    "agro": ("bn-IN-BashkarNeural", "+0%", "+0Hz"),
    "titi": ("bn-IN-TanishaaNeural", "+8%", "+2Hz"),
    "moto": ("bn-BD-NabanitaNeural", "-2%", "-2Hz"),
    "islamic": ("bn-BD-PradeepNeural", "-4%", "-3Hz"),
    "business": ("bn-BD-PradeepNeural", "+2%", "+0Hz"),
}

def _edge_tts(text, path):
    voice, rate, pitch = VOICE_PROFILES[CONTENT_TYPE]
    async def _go():
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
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
            "borderw=4:bordercolor=black@0.85:box=1:boxcolor=black@0.62:boxborderw=18:x=(w-text_w)/2:y=h-320[v%d]"
            % (i, W, H, W, H, frames, W, H, FPS, FONT_BN, line_files[i], i)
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


def send_to_telegram(video_path, draft_info=None, draft_error=None):
    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("BOT_TOKEN / CHAT_ID missing")

    keyboard = {
        "inline_keyboard": [[
            {"text": "✅ APPROVE", "callback_data": "approve:" + JOB_ID},
            {"text": "❌ REJECT", "callback_data": "reject:" + JOB_ID},
        ]]
    }
    draft_status = (
        "Blogger Draft: FAILED\nError: " + str(draft_error)[:500]
        if draft_error
        else "Blogger Draft: CREATED"
    )
    caption = (
        "🎬 VIDEO READY — " + TITLE + "\n"
        "Type: " + CONTENT_TYPE + "\n"
        + CAPTION + "\n"
        "Job: " + JOB_ID + "\n"
        "Voice: Bangla | Screen: English | 1080x1920\n"
        + draft_status + "\n"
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
                    {"video": (CONTENT_TYPE + ".mp4", fh, "video/mp4")},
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
    video = build_video(images, voice, os.path.join(OUT, CONTENT_TYPE + ".mp4"))
    with open(os.path.join(OUT, "content.json"), "w", encoding="utf-8") as f:
        json.dump({"content_type": CONTENT_TYPE, "title": TITLE, "script": NARRATION, "caption": CAPTION, "category": PACK["category"]}, f, ensure_ascii=False, indent=2)
    log("VIDEO_READY " + video + " (%.1f MB)" % (os.path.getsize(video) / 1048576.0))
    return video


def deliver():
    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("BOT_TOKEN / CHAT_ID missing")
    webhook = (os.environ.get("MAKE_WEBHOOK_URL") or "").strip()
    video_url = (os.environ.get("MP4_URL") or "").strip()
    payload = {
        "job_id": JOB_ID,
        "content_type": CONTENT_TYPE,
        "title": TITLE,
        "script": NARRATION,
        "caption": CAPTION,
        "category": PACK["category"],
        "video_url": video_url,
        "post_status": "draft",
        "publish": False,
    }
    draft_info = None
    draft_error = None

    if not webhook or not video_url:
        missing = []
        if not webhook:
            missing.append("MAKE_WEBHOOK_URL")
        if not video_url:
            missing.append("MP4_URL")
        draft_error = "Missing required configuration: " + " / ".join(missing)
    else:
        try:
            log("Sending MP4 Release URL to Make; waiting for Blogger Draft response ...")
            response = requests.post(webhook, json=payload, timeout=180)
            try:
                draft_info = response.json()
            except ValueError:
                raise RuntimeError(
                    "Make webhook returned non-JSON response (HTTP %s): %s"
                    % (response.status_code, response.text[:500] or "<empty body>")
                )
            if not isinstance(draft_info, dict):
                raise RuntimeError("Make webhook returned JSON that was not an object")
            if response.status_code >= 400:
                raise RuntimeError(
                    "Make webhook returned HTTP %s: %s"
                    % (response.status_code, response.text[:500])
                )
            if (
                str(draft_info.get("status", "")).lower() != "draft"
                or not draft_info.get("post_id")
            ):
                raise RuntimeError(
                    "Blogger Draft was not confirmed by Make: "
                    + response.text[:500]
                )
            log("Blogger Draft confirmed: " + str(draft_info.get("post_id")))
        except (requests.RequestException, RuntimeError) as error:
            draft_error = str(error)

    send_to_telegram(
        os.path.join(OUT, CONTENT_TYPE + ".mp4"),
        draft_info if not draft_error else None,
        draft_error,
    )
    if draft_error:
        log("DONE — Telegram video sent; Blogger Draft: FAILED: " + draft_error)
    else:
        log("DONE — Blogger Draft created; Telegram approval sent")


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
