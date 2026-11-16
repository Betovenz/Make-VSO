from pathlib import Path

html = Path('view_video_extracted.html').read_text(encoding='utf-8')
pos = html.find('vdoFinalVideoPreviewCard')
if pos != -1:
    print("Found vdoFinalVideoPreviewCard at", pos)
    print(html[pos-100:pos+1500].encode('ascii', 'backslashreplace').decode('ascii'))
else:
    print("Not found in view_video_extracted.html")
