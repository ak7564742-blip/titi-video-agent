import importlib.util
import json
import os
import sys
import tempfile
import types
import unittest
import wave
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]

if "requests" not in sys.modules:
    try:
        import requests  # noqa: F401
    except ModuleNotFoundError:
        requests_stub = types.ModuleType("requests")

        class RequestException(Exception):
            pass

        requests_stub.RequestException = RequestException
        requests_stub.post = None
        sys.modules["requests"] = requests_stub

if "edge_tts" not in sys.modules:
    try:
        import edge_tts  # noqa: F401
    except ModuleNotFoundError:
        sys.modules["edge_tts"] = types.ModuleType("edge_tts")

spec = importlib.util.spec_from_file_location(
    "make_video", ROOT / "scripts" / "make_video.py"
)
make_video = importlib.util.module_from_spec(spec)
spec.loader.exec_module(make_video)


class MakeVideoDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.settings = mock.patch.dict(
            os.environ,
            {
                "MAKE_WEBHOOK_URL": "https://make.example/webhook",
                "MP4_URL": "https://github.example/agro.mp4",
            },
        )
        self.settings.start()
        self.addCleanup(self.settings.stop)
        self.telegram_sender = make_video.send_to_telegram
        self.telegram = mock.patch.object(make_video, "send_to_telegram")
        self.send_to_telegram = self.telegram.start()
        self.addCleanup(self.telegram.stop)
        self.constants = mock.patch.multiple(
            make_video, BOT_TOKEN="token", CHAT_ID="12345", CONTENT_TYPE="agro"
        )
        self.constants.start()
        self.addCleanup(self.constants.stop)

    def test_empty_webhook_response_still_sends_video_as_failed_draft(self):
        response = mock.Mock(status_code=502, text="")
        response.json.side_effect = ValueError("empty response")

        with mock.patch.object(make_video.requests, "post", return_value=response):
            make_video.deliver()

        self.assertIn("HTTP 502", self.send_to_telegram.call_args.args[2])
        self.assertIn("<empty body>", self.send_to_telegram.call_args.args[2])

    def test_non_json_webhook_response_still_sends_video(self):
        response = mock.Mock(status_code=200, text="gateway response")
        response.json.side_effect = ValueError("not JSON")

        with mock.patch.object(make_video.requests, "post", return_value=response):
            make_video.deliver()

        self.assertIn(
            "Make webhook returned non-JSON response",
            self.send_to_telegram.call_args.args[2],
        )
        self.assertEqual(self.send_to_telegram.call_args.args[0], "build/agro.mp4")

    def test_webhook_requests_draft_and_never_publish(self):
        response = mock.Mock(
            status_code=200,
            text='{"status":"draft","post_id":"42"}',
        )
        response.json.return_value = {"status": "draft", "post_id": "42"}

        with mock.patch.object(
            make_video.requests, "post", return_value=response
        ) as post:
            make_video.deliver()

        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["content_type"], "agro")
        self.assertEqual(payload["post_status"], "draft")
        self.assertIs(payload["publish"], False)
        self.assertIsNone(self.send_to_telegram.call_args.args[2])

    def test_telegram_caption_reports_draft_failure(self):
        with tempfile.NamedTemporaryFile() as video:
            with mock.patch.object(
                make_video, "_tg_post", return_value=(200, True, "ok")
            ) as telegram_post:
                self.telegram_sender(video.name, draft_error="webhook error")

        caption = telegram_post.call_args.args[1]["caption"]
        self.assertIn("Blogger Draft: FAILED", caption)
        self.assertIn("Error: webhook error", caption)

    def test_background_music_contains_soft_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "music.wav"
            make_video.make_background_music(str(path), 0.25)

            with wave.open(str(path), "rb") as track:
                self.assertEqual(track.getframerate(), 22050)
                self.assertEqual(track.getnframes(), 5512)
                samples = track.readframes(track.getnframes())

        self.assertTrue(any(samples))

    def test_titi_facebook_and_youtube_are_distinct_with_locked_cast(self):
        with mock.patch.object(make_video, "CONTENT_TYPE", "titi_fb"), mock.patch.object(
            make_video, "JOB_ID", "test-facebook"
        ):
            facebook = make_video.make_daily_titi_story()
        with mock.patch.object(make_video, "CONTENT_TYPE", "titi_yt"), mock.patch.object(
            make_video, "JOB_ID", "test-youtube"
        ):
            youtube = make_video.make_daily_titi_story()

        self.assertNotEqual(facebook[0], youtube[0])
        for prompt, _ in facebook[4] + youtube[4]:
            self.assertIn("light-blue elephant Titi", prompt)
            self.assertIn("bright green shirt", prompt)
            for friend in ("Ellu", "Billy", "monkey", "giraffe", "rabbit"):
                self.assertIn(friend, prompt)

    def test_five_channel_pack_effects_include_icons_hooks_and_poses(self):
        with mock.patch.object(make_video, "PACK_EFFECT", make_video.PACK_EFFECTS["titi_fb"]):
            self.assertEqual(make_video.PACK_EFFECT["icon"], "FB")
            self.assertIn("Ellu", make_video.PACK_EFFECT["pose"])
            self.assertIn("village surprise", make_video.PACK_EFFECT["hook"])

    def test_voice_quality_gate_rejects_quiet_track(self):
        with mock.patch.object(make_video, "audio_duration", return_value=12), mock.patch.object(
            make_video.subprocess,
            "run",
            return_value=mock.Mock(returncode=0, stdout="mean_volume: -55.0 dB"),
        ):
            with self.assertRaisesRegex(RuntimeError, "silent or too quiet"):
                make_video.validate_voice("voice.mp3")

    def test_rendered_video_gate_requires_video_audio_and_dimensions(self):
        metadata = {
            "streams": [
                {"codec_type": "video", "width": 1080, "height": 1920},
                {"codec_type": "audio"},
            ],
            "format": {"duration": "25.0"},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "render.mp4"
            path.write_bytes(b"x" * 60000)
            with mock.patch.object(
                make_video.subprocess,
                "run",
                return_value=mock.Mock(
                    returncode=0, stdout=json.dumps(metadata), stderr=""
                ),
            ):
                make_video.validate_rendered_video(str(path))

            metadata["streams"].pop()
            with mock.patch.object(
                make_video.subprocess,
                "run",
                return_value=mock.Mock(
                    returncode=0, stdout=json.dumps(metadata), stderr=""
                ),
            ):
                with self.assertRaisesRegex(RuntimeError, "video quality gate failed"):
                    make_video.validate_rendered_video(str(path))


if __name__ == "__main__":
    unittest.main()
