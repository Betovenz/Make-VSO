import sys

with open('web/styles.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

brace_count = 0
in_comment = False

for idx, line in enumerate(lines):
    # check comments
    i = 0
    while i < len(line):
        if not in_comment and line[i:i+2] == '/*':
            in_comment = True
            i += 2
            continue
        if in_comment and line[i:i+2] == '*/':
            in_comment = False
            i += 2
            continue
        if not in_comment:
            if line[i] == '{':
                brace_count += 1
            elif line[i] == '}':
                brace_count -= 1
                if brace_count < 0:
                    print(f"Extra closing brace at line {idx+1}: {line.strip()[:60]}")
                    brace_count = 0
        i += 1

print(f"Final unclosed braces: {brace_count}")
print(f"Still in comment? {in_comment}")
