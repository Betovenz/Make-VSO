import os

print("=== UPDATING WEB/VIDEO-STUDIO.JS ===")
with open('web/video-studio.js', 'r', encoding='utf-8') as f:
    vdo_js = f.read()

# 1. syncMediaCache vid creation
target1 = """        const vid = document.createElement('video');
        vid.crossOrigin = 'anonymous';
        vid.src = asset.url;
        vid.muted = true;
        vid.loop = true;"""
replacement1 = """        const vid = document.createElement('video');
        vid.crossOrigin = 'anonymous';
        vid.src = asset.url;
        vid.muted = true;
        vid.defaultMuted = true;
        vid.volume = 0;
        vid.loop = true;"""

if target1 in vdo_js:
    vdo_js = vdo_js.replace(target1, replacement1)
    print("1. Replaced vid creation in syncMediaCache (LF)")
elif target1.replace('\n', '\r\n') in vdo_js:
    vdo_js = vdo_js.replace(target1.replace('\n', '\r\n'), replacement1.replace('\n', '\r\n'))
    print("1. Replaced vid creation in syncMediaCache (CRLF)")
else:
    print("1. Target 1 NOT found in web/video-studio.js")

# 2. Preview playback
target2 = """                if (vid.paused && vid.readyState >= 2) {
                  vid.play().catch(() => {});
                }"""
replacement2 = """                if (vid.paused && vid.readyState >= 2) {
                  vid.muted = true;
                  vid.defaultMuted = true;
                  vid.volume = 0;
                  vid.play().catch(() => {});
                }"""

if target2 in vdo_js:
    vdo_js = vdo_js.replace(target2, replacement2)
    print("2. Replaced preview play (LF)")
elif target2.replace('\n', '\r\n') in vdo_js:
    vdo_js = vdo_js.replace(target2.replace('\n', '\r\n'), replacement2.replace('\n', '\r\n'))
    print("2. Replaced preview play (CRLF)")
else:
    print("2. Target 2 NOT found in web/video-studio.js")

# 3. Export render frame playback
target3 = """                  if (vid.paused && vid.readyState >= 2) {
                    vid.play().catch(() => {});
                  }"""
replacement3 = """                  if (vid.paused && vid.readyState >= 2) {
                    vid.muted = true;
                    vid.defaultMuted = true;
                    vid.volume = 0;
                    vid.play().catch(() => {});
                  }"""

if target3 in vdo_js:
    vdo_js = vdo_js.replace(target3, replacement3)
    print("3. Replaced export play (LF)")
elif target3.replace('\n', '\r\n') in vdo_js:
    vdo_js = vdo_js.replace(target3.replace('\n', '\r\n'), replacement3.replace('\n', '\r\n'))
    print("3. Replaced export play (CRLF)")
else:
    print("3. Target 3 NOT found in web/video-studio.js")

# 4. Thumb video
target4 = '<video src="${a.url}" class="w-full h-full object-cover rounded-lg bg-black" muted playsinline preload="metadata"></video>'
replacement4 = '<video src="${a.url}" class="w-full h-full object-cover rounded-lg bg-black" muted playsinline preload="metadata" oncanplay="this.muted=true;this.volume=0;"></video>'
if target4 in vdo_js:
    vdo_js = vdo_js.replace(target4, replacement4)
    print("4. Replaced asset thumbnail video tag")
else:
    print("4. Target 4 NOT found in web/video-studio.js")

with open('web/video-studio.js', 'w', encoding='utf-8') as f:
    f.write(vdo_js)

print("Finished updating web/video-studio.js")
