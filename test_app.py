"""Tests for the Flask app (3D builder + Voice Studio routes)."""
import io
import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch, PropertyMock

# Ensure the app directory is on the path
sys.path.insert(0, os.path.dirname(__file__))

# Stub heavy imports before app loads so tests don't need cadquery/anthropic installed
for mod in ("cadquery", "cadquery.exporters", "anthropic", "trimesh"):
    sys.modules.setdefault(mod, MagicMock())

import app as flask_app  # noqa: E402  (must come after stubs)


def _el_client_mock(voices=None, tts_chunks=None, sts_chunks=None):
    """Build a mock ElevenLabs client with sensible defaults."""
    mock = MagicMock()

    # voices.get_all()
    v = MagicMock()
    v.voice_id = "voice-abc"
    v.name = "Rachel"
    v.category = "premade"
    v.preview_url = None
    resp = MagicMock()
    resp.voices = voices if voices is not None else [v]
    mock.voices.get_all.return_value = resp

    # text_to_speech.convert()
    mock.text_to_speech.convert.return_value = iter(
        tts_chunks if tts_chunks is not None else [b"audio_data"]
    )

    # speech_to_speech.convert()
    mock.speech_to_speech.convert.return_value = iter(
        sts_chunks if sts_chunks is not None else [b"sts_data"]
    )

    # voices.ivc.create()
    cloned = MagicMock()
    cloned.voice_id = "cloned-123"
    cloned.name = "My Clone"
    mock.voices.ivc.create.return_value = cloned

    # voices.delete()
    mock.voices.delete.return_value = None

    return mock


