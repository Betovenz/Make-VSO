from pathlib import Path

html = Path(r"C:\Users\Betovenz\Documents\Test\AIPostFB\web\index.html").read_text(encoding="utf-8")
import re
matches = [m.start() for m in re.finditer(r'CodeVDOStudio', html)]
print(f"Total CodeVDOStudio in index.html: {len(matches)}")
for m in matches[:10]:
    print(html[m-20:m+60].encode('ascii', 'backslashreplace').decode('ascii'))
