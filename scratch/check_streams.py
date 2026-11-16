import subprocess, json

# Use ffprobe to check streams and video duration
res = subprocess.run([
    'ffprobe', '-v', 'error', '-show_streams', '-show_format',
    '-of', 'json', r'C:\Users\Betovenz\Downloads\test_v5_fixed.mp4'
], capture_output=True, text=True)

data = json.loads(res.stdout)
for s in data.get('streams', []):
    print(f"Stream #{s.get('index')}: {s.get('codec_type')} ({s.get('codec_name')}) {s.get('width')}x{s.get('height')} dur={s.get('duration')}s")

# Extract frame 1 and frame 50 as png images to see what was rendered
subprocess.run(['ffmpeg', '-y', '-ss', '00:00:02', '-i', r'C:\Users\Betovenz\Downloads\test_v5_fixed.mp4', '-vframes', '1', r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\extracted_v5_frame2s.png'])
subprocess.run(['ffmpeg', '-y', '-ss', '00:00:06', '-i', r'C:\Users\Betovenz\Downloads\test_v5_fixed.mp4', '-vframes', '1', r'C:\Users\Betovenz\.gemini\antigravity\brain\d961e788-664d-41bf-b0b8-1e907a50c1e9\extracted_v5_frame6s.png'])
print('Extracted frames!')
