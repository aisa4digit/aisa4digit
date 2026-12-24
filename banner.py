"""Run with Python, Pillow, Playwright and Edge alongside a checkout of aisa4digit/dapple-ui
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

def label(text, size, y, weight, color, stroke=0):
    font = ImageFont.truetype(str(ui / f"src/assets/fonts/Inter-{weight}.ttf"), size)
    draw.text((80,y), text, font=font, anchor="lt", fill=color, stroke_width=stroke)

# Render the actual TitleBar typography at high device resolution.
from io import BytesIO
from playwright.sync_api import sync_playwright
with sync_playwright() as runtime:
    browser = runtime.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 174, "height": 74}, device_scale_factor=10)
    page.goto((ui / "index.html").as_uri())
    page.set_content(f"""<!doctype html><html><head>
    <link rel="stylesheet" href="{(ui / 'src/styles/tokens.css').as_uri()}">
    <link rel="stylesheet" href="{(ui / 'src/components/navigation.module.css').as_uri()}">
    <style>
    body {{margin:0;display:grid;justify-items:center;text-rendering:optimizeLegibility}}
    .brand {{margin-top:20px;min-width:0;padding:0}}
    </style></head><body><div class="brand"><svg width="20" height="20" viewBox="0 0 5 5">
    {(ui / 'public/mark.svg').read_text().split('<path fill="#101112"')[-1].split('/>',1)[1]}
    <span>dapple ui</span></div></body></html>""")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.fonts.check('600 17px Inter') && document.fonts.size >= 3")
    overlay = Image.open(BytesIO(page.screenshot(omit_background=True))).convert("RGBA")
    canvas.paste(overlay, (0,0), overlay)
    browser.close()

font = ImageFont.truetype(str(ui / "src/assets/fonts/Inter-Medium.ttf"), 48)
draw.text((870,485), "React elements with living dither.", font=font, anchor="mt", fill="#d0d3d9")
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
