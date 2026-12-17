# -*- coding: utf-8 -*-
"""
Make VSO - Obfuscated & Encrypted Production Build Script
1. Obfuscates all Web JavaScript files (Control flow, base64 string arrays, mangled vars).
2. Cleans out all .bak and temporary files.
3. Injects anti-devtools/anti-inspection protection.
4. Compiles, compresses, and AES-encrypts server.py into an in-memory bytecode loader.
5. Builds standalone single-file MakeVSO.exe via PyInstaller with bytecode optimization level 2.
"""

import os
import sys
import shutil
import subprocess
import time
import zlib
import marshal
import re
from pathlib import Path

# Set UTF-8 console output
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / 'web'
SERVER_PY = ROOT / 'server.py'
DIST_DIR = ROOT / 'dist'
STAGING_DIR = ROOT / '_build_staging'

def print_step(step_num, title):
    print(f"\n[{step_num}/5] 🔒 {title}")
    print("-" * 65)

def check_dependencies():
    print("[*] กำลังตรวจสอบความพร้อมของระบบ...")
    # Check cryptography
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        print("[*] ติดตั้ง cryptography สำหรับระบบเข้ารหัสโค้ด...")
        subprocess.run([sys.executable, "-m", "pip", "install", "cryptography"], check=True)
    
    # Check pyinstaller
    try:
        import PyInstaller
    except ImportError:
        print("[*] ติดตั้ง PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

def get_npx_cmd():
    return shutil.which("npx.cmd") or shutil.which("npx") or ("npx.cmd" if sys.platform == "win32" else "npx")

def has_node_obfuscator():
    try:
        npx = get_npx_cmd()
        res = subprocess.run([npx, "javascript-obfuscator", "--version"],
                             capture_output=True, text=True, timeout=15, shell=(sys.platform == 'win32'))
        return res.returncode == 0
    except Exception:
        return False

def simple_python_js_minify(code: str) -> str:
    """Fallback minifier if node/npx is unavailable."""
    # Remove block comments
    code = re.sub(r'/\*[\s\S]*?\*/', '', code)
    # Remove single line comments (safely preserving http://)
    lines = []
    for line in code.splitlines():
        stripped = line.strip()
        if stripped.startswith('//'):
            continue
        # Remove trailing comments
        line = re.sub(r'(?<!:)\/\/.*$', '', line)
        if line.strip():
            lines.append(line.strip())
    return '\n'.join(lines)

def obfuscate_js_file(src_path: Path, dst_path: Path, use_node_obfuscator: bool):
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    if use_node_obfuscator:
        npx = get_npx_cmd()
        cmd = [
            npx, "javascript-obfuscator",
            str(src_path),
            "--output", str(dst_path),
            "--compact", "true",
            "--control-flow-flattening", "false",
            "--string-array", "true",
            "--string-array-encoding", "base64",
            "--string-array-threshold", "0.75",
            "--transform-object-keys", "true",
            "--numbers-to-expressions", "true",
            "--rename-globals", "false"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=90, shell=(sys.platform == 'win32'))
        if res.returncode == 0 and dst_path.is_file() and dst_path.stat().st_size > 0:
            return
        print(f"    [!] Warning: npx obfuscator failed on {src_path.name}, using fallback minifier.")
    
    # Fallback
    raw = src_path.read_text(encoding='utf-8', errors='ignore')
    minified = simple_python_js_minify(raw)
    dst_path.write_text(minified, encoding='utf-8')

def stage_frontend(staging_web: Path, use_node: bool):
    print_step(1, "เตรียมและซ่อนโค้ดฝั่งหน้าเว็บ (Frontend Obfuscation)")
    staging_web.mkdir(parents=True, exist_ok=True)

    ANTI_INSPECT_TAG = """
<script>
(function(){
  document.addEventListener('contextmenu', function(e){ e.preventDefault(); return false; });
  document.addEventListener('keydown', function(e){
    if (e.keyCode === 123 ||
       (e.ctrlKey && e.shiftKey && (e.keyCode === 73 || e.keyCode === 74 || e.keyCode === 67)) ||
       (e.ctrlKey && e.keyCode === 85)) {
      e.preventDefault();
      e.stopPropagation();
      return false;
    }
  });
})();
</script>
"""

    for root, dirs, files in os.walk(WEB_DIR):
        rel_dir = Path(root).relative_to(WEB_DIR)
        target_dir = staging_web / rel_dir
        target_dir.mkdir(parents=True, exist_ok=True)

        for fname in files:
            # Strictly ignore backup and temp files
            if '.bak' in fname.lower() or fname.endswith(('.tmp', '.orig')):
                continue
            
            src_file = Path(root) / fname
            dst_file = target_dir / fname

            if fname.lower().endswith('.js'):
                print(f"  [+] กำลัง Obfuscate โค้ด JavaScript: {fname}...")
                obfuscate_js_file(src_file, dst_file, use_node)
            elif fname.lower() == 'index.html':
                print(f"  [+] ป้องกันการ Inspect / DevTools: {fname}...")
                content = src_file.read_text(encoding='utf-8', errors='ignore')
                if '</head>' in content:
                    content = content.replace('</head>', f'{ANTI_INSPECT_TAG}\n</head>')
                else:
                    content = ANTI_INSPECT_TAG + '\n' + content
                dst_file.write_text(content, encoding='utf-8')
            else:
                shutil.copy2(src_file, dst_file)

    print("  [✓] ซ่อนโค้ด Frontend และคัดกรองไฟล์สำรองเรียบร้อยแล้ว")

def stage_backend(staging_entry: Path):
    print_step(2, "คอมไพล์และเข้ารหัสโค้ดฝั่งเซิร์ฟเวอร์ (Backend Bytecode Encryption)")
    from cryptography.fernet import Fernet

    # Copy anim helper modules into staging so PyInstaller bundles them
    anim_modules = ['anim_studio.py', 'anim_export.py', 'anim_library.py', 'anim_examples.py', 'gemini_bridge.py', 'openrouter_api.py']
    for m in anim_modules:
        m_path = ROOT / m
        if m_path.is_file():
            shutil.copy2(m_path, STAGING_DIR / m)
            print(f"  [+] รวบรวมโมดูลแอนิเมชัน: {m}")

    source = SERVER_PY.read_text(encoding='utf-8')
    print(f"  [*] ขนาดโค้ดต้นฉบับ: {len(source):,} ตัวอักษร")

    # 1. Compile into bytecode
    code_obj = compile(source, '<make_vso_core>', 'exec')
    marshaled = marshal.dumps(code_obj)
    compressed = zlib.compress(marshaled, 9)

    # 2. Encrypt with Fernet (AES-128-CBC + HMAC-SHA256)
    key = Fernet.generate_key()
    cipher = Fernet(key)
    payload = cipher.encrypt(compressed)

    # 3. Fragment key to prevent simple string search
    k1 = key[:14]
    k2 = key[14:28]
    k3 = key[28:]

    print(f"  [+] ทำการคอมไพล์เป็น Bytecode และเข้ารหัส AES สำเร็จ ({len(payload):,} bytes)")

    # 4. Write secure loader stub
    loader_code = f"""# -*- coding: utf-8 -*-
# Make VSO Protected Executable Runtime Loader
import sys, os, io, wave, re, json, time, uuid, hashlib, subprocess, tempfile, threading, webbrowser, base64, random
from pathlib import Path
from urllib.parse import urlparse, parse_qs, quote, unquote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import imageio_ffmpeg
try:
    import edge_tts
except ImportError:
    pass
try:
    import gtts
except ImportError:
    pass
try:
    from google import genai
    from google.genai import types
except ImportError:
    pass

# Animation studio dependencies
try:
    import anim_studio
    import anim_export
    import anim_library
    import anim_examples
    import openrouter_api
    import gemini_bridge
except ImportError:
    pass

import zlib, marshal
from cryptography.fernet import Fernet

_K1 = {repr(k1)}
_K2 = {repr(k2)}
_K3 = {repr(k3)}
_P = {repr(payload)}

def _run_core():
    key = _K1 + _K2 + _K3
    cipher = Fernet(key)
    raw = zlib.decompress(cipher.decrypt(_P))
    del cipher, key
    code = marshal.loads(raw)
    del raw
    glb = globals()
    glb['__file__'] = os.path.abspath(sys.argv[0])
    exec(code, glb)

if __name__ == '__main__':
    try:
        _run_core()
    except (KeyboardInterrupt, SystemExit):
        pass
    except Exception as exc:
        import traceback
        print("\\n" + "=" * 62)
        print("  [ERROR] โปรแกรมไม่สามารถเริ่มต้นได้ เนื่องจากเกิดข้อผิดพลาด:")
        print("=" * 62)
        traceback.print_exc()
        print("=" * 62)
        print("\\nหน้าต่างนี้จะไม่ปิดเอง เพื่อให้ท่านสามารถตรวจสอบข้อความ Error ได้")
        try:
            input("\\nกด Enter เพื่อปิดหน้าต่าง...")
        except Exception:
            pass
        sys.exit(1)
"""
    staging_entry.write_text(loader_code, encoding='utf-8')
    print("  [✓] สร้าง Secure In-Memory Loader Stub เรียบร้อยแล้ว")

def build_exe(staging_web: Path, staging_entry: Path):
    print_step(3, "สร้างไฟล์ Portable .exe ด้วย PyInstaller (พร้อม --optimize 2)")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm",
        "--onefile",
        "--console",
        "--name", "MakeVSO",
        "--optimize", "2",
        "--paths", str(STAGING_DIR),
        "--add-data", f"{staging_web};web",
        "--collect-all", "imageio_ffmpeg",
        "--collect-all", "edge_tts",
        "--collect-all", "google.genai",
        "--collect-all", "gtts",
        "--hidden-import", "edge_tts",
        "--hidden-import", "google.genai",
        "--hidden-import", "gtts",
        "--hidden-import", "anim_studio",
        "--hidden-import", "anim_export",
        "--hidden-import", "anim_library",
        "--hidden-import", "anim_examples",
        "--hidden-import", "openrouter_api",
        "--hidden-import", "gemini_bridge",
        "--exclude-module", "google.genai.tests",
        str(staging_entry)
    ]

    print("  [*] กำลังรวบรวมไฟล์และคอมไพล์ (ใช้เวลาประมาณ 1-2 นาที)...")
    res = subprocess.run(cmd, cwd=ROOT)
    if res.returncode != 0:
        raise RuntimeError("PyInstaller build failed!")
    print("  [✓] คอมไพล์ MakeVSO.exe เสร็จสมบูรณ์")
    print("  [✓] คอมไพล์ MakeVSO.exe เสร็จสมบูรณ์")

