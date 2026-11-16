import os, glob, base64, subprocess

download_dir = r'C:\Users\Betovenz\Downloads'
pattern = os.path.join(download_dir, 'DropClip_*.mp4')
files = glob.glob(pattern)

print(f'Found {len(files)} DropClip files')

for f in files:
    try:
        with open(f, 'rb') as fp:
            head = fp.read(16)
        
        # Check if corrupted with base64 text
        if b'ftyp' in head:
            print(f'Already valid MP4: {os.path.basename(f)}')
            continue

        print(f'Fixing corrupted file: {os.path.basename(f)}')
        with open(f, 'r', encoding='latin1') as fp:
            txt = fp.read()

        if 'base64,' in txt:
            b64 = txt.split('base64,', 1)[-1]
            decoded = base64.b64decode(b64)
            tmp_webm = f + '.tmp.webm'
            with open(tmp_webm, 'wb') as fp:
                fp.write(decoded)

            # Convert with ffmpeg
            fixed_mp4 = f + '.tmp.mp4'
            cmd = [
                'ffmpeg', '-y', '-i', tmp_webm,
                '-c:v', 'libx264', '-crf', '20', '-preset', 'fast',
                '-c:a', 'aac', '-b:a', '192k', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', fixed_mp4
            ]
            res = subprocess.run(cmd, capture_output=True)
            if res.returncode == 0 and os.path.exists(fixed_mp4) and os.path.getsize(fixed_mp4) > 0:
                os.remove(f)
                os.rename(fixed_mp4, f)
                print(f'   Successfully fixed and converted to real MP4: {os.path.basename(f)} ({os.path.getsize(f)} bytes)')
            else:
                print(f'   FFmpeg failed for {os.path.basename(f)}:', res.stderr[-200:])

            if os.path.exists(tmp_webm):
                os.remove(tmp_webm)
    except Exception as e:
        print(f'Error processing {f}: {e}')

print('Done fixing existing DropClip files!')
