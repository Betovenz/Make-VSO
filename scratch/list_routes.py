with open('server.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
routes = re.findall(r'@app\.(?:get|post|route)\([\'"]([^\'"]+)[\'"]', text)
for r in routes:
    print(r)