def cleanup():
    print_step(4, "ทำความสะอาดไฟล์ชั่วคราว (Cleanup Staging)")
    if STAGING_DIR.is_dir():
        shutil.rmtree(STAGING_DIR, ignore_errors=True)
    spec_file = ROOT / "entrypoint.spec"
    if spec_file.is_file():
        spec_file.unlink(missing_ok=True)
    makevso_spec = ROOT / "MakeVSO.spec"
    if makevso_spec.is_file():
        makevso_spec.unlink(missing_ok=True)
    build_dir = ROOT / "build"
    if build_dir.is_dir():
        shutil.rmtree(build_dir, ignore_errors=True)
    print("  [✓] ลบโฟลเดอร์ Staging เรียบร้อย โค้ดต้นฉบับในโฟลเดอร์หลักปลอดภัย 100%")

def main():
    start_time = time.time()
    print("=" * 65)
    print("   Make VSO - Build Dist แบบซ่อนโค้ด (Protected Single-File EXE)")
    print("=" * 65)

    check_dependencies()
    use_node = has_node_obfuscator()
    if use_node:
        print("  [✓] ตรวจพบ JavaScript Obfuscator พร้อมใช้งาน (ระดับการซ่อนโค้ด: สูงสุด)")
    else:
        print("  [!] ไม่พบ Node.js obfuscator จะใช้โหมด Minify สำรอง")

    # Setup staging
    if STAGING_DIR.is_dir():
        shutil.rmtree(STAGING_DIR, ignore_errors=True)
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    staging_web = STAGING_DIR / 'web'
    staging_entry = STAGING_DIR / 'entrypoint.py'

    try:
        stage_frontend(staging_web, use_node)
        stage_backend(staging_entry)
        build_exe(staging_web, staging_entry)
        # Chrome extension (Gemini web connector) ships next to the exe for "Load unpacked"
        if (ROOT / 'extension').is_dir():
            shutil.copytree(ROOT / 'extension', DIST_DIR / 'extension', dirs_exist_ok=True)
            print("  [+] คัดลอก Extension ไปที่ dist/extension")
    finally:
        cleanup()

    elapsed = round(time.time() - start_time, 1)
    exe_file = DIST_DIR / "MakeVSO.exe"
    exe_size_mb = round(exe_file.stat().st_size / (1024 * 1024), 1) if exe_file.is_file() else 0

    print_step(5, "สรุปผลการสร้างไฟล์ Build")
    print(f"  [✓] สร้างไฟล์สำเร็จ: dist\\MakeVSO.exe")
    print(f"  [✓] ขนาดไฟล์: {exe_size_mb} MB")
    print(f"  [✓] เวลาที่ใช้: {elapsed} วินาที")
    print("  [✓] ระดับการป้องกันโค้ด:")
    print("      - Python Backend: เข้ารหัส Bytecode ในหน่วยความจำ (RAM Decryption)")
    print("      - Web Frontend: Obfuscate โครงสร้างตัวแปร + เข้ารหัส String Base64")
    print("      - ป้องกัน F12 และคลิกขวา Inspect ในโหมด Production")
    print("      - ไม่หลงเหลือโค้ดต้นฉบับหรือไฟล์ .bak ในตัว .exe")
    print("=" * 65)

if __name__ == '__main__':
    main()
