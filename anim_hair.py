"""Hand-drawn hair kit for the tall "story-time cartoon" (data-skel="h") women and girls.

The text model draws the character WITHOUT hair (its hair was never reliable); the server then attaches one of these
hairstyles in the right colour. Coordinates match the tall skeleton: face ~x 76-131, y -26..44, head joint (100,44).
"""
import re

_STROKE = 'stroke="#3b2a22" stroke-width="2.2" stroke-linejoin="round"'

# {D} base, {M} mid (locks), {L} strand lines, {H} highlight; url(#hairKitG) = base gradient
HAIR_KIT = {
    'long': {
        'back': '<path d="M66 6 Q52 34 55 64 Q57 84 66 95 Q72 101 79 96 Q85 102 92 95 Q99 87 99 70 L100 36 Q98 16 88 4 Z" fill="{D}"/>'
                '<path d="M126 -4 Q142 22 138 50 Q136 62 128 70 Q122 72 118 66 Q120 52 114 40 Q110 30 112 20 Z" fill="{D}"/>'
                '<path d="M130 20 Q134 40 128 62" fill="none" stroke="{L}" stroke-width="1.6" stroke-linecap="round"/>'
                '<path d="M62 40 Q60 66 70 90 M78 50 Q78 74 86 94" fill="none" stroke="{L}" stroke-width="1.8" stroke-linecap="round"/>',
        'skull': '<path d="M62 18 Q54 -16 72 -32 Q90 -44 112 -40 Q138 -34 140 -6 Q141 10 134 22 L128 30 L80 44 Q66 36 62 18 Z" fill="{D}"/>',
        'front': '<path d="M64 16 Q58 -28 96 -40 Q128 -46 138 -16 Q141 -4 136 8 Q133 -6 126 -12 Q120 -17 112 -18 Q104 -10 92 -9 Q84 -8 80 -2 Q77 6 78 18 Q70 20 64 16 Z" fill="url(#hairKitG)"/>'
                 '<path d="M66 2 Q58 26 61 46 Q62 60 70 70 Q76 76 82 70 Q84 64 79 58 Q74 46 77 30 Q79 14 82 2 Z" fill="{M}"/>'
                 '<path d="M70 20 Q67 40 71 58" fill="none" stroke="{L}" stroke-width="1.6" stroke-linecap="round"/>'
                 '<path d="M84 -32 Q100 -40 118 -34" fill="none" stroke="{H}" stroke-width="3" stroke-linecap="round"/>'
                 '<path d="M111 -39 Q113 -28 112 -18" fill="none" stroke="{L}" stroke-width="1.6"/>',
    },
    'pony': {
        'back': '<path d="M68 4 Q50 10 47 34 Q45 58 55 82 Q60 92 66 93 Q68 82 64 68 Q60 48 66 30 Q70 18 76 12 Z" fill="{D}"/>'
                '<path d="M58 30 Q54 54 62 84" fill="none" stroke="{L}" stroke-width="1.8" stroke-linecap="round"/>',
        'skull': '<path d="M62 18 Q56 -16 74 -32 Q92 -44 114 -40 Q138 -34 140 -6 Q141 10 134 22 L128 30 L80 40 Q66 34 62 18 Z" fill="{D}"/>',
        'front': '<path d="M63 14 Q58 -28 96 -40 Q128 -46 138 -16 Q140 -2 134 6 Q126 -15 104 -19 Q86 -19 80 -5 Q76 6 76 16 Q68 20 63 14 Z" fill="url(#hairKitG)"/>'
                 '<circle cx="66" cy="6" r="4.6" fill="{T}"/>'
                 '<path d="M78 -2 Q76 10 77 20" fill="none" stroke="{L}" stroke-width="1.4"/>'
                 '<path d="M80 -30 Q100 -40 120 -34" fill="none" stroke="{H}" stroke-width="3" stroke-linecap="round"/>'
                 '<path d="M72 -20 Q86 -30 104 -32" fill="none" stroke="{L}" stroke-width="1.4"/>',
    },
    'bob': {
        'back': '',
        'skull': '<path d="M60 20 Q52 -20 76 -36 Q100 -46 126 -38 Q142 -28 142 0 Q144 20 136 36 Q130 44 122 42 L80 46 Q64 44 60 20 Z" fill="{D}"/>',
        'front': '<path d="M62 22 Q56 -28 96 -40 Q130 -46 140 -14 Q142 0 138 10 L136 -8 Q120 -6 100 -7 Q86 -7 80 -6 Q78 10 80 30 Q82 40 78 46 Q66 44 62 22 Z" fill="url(#hairKitG)"/>'
                 '<path d="M86 -36 Q84 -20 86 -8 M100 -40 Q100 -22 102 -8 M116 -38 Q118 -22 118 -8" fill="none" stroke="{L}" stroke-width="1.4"/>'
                 '<path d="M80 -30 Q100 -40 120 -34" fill="none" stroke="{H}" stroke-width="3" stroke-linecap="round"/>',
    },
}

