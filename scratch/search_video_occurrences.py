import sys
sys.stdout.reconfigure(encoding='utf-8')

def search_patterns(filename, patterns):
    print(f"=== {filename} ===")
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
        for i, line in enumerate(f):
            for pat in patterns:
                if pat in line:
                    print(f"{i+1}: {line.strip()[:140]}")
                    break

search_patterns('web/video-studio.js', ['createElement(\'video\')', 'createElement("video")', 'type="file"', 'type=\'file\'', '.play(', 'cache.videos', 'videoEl'])
search_patterns('web/app.js', ['createElement(\'video\')', 'createElement("video")', 'batch-custom-media-files', 'dropclip-file-input', 'batchCustomMediaList', 'dropclip-video-player'])
