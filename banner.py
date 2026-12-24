"""Run with Python and Pillow alongside a checkout of aisa4digit/dapple-ui
at 3f1f5bb23a58d29ad1b42b3e4334fc320a7f0c03.
"""
from pathlib import Path
from math import sin
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
ui = root.parent / "dapple-ui"
lime = "#b6ff2e"
canvas = Image.new("RGB", (1740, 740), "#0c0d0e")
draw = ImageDraw.Draw(canvas)

# Adapted from Dapple UI src/lib/dither.ts (corner and smoke).
from math import floor

def noise(x, y):
    def sample(i, j):
        return (sin((i & 63)*127.1 + (j & 63)*311.7)*43758.5453) % 1
    i, j = floor(x), floor(y)
    f, g = x-i, y-j
    f, g = f*f*(3-2*f), g*g*(3-2*g)
    def row(k):
        return sample(i,k)*(1-f) + sample(i+1,k)*f
    return row(j)*(1-g) + row(j+1)*g

def threshold(x, y):
    q = x ^ y
    return (sum((((q >> i)&1)*2 + ((x >> i)&1))*4**(2-i)
                for i in range(3)) + .5)/64

for y in range(93):
    for x in range(218):
        u, v = x/217, y/92
        corner = max(0, u*1.55-.6)*max(0, 1-v*3.65)
        corner *= .78*(.6 + noise(x*.16-1, y*.16)*.9)
        smoke = max(0, v*4-3)**2
        smoke *= max(0, noise(x*.022-.1,y*.03+.08)*.7 +
                     noise(x*.05+.08,y*.06)*.5-.42)*1.6
        t = threshold(x,y)
        if max(corner,smoke) > t:
            ink = "#8ac12a" if corner > t else "#557425"
            draw.rectangle((8*x,8*y,8*x+7,8*y+7),fill=ink)

# Keep the mark and wordmark together on one optical centerline.
for y, row in enumerate(("11111","11110","11101","11010","10100")):
    for x, cell in enumerate(row):
        if cell == "1":
            a,b = 365+x*32, 244+y*32
            draw.rectangle((a,b,a+31,b+31), fill=lime)

def label(text, size, y, weight, color, stroke=0):
    font = ImageFont.truetype(str(ui / f"src/assets/fonts/Inter-{weight}.ttf"), size)
    draw.text((80,y), text, font=font, anchor="lt", fill=color, stroke_width=stroke)

def centered(text, size, y, weight, color, x, stroke=0):
    font = ImageFont.truetype(str(ui / f"src/assets/fonts/Inter-{weight}.ttf"), size)
    draw.text((x,y), text, font=font, anchor="mt", fill=color, stroke_width=stroke)

centered("dapple ui", 184, 235, "SemiBold", "#f5f6f7", 975, 4)
centered("React elements with living dither.", 48, 473, "Medium", "#bfc1c6", 870)
canvas.save(root / "assets/dapple-ui-cover.webp", lossless=True, method=6)

# Vial profile, cropped above the cookie and sign-up overlays.
from PIL import ImageFilter, ImageEnhance
shot = Image.open(root / "assets/aisa.webp").convert("RGB")
canvas = shot.crop((180,70,2520,620)).resize(canvas.size).filter(ImageFilter.GaussianBlur(70))
canvas = ImageEnhance.Brightness(canvas).enhance(.32)
draw = ImageDraw.Draw(canvas)
canvas.paste(shot.resize((1195,625), Image.Resampling.LANCZOS), (675,115))
icon = shot.crop((44,28,76,84)).convert("L").resize((54,94), Image.Resampling.LANCZOS)
icon = icon.point(lambda v: max(0,v-10))
canvas.paste("white", (80,139,134,233), icon)
label("vial.social", 110, 264, "SemiBold", "#f5f6f7", 2)
label("@aisa", 42, 411, "Medium", "#dedede")
canvas.save(root / "assets/vial.webp", lossless=True, method=6)
