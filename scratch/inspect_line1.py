import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/styles.css', 'r', encoding='utf-8') as f:
    line1 = f.readline()

print(f"Line 1 length: {len(line1)}")
print(line1[:500])
