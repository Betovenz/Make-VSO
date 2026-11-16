import subprocess, json, time, os, sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')

# Check if chrome is available
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(chrome_path):
    chrome_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"

print("Chrome path:", chrome_path)
