from pathlib import Path

html = Path(r"C:\Users\Betovenz\Documents\Test\AIPostFB\web\index.html").read_text(encoding="utf-8")
pos = html.find("CodeVDOStudio.init")
print("CodeVDOStudio.init at", pos)
if pos != -1:
    print(html[pos-100:pos+200].encode('ascii', 'backslashreplace').decode('ascii'))
