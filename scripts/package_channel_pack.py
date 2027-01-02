#!/usr/bin/env python3
"""Package the five daily channel presets into a single distributable ZIP."""

import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
CHANNELS = ["islamic", "moto", "titi_fb", "titi_yt", "business"]
FILES = [
    "README.md",
    "prompt.txt",
    ".github/workflows/titi-video.yml",
    "scripts/make_video.py",
    "scripts/package_channel_pack.py",
]


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    archive = DIST / "titi-5-channel-pack.zip"
    manifest = {
        "name": "Titi 5 Channel Pack",
        "channels": CHANNELS,
        "features": ["cartoon-pose-presets", "icon-pop-overlay", "subtitle-text", "voice-log", "viral-hook"],
        "approval_required": True,
    }
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as pack:
        pack.writestr("channel-pack.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        for relative in FILES:
            path = ROOT / relative
            if path.exists():
                pack.write(path, relative)
    print(archive)
    return archive


if __name__ == "__main__":
    main()
