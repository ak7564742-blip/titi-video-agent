# titi-video-agent

GitHub Actions side of the `video-agent` Worker.

## Files

- `.github/workflows/titi-video.yml` - the workflow the Worker dispatches (`workflow_dispatch`).
- `scripts/make_video.py` - renders a short mp4 with ffmpeg and writes it to `out/`.
- `README.md` - this file.

## Trigger

The Worker calls:

```
POST /repos/<owner>/<repo>/actions/workflows/titi-video.yml/dispatches
body: { "ref": "main", "inputs": { "content_type": "agro", "chat_id": "<telegram-chat-id>" } }
```

Required token permission: **Actions: write** (and **Contents: write** for `/setup`).
Manual runs require `content_type` and a non-empty Telegram `chat_id`.

The delivery step requests a Blogger draft only. If draft creation fails, it
still sends the video to Telegram and labels the message `Blogger Draft: FAILED`;
public publishing is not performed by this workflow.

Videos use category-specific illustrated scenes, English scene captions,
gentle zoom motion, normalized Bengali narration, and a quiet generated music
bed. A quality gate checks image detail, audible narration, and the final
video's dimensions, duration, and audio stream before delivery. Titi Facebook
and YouTube are separate content types; Titi stays light blue with a green
shirt and appears with Ellu, Billy, a monkey, a giraffe, and a rabbit.

The five daily schedule slots are Islamic, Moto, Titi Facebook, Titi YouTube,
and Business.

## Output

Each run uploads an artifact named `video-<job_id>` containing `out/titi-<job_id>.mp4`.
