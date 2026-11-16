import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

with open('web/styles.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Extract all class names from index.html
classes_in_html = set(re.findall(r'class=["\']([^"\']+)["\']', html))
all_classes = set()
for cstr in classes_in_html:
    for c in cstr.split():
        if c.strip():
            all_classes.add(c.strip())

# Check which classes are defined in CSS
found = []
missing = []
for c in sorted(all_classes):
    pattern = r'\.' + re.escape(c) + r'[\s,\.:\{#\[>]'
    if re.search(pattern, css):
        found.append(c)
    else:
        missing.append(c)

print(f"Total classes in HTML: {len(all_classes)}")
print(f"Defined in CSS: {len(found)}")
print(f"Missing in CSS: {len(missing)}")
print("\nMissing list:")
for m in missing:
    print(" -", m)
