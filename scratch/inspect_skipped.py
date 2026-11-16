with open('web/styles.css', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect where '/* Restored studio layouts for Batch and Drop Clip */' is in the backup/original
import glob
for p in ['scratch/complete_restored_styles.css']:
    try:
        c = open(p, encoding='utf-8').read()
        i1 = c.find('/* Restored studio layouts for Batch and Drop Clip */')
        i2 = c.find('/* Batch and Drop Clip dynamic cards */')
        print(f"In {p}: i1={i1}, i2={i2}")
        if i1 != -1 and i2 != -1:
            print("Length of skipped section:", i2 - i1)
            print("Preview of skipped section:")
            print(c[i1:i1+500])
    except Exception as e:
        print(e)
