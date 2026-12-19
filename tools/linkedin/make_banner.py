from PIL import Image, ImageDraw, ImageFont
import sys

SRC = "/mnt/user-data/uploads/renanmgs.github.io/assets/images/projects/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/banner/linkedin-banner.png"

W, H = 1584, 396
BG = (10, 10, 15)
WHITE = (255, 255, 255)
RED = (239, 91, 79)       # --accent-text
AMBER = (245, 158, 11)    # --accent-secondary
GREY = (160, 160, 176)    # --text-secondary
GAP = 8

FD = "/usr/share/fonts/truetype/inter/"


def font(name, size):
    import glob
    hits = glob.glob(f"/usr/share/fonts/**/{name}", recursive=True)
    return ImageFont.truetype(hits[0], size)


def cover(path, w, h, fx=0.5, fy=0.5):
    im = Image.open(SRC + path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx)
    y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def caption(canvas, box, title, sub):
    x0, y0, x1, y1 = box
    # dark gradient at bottom of tile
    gh = 96
    grad = Image.new("L", (1, gh))
    for i in range(gh):
        grad.putpixel((0, i), int(240 * (i / gh) ** 1.1))
    grad = grad.resize((x1 - x0, gh))
    shade = Image.new("RGB", (x1 - x0, gh), (0, 0, 0))
    canvas.paste(shade, (x0, y1 - gh), grad)
    d = ImageDraw.Draw(canvas)
    ft = font("Inter-SemiBold.otf", 19)
    fs = font("Inter-Medium.otf", 15)
    tw = d.textlength(title, font=ft)
    for dx, dy, col in ((1, 1, (0, 0, 0)), (0, 0, None)):
        d.text((x0 + 16 + dx, y1 - 22 + dy), title, font=ft, fill=col or WHITE, anchor="ls")
        d.text((x0 + 16 + tw + 10 + dx, y1 - 22 + dy), sub, font=fs, fill=col or (225, 225, 232), anchor="ls")


canvas = Image.new("RGB", (W, H), BG)

# right side: one tall tile + two stacked tiles
tw = 412
x_big = W - 2 * tw - GAP          # 752
x_small = W - tw                  # 1172
th = (H - GAP) // 2               # 194

big = cover("morningstar-demo-poster.jpg", tw, H, fx=0.45)
canvas.paste(big, (x_big, 0))
ph = cover("pulsehero-classes-cover.jpg", tw, th, fx=0.5, fy=0.35)
canvas.paste(ph, (x_small, 0))
aj = cover("ajornada-3.jpg", tw, H - th - GAP, fx=0.5, fy=0.45)
canvas.paste(aj, (x_small, th + GAP))

caption(canvas, (x_big, 0, x_big + tw, H), "The Morning Star", "in production")
caption(canvas, (x_small, 0, W, th), "Pulse Hero", "live on iOS & Android")
caption(canvas, (x_small, th + GAP, W, H), "A Jornada", "puzzle game, shipped")

# soft fade from the background into the tiles
fade_w = 60
fade = Image.new("L", (fade_w, 1))
for i in range(fade_w):
    fade.putpixel((i, 0), int(255 * (1 - i / fade_w) ** 2))
fade = fade.resize((fade_w, H))
pass

d = ImageDraw.Draw(canvas)
# text block, kept above the profile photo (which covers roughly x 49-359, y 206+)
X = 64
d.rectangle((X, 44, X + 44, 49), fill=RED)
d.text((X, 120), "Game Designer", font=font("InterDisplay-Bold.otf", 66), fill=WHITE, anchor="ls")
d.text((X, 160), "Systems & Gameplay", font=font("Inter-SemiBold.otf", 30), fill=RED, anchor="ls")
d.text((X, 194), "Combat · Economy · Progression · Unity C# · Unreal", font=font("Inter-Medium.otf", 21), fill=GREY, anchor="ls")

# URL bottom-right of the text area, clear of the photo
url_font = font("Inter-SemiBold.otf", 22)
url = "renanmgs.github.io"
uw = d.textlength(url, font=url_font)
ux = x_big - 48 - uw
d.text((ux, H - 44), url, font=url_font, fill=WHITE, anchor="ls")
d.rectangle((ux, H - 36, ux + 36, H - 33), fill=AMBER)

canvas.save(OUT)
print(OUT, canvas.size)