# base, mid, line, highlight, gradient top, gradient bottom
HAIR_COLORS = {
    'black': ('#2a2222', '#342b2b', '#120e0e', '#6e6262', '#3a3030', '#221b1b'),
    'darkbrown': ('#4a2c1a', '#553320', '#2e1a0e', '#8a5a3a', '#5a3622', '#43271a'),
    'brown': ('#6e3820', '#7a4026', '#552a17', '#b5764d', '#8b4a2b', '#6e3820'),
    'blonde': ('#c8962e', '#d6a63e', '#9a6e1a', '#f5dc8a', '#e0b450', '#c08a28'),
    'red': ('#a8401f', '#b84a26', '#7a2a12', '#e08a5a', '#c0502a', '#9a3a1c'),
    'gray': ('#9a9a9a', '#a8a8a8', '#6a6a6a', '#e4e4e4', '#b5b5b5', '#8f8f8f'),
    'white': ('#d9d9d6', '#e4e4e1', '#a5a5a0', '#ffffff', '#ececea', '#cfcfcb'),
}

_COLOR_WORDS = [
    ('blonde', r'blond|golden|yellow|platinum|บลอนด์|สีทอง'),
    ('red', r'\bred\b|ginger|auburn|copper|สีแดง|แดง'),
    ('white', r'\bwhite\b|silver|สีขาว|ขาว'),
    ('gray', r'gr[ae]y|ash|สีเทา|หงอก|เทา'),
    ('darkbrown', r'dark[- ]brown|espresso|น้ำตาลเข้ม'),
    ('brown', r'brown|chestnut|caramel|hazel|น้ำตาล'),
    ('black', r'black|jet|raven|ดำ'),
]


def _hair_phrase(text):
    """The words right around 'hair' / 'ผม' (so 'red dress, black hair' gives black, not red)."""
    t = text.lower()
    parts = re.findall(r'((?:[\w-]+[ ,]+){0,4})hair|ผม\S{0,30}', t)
    found = ' '.join(p if isinstance(p, str) else ' '.join(p) for p in parts)
    for m in re.finditer(r'ผม[^\s,]{0,30}', t):
        found += ' ' + m.group(0)
    return found


def pick_style(text):
    t = text.lower()
    if re.search(r'ponytail|pony tail|tied|bun\b|braid|updo|หางม้า|มัด|มวย|เปีย|ถักเปีย', t):
        return 'pony'
    if re.search(r'\bbob\b|short hair|pixie|chin[- ]length|ear[- ]length|ผมสั้น|บ็อบ|ประบ่า', t):
        return 'bob'
    return 'long'


def pick_color(text):
    phrase = _hair_phrase(text)
    for name, pat in _COLOR_WORDS:
        if re.search(pat, phrase):
            return name
    return 'darkbrown'


def _balanced_group(svg, gid):
    m = re.search(r'<g\b[^>]*\bid="%s"[^>]*>' % gid, svg)
    if not m:
        return None
    depth = 0
    for t in re.finditer(r'<g\b[^>]*?(/?)>|</g>', svg[m.start():]):
        if t.group(0).startswith('</g'):
            depth -= 1
        elif not t.group(1):
            depth += 1
        if depth == 0:
            return m.start(), m.start() + t.end()
    return None


