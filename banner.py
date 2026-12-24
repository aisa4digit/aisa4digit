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

# Ordered Bayer thresholds, doubled recursively to 8 by 8.
matrix = [[0]]
for n in (1, 2, 4):
    matrix = [[4 * matrix[y % n][x % n] + ((0, 2), (3, 1))[y // n][x // n]
               for x in range(2*n)] for y in range(2*n)]

def wave(top, depth, color):
    for x in range(0, canvas.width, 5):
        edge = top(x)
        for y in range(0, canvas.height, 5):
            level = (y - edge) / depth
            if level > (matrix[y//5 % 8][x//5 % 8] + .5) / 64:
                draw.rectangle((x,y,x+3,y+3), fill=color)

wave(lambda x: 950 - .65*x + 45*sin(x/120), 145, "#648924")
wave(lambda x: 570 + 80*sin(x/150) - .10*x, 165, "#567a21")
wave(lambda x: 635 + 70*sin(x/151-1.65) - .06*x, 157, lime)

# Pixel grid from public/mark.svg.
for y, row in enumerate(("11111","11110","11101","11010","10100")):
    for x, cell in enumerate(row):
        if cell == "1":
            a,b = 1070+x*84, 125+y*84
            draw.rectangle((a,b,a+83,b+83), fill=lime)

def label(text, size, y, weight, color, stroke=0):
    font = ImageFont.truetype(str(ui / f"src/assets/fonts/Inter-{weight}.ttf"), size)
    draw.text((80,y), text, font=font, anchor="lt", fill=color, stroke_width=stroke)

label("Dapple UI", 110, 264, "SemiBold", "#f5f6f7", 2)
label("React elements with living dither.", 35, 411, "Medium", "#c7c9cb")
canvas.save(root / "assets/dapple.webp", lossless=True, method=6)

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

