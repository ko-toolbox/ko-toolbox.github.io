#!/usr/bin/env python3
"""Render assets/og-en.png and assets/og-fr.png (1200x630) with rsvg-convert."""
import base64, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SHOTS = ["mahjong", "havannah", "codewords"]
TXT = {"en": ("Games and tools", "for KOReader", "Free plugins designed for e-ink. Tested on Kobo."),
       "fr": ("Jeux et outils", "pour KOReader", "Plugins gratuits pensés pour l'encre électronique.")}
def uri(p, lang):
    return "data:image/webp;base64," + base64.b64encode((R / "assets/screens" / lang / f"{p}.webp").read_bytes()).decode()
logo = (R / "assets/logo.svg").read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
for lang, (a, b, c) in TXT.items():
    devs = ""
    for i, p in enumerate(SHOTS):
        x, y, rot = 590 + i * 165, 70 + (i % 2) * 40, (-4, 2, 5)[i]
        devs += (f'<g transform="rotate({rot} {x+110} {y+160})"><rect x="{x}" y="{y}" width="220" height="318" rx="18" fill="#2a2927"/>'
                 f'<image x="{x+10}" y="{y+10}" width="200" height="267" href="{uri(p, lang)}" preserveAspectRatio="xMidYMid slice"/></g>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#f3f0e8"/>
<g transform="translate(72 70) scale(1.1)">{logo}</g>
<text x="152" y="118" font-family="Palatino, Georgia, serif" font-size="34" font-weight="600" fill="#1d1c1a">ko-toolbox</text>
<text x="72" y="300" font-family="Palatino, Georgia, serif" font-size="68" font-weight="600" fill="#1d1c1a">{a}</text>
<text x="72" y="380" font-family="Palatino, Georgia, serif" font-size="68" font-weight="600" fill="#9c3a26">{b}</text>
<text x="72" y="460" font-family="Helvetica, Arial, sans-serif" font-size="27" fill="#4f4c46">{c}</text>
<text x="72" y="560" font-family="Helvetica, Arial, sans-serif" font-size="24" fill="#77736b">ko-toolbox.github.io</text>
{devs}</svg>'''
    src = R / f"brand/og-{lang}.svg"
    src.write_text(svg)
    subprocess.run(["rsvg-convert", "-w", "1200", "-h", "630", str(src), "-o", str(R / f"assets/og-{lang}.png")], check=True)
    src.unlink()
print("og images done")
