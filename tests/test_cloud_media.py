"""A healthy old replica must not pass the release check."""
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import Mock

from cloud_media import verify


class MediaTests(TestCase):
    files = [Path("media/bulle.webm"), Path("media/retur.webm")]

    def test_rollout(self):
        a, b = [path.read_bytes() for path in self.files]
        read = Mock(side_effect=[TimeoutError(), a, b"old", a, b])
        pause = Mock()
        verify("https://example.test", self.files, read, pause, 3)
        self.assertEqual(read.call_count, 5)
        self.assertEqual(pause.call_count, 2)

    def test_permanent_mismatch(self):
        read = Mock(return_value=b"wrong")
        pause = Mock()
        with self.assertRaises(RuntimeError):
            verify("https://example.test", self.files, read, pause, 3)
        self.assertEqual(read.call_count, 3)
        self.assertEqual(pause.call_count, 2)


if __name__ == "__main__":
    main()
