with open('web/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Make Button 3 active
old_btn1 = '''      <button type="button" class="dropclip-layout-btn active" data-layout="1" id="dropclip-btn-layout-1">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 1</span>
          <span class="layout-pill recommend">⭐ แนะนำ: สมดุลโปร</span>
        </div>'''
new_btn1 = '''      <button type="button" class="dropclip-layout-btn" data-layout="1" id="dropclip-btn-layout-1">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 1</span>
          <span class="layout-pill">3 คอลัมน์</span>
        </div>'''

old_btn3 = '''      <button type="button" class="dropclip-layout-btn" data-layout="3" id="dropclip-btn-layout-3">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 3</span>
          <span class="layout-pill">โชว์รูมสไตล์ 4 ช่อง</span>
        </div>'''
new_btn3 = '''      <button type="button" class="dropclip-layout-btn active" data-layout="3" id="dropclip-btn-layout-3">
        <div class="layout-btn-top">
          <span class="layout-badge">แบบที่ 3</span>
          <span class="layout-pill recommend">⭐ ใช้งานอยู่ (ค่าเริ่มต้น)</span>
        </div>'''

old_workspace = '''  <div class="dropclip-workspace" id="dropclip-workspace" data-current-layout="1">
    <!-- LAYOUT MODE 1: 3-COLUMN CENTER STAGE -->
    <div id="dropclip-layout-mode-1" class="dropclip-layout-view dropclip-l1-grid">'''

new_workspace = '''  <div class="dropclip-workspace" id="dropclip-workspace" data-current-layout="3">
    <!-- LAYOUT MODE 1: 3-COLUMN CENTER STAGE -->
    <div id="dropclip-layout-mode-1" class="dropclip-layout-view dropclip-l1-grid" style="display:none;">'''

old_mode3 = '''    <!-- LAYOUT MODE 3: TOP STUDIO + BOTTOM TEMPLATE SHELF -->
    <div id="dropclip-layout-mode-3" class="dropclip-layout-view dropclip-l3-flow" style="display:none;">'''

new_mode3 = '''    <!-- LAYOUT MODE 3: TOP STUDIO + BOTTOM TEMPLATE SHELF -->
    <div id="dropclip-layout-mode-3" class="dropclip-layout-view dropclip-l3-flow">'''

assert old_btn1 in html, "old_btn1 not found"
assert old_btn3 in html, "old_btn3 not found"
assert old_workspace in html, "old_workspace not found"
assert old_mode3 in html, "old_mode3 not found"

html = html.replace(old_btn1, new_btn1).replace(old_btn3, new_btn3).replace(old_workspace, new_workspace).replace(old_mode3, new_mode3)

with open('web/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("web/index.html updated for Layout 3 default!")
