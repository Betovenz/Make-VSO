import re

with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = r"function calcSubFitStyle\(text, isBottom = false, aspect = '9:16'\) \{[\s\S]*?\n\}"

proper_func = r"""function calcSubFitStyle(text, isBottom = false, aspect = '9:16') {
  const clean = String(text || '').replace(/<[^>]+>/g, '').trim();
  const visualLen = clean.replace(/[\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]/g, '').length;
  const isWide = aspect === '16:9';
  const baseSize = isWide ? (isBottom ? 22 : 18) : (isBottom ? 16.5 : 13.5);
  const strokeW = isBottom ? '1.5px' : '1.2px';
  const maxNormal = isWide ? 28 : (isBottom ? 15 : 18);
  const minSize = isWide ? 14 : (isBottom ? 11.5 : 10.0);

  if (visualLen <= maxNormal) {
    return `font-size:${baseSize}px;-webkit-text-stroke:${strokeW} #000000;`;
  }
  const scale = Math.max(0.68, Math.min(1.0, maxNormal / visualLen));
  const scaledSize = Math.max(minSize, Math.round(baseSize * scale * 10) / 10);
  const scaledStroke = isBottom ? Math.max(1.1, Math.round(scaledSize * 0.09 * 10) / 10) : Math.max(0.9, Math.round(scaledSize * 0.08 * 10) / 10);
  return `font-size:${scaledSize}px;-webkit-text-stroke:${scaledStroke}px #000000;`;
}"""

new_text = re.sub(pattern, lambda m: proper_func, text, count=1)
with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(new_text)

print("Replacement complete.")
