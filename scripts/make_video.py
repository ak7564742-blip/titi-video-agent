#!/usr/bin/env python3
"""Titi and Friends - 1080x1920 short video, Bangla voice, English on-screen text."""

import asyncio
import array
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.parse
import wave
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
            ("peaceful mosque at sunrise, Islamic architecture, warm golden light, respectful serene scene", "Remember Allah"),
            ("prayer mat beside window with soft morning sunlight, peaceful spiritual atmosphere", "Find peace in prayer"),
            ("hands raised in dua, soft natural light, respectful Islamic devotional scene", "Make a sincere dua"),
            ("sunrise over peaceful landscape, hopeful calm atmosphere", "Choose kindness each day"),
        ],
    },
    "moto": {
        "title": "MOTO CLEAN PRODUCT CARE", "subtitle": "Care for Every Ride",
        "category": "Moto Clean",
        "narration": "আপনার গাড়ির যত্নে ব্যবহার করুন সঠিক অটো কেয়ার পণ্য। ভালো মানের কার শ্যাম্পু গাড়ি পরিষ্কার রাখতে সাহায্য করে। রেডিয়েটর কুল্যান্ট ইঞ্জিনের তাপমাত্রা নিয়ন্ত্রণে সহায়তা করে। নিয়মিত পরিচর্যা করুন, পণ্যের নির্দেশনা মেনে ব্যবহার করুন। বিস্তারিত জানতে Moto Clean-এর সঙ্গে যোগাযোগ করুন।",
        "caption": "গাড়ির সঠিক যত্নে Moto Clean অটো কেয়ার পণ্য। বিস্তারিত জানতে ইনবক্স করুন।",
        "shots": [
            ("premium car shampoo bottle beside freshly washed glossy car, automotive product photography", "Choose quality car shampoo"),
            ("car radiator coolant bottle in clean automotive workshop, product commercial photo", "Check coolant regularly"),
            ("mechanic applying car polish to shiny vehicle, professional detailing studio", "Polish with care"),
            ("clean car in bright detailing bay, premium automotive care advertisement", "Follow product directions"),
        ],
    },
    "agro": {
        "title": "SMART AGRICULTURE TIPS", "subtitle": "Grow Better, Farm Smarter",
        "category": "K.K Agro",
        "narration": "কৃষিতে ভালো ফলনের জন্য জমির পরিচর্যা খুব গুরুত্বপূর্ণ। মাটির ধরন বুঝে ফসল নির্বাচন করুন। সময়মতো সেচ দিন, জমির আগাছা পরিষ্কার রাখুন এবং প্রয়োজন অনুযায়ী সুষম সার ব্যবহার করুন। রোগবালাই দেখা দিলে স্থানীয় কৃষি কর্মকর্তার পরামর্শ নিন। সচেতন কৃষি চর্চায় ফলন বাড়ুক, কৃষক ভালো থাকুন।",
        "caption": "কৃষকের জন্য সহজ কৃষি পরামর্শ। নিয়ম মেনে চাষ করুন, ভালো ফলন পান।",
        "shots": [
            ("lush green paddy field in Bangladesh countryside, agriculture photography", "Plan for healthy crops"),
            ("farmer checking healthy rice seedlings in green field, Bangladesh", "Care for young seedlings"),
            ("watering vegetable crops in fertile farm rows, agriculture scene", "Water at the right time"),
            ("farmer inspecting crop leaves in sunny field, healthy agriculture", "Ask a local farm expert"),
        ],
    },
    "titi": {
        "title": "TITI AND FRIENDS", "subtitle": "A Happy Little Elephant Story",
        "category": "Titi",
        "narration": "ছোট্ট হাতি টিটি আজ তার বন্ধুদের সঙ্গে গ্রামের বাগানে গেল। সেখানে তারা রঙিন প্রজাপতি দেখল, ফুলে পানি দিল আর একসঙ্গে খেলল। টিটি বন্ধুকে সাহায্য করল, আর সবাই মিলে আনন্দে দিন কাটাল। বন্ধুত্ব, দয়া আর ভাগাভাগি আমাদের প্রতিদিনকে সুন্দর করে তোলে।",
        "caption": "টিটি আর বন্ধুদের নতুন মজার গল্প! ছোট্টদের সঙ্গে দেখে নিন।",
        "shots": [
            ("cute baby elephant cartoon character in colorful village garden, children's storybook illustration", "Titi visits the village garden"),
            ("cute baby elephant cartoon watching colorful butterflies, kids animation style", "A new friend needs help"),
            ("two cute baby elephants watering flowers together, bright cartoon illustration", "Friends solve it together"),
            ("happy baby elephants playing in village garden, adorable kids cartoon", "Kindness makes us stronger"),
        ],
    },
    "titi_fb": {
        "title": "TITI AND FRIENDS — FACEBOOK STORY",
        "subtitle": "A Kindness Story for Everyone",
        "category": "Titi Facebook",
        "narration": "",
        "caption": "",
        "shots": [],
    },
    "titi_yt": {
        "title": "TITI AND FRIENDS — YOUTUBE ADVENTURE",
        "subtitle": "A New Village Adventure",
        "category": "Titi YouTube",
        "narration": "",
        "caption": "",
        "shots": [],
    },
    "business": {
        "title": "SMALL BUSINESS IDEA", "subtitle": "Start Small, Grow Steady",
        "category": "Business",
        "narration": "কম পুঁজিতে ব্যবসা শুরু করতে চাইলে আগে এলাকার চাহিদা বুঝুন। এমন পণ্য বা সেবা বেছে নিন যার নিয়মিত ক্রেতা আছে। শুরুতে অল্প স্টক রাখুন, প্রতিটি খরচ লিখে রাখুন এবং লাভের একটি অংশ ব্যবসায় ফিরিয়ে দিন। ক্রেতার সঙ্গে ভালো ব্যবহার ও সঠিক হিসাবই দীর্ঘমেয়াদি ব্যবসার ভিত্তি।",
        "caption": "ছোট ব্যবসার বাস্তবসম্মত আইডিয়া ও কাজের পরামর্শ।",
        "shots": [
            ("small local retail shop owner arranging products on shelves, Bangladesh small business", "Understand local needs"),
            ("entrepreneur writing business expenses in notebook calculator, desk", "Track every expense"),
            ("small business owner packing customer order, neat workspace", "Serve every customer well"),
            ("growing small shop with organized products, hopeful business scene", "Grow one step at a time"),
        ],
    },
}

