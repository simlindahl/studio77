"""Check the Studio 77 deliverables against a checkout of the previous revision."""
import json
import subprocess
import sys
from pathlib import Path

SILENT = {'blick': 84, 'nick': 60, 'blink': 60, 'vila': 144}
SPOKEN = 'bulle jubel klipp lika retur rune tack vandning'.split()
NY = Path('src/Studio77.Client/wwwroot/nyar-2026')


def probe(path):
    data = subprocess.check_output([
        'ffprobe', '-v', 'error', '-count_frames', '-show_streams',
        '-of', 'json', str(path)
    ])
    return json.loads(data)['streams']


def audio(path):
    return subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:a',
        '-c', 'copy', '-f', 'streamhash', '-'
    ])


def check(old, new):
    files = {Path('media', name + '.webm'): count
             for name, count in {**SILENT, **dict.fromkeys(SPOKEN, 96)}.items()}
    files.update({NY / (name + '.webm'): 108 for name in ['start', 'slut']})
    for path, frames in files.items():
        current = new / path
        video, *sound = probe(current)
        assert video['codec_name'] == 'vp9', path
        assert (video['width'], video['height']) == (1280, 720), path
        assert video['r_frame_rate'] == '24/1', path
        assert int(video['nb_read_frames']) == frames, path
        if path.stem in SILENT:
            assert not sound, path
        else:
            assert len(sound) == 1 and sound[0]['codec_name'] == 'opus', path
            assert audio(current) == audio(old / path), path
        print(path, frames, current.stat().st_size)
    poster = probe(new / 'media/vila.webp')[0]
    assert (poster['width'], poster['height']) == (1280, 720)


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