class TestVoiceRoutes(unittest.TestCase):

    def setUp(self):
        flask_app.app.config["TESTING"] = True
        flask_app.app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
        self.client = flask_app.app.test_client()
        # Reset lazy client so each test gets a fresh mock
        flask_app._eleven_client = None

    # ── /voice ──────────────────────────────────────────────────────────────

    def test_voice_index(self):
        r = self.client.get("/voice")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Voice Studio", r.data)

    # ── /voice/voices ────────────────────────────────────────────────────────

    @patch("app._get_eleven_client")
    def test_voice_list(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.get("/voice/voices")
        d = json.loads(r.data)
        self.assertTrue(d["success"])
        self.assertEqual(len(d["voices"]), 1)
        self.assertEqual(d["voices"][0]["name"], "Rachel")

    def test_voice_list_no_key(self):
        flask_app._eleven_client = None
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("ELEVENLABS_API_KEY", None)
            r = self.client.get("/voice/voices")
        self.assertEqual(r.status_code, 503)
        d = json.loads(r.data)
        self.assertFalse(d["success"])

    # ── /voice/tts ───────────────────────────────────────────────────────────

    @patch("app._get_eleven_client")
    def test_tts_success(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.post(
            "/voice/tts",
            json={"text": "Hello world", "voice_id": "voice-abc"},
        )
        d = json.loads(r.data)
        self.assertTrue(d["success"])
        self.assertIn("audio_id", d)
        self.assertIn("/voice/audio/", d["audio_url"])

        # Generated file should exist
        audio_path = os.path.join(flask_app.VOICES_DIR, d["audio_id"] + ".mp3")
        self.assertTrue(os.path.exists(audio_path))
        os.remove(audio_path)

    @patch("app._get_eleven_client")
    def test_tts_empty_text(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.post("/voice/tts", json={"text": "", "voice_id": "v"})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(json.loads(r.data)["success"])

    @patch("app._get_eleven_client")
    def test_tts_no_voice(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.post("/voice/tts", json={"text": "hi", "voice_id": ""})
        self.assertEqual(r.status_code, 400)

    @patch("app._get_eleven_client")
    def test_tts_text_too_long(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.post(
            "/voice/tts",
            json={"text": "x" * 5001, "voice_id": "v"},
        )
        self.assertEqual(r.status_code, 400)

    @patch("app._get_eleven_client")
    def test_tts_rate_limit_error(self, mock_get):
        from unittest.mock import MagicMock
        mock_client = _el_client_mock()
        err = MagicMock()
        err.status_code = 429
        mock_client.text_to_speech.convert.side_effect = err
        mock_get.return_value = mock_client
        r = self.client.post("/voice/tts", json={"text": "hi", "voice_id": "v"})
        d = json.loads(r.data)
        self.assertFalse(d["success"])
        self.assertIn("Rate limit", d["error"])

    # ── /voice/audio/<id>.mp3 ────────────────────────────────────────────────

    def test_serve_audio_bad_id(self):
        r = self.client.get("/voice/audio/../../etc/passwd.mp3")
        self.assertIn(r.status_code, (400, 404))

    def test_serve_audio_non_uuid(self):
        r = self.client.get("/voice/audio/not-a-uuid.mp3")
        self.assertEqual(r.status_code, 400)

    def test_serve_audio_not_found(self):
        import uuid
        r = self.client.get(f"/voice/audio/{uuid.uuid4()}.mp3")
        self.assertEqual(r.status_code, 404)

    # ── /voice/clone ─────────────────────────────────────────────────────────

    @patch("app._get_eleven_client")
    def test_clone_success(self, mock_get):
        mock_get.return_value = _el_client_mock()
        data = {
            "name": "My Voice",
            "audio": (io.BytesIO(b"fake_audio"), "sample.webm", "audio/webm"),
        }
        r = self.client.post("/voice/clone", data=data, content_type="multipart/form-data")
        d = json.loads(r.data)
        self.assertTrue(d["success"])
        self.assertEqual(d["voice_id"], "cloned-123")

    @patch("app._get_eleven_client")
    def test_clone_bad_content_type(self, mock_get):
        mock_get.return_value = _el_client_mock()
        data = {
            "name": "My Voice",
            "audio": (io.BytesIO(b"not audio"), "file.txt", "text/plain"),
        }
        r = self.client.post("/voice/clone", data=data, content_type="multipart/form-data")
        self.assertEqual(r.status_code, 400)
        # Should NOT have called ElevenLabs
        mock_get.return_value.voices.ivc.create.assert_not_called()

    @patch("app._get_eleven_client")
    def test_clone_no_name(self, mock_get):
        mock_get.return_value = _el_client_mock()
        data = {"audio": (io.BytesIO(b"audio"), "s.webm", "audio/webm")}
        r = self.client.post("/voice/clone", data=data, content_type="multipart/form-data")
        self.assertEqual(r.status_code, 400)

    @patch("app._get_eleven_client")
    def test_clone_no_file(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.post("/voice/clone", data={"name": "x"}, content_type="multipart/form-data")
        self.assertEqual(r.status_code, 400)

    # ── /voice/speech-to-speech ───────────────────────────────────────────────

    @patch("app._get_eleven_client")
    def test_sts_success(self, mock_get):
        mock_get.return_value = _el_client_mock()
        data = {
            "voice_id": "voice-abc",
            "audio": (io.BytesIO(b"source"), "src.webm", "audio/webm"),
        }
        r = self.client.post(
            "/voice/speech-to-speech", data=data, content_type="multipart/form-data"
        )
        d = json.loads(r.data)
        self.assertTrue(d["success"])
        audio_path = os.path.join(flask_app.VOICES_DIR, d["audio_id"] + ".mp3")
        self.assertTrue(os.path.exists(audio_path))
        os.remove(audio_path)

    @patch("app._get_eleven_client")
    def test_sts_no_voice(self, mock_get):
        mock_get.return_value = _el_client_mock()
        data = {"audio": (io.BytesIO(b"source"), "src.webm", "audio/webm")}
        r = self.client.post(
            "/voice/speech-to-speech", data=data, content_type="multipart/form-data"
        )
        self.assertEqual(r.status_code, 400)

    # ── /voice/voices/<id> DELETE ─────────────────────────────────────────────

    @patch("app._get_eleven_client")
    def test_delete_voice(self, mock_get):
        mock_get.return_value = _el_client_mock()
        r = self.client.delete("/voice/voices/voice-abc")
        d = json.loads(r.data)
        self.assertTrue(d["success"])
        mock_get.return_value.voices.delete.assert_called_once_with("voice-abc")

    # ── No ElevenLabs key does not break 3D builder ───────────────────────────

    def test_3d_builder_unaffected_when_no_eleven_key(self):
        flask_app._eleven_client = None
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)


if __name__ == "__main__":
    unittest.main()
