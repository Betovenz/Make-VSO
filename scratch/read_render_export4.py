import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 183052 + 9600
print("renderAndExportMp4 part 4:")
print(text[pos:pos+3500])
