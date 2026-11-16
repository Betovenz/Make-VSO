from pathlib import Path

app_py = Path(r"C:\Users\Betovenz\Documents\Test\AIPostFB\app.py").read_text(encoding="utf-8")
pos = app_py.find("async def _edge_tts_synthesize")
if pos != -1:
    print(app_py[pos:pos+1500].encode('ascii', 'backslashreplace').decode('ascii'))
else:
    pos2 = app_py.find("edge_tts.")
    print("edge_tts. at", pos2)
    print(app_py[pos2-200:pos2+1000].encode('ascii', 'backslashreplace').decode('ascii'))
