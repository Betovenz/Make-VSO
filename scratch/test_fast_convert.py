import base64, subprocess, time, os

p = r'C:\Users\Betovenz\Downloads\DropClip_V5_ป้ายยาแรง__ใบนี้ต้อง.mp4'
with open(p, 'r', encoding='latin1') as fp:
    txt = fp.read()

b64 = txt.split('base64,', 1)[-1]
decoded = base64.b64decode(b64)

tmp_webm = r'C:\Users\Betovenz\Downloads\DropClip_MP4_Fixed\test.webm'
out_mp4 = r'C:\Users\Betovenz\Downloads\DropClip_MP4_Fixed\DropClip_V5_Fixed.mp4'

with open(tmp_webm, 'wb') as fp:
    fp.write(decoded)

t0 = time.time()
cmd = [
    'ffmpeg', '-y', '-i', tmp_webm,
    '-c:v', 'libx264', '-crf', '22', '-preset', 'ultrafast',
    '-fps_mode', 'vfr', '-r', '30',
    '-c:a', 'aac', '-b:a', '192k',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    out_mp4
]
res = subprocess.run(cmd, capture_output=True)
t1 = time.time()

print(f'Done in {t1-t0:.2f}s! Status: {res.returncode}')
if os.path.exists(out_mp4):
    print(f'Output size: {os.path.getsize(out_mp4)} bytes')
if os.path.exists(tmp_webm):
    os.remove(tmp_webm)