if CONTENT_TYPE not in CONTENT_PACKS:
    raise ValueError(
        "CONTENT_TYPE must be one of: islamic, moto, agro, titi, titi_fb, titi_yt, business"
    )

PACK = CONTENT_PACKS[CONTENT_TYPE]
TITLE = PACK["title"]
SUBTITLE = PACK["subtitle"]
NARRATION = PACK["narration"]
CAPTION = PACK["caption"]
SHOTS = PACK["shots"]

PACK_EFFECTS = {
    "islamic": {"icon": "DUA", "pose": "hands raised in prayer pose", "hook": "Pause for 15 seconds"},
    "moto": {"icon": "AUTO", "pose": "confident product-care reveal pose", "hook": "Protect every ride"},
    "agro": {"icon": "FARM", "pose": "farmer lifting one healthy seedling", "hook": "One farm fix today"},
    "titi": {"icon": "TITI", "pose": "Titi waves while Ellu, Billy and friends pose together", "hook": "A new kindness lesson"},
    "titi_fb": {"icon": "FB", "pose": "Titi waves with Ellu and Billy in a storybook pose", "hook": "Today’s village surprise"},
    "titi_yt": {"icon": "YT", "pose": "Titi points forward to the next adventure", "hook": "Adventure starts now"},
    "business": {"icon": "IDEA", "pose": "owner presents an open-notebook plan", "hook": "A small idea can grow"},
}
PACK_EFFECT = PACK_EFFECTS[CONTENT_TYPE]

