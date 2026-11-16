from pathlib import Path
import re

html = Path("view_video_extracted.html").read_text(encoding="utf-8")
js = Path("web/video-studio.js").read_text(encoding="utf-8")

ids = set(re.findall(r"getElementById\(['\"]([a-zA-Z0-9_\-]+)['\"]\)", js))
ids.update(re.findall(r"querySelector\(['\"]#([a-zA-Z0-9_\-]+)['\"]\)", js))

html_ids = set(re.findall(r'id=["\']([a-zA-Z0-9_\-]+)["\']', html))
missing = ids - html_ids
print("Missing from view_video_extracted.html:", sorted(list(missing)))
