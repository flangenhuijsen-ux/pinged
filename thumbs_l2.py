from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
FD = "/home/claude/pinged/engine/fonts/"
def F(n, s): return ImageFont.truetype(FD + n, s)
W, H = 1280, 720
BLUE = (16, 113, 214); BLUE2 = (8, 74, 160); RED = (235, 52, 40); YEL = (255, 214, 90); WHITE = (250, 250, 250)
OUT = "/home/claude/live2/"

def crash_screen(w, h, seed=0, dim=1.0):
    """generic blue crash screen: frown, a few text bars, progress (no logos, no real wording)"""
    im = Image.new("RGB", (w, h), tuple(int(c * dim) for c in BLUE)); d = ImageDraw.Draw(im); r = random.Random(seed)
    m = int(w * .09); fs = int(h * .36)
    d.text((m, int(h * .08)), ":(", font=F("barlow-condensed-500.ttf", fs), fill=tuple(int(c * dim) for c in WHITE))
    y = int(h * .58)
    for i in range(3):
        L = int(w * r.uniform(.45, .8)); d.rounded_rectangle([m, y, m + L, y + max(2, int(h * .045))], 2, fill=tuple(int(c * dim * .92) for c in WHITE)); y += int(h * .085)
    d.text((m, y + int(h * .02)), f"{r.randint(0, 100)}%", font=F("barlow-condensed-500.ttf", max(8, int(h * .07))), fill=tuple(int(c * dim * .85) for c in WHITE))
    return im

def stroke_text(d, xy, txt, font, fill, sw=8, anchor="la", sc=(0, 0, 0)):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=sc)

def glow(img, color, box, rad=60, a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(box, fill=color + (a,)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(rad)))

# ---------- A: wall of crashed screens ----------
def thumb_a():
    im = Image.new("RGBA", (W, H), (6, 10, 20, 255)); glow(im, BLUE, (100, 60, 1200, 700), 120, 120)
    cols, rows = 4, 3; mw, mh, gap = 330, 215, 24; ox, oy = 0, 20
    for rr in range(rows):
        for cc in range(cols):
            x = ox + cc * (mw + gap) + (rr % 2) * 40; y = oy + rr * (mh + gap)
            dim = .55 + .45 * random.Random(rr * 9 + cc).random()
            s = crash_screen(mw, mh, rr * 9 + cc, dim).convert("RGBA")
            fr = Image.new("RGBA", (mw + 16, mh + 16), (20, 22, 28, 255)); fr.alpha_composite(s, (8, 8)); im.alpha_composite(fr, (x, y))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, 760, H], fill=(0, 0, 0, 170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(im)
    stroke_text(d, (56, 70), "8.5", F("bebas.ttf", 330), WHITE, 10)
    stroke_text(d, (60, 380), "MILLION", F("bebas.ttf", 190), WHITE, 9)
    d.rectangle([60, 590, 470, 676], fill=RED); d.text((265, 633), "ONE UPDATE", font=F("bebas.ttf", 84), fill=WHITE, anchor="mm")
    return im

# ---------- B: departures board, everything cancelled ----------
def thumb_b():
    im = Image.new("RGBA", (W, H), (10, 12, 16, 255)); d = ImageDraw.Draw(im)
    bx, by, bw, bh = 40, 40, 1200, 640
    d.rectangle([bx, by, bx + bw, by + bh], fill=(18, 20, 26)); d.rectangle([bx, by, bx + bw, by + 80], fill=(240, 190, 40))
    d.text((bx + 30, by + 40), "DEPARTURES", font=F("bebas.ttf", 70), fill=(18, 18, 18), anchor="lm")
    d.text((bx + bw - 30, by + 40), "07:41", font=F("ibm-plex-mono-700.ttf", 50), fill=(18, 18, 18), anchor="rm")
    cities = ["LONDON", "NEW YORK", "SYDNEY", "BERLIN"]; times = ["07:50", "08:05", "08:15", "08:30"]
    y = by + 110
    for i, (c, t) in enumerate(zip(cities, times)):
        d.text((bx + 30, y), t, font=F("ibm-plex-mono-600.ttf", 46), fill=(230, 220, 160))
        d.text((bx + 230, y), c, font=F("ibm-plex-mono-600.ttf", 46), fill=(230, 230, 230))
        d.text((bx + 560, y), "CANCELLED", font=F("ibm-plex-mono-700.ttf", 46), fill=RED); y += 76
    # crashed monitor in front, tilted
    s = crash_screen(560, 340, 3).convert("RGBA"); fr = Image.new("RGBA", (590, 370), (16, 16, 20, 255)); fr.alpha_composite(s, (15, 15))
    fr = fr.rotate(-6, expand=True, resample=Image.BICUBIC)
    shd = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(shd).rectangle([640, 330, 1270, 720], fill=(0, 0, 0, 200)); im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(30)))
    glow(im, BLUE, (600, 260, 1280, 760), 80, 150); im.alpha_composite(fr, (660, 300))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 420, 700, H], fill=(0, 0, 0, 200)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    stroke_text(d, (50, 455), "ONE UPDATE", F("bebas.ttf", 160), WHITE, 9)
    d.rectangle([54, 615, 560, 690], fill=RED); d.text((307, 652), "8.5M PCs DOWN", font=F("bebas.ttf", 70), fill=WHITE, anchor="mm")
    return im

# ---------- C: one giant crash screen + the 78-minute window ----------
def thumb_c():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    s = crash_screen(700, 560, 11).convert("RGBA"); fr = Image.new("RGBA", (730, 590), (14, 14, 18, 255)); fr.alpha_composite(s, (15, 15))
    glow(im, BLUE, (480, 0, 1400, 760), 110, 200); im.alpha_composite(fr, (560, 65))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, 520, H], fill=(0, 0, 0, 235)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(im)
    stroke_text(d, (40, 40), "78", F("bebas.ttf", 400), YEL, 10)
    stroke_text(d, (48, 400), "MINUTES", F("bebas.ttf", 150), WHITE, 9)
    d.rectangle([48, 575, 540, 665], fill=RED); d.text((294, 620), "8.5M COMPUTERS", font=F("bebas.ttf", 76), fill=WHITE, anchor="mm")
    return im

for n, fn in (("A", thumb_a), ("B", thumb_b), ("C", thumb_c)):
    fn().convert("RGB").save(OUT + f"PINGED-LONG-002-thumb-{n}.jpg", quality=92)
row = Image.new("RGB", (W * 3 // 2, H * 3 // 2 // 3 * 2 + 0))
sheet = Image.new("RGB", (1920, 360)); [sheet.paste(Image.open(OUT + f"PINGED-LONG-002-thumb-{n}.jpg").resize((640, 360)), (i * 640, 0)) for i, n in enumerate("ABC")]
sheet.save(OUT + "PINGED-LONG-002-thumbs-ABC.jpg", quality=90)
