import base64, subprocess

p = r'C:\Users\Betovenz\Downloads\DropClip_V5_ป้ายยาแรง__ใบนี้ต้อง.mp4'
with open(p, 'r', encoding='latin1') as fp:
    txt = fp.read()

# Strip everything before the base64 data
b64 = txt.split('base64,', 1)[-1]
decoded = base64.b64decode(b64)
print('Decoded size:', len(decoded), 'bytes')
print('Decoded header:', decoded[:16].hex())

webm_path = r'C:\Users\Betovenz\Downloads\test_v5.webm'
out_mp4 = r'C:\Users\Betovenz\Downloads\test_v5_fixed.mp4'

with open(webm_path, 'wb') as fp:
    fp.write(decoded)

res = subprocess.run([
    'ffmpeg', '-y', '-i', webm_path,
    '-c:v', 'libx264', '-crf', '20', '-preset', 'fast',
    '-c:a', 'aac', '-b:a', '192k', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', out_mp4
], capture_output=True, text=True)

print('FFmpeg returncode:', res.returncode)
if res.returncode == 0:
    import os
    print('Converted successfully! Output MP4 size:', os.path.getsize(out_mp4))
else:
    print('FFmpeg error:', res.stderr[-500:])
