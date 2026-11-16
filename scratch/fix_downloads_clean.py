import os, glob, base64, subprocess

download_dir = r'C:\Users\Betovenz\Downloads'
out_dir = os.path.join(download_dir, 'DropClip_MP4_Fixed')
os.makedirs(out_dir, exist_ok=True)

files = glob.glob(os.path.join(download_dir, 'DropClip_*.mp4'))
print(f'Found {len(files)} DropClip files to convert')

for f in files:
    name = os.path.basename(f)
    if name.endswith('.tmp.mp4'):
        continue

    dest_file = os.path.join(out_dir, name)
    print(f'Processing {name} -> {dest_file}...')

    try:
        with open(f, 'rb') as fp:
            head = fp.read(16)
        if b'ftyp' in head:
            print('  Already genuine MP4!')
            continue

        with open(f, 'r', encoding='latin1') as fp:
            txt = fp.read()

        if 'base64,' in txt:
            b64 = txt.split('base64,', 1)[-1]
            decoded = base64.b64decode(b64)
            tmp_webm = dest_file + '.tmp.webm'
            with open(tmp_webm, 'wb') as fp:
                fp.write(decoded)

            cmd = [
                'ffmpeg', '-y', '-i', tmp_webm,
                '-c:v', 'libx264', '-crf', '20', '-preset', 'fast',
                '-c:a', 'aac', '-b:a', '192k', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', dest_file
            ]
            res = subprocess.run(cmd, capture_output=True)
            if res.returncode == 0 and os.path.exists(dest_file):
                print(f'  [SUCCESS] Converted to genuine MP4: {os.path.getsize(dest_file)} bytes')
            else:
                print('  [FAIL] FFmpeg failed:', res.stderr[-200:])

            if os.path.exists(tmp_webm):
                os.remove(tmp_webm)
    except Exception as e:
        print(f'  [ERROR] {e}')

# Clean up any leftover .tmp files in Downloads
for tmp in glob.glob(os.path.join(download_dir, '*.tmp.*')):
    try: os.remove(tmp)
    except: pass

print('Finished converting all DropClip files!')
