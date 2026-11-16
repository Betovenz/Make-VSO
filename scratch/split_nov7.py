import re

with open('scratch/nov7_line32.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print("Total length:", len(text))

# Where does index.html end?
p_html = text.find('</html>')
if p_html != -1:
    print("Found </html> at:", p_html)
    html_content = text[:p_html+7]
    print("HTML length:", len(html_content))
    with open('scratch/extracted_index_nov7.html', 'w', encoding='utf-8') as f_html:
        f_html.write(html_content)

# Where does styles.css start? It starts with :root{--ink:
p_css = text.find(':root{--ink:')
if p_css != -1:
    print("Found CSS at:", p_css)
    css_content = text[p_css:]
    print("CSS length:", len(css_content))
    with open('scratch/extracted_styles_nov7.css', 'w', encoding='utf-8') as f_css:
        f_css.write(css_content)
    print("CSS preview:", css_content[:200])
    print("CSS tail:", css_content[-200:])
