import sys, re
sys.stdout.reconfigure(encoding='utf-8')

for fname in ['scratch/line_989_agg.txt', 'scratch/nov7_line32.txt']:
    try:
        with open(fname, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        idx = text.find('compact-transition-studio')
        if idx != -1:
            print(f"Found in {fname} around index {idx}:")
            print(text[max(0, idx-50):idx+350])
    except Exception as e:
        print(f"Error in {fname}: {e}")
