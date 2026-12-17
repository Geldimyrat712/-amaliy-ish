"""Demo taomlar uchun Pillow yordamida chiroyli rasmlar yaratadi.

Bu modul faqat Pillow'ga bog'liq (Django kerak emas). Haqiqiy fotosuratlarni
admin panel orqali yuklash mumkin — demo rasmlar faqat vaqtinchalik.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 800, 600
GOLD = (201, 162, 39)
CREAM = (250, 246, 236)


def _jitter(rnd, color, amount=18):
    return tuple(max(0, min(255, c + rnd.randint(-amount, amount))) for c in color)


def _background(img):
    d = ImageDraw.Draw(img)
    top, bottom = (14, 58, 44), (32, 104, 74)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    for r in (300, 350, 400):
        d.ellipse([W / 2 - r, 280 - r * 0.75, W / 2 + r, 280 + r * 0.75], outline=(60, 120, 88), width=1)
    d.ellipse([W / 2 - 330, 280 - 250, W / 2 + 330, 280 + 250], outline=(120, 140, 70), width=1)


def _shadow(img, box, blur=16, alpha=120):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=(0, 0, 0, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def _plate(img, cx=400, cy=285, rx=250, ry=185):
    _shadow(img, [cx - rx + 10, cy - ry + 34, cx + rx + 10, cy + ry + 34])
    d = ImageDraw.Draw(img)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(244, 240, 230))
    d.ellipse([cx - rx + 22, cy - ry + 18, cx + rx - 22, cy + ry - 18], fill=(255, 255, 252), outline=GOLD, width=3)
    d.ellipse([cx - rx + 60, cy - ry + 46, cx + rx - 60, cy + ry - 46], fill=(250, 248, 242))
    return d


def _point_in_ellipse(rnd, cx, cy, rx, ry, spread=0.8):
    a = rnd.random() * math.tau
    r = math.sqrt(rnd.random()) * spread
    return cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r


def _blob(d, rnd, x, y, size, color):
    d.ellipse([x - size, y - size * 0.8, x + size, y + size * 0.8], fill=color)
    d.ellipse([x - size * 0.5, y - size * 0.6, x - size * 0.05, y - size * 0.25], fill=tuple(min(255, c + 40) for c in color))


def _garnish(d, rnd, cx, cy, rx, ry, count=7):
    for _ in range(count):
        x, y = _point_in_ellipse(rnd, cx, cy, rx, ry, 0.7)
        s = rnd.randint(8, 14)
        d.ellipse([x - s, y - s / 2, x + s, y + s / 2], fill=_jitter(rnd, (70, 150, 80)))


def _draw_plate(img, rnd, colors, rice=False):
    d = _plate(img)
    cx, cy, rx, ry = 400, 285, 175, 125
    if rice:
        for _ in range(260):
            x, y = _point_in_ellipse(rnd, cx, cy, rx, ry, 0.85)
            s = rnd.randint(5, 9)
            d.ellipse([x - s, y - s / 2, x + s, y + s / 2], fill=_jitter(rnd, colors[0], 14))
        chunks = colors[1:]
        count = 16
    else:
        chunks = colors
        count = 22
    for _ in range(count):
        x, y = _point_in_ellipse(rnd, cx, cy, rx, ry, 0.78)
        _blob(d, rnd, x, y, rnd.randint(20, 34), _jitter(rnd, rnd.choice(chunks)))
    _garnish(d, rnd, cx, cy, rx, ry)


def _draw_bowl(img, rnd, colors):
    cx = 400
    _shadow(img, [cx - 235, 430, cx + 255, 520], blur=18)
    d = ImageDraw.Draw(img)
    d.chord([cx - 230, 150, cx + 230, 470], 0, 180, fill=(250, 247, 238), outline=GOLD, width=3)
    d.ellipse([cx - 230, 250, cx + 230, 370], fill=(255, 253, 248), outline=GOLD, width=4)
    d.ellipse([cx - 205, 262, cx + 205, 358], fill=_jitter(rnd, colors[0], 6))
    for _ in range(26):
        x, y = _point_in_ellipse(rnd, cx, 310, 190, 44, 0.9)
        _blob(d, rnd, x, y, rnd.randint(9, 18), _jitter(rnd, rnd.choice(colors)))
    for _ in range(14):
        x, y = _point_in_ellipse(rnd, cx, 310, 190, 44, 0.9)
        s = rnd.randint(4, 7)
        d.ellipse([x - s, y - s / 2, x + s, y + s / 2], fill=(80, 160, 80))
    steam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam)
    for off in (-90, 0, 90):
        pts = [(cx + off + math.sin(t / 14) * 16, 230 - t) for t in range(0, 110, 6)]
        sd.line(pts, fill=(255, 255, 255, 90), width=8, joint="curve")
    steam = steam.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(steam)


def _draw_skewer(img, rnd, colors):
    _plate(img, rx=265, ry=170)
    d = ImageDraw.Draw(img)
    for k in range(3):
        y0 = 360 + (k - 1) * 58
        x0, x1, y1 = 150, 650, y0 - 130
        d.line([(x0, y0), (x1, y1)], fill=(196, 196, 200), width=6)
        for i in range(7):
            t = 0.14 + i * 0.12
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if i % 3 == 2:
                _blob(d, rnd, x, y, 17, _jitter(rnd, (230, 120, 130)))
            else:
                _blob(d, rnd, x, y, 26, _jitter(rnd, rnd.choice(colors), 10))
    _garnish(d, rnd, 400, 290, 220, 120, 6)


def _draw_glass(img, rnd, colors):
    liquid = colors[0]
    _shadow(img, [260, 440, 540, 510], blur=14, alpha=130)
    d = ImageDraw.Draw(img)
    d.ellipse([275, 455, 525, 500], fill=(245, 245, 240), outline=GOLD, width=2)
    d.polygon([(300, 130), (500, 130), (470, 470), (330, 470)], fill=(230, 245, 240))
    d.polygon([(306, 190), (494, 190), (468, 464), (332, 464)], fill=liquid)
    d.polygon([(306, 190), (494, 190), (492, 206), (308, 206)], fill=tuple(min(255, c + 25) for c in liquid))
    for _ in range(5):
        x, y = rnd.randint(335, 440), rnd.randint(220, 400)
        d.rounded_rectangle([x, y, x + 52, y + 52], radius=10, fill=(255, 255, 255), outline=(210, 230, 235))
    d.line([(420, 60), (445, 300)], fill=GOLD, width=9)
    d.ellipse([470, 100, 560, 190], fill=(250, 225, 90), outline=(120, 170, 60), width=5)
    d.line([(515, 100), (515, 190)], fill=(250, 245, 200), width=3)
    d.polygon([(318, 140), (338, 140), (356, 450), (344, 450)], fill=(255, 255, 255))


def _draw_dessert(img, rnd, colors):
    d = _plate(img)
    x0, x1 = 275, 525
    y = 380
    layers = [colors[0], colors[2], colors[1], colors[2], colors[0], colors[2]]
    for color in layers:
        d.rounded_rectangle([x0, y - 34, x1, y], radius=10, fill=_jitter(rnd, color, 6))
        y -= 36
    d.rounded_rectangle([x0, y - 22, x1, y + 12], radius=14, fill=(252, 244, 220))
    for i in range(7):
        d.ellipse([x0 + 20 + i * 32, y - 30, x0 + 44 + i * 32, y - 6], fill=_jitter(rnd, (240, 200, 110)))
    d.ellipse([385, y - 52, 415, y - 22], fill=(200, 40, 60))
    d.line([(400, y - 52), (408, y - 70)], fill=(70, 140, 60), width=4)


def _caption(img, title):
    d = ImageDraw.Draw(img)
    band = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, 528, W, H], fill=(8, 36, 27, 215))
    img.alpha_composite(band)
    font = None
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "arial.ttf"):
        try:
            font = ImageFont.truetype(name, 34)
            break
        except OSError:
            continue
    if font is None:
        try:
            font = ImageFont.load_default(size=34)
        except TypeError:
            font = ImageFont.load_default()
    box = d.textbbox((0, 0), title, font=font)
    d.text(((W - (box[2] - box[0])) / 2, 540), title, fill=(230, 198, 92), font=font)
    d.rectangle([W / 2 - 40, 522, W / 2 + 40, 525], fill=GOLD)


def make_dish_image(path, title, kind, colors, seed=0):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    _background(img)
    if kind == "bowl":
        _draw_bowl(img, rnd, colors)
    elif kind == "skewer":
        _draw_skewer(img, rnd, colors)
    elif kind == "glass":
        _draw_glass(img, rnd, colors)
    elif kind == "dessert":
        _draw_dessert(img, rnd, colors)
    elif kind == "rice":
        _draw_plate(img, rnd, colors, rice=True)
    else:
        _draw_plate(img, rnd, colors)
    _caption(img, title)
    img.convert("RGB").save(path, "JPEG", quality=88)
