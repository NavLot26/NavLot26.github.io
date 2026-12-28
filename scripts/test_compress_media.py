import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

from scripts import compress_home_media, compress_project_videos


class CompressionSkipTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_home_image_within_limit_is_unchanged(self):
        source = self.directory / "small.png"
        Image.new("RGB", (320, 240)).save(source)
        original = source.read_bytes()

        self.assertFalse(compress_home_media.compress_image(source))
        self.assertEqual(source.read_bytes(), original)

    def test_home_video_within_limit_is_not_encoded(self):
        source = self.directory / "small.mp4"
        source.write_bytes(b"video")

        with patch(
            "scripts.compress_home_media.subprocess.run",
            return_value=SimpleNamespace(stdout="480x270\n"),
        ) as run:
            self.assertFalse(compress_home_media.compress_video(source))

        self.assertEqual(source.read_bytes(), b"video")
        self.assertEqual(run.call_args.args[0][0], "ffprobe")

    def test_project_video_within_limit_is_not_encoded(self):
        source = self.directory / "small.mp4"
        source.write_bytes(b"video")

        with patch(
            "scripts.compress_project_videos.subprocess.run",
            return_value=SimpleNamespace(stdout="1080x720\n"),
        ) as run:
            self.assertFalse(compress_project_videos.compress_video(source))

        self.assertEqual(source.read_bytes(), b"video")
        self.assertEqual(run.call_args.args[0][0], "ffprobe")


if __name__ == "__main__":
    unittest.main()