def apply_hair(svg, style='long', color='darkbrown', tie='#c0392b'):
    """Attach a kit hairstyle to a hair-less tall-skeleton character. Any hair_back the model drew is replaced."""
    kit = HAIR_KIT.get(style) or HAIR_KIT['long']
    D, M, L, H, G1, G2 = HAIR_COLORS.get(color) or HAIR_COLORS['darkbrown']
    fill = lambda s: s.replace('{D}', D).replace('{M}', M).replace('{L}', L).replace('{H}', H).replace('{T}', tie)
    span = _balanced_group(svg, 'hair_back')
    if span:
        svg = svg[:span[0]] + svg[span[1]:]
    defs = (f'<defs><linearGradient id="hairKitG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{G1}"/>'
            f'<stop offset="1" stop-color="{G2}"/></linearGradient></defs>')
    svg = re.sub(r'(<svg\b[^>]*>)', lambda m: m.group(1) + defs, svg, count=1)
    if kit['back']:
        back = f'<g id="hair_back" {_STROKE}>{fill(kit["back"])}</g>'
        anchors = [svg.find(f'<g id="{g}"') for g in ('arm_l', 'skirt', 'body')]
        anchors = [a for a in anchors if a >= 0]
        if anchors:
            at = min(anchors)
            svg = svg[:at] + back + '\n' + svg[at:]
    svg = re.sub(r'(<g\b[^>]*\bid="head"[^>]*>)', lambda m: m.group(1) + f'<g {_STROKE}>{fill(kit["skull"])}</g>', svg, count=1)
    front = f'<g {_STROKE}>{fill(kit["front"])}</g>'
    for anchor in ('<g id="brows"', '<g id="eyes"'):
        i = svg.find(anchor)
        if i >= 0:
            return svg[:i] + front + svg[i:]
    return svg


def bald(svg):
    """Strip the kit hair out of a reference so the model sees the face it should draw without copying hair."""
    span = _balanced_group(svg, 'hair_back')
    if span:
        svg = svg[:span[0]] + svg[span[1]:]
    hair_fills = r'(?:#6e3820|#7a4026|url\(#wHair\)|#c0392b)'
    svg = re.sub(r'<(?:path|circle)\b[^>]*\bfill="%s"[^>]*/>' % hair_fills, '', svg)
    svg = re.sub(r'<path\b[^>]*\bstroke="(?:#552a17|#b5764d)"[^>]*/>', '', svg)
    return svg


# ---------------------------------------------------------------- standard head (face template)
def _hex_hsl(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        return 0.0, 0.0, l
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        hue = ((g - b) / d) % 6
    elif mx == g:
        hue = (b - r) / d + 2
    else:
        hue = (r - g) / d + 4
    return hue * 60, s, l


def _shade(h, k):
    h = h.lstrip('#')
    return '#' + ''.join(f'{max(0, min(255, round(int(h[i:i + 2], 16) * k))):02x}' for i in (0, 2, 4))


_SKIN_WORDS = [(r'\bdark\b|deep brown|ebony|ผิวคล้ำ|ผิวเข้ม', '#8d5a3b'), (r'\bbrown skin|medium brown|ผิวน้ำตาล', '#b9794f'),
               (r'\btan|olive|caramel|ผิวแทน|ผิวสองสี', '#e0aa82'), (r'fair|pale|light skin|ผิวขาว', '#f8d5bd')]


def skin_of(svg, text=''):
    """The skin colour the model used for the near arm (hands/forearms), else from the description."""
    from collections import Counter
    span = _balanced_group(svg, 'arm_r') or _balanced_group(svg, 'arm_l')
    cands = Counter()
    if span:
        for c in re.findall(r'fill="(#[0-9a-fA-F]{6})"', svg[span[0]:span[1]]):
            hue, s, l = _hex_hsl(c)
            if (hue <= 48 or hue >= 345) and 0.12 <= s <= 0.85 and 0.28 <= l <= 0.93:
                cands[c.lower()] += 1
    if cands:
        return max(cands, key=lambda c: (cands[c], _hex_hsl(c)[2]))
    for pat, col in _SKIN_WORDS:
        if re.search(pat, text.lower()):
            return col
    return '#f8d5bd'


_EYES = [(r'blue eye|ตาสีฟ้า', '#3d6fb5'), (r'green eye|ตาสีเขียว', '#4a8a4a'), (r'gr[ae]y eye', '#6f7f8a'), (r'hazel', '#8a6a2b')]


def standard_head(svg, ref_svg, text=''):
    """Replace the model's head with the reference face (no hair) recoloured to the body's skin tone."""
    ref = bald(ref_svg)
    rs = _balanced_group(ref, 'head')
    hs = _balanced_group(svg, 'head')
    if not rs or not hs:
        return svg
    head = ref[rs[0]:rs[1]]
    skin = skin_of(svg, text)
    if skin != '#f8d5bd':
        head = (head.replace('#ecb99b', _shade(skin, 0.93)).replace('#d49a7c', _shade(skin, 0.82))
                .replace('#f8d5bd', skin))
    for pat, col in _EYES:
        if re.search(pat, text.lower()):
            head = head.replace('#5b3a1e', col)
            break
    return svg[:hs[0]] + head + svg[hs[1]:]