# Titi episode generator: date and job id produce separate FB/YT plots each run.
def make_daily_titi_story():
    day = date.today().timetuple().tm_yday - 1
    run_variant = int(hashlib.sha256(JOB_ID.encode("utf-8")).hexdigest()[:8], 16)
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
        ("Ellu the little elephant brings a small basket", "এলু ছোট্ট ঝুড়ি নিয়ে এল"),
        ("Billy the bear finds the safe path", "বিলি নিরাপদ পথটি খুঁজে পেল"),
        ("the monkey spots the solution from a tree", "বানরটি গাছ থেকে উপায়টি খুঁজে পেল"),
        ("the giraffe reaches the kite carefully", "জিরাফটি সাবধানে ঘুড়িটি নামাল"),
        ("the rabbit and Ellu work together", "খরগোশ আর এলু একসঙ্গে কাজ করল"),
        ("all the village friends join in", "গ্রামের বন্ধুরা সবাই এগিয়ে এল"),
        ("Billy makes a simple plan with the monkey", "বিলি আর বানর মিলে সহজ পরিকল্পনা করল"),
        ("the giraffe calls the nearby friends", "জিরাফটি কাছের বন্ধুদের ডেকে আনল"),
        ("the rabbit finds a gentle solution", "খরগোশটি বুদ্ধি করে সমাধান বের করল"),
        ("Ellu patiently guides everyone", "এলু ধীরে ধীরে সবাইকে পথ দেখাল"),
        ("Billy encourages the smallest friend", "বিলি ছোট্ট বন্ধুটিকে সাহস দিল"),
        ("the monkey shares the picnic basket", "বানরটি পিকনিকের খাবার ভাগ করে দিল"),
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
    place, place_bn = places[(day + run_variant) % 12]
    problem, problem_bn, resolve_bn = problems[(day // 12 + run_variant // 12) % 12]
    helper, helper_bn = helpers[(day // 144 + run_variant // 144) % 12]
    lesson, lesson_bn = lessons[(day // 1728 + run_variant // 1728) % 12]
    title = "TITI'S VILLAGE ADVENTURE: " + place.upper()
    narration = (
        "ছোট্ট নীল হাতি টিটি আজ বন্ধু এলু, বিলি, বানর, জিরাফ আর খরগোশের সঙ্গে "
        + place_bn + " ঘুরতে গেল। "
        + problem_bn + "। টিটি ভয় না পেয়ে বন্ধুদের সঙ্গে কথা বলল। "
        + helper_bn + "। সবাই মিলে " + resolve_bn + "। "
        + "শেষে সবাই খুশি হয়ে বলল, " + lesson_bn + "। "
        + "বন্ধুরা একসঙ্গে হাসল আর খেলল। কাল আবার নতুন গল্প নিয়ে আসব।"
    )
    character = (
        "same recurring cast in every frame: cute baby light-blue elephant Titi in a bright green shirt; "
        "small lavender elephant Ellu; friendly brown bear Billy; cheerful brown monkey; "
        "tall yellow giraffe with brown spots; white rabbit with a pink bow; polished 3D cartoon"
    )
    channel_name = {
        "titi_fb": "FACEBOOK",
        "titi_yt": "YOUTUBE",
    }.get(CONTENT_TYPE, "VILLAGE")
    channel_caption = {
        "titi_fb": "টিটি আর বন্ধুদের ফেসবুকের জন্য নতুন গল্প।",
        "titi_yt": "টিটি আর বন্ধুদের ইউটিউবের জন্য নতুন অভিযান।",
    }.get(CONTENT_TYPE, "টিটি আর বন্ধুদের আজকের নতুন অভিযান।")
    shots = [
        (character + " arriving at " + place + " in a beautiful Bangladeshi village, polished 3D kids animation", "Titi and friends explore " + place),
        (character + ", " + problem + ", expressive but gentle children's cartoon scene", problem.capitalize()),
        (character + " helping together, " + helper + ", warm friendly teamwork scene", helper.capitalize()),
        (character + " celebrating after solving the problem, joyful village scene, " + lesson, lesson.capitalize())
    ]
    title = "TITI " + channel_name + " STORY: " + place.upper()
    subtitle = (
        "A Fresh Facebook Story" if CONTENT_TYPE == "titi_fb"
        else "A Fresh YouTube Adventure" if CONTENT_TYPE == "titi_yt"
        else "A Brand-New Story Every Day"
    )
    return title, subtitle, narration, channel_caption, shots

if CONTENT_TYPE in ("titi", "titi_fb", "titi_yt"):
    TITLE, SUBTITLE, NARRATION, CAPTION, SHOTS = make_daily_titi_story()


def log(m):
    print("[%s] %s" % (CONTENT_TYPE, m), flush=True)


def run(cmd):
    log("ffmpeg: " + " ".join(cmd[:8]) + " ...")
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode != 0:
        print(p.stdout[-4000:], flush=True)
        raise RuntimeError("ffmpeg failed, exit code " + str(p.returncode))
    return p.stdout


def _free_image_urls(seed, prompt):
    style = (
        prompt + ", polished 3D cartoon illustration, rich colors, soft cinematic "
        "lighting, detailed friendly scene, portrait composition, no words, no logo"
    )
    encoded_prompt = urllib.parse.quote(style, safe="")
    return [
        "https://image.pollinations.ai/prompt/%s?width=768&height=1365&seed=%d&nologo=true&model=flux"
        % (encoded_prompt, seed),
    ]

def _download_image(url, path):
    r = requests.get(url, timeout=25, headers={"User-Agent": "Mozilla/5.0 (titi-video-agent)"})
    content_type = r.headers.get("content-type", "").split(";", 1)[0].lower()
    if r.status_code == 200 and content_type.startswith("image/") and len(r.content) > 15000:
        with open(path, "wb") as f:
            f.write(r.content)
        return True, "ok %d bytes" % len(r.content)
    return False, "HTTP %s / %s bytes" % (r.status_code, len(r.content))

def _gradient_background(size, top, bottom):
    from PIL import Image, ImageDraw

    image = Image.new("RGB", size)
    draw = ImageDraw.Draw(image)
    for y in range(size[1]):
        amount = y / max(1, size[1] - 1)
        color = tuple(int(a + (b - a) * amount) for a, b in zip(top, bottom))
        draw.line((0, y, size[0], y), fill=color)
    return image


def _draw_sphere(draw, box, fill, shade, outline):
    x0, y0, x1, y1 = box
    inset = max(4, int((x1 - x0) * 0.035))
    draw.ellipse((x0 + 8, y0 + 18, x1 + 8, y1 + 18), fill=(28, 38, 48))
    draw.ellipse(box, fill=outline)
    draw.ellipse((x0 + inset, y0 + inset, x1 - inset, y1 - inset), fill=fill)
    draw.ellipse((x0 + inset * 3, y0 + inset * 2, x1 - inset * 2, y1 - inset), fill=shade)
    draw.ellipse(
        (x0 + (x1 - x0) * 0.18, y0 + (y1 - y0) * 0.12,
         x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.3),
        fill=(235, 248, 255),
    )


def _draw_titi_friends(draw):
    navy = (35, 65, 92)
    blue = (100, 185, 245)
    _draw_sphere(draw, (390, 900, 590, 1160), blue, (135, 205, 250), navy)
    _draw_sphere(draw, (650, 900, 850, 1160), blue, (135, 205, 250), navy)
    draw.ellipse((425, 950, 545, 1115), fill=(245, 145, 170))
    draw.ellipse((695, 950, 815, 1115), fill=(245, 145, 170))
    _draw_sphere(draw, (435, 850, 790, 1220), blue, (135, 205, 250), navy)
    _draw_sphere(draw, (430, 1120, 800, 1580), blue, (120, 185, 235), navy)
    draw.rounded_rectangle((455, 1280, 775, 1510), radius=75, fill=(26, 155, 75), outline=(22, 100, 57), width=12)
    draw.rounded_rectangle((470, 1300, 755, 1400), radius=45, fill=(45, 190, 90))
    draw.rounded_rectangle((480, 1500, 590, 1630), radius=48, fill=blue, outline=navy, width=10)
    draw.rounded_rectangle((645, 1500, 755, 1630), radius=48, fill=blue, outline=navy, width=10)
    trunk = [(635, 1085), (660, 1165), (655, 1230), (615, 1270), (575, 1255)]
    draw.line(trunk, fill=navy, width=76, joint="curve")
    draw.line(trunk, fill=(115, 195, 245), width=54, joint="curve")
    for x in (570, 695):
        draw.ellipse((x - 30, 1020, x + 30, 1100), fill=(255, 255, 250), outline=navy, width=5)
        draw.ellipse((x - 8, 1040, x + 18, 1088), fill=(18, 30, 43))
        draw.ellipse((x - 4, 1042, x + 5, 1054), fill="white")

    # Ellu, Billy, the monkey, giraffe, and white rabbit recur across Titi scenes.
    _draw_sphere(draw, (55, 1195, 195, 1395), (175, 150, 215), (205, 185, 235), (95, 75, 120))
    draw.ellipse((35, 1220, 85, 1305), fill=(190, 160, 225), outline=(95, 75, 120), width=5)
    draw.ellipse((165, 1220, 215, 1305), fill=(190, 160, 225), outline=(95, 75, 120), width=5)
    draw.line([(130, 1320), (145, 1370), (120, 1395)], fill=(130, 105, 175), width=26)
    draw.rounded_rectangle((70, 1390, 180, 1510), radius=35, fill=(140, 105, 190))
    draw.ellipse((95, 1255, 110, 1275), fill=(25, 30, 45))
    draw.ellipse((145, 1255, 160, 1275), fill=(25, 30, 45))

    for box, fill in (((205, 1070, 280, 1370), (250, 250, 247)),
                      ((300, 1060, 375, 1370), (250, 250, 247))):
        draw.ellipse(box, fill=fill, outline=(115, 130, 145), width=8)
    draw.ellipse((225, 1120, 260, 1320), fill=(245, 160, 180))
    draw.ellipse((320, 1110, 355, 1320), fill=(245, 160, 180))
    _draw_sphere(draw, (190, 1260, 400, 1545), (250, 250, 245), (230, 235, 240), (120, 135, 150))
    _draw_sphere(draw, (205, 1135, 385, 1325), (250, 250, 245), (232, 236, 242), (120, 135, 150))
    draw.ellipse((250, 1205, 270, 1240), fill=(35, 40, 50))
    draw.ellipse((320, 1205, 340, 1240), fill=(35, 40, 50))
    draw.polygon([(260, 1135), (220, 1095), (275, 1110), (295, 1070), (325, 1110), (370, 1095), (340, 1150), (300, 1165)],
                 fill=(250, 90, 145), outline=(185, 55, 100))

    # Billy is a small bear; the monkey has round ears and a curled tail.
    draw.arc((790, 1310, 1010, 1580), 35, 320, fill=(108, 65, 43), width=18)
    _draw_sphere(draw, (805, 1285, 945, 1485), (145, 91, 57), (180, 125, 79), (80, 48, 37))
    draw.ellipse((805, 1250, 850, 1300), fill=(145, 91, 57), outline=(80, 48, 37), width=5)
    draw.ellipse((900, 1250, 945, 1300), fill=(145, 91, 57), outline=(80, 48, 37), width=5)
    draw.ellipse((845, 1330, 860, 1350), fill=(25, 30, 40))
    draw.ellipse((895, 1330, 910, 1350), fill=(25, 30, 40))
    draw.rounded_rectangle((820, 1420, 935, 1535), radius=35, fill=(250, 190, 70))

    draw.arc((925, 1270, 1075, 1460), 20, 300, fill=(100, 60, 42), width=14)
    _draw_sphere(draw, (920, 1220, 1050, 1410), (135, 80, 48), (177, 115, 72), (80, 48, 37))
    draw.ellipse((915, 1190, 950, 1235), fill=(135, 80, 48), outline=(80, 48, 37), width=4)
    draw.ellipse((1020, 1190, 1055, 1235), fill=(135, 80, 48), outline=(80, 48, 37), width=4)
    draw.ellipse((950, 1260, 965, 1280), fill=(20, 25, 35))
    draw.ellipse((1000, 1260, 1015, 1280), fill=(20, 25, 35))

    # Giraffe's long neck, ossicones, and spots remain visible at the right edge.
    draw.rounded_rectangle((1000, 920, 1065, 1460), radius=30, fill=(244, 194, 85), outline=(150, 105, 48), width=7)
    draw.ellipse((985, 850, 1080, 1020), fill=(244, 194, 85), outline=(150, 105, 48), width=7)
    draw.line((1005, 875, 995, 825), fill=(150, 105, 48), width=9)
    draw.line((1055, 875, 1065, 825), fill=(150, 105, 48), width=9)
    draw.ellipse((988, 815, 1003, 835), fill=(150, 105, 48))
    draw.ellipse((1058, 815, 1073, 835), fill=(150, 105, 48))
    draw.ellipse((1002, 925, 1028, 958), fill=(176, 112, 47))
    draw.ellipse((1038, 1030, 1060, 1060), fill=(176, 112, 47))
    draw.ellipse((1000, 1165, 1024, 1195), fill=(176, 112, 47))
    draw.ellipse((1038, 1330, 1060, 1360), fill=(176, 112, 47))
    draw.ellipse((1010, 900, 1024, 918), fill=(30, 35, 45))
    draw.ellipse((1042, 900, 1056, 918), fill=(30, 35, 45))


def draw_fallback(path, seed):
    """Draw polished, type-specific illustrations when the free art source is down."""
    from PIL import ImageDraw
    import random

    rng = random.Random(seed)
    scene = (seed - 1000) % 4
    palettes = {
        "agro": ((174, 218, 249), (245, 233, 190), (74, 145, 72)),
        "moto": ((22, 42, 70), (115, 165, 195), (40, 45, 54)),
        "islamic": ((17, 54, 86), (240, 183, 113), (18, 82, 77)),
        "business": ((140, 205, 236), (255, 228, 176), (185, 128, 72)),
        "titi": ((125, 196, 245), (226, 242, 255), (76, 158, 85)),
        "titi_fb": ((113, 190, 245), (244, 224, 193), (75, 156, 82)),
        "titi_yt": ((91, 166, 230), (255, 218, 156), (61, 143, 79)),
    }
    top, sky_end, ground = palettes[CONTENT_TYPE]
    img = _gradient_background((W, H), top, sky_end)
    d = ImageDraw.Draw(img)
    d.ellipse((750, 150, 1030, 430), fill=(255, 229, 155))
    d.ellipse((790, 190, 990, 390), fill=(255, 245, 200))
    for x, y, scale in ((100, 300, 1), (450, 180, 0.75), (800, 540, 0.9)):
        cloud = (245, 250, 255)
        d.ellipse((x, y + 40, x + 150 * scale, y + 120 * scale), fill=cloud)
        d.ellipse((x + 45 * scale, y, x + 190 * scale, y + 125 * scale), fill=cloud)
        d.ellipse((x + 105 * scale, y + 35, x + 250 * scale, y + 125 * scale), fill=cloud)

    if CONTENT_TYPE in ("titi", "titi_fb", "titi_yt"):
        d.polygon([(0, 1180), (220, 910), (470, 1170), (735, 870), (1080, 1160), (1080, H), (0, H)], fill=(104, 183, 112))
        d.polygon([(0, 1310), (280, 1080), (540, 1340), (820, 1040), (1080, 1280), (1080, H), (0, H)], fill=(72, 152, 86))
        d.polygon([(55, 1000), (250, 820), (450, 1000)], fill=(105, 73, 48), outline=(66, 54, 47))
        d.rectangle((95, 1000, 410, 1235), fill=(219, 180, 115), outline=(111, 76, 49), width=10)
        d.rectangle((205, 1080, 300, 1235), fill=(91, 61, 43))
        d.rectangle((115, 1040, 180, 1100), fill=(145, 210, 232), outline=(111, 76, 49), width=7)
        if scene == 0:
            d.ellipse((0, 1390, W, 1800), fill=(74, 177, 201), outline=(230, 246, 232), width=12)
            for x in range(90, 1030, 180):
                y = rng.randint(1460, 1650)
                d.arc((x, y, x + 120, y + 46), 0, 180, fill=(210, 246, 235), width=7)
                d.ellipse((x + 40, y - 10, x + 82, y + 28), fill=(90, 185, 95))
        elif scene == 1:
            for x in range(80, 1040, 155):
                d.line((x, 1710, x + rng.randint(-40, 40), 1430), fill=(38, 108, 48), width=10)
                d.ellipse((x - 55, 1460, x + 5, 1515), fill=(246, 126, 118))
                d.ellipse((x + 3, 1510, x + 62, 1565), fill=(252, 205, 92))
        elif scene == 2:
            for x in (70, 980):
                d.rectangle((x - 22, 950, x + 22, 1510), fill=(111, 74, 43))
                for dx, dy in ((-75, 0), (0, -85), (72, 12)):
                    d.ellipse((x + dx - 90, 780 + dy, x + dx + 90, 990 + dy), fill=(48, 132, 65))
                d.ellipse((x - 120, 910, x - 90, 940), fill=(249, 191, 69))
                d.ellipse((x + 50, 860, x + 82, 892), fill=(249, 191, 69))
        else:
            d.polygon([(0, 1720), (230, 1440), (400, 1720)], fill=(170, 137, 82))
            d.polygon([(1080, 1720), (835, 1410), (670, 1720)], fill=(170, 137, 82))
            for x in range(90, 1000, 150):
                d.ellipse((x, 1480 + x % 100, x + 62, 1542 + x % 100), fill=(255, 222, 105))
        _draw_titi_friends(d)
    elif CONTENT_TYPE == "islamic":
        d.rectangle((0, 1120, W, H), fill=ground)
        d.rectangle((215, 890, 865, 1480), fill=(238, 219, 176), outline=(125, 96, 59), width=12)
        d.pieslice((330, 580, 750, 1110), 180, 360, fill=(31, 123, 111), outline=(225, 188, 108), width=12)
        d.rectangle((330, 845, 750, 1010), fill=(31, 123, 111))
        for x in (130, 880):
            d.rectangle((x, 610, x + 75, 1430), fill=(236, 217, 171), outline=(125, 96, 59), width=9)
            d.polygon([(x - 10, 610), (x + 37, 500), (x + 85, 610)], fill=(31, 123, 111), outline=(225, 188, 108))
            d.rectangle((x + 15, 700, x + 60, 780), fill=(36, 111, 101))
            d.rectangle((x + 15, 920, x + 60, 1000), fill=(36, 111, 101))
        d.pieslice((490, 1090, 590, 1330), 180, 360, fill=(36, 111, 101))
        d.rectangle((490, 1210, 590, 1330), fill=(36, 111, 101))
        for x in range(285, 820, 90):
            d.ellipse((x, 1010, x + 32, 1042), fill=(255, 220, 125))
        d.ellipse((820, 300, 950, 430), fill=(255, 225, 140))
        d.ellipse((865, 275, 985, 395), fill=top)
        for _ in range(28):
            x, y = rng.randint(35, 1040), rng.randint(140, 590)
            d.ellipse((x, y, x + 8, y + 8), fill=(255, 247, 215))
    elif CONTENT_TYPE == "moto":
        d.rectangle((0, 1210, W, H), fill=(47, 57, 72))
        for x in range(0, W, 180):
            d.line((x, 1210, x - 125, H), fill=(68, 80, 96), width=8)
        if scene in (0, 3):
            d.ellipse((180, 1250, 420, 1535), fill=(15, 22, 31))
            d.ellipse((670, 1250, 910, 1535), fill=(15, 22, 31))
            d.polygon([(120, 1330), (270, 1130), (675, 1120), (915, 1325), (970, 1450), (75, 1450)],
                      fill=(198, 35, 52), outline=(55, 30, 38))
            d.polygon([(315, 1160), (650, 1150), (790, 1300), (230, 1300)], fill=(124, 197, 224))
            d.line((180, 1380, 850, 1380), fill=(255, 143, 111), width=14)
            d.ellipse((105, 1315, 180, 1365), fill=(255, 240, 150))
            d.ellipse((890, 1315, 960, 1365), fill=(255, 240, 150))
        bottle_x = 410 if scene in (1, 2) else 770
        d.rounded_rectangle((bottle_x + 82, 770, bottle_x + 212, 875), radius=20, fill=(219, 230, 236))
        d.rounded_rectangle((bottle_x, 850, bottle_x + 300, 1400), radius=55, fill=(225, 42, 53), outline=(106, 28, 38), width=14)
        d.rounded_rectangle((bottle_x + 28, 990, bottle_x + 272, 1245), radius=24, fill=(244, 244, 235))
        d.text((bottle_x + 47, 1050), "MOTO", fill=(30, 46, 64))
        d.text((bottle_x + 45, 1120), "CLEAN", fill=(30, 46, 64))
        d.ellipse((bottle_x + 24, 875, bottle_x + 90, 1000), fill=(255, 255, 255))
    elif CONTENT_TYPE == "agro":
        d.polygon([(0, 1000), (300, 720), (570, 1050), (850, 680), (1080, 960), (1080, H), (0, H)], fill=(102, 171, 106))
        d.rectangle((0, 1250, W, H), fill=(76, 143, 73))
        for y in range(1280, 1900, 100):
            d.line((0, y, W, y - 240), fill=(184, 203, 108), width=8)
            for x in range(75, 1080, 130):
                d.line((x, y + 35, x - 28, y - 22), fill=(44, 107, 53), width=7)
                d.ellipse((x - 48, y - 40, x - 6, y - 18), fill=(233, 206, 112))
        d.ellipse((420, 810, 660, 1060), fill=(129, 83, 55))
        d.arc((355, 760, 725, 1010), 180, 360, fill=(194, 147, 82), width=48)
        d.rounded_rectangle((380, 1030, 700, 1510), radius=80, fill=(190, 126, 67), outline=(91, 64, 45), width=12)
        d.line((420, 1160, 260, 1360), fill=(129, 83, 55), width=55)
        d.line((650, 1160, 800, 1360), fill=(129, 83, 55), width=55)
        if scene == 2:
            d.line((800, 1360, 980, 1610), fill=(100, 168, 230), width=22)
            for y in range(1460, 1740, 55):
                d.arc((870, y, 1080, y + 70), 190, 350, fill=(135, 205, 240), width=8)
        else:
            for x in (135, 880):
                d.ellipse((x, 1080, x + 120, 1185), fill=(255, 222, 130))
    else:
        d.rectangle((0, 1150, W, H), fill=(172, 129, 82))
        d.rectangle((105, 700, 975, 1510), fill=(242, 218, 170), outline=(97, 71, 51), width=14)
        d.rectangle((145, 840, 935, 1350), fill=(65, 90, 105))
        for i in range(7):
            x0 = 155 + i * 112
            color = ((210, 80, 75), (242, 185, 65), (85, 155, 115), (100, 155, 205))[i % 4]
            d.rectangle((x0, 730, x0 + 112, 850), fill=color)
            d.line((x0, 850, x0 + 112, 850), fill=(255, 245, 220), width=10)
        for shelf_y in (1000, 1180):
            d.rectangle((180, shelf_y, 900, shelf_y + 20), fill=(206, 173, 125))
            for x in range(220, 860, 130):
                d.rounded_rectangle((x, shelf_y - 105, x + 75, shelf_y), radius=12,
                                    fill=rng.choice(((235, 106, 77), (91, 164, 119), (244, 190, 78))))
        d.rectangle((425, 1320, 650, 1505), fill=(104, 70, 50))
        d.rectangle((470, 1360, 605, 1415), fill=(247, 225, 167))
        d.text((475, 1370), "SHOP", fill=(53, 78, 94))

    img.save(path, "JPEG", quality=94, optimize=True)
    return path

def fetch_image(prompt, seed, path):
    if CONTENT_TYPE in ("titi", "titi_fb", "titi_yt"):
        log("drawing consistent Titi and friends illustration -> %s" % path)
        return draw_fallback(path, seed)

    last = "no source tried"
    for url in _free_image_urls(seed, prompt):
        try:
            log("image %s -> free 3D-art source" % path)
            ok, info = _download_image(url, path)
            if ok:
                return path
            last = info
        except requests.RequestException as e:
            last = str(e)
    log("free 3D-art source unavailable (%s); drawing a polished local scene" % last)
    return draw_fallback(path, seed)


def validate_image(path):
    from PIL import Image

    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        if image.width < 480 or image.height < 800:
            raise RuntimeError(
                "image quality gate failed: %s is %dx%d"
                % (path, image.width, image.height)
            )
        colors = image.convert("RGB").resize((64, 64)).getcolors(4096)
        if not colors or len(colors) < 24:
            raise RuntimeError("image quality gate failed: insufficient visual detail in " + path)
    log("image quality passed: " + path)


# Keep each content type on its own Bengali voice profile. Never use Titi's
# children's-story voice for agriculture, automotive, Islamic or business videos.
VOICE_PROFILES = {
    "agro": ("bn-BD-NabanitaNeural", "+0%", "+0Hz"),
    "titi": ("bn-BD-NabanitaNeural", "+0%", "+0Hz"),
    "titi_fb": ("bn-BD-NabanitaNeural", "+0%", "+0Hz"),
    "titi_yt": ("bn-BD-NabanitaNeural", "+0%", "+0Hz"),
    "moto": ("bn-BD-PradeepNeural", "+0%", "+0Hz"),
    "islamic": ("bn-BD-PradeepNeural", "+0%", "+0Hz"),
    "business": ("bn-BD-NabanitaNeural", "+0%", "+0Hz"),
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


def validate_voice(path):
    duration = audio_duration(path)
    if duration < 5 or duration > 60:
        raise RuntimeError("voice duration outside quality range: %.1fs" % duration)
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode:
        raise RuntimeError("voice analysis failed: " + result.stdout[-500:])
    match = re.search(r"mean_volume:\s*(-?[\d.]+)\s*dB", result.stdout)
    if not match or float(match.group(1)) < -42:
        raise RuntimeError("voice is silent or too quiet for delivery")
    log("voice quality passed: %.1fs, mean %.1f dB" % (duration, float(match.group(1))))


def make_voice(text, path):
    for attempt in range(1, 4):
        try:
            log("edge-tts try %d -> %s" % (attempt, path))
            if _edge_tts(text, path):
                try:
                    validate_voice(path)
                    return path
                except RuntimeError as error:
                    log("edge-tts quality gate rejected audio: %s" % error)
            log("edge-tts try %d produced no audio" % attempt)
        except Exception as e:
            log("edge-tts try %d failed: %s" % (attempt, e))
        time.sleep(3 * attempt)

    log("edge-tts failed 3x - falling back to gTTS (bn)")
    try:
        if _gtts(text, path):
            validate_voice(path)
            return path
        log("gTTS produced no audio")
    except Exception as e:
        log("gTTS failed: %s" % e)

    raise RuntimeError("Bangla TTS failed; refusing to render a video without narration")

def audio_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path],
        stdout=subprocess.PIPE, text=True,
    ).stdout.strip()
    return float(out or 0)


def validate_rendered_video(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-of", "json", path,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode:
        raise RuntimeError("video quality gate failed: ffprobe: " + result.stderr[-500:])
    try:
        metadata = json.loads(result.stdout)
    except ValueError as error:
        raise RuntimeError("video quality gate failed: invalid ffprobe JSON") from error
    streams = metadata.get("streams", [])
    video = next((stream for stream in streams if stream.get("codec_type") == "video"), None)
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    duration = float(metadata.get("format", {}).get("duration", 0))
    if (
        not video
        or video.get("width") != W
        or video.get("height") != H
        or not audio
        or duration < 20
        or duration > 60
        or os.path.getsize(path) < 50000
    ):
        raise RuntimeError(
            "video quality gate failed: expected 1080x1920 video, audio, 20-60s; "
            "got %s" % result.stdout[:500]
        )
    log("video quality passed: 1080x1920, %.1fs, audio present" % duration)


def make_background_music(path, duration):
    sample_rate = 22050
    progression = (
        (130.81, 164.81, 196.00, 261.63),
        (98.00, 146.83, 196.00, 246.94),
        (110.00, 164.81, 220.00, 261.63),
        (87.31, 130.81, 174.61, 220.00),
    )
    frame_count = int(sample_rate * duration)
    pcm = array.array("h")
    for frame in range(frame_count):
        t = frame / sample_rate
        chord = progression[int(t / 6.0) % len(progression)]
        pad = sum(math.sin(2 * math.pi * hz * t) for hz in chord) * 0.045
        beat = int(t / 1.5)
        age = t - beat * 1.5
        note = chord[1 + (beat % 3)]
        pluck = math.sin(2 * math.pi * note * t) * math.exp(-3.2 * age) * 0.035
        fade = min(1.0, t / 1.5, max(0.0, duration - t) / 1.5)
        sample = max(-0.32, min(0.32, (pad + pluck) * fade))
        pcm.append(int(sample * 32767))

    with wave.open(path, "wb") as track:
        track.setnchannels(1)
        track.setsampwidth(2)
        track.setframerate(sample_rate)
        track.writeframes(pcm.tobytes())
    return path


def build_video(images, voice, out_path):
    dur = audio_duration(voice)
    target = max(25.0, float(math.ceil(dur)))
    seg = target / len(images)
    frames = max(1, int(round(seg * FPS)))
    log("audio %.1fs -> target %.1fs, %d shots x %.1fs" % (dur, target, len(images), seg))
    music = make_background_music(os.path.join(OUT, "background.wav"), target)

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

    icon_file = os.path.join(OUT, "icon.txt")
    with open(icon_file, "w", encoding="utf-8") as f:
        f.write(PACK_EFFECT["icon"])

    hook_file = os.path.join(OUT, "hook.txt")
    with open(hook_file, "w", encoding="utf-8") as f:
        f.write(PACK_EFFECT["hook"])

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for img in images:
        cmd += ["-i", img]
    cmd += ["-i", voice, "-i", music]

    parts = []
    for i in range(len(images)):
        parts.append(
            "[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,"
            "crop=%d:%d,setsar=1,"
            "zoompan=z='min(zoom+0.0007,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            ":d=%d:s=%dx%d:fps=%d,"
            "drawtext=fontfile=%s:textfile=%s:fontcolor=0xFFE066:fontsize=48:"
            "borderw=4:bordercolor=black@0.8:box=1:boxcolor=black@0.72:boxborderw=16:"
            "x=w-text_w-70:y=110:enable='lte(t,2.2)',"
            "drawtext=fontfile=%s:textfile=%s:fontcolor=white:fontsize=42:"
            "borderw=4:bordercolor=black@0.85:box=1:boxcolor=black@0.62:boxborderw=18:x=(w-text_w)/2:y=h-245[v%d]"
            % (i, W, H, W, H, frames, W, H, FPS, FONT, icon_file, FONT, line_files[i], i)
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
    voice_index = len(images)
    music_index = voice_index + 1
    parts.append(
        "[%d:a]loudnorm=I=-16:TP=-1.5:LRA=11[voice];"
        "[%d:a]volume=0.22[music];"
        "[voice][music]amix=inputs=2:duration=longest:dropout_transition=1:"
        "normalize=0,apad[aout]" % (voice_index, music_index)
    )

    cmd += [
        "-filter_complex", ";".join(parts),
        "-map", "[vo]",
        "-map", "[aout]",
        "-t", "%.2f" % target,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart",
        out_path,
    ]
    run(cmd)
    if not os.path.exists(out_path) or os.path.getsize(out_path) < 50000:
        raise RuntimeError("video not produced")
    validate_rendered_video(out_path)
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
        "Status: WAITING_APPROVAL\n"
        "Voice log: " + str(VOICE_PROFILES[CONTENT_TYPE][0]) + "\n"
        "Viral hook: " + PACK_EFFECT["hook"] + "\n"
        "Cartoon pose: " + PACK_EFFECT["pose"] + "\n"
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
    seed_base = int(hashlib.sha256(JOB_ID.encode("utf-8")).hexdigest()[:8], 16) % 10000000
    for i, (prompt, _) in enumerate(SHOTS):
        image = fetch_image(
            prompt,
            1000 + seed_base * len(SHOTS) + i,
            os.path.join(OUT, "shot%d.jpg" % i),
        )
        validate_image(image)
        images.append(image)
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
