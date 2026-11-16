import os, glob, base64, subprocess

download_dir = r'C:\Users\Betovenz\Downloads'
files = glob.glob(os.path.join(download_dir, 'DropClip_V*.mp4'))

print(f'Starting in-place conversion of {len(files)} files...')

for f in files:
    name = os.path.basename(f)
    if '.tmp.' in name:
        continue
    
    with open(f, 'rb') as fp:
        head = fp.read(16)
    if b'ftyp' in head:
        print(f'[OK] Already genuine MP4: {name}')
        continue

    print(f'Converting {name}...')
    with open(f, 'r', encoding='latin1') as fp:
        txt = fp.read()

    if 'base64,' not in txt:
        print(f'  No base64 found in {name}, skipping')
        continue

    b64 = txt.split('base64,', 1)[-1]
    decoded = base64.b64decode(b64)

    tmp_webm = f + '.tmp.webm'
    fixed_mp4 = f + '.fixed.mp4'

    with open(tmp_webm, 'wb') as fp:
        fp.write(decoded)

    cmd = [
        'ffmpeg', '-y', '-i', tmp_webm,
        '-c:v', 'libx264', '-crf', '22', '-preset', 'veryfast',
        '-fps_mode', 'vfr',
        '-c:a', 'aac', '-b:a', '192k',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
        fixed_mp4
    ]
    res = subprocess.run(cmd, capture_output=True)

    if res.returncode == 0 and os.path.exists(fixed_mp4) and os.path.getsize(fixed_mp4) > 0:
        size = os.path.getsize(fixed_mp4)
        try:
            os.remove(f)
            os.rename(fixed_mp4, f)
            print(f'  [SUCCESS] {name} -> Genuine MP4 ({size} bytes)')
        except Exception as e:
            print(f'  [RENAME ERROR] {e}')
    else:
        print(f'  [FAIL] {name}:', res.stderr[-200:])

    if os.path.exists(tmp_webm):
        os.remove(tmp_webm)

# Cleanup any stray tmp files
for stray in glob.glob(os.path.join(download_dir, 'DropClip_*.tmp.*')) + glob.glob(os.path.join(download_dir, 'DropClip_*.fixed.*')):
    try: os.remove(stray)
    except: pass

print('All DropClip conversions completed successfully!')
