#!/usr/bin/env python3
"""Rebrand an Amethyst-Android checkout. Usage: python3 rebrand.py <checkout>"""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw

NAME, APP_ID = "Sunset Launcher", "org.sunsetlauncher.app"
app = Path(sys.argv[1]) / "app_pojavlauncher"
res = app / "src/main/res"

gradle = app / "build.gradle"
g = gradle.read_text()
if "org.angelauramc.amethyst" not in g:
    sys.exit("Package ID not found: already rebranded, or upstream changed")
g = g.replace("org.angelauramc.amethyst", APP_ID)
g = g.replace("Amethyst (Debug)", NAME)
g = g.replace('"Amethyst"', f'"{NAME}"')
gradle.write_text(g)

# Visible text only: <string> bodies. Links are left alone.
def fix(m):
    body = m[2] if "://" in m[2] else re.sub("Amethyst|Ametiszt", NAME, m[2])
    return m[1] + body + m[3]
for f in res.glob("values*/strings.xml"):
    t = f.read_text(encoding="utf-8")
    f.write_text(re.sub(r"(<string\b[^>]*>)(.*?)(</string>)", fix, t, flags=re.S), encoding="utf-8")

def sky(n):
    im = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(im)
    for y in range(n):
        t = y / (n - 1)
        d.line([(0, y), (n, y)], fill=(int(60+195*t), int(30+110*t), int(110-60*t), 255))
    return im

def sun(n, color=(255, 214, 90, 255)):
    im = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(im)
    d.pieslice([n*.30, n*.34, n*.70, n*.74], 180, 360, fill=color)
    for y, half in ((.57, .26), (.63, .19), (.69, .11)):
        d.rectangle([n*(.5-half), n*y, n*(.5+half), n*(y+.03)], fill=color)
    return im

full = sky(1024)
full.alpha_composite(sun(1024))
for f in list(res.glob("*/ic_launcher*.webp")):
    n = Image.open(f).width
    kind = f.stem
    if kind.endswith("background"): im = sky(1024)
    elif kind.endswith("foreground"): im = sun(1024)
    elif kind.endswith("monochrome"): im = sun(1024, (255, 255, 255, 255))
    else:
        im = full.copy()
        if kind.endswith("round"):
            mask = Image.new("L", im.size, 0)
            ImageDraw.Draw(mask).ellipse([0, 0, 1023, 1023], fill=255)
            im.putalpha(mask)
    im.resize((n, n), Image.LANCZOS).save(f, lossless=True)
full.resize((512, 512), Image.LANCZOS).save(app / "src/main/ic_launcher-playstore.png")
print("Rebranded to", NAME)
