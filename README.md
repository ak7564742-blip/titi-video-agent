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
body: { "ref": "main" }
```

Required token permission: **Actions: write** (and **Contents: write** for `/setup`).

## Output

Each run uploads an artifact named `video-<job_id>` containing `out/titi-<job_id>.mp4`.
