"""Run with numpy, Pillow, Playwright (Edge), ffmpeg and a sibling dapple-ui checkout."""
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
ui = root.parent / "dapple-ui"
assets = root / "assets"
fps, seconds = 25, 8
# Render the actual TitleBar typography at high device resolution.
from io import BytesIO
from playwright.sync_api import sync_playwright
with sync_playwright() as runtime:
    browser = runtime.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 174, "height": 74}, device_scale_factor=20)
    page.goto((ui / "index.html").as_uri())
    page.set_content(f"""<!doctype html><html><head>
    <link rel="stylesheet" href="{(ui / 'src/styles/tokens.css').as_uri()}">
    <link rel="stylesheet" href="{(ui / 'src/components/navigation.module.css').as_uri()}">
    <style>
    body {{margin:0;display:grid;justify-items:center;text-rendering:optimizeLegibility}}
    .brand {{margin-top:25px;min-width:0;padding:0}}
    </style></head><body><div class="brand"><svg width="20" height="20" viewBox="0 0 5 5">
    {(ui / 'public/mark.svg').read_text().split('<path fill="#101112"')[-1].split('/>',1)[1]}
    <span>dapple ui</span></div></body></html>""")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.fonts.check('600 17px Inter') && document.fonts.size >= 3")
    overlay = Image.open(BytesIO(page.screenshot(omit_background=True))).convert("RGBA")
    browser.close()

# Dapple UI src/lib/dither.ts: periodic noise paths meet at the loop boundary.
y, x = np.indices((93,218))
u, v = x/217, y/92
threshold = (sum(((((x^y)>>i)&1)*2 + ((x>>i)&1))*4**(2-i)
                 for i in range(3)) + .5)/64
j, i = np.indices((64,64))
grid = (np.sin(i*127.1+j*311.7)*43758.5453)%1

def noise(a,b):
    i,j = np.floor(a).astype(int),np.floor(b).astype(int)
    f,g = a-i,b-j
    f,g = f*f*(3-2*f),g*g*(3-2*g)
    def row(k):
        return grid[k%64,i%64]*(1-f)+grid[k%64,(i+1)%64]*f
    return row(j)*(1-g)+row(j+1)*g

def cells(phase):
    dx,dy = np.sin(phase),1-np.cos(phase)
    corner = np.maximum(0,u*1.55-.6)*np.maximum(0,1-v*3.65)
    corner *= .78*(.6+noise(x*.16-1-.72*dx,y*.16+.53*dy)*.9)
    smoke = np.maximum(0,v*4-3)**2
    smoke *= np.maximum(0,noise(x*.022-.1-.24*dx,y*.03+.08+.21*dy)*.7+
                        noise(x*.05+.08+.31*dy,y*.06+.29*dx)*.5-.42)*1.6
    return np.where(corner>threshold,1,np.where(smoke>threshold,2,0)).astype('uint8')

assert np.array_equal(cells(0),cells(2*np.pi))
palette = np.array([[12,13,14],[138,193,42],[85,116,37]],dtype='uint8')
logo = overlay.crop(overlay.getbbox())
small = logo.resize(tuple(n//2 for n in logo.size),Image.Resampling.LANCZOS)

def render(field,scale,mark):
    im = field.resize((218*scale,93*scale),Image.Resampling.NEAREST).crop((0,0,1740*scale//8,740*scale//8))
    im.paste(mark,((im.width-mark.width)//2,(im.height-mark.height)//2),mark)
    return im

frames=[]
video = assets/'dapple-live.mp4'
cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','3480x1480',
     '-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','6','-preset','fast',
     '-crf','12','-pix_fmt','yuv420p','-movflags','+faststart',str(video)]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
    for k in range(fps*seconds):
        field=Image.fromarray(palette[cells(2*np.pi*k/(fps*seconds))])
        frames.append(render(field,8,small))
        encoder.stdin.write(render(field,16,logo).tobytes())
if encoder.returncode:
    raise RuntimeError("Video encoding failed")
frames[0].save(assets/'dapple-live.webp',save_all=True,append_images=frames[1:],
               duration=1000//fps,loop=0,lossless=True,method=4)
