import urllib.request, json, base64

# Let's test /api/video/convert-mp4 with a small dummy WebM or test if ffmpeg works
import subprocess
try:
    res = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
    print('FFmpeg on PATH:', res.returncode == 0, res.stdout.splitlines()[0] if res.returncode == 0 else '')
except Exception as e:
    print('FFmpeg on PATH error:', e)

import imageio_ffmpeg
print('imageio_ffmpeg exe:', imageio_ffmpeg.get_ffmpeg_exe())
