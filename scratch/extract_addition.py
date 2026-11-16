with open('scratch/append_styles.py', 'r', encoding='utf-8') as f:
    text = f.read()

s = text.find("addition = '''") + len("addition = '''")
e = text.find("'''", s)
addition_css = text[s:e].strip()
print("addition_css length:", len(addition_css))
print("First 300 chars:")
print(addition_css[:300])
print("Last 300 chars:")
print(addition_css[-300:])
