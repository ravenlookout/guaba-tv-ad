# Drawing helpers: Y2K TV-shopping backgrounds, gold bevelled lettering, original cartoon mascots.
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 960
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
TC = 3
_fonts = {}
def font(size):
    size = int(size)
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size, index=TC)
    return _fonts[size]

def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def ease_back(t, s=1.9):
    t = clamp(t); t -= 1
    return 1 + t * t * ((s + 1) * t + s)
def ease_out_elastic(t):
    t = clamp(t)
    if t in (0, 1): return t
    return 2 ** (-9 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1
def pulse(t, period=0.5): return 0.5 + 0.5 * math.sin(2 * math.pi * t / period)

# ---------------- backgrounds ----------------
_bg_cache = {}
def radial_bg(inner, outer, cx=W/2, cy=H/2, power=1.0, key=None):
    k = key or (inner, outer, cx, cy, power)
    if k in _bg_cache: return _bg_cache[k].copy()
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - cx) / (W * 0.62)) ** 2 + ((y - cy) / (H * 0.62)) ** 2)
    d = np.clip(d, 0, 1) ** power
    a = np.array(inner, float); b = np.array(outer, float)
    img = a[None, None, :] * (1 - d[..., None]) + b[None, None, :] * d[..., None]
    im = Image.fromarray(img.astype(np.uint8), 'RGB')
    _bg_cache[k] = im
    return im.copy()

def rays(im, cx, cy, n, rot, color, alpha=90, r=1400):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    step = 2 * math.pi / n
    for i in range(n):
        a0 = rot + i * step; a1 = a0 + step / 2
        d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))], fill=color + (alpha,))
    im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))

def grid_floor(im, horizon, color, t=0.0, vp=(W/2, None), ncol=16, alpha=150):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    vx = W / 2
    for i in range(-ncol, ncol + 1):
        d.line([(vx + i * 60, horizon), (vx + i * 420, H)], fill=color + (alpha,), width=3)
    k = 0
    z = (t * 0.8) % 1.0
    while True:
        f = (k + z)
        yy = horizon + (H - horizon) * (f / 9.0) ** 2.0
        if yy > H: break
        d.line([(0, yy), (W, yy)], fill=color + (alpha,), width=3)
        k += 1
    im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))

def marquee(im, t, inset=22, spacing=46, r=9, colors=((255, 240, 120), (255, 120, 40))):
    d = ImageDraw.Draw(im)
    pts = []
    x = inset
    while x <= W - inset: pts.append((x, inset)); x += spacing
    y = inset + spacing
    while y <= H - inset: pts.append((W - inset, y)); y += spacing
    x = W - inset - spacing
    while x >= inset: pts.append((x, H - inset)); x -= spacing
    y = H - inset - spacing
    while y > inset: pts.append((inset, y)); y -= spacing
    ph = int(t * 8)
    for i, (px, py) in enumerate(pts):
        on = (i + ph) % 3 != 0
        c = colors[0] if on else colors[1]
        if on:
            d.ellipse([px - r - 5, py - r - 5, px + r + 5, py + r + 5], fill=tuple(int(v * 0.55 + 120) if j == 0 else int(v * 0.5) for j, v in enumerate(c)))
        d.ellipse([px - r, py - r, px + r, py + r], fill=c, outline=(120, 40, 0), width=2)
        if on: d.ellipse([px - r * 0.45, py - r * 0.6, px + r * 0.05, py - r * 0.1], fill=(255, 255, 240))

def sparkle(d, x, y, s, color=(255, 255, 255), rot=0.0):
    pts = []
    for i in range(8):
        a = rot + i * math.pi / 4
        rr = s if i % 2 == 0 else s * 0.22
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=color)

def star_poly(cx, cy, R, r, n=12, rot=0.0):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def starburst(im, cx, cy, R, t_scale=1.0, rot=0.0, fill=(255, 230, 60), outline=(220, 20, 20), n=16, inner=0.72, width=8):
    if t_scale <= 0: return
    d = ImageDraw.Draw(im)
    R = R * t_scale
    d.polygon(star_poly(cx + 8, cy + 10, R, R * inner, n, rot), fill=(90, 0, 0))
    d.polygon(star_poly(cx, cy, R, R * inner, n, rot), fill=outline)
    d.polygon(star_poly(cx, cy, R - width * 1.6, (R - width * 1.6) * inner, n, rot), fill=fill)
    d.polygon(star_poly(cx, cy, R * 0.80, R * 0.80 * inner, n, rot), fill=tuple(min(255, c + 20) for c in fill))

# ---------------- gold bevelled lettering ----------------
_gold_cache = {}
def gold_gradient(h):
    if h in _gold_cache: return _gold_cache[h]
    stops = [(0.0, (255, 255, 220)), (0.28, (255, 226, 90)), (0.48, (250, 180, 30)), (0.52, (255, 250, 190)), (0.75, (255, 205, 60)), (1.0, (200, 110, 10))]
    col = np.zeros((h, 3), np.uint8)
    for y in range(h):
        f = y / max(1, h - 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= f <= b:
                u = (f - a) / (b - a)
                col[y] = [int(lerp(ca[i], cb[i], u)) for i in range(3)]
                break
    im = Image.fromarray(np.repeat(col[:, None, :], 4, axis=1), 'RGB')
    _gold_cache[h] = im
    return im

_text_cache = {}
def gold_text_img(text, size, stroke=None, outline=(200, 10, 10), depth=None, outer=(60, 0, 0)):
    """Returns an RGBA image of fat gold bevelled lettering with red outline and 3D extrusion."""
    key = (text, int(size), stroke, outline, depth, outer)
    if key in _text_cache: return _text_cache[key]
    size = int(size)
    stroke = stroke if stroke is not None else max(4, int(size * 0.075))
    depth = depth if depth is not None else max(4, int(size * 0.09))
    f = font(size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = stroke + depth + 14
    w = r - l + pad * 2; h = b - t + pad * 2
    ox, oy = pad - l, pad - t
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # drop shadow
    sh = Image.new('L', (w, h), 0)
    ImageDraw.Draw(sh).text((ox + depth + 6, oy + depth + 8), text, font=f, fill=170, stroke_width=stroke + 3, stroke_fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    img.paste((0, 0, 0, 255), (0, 0), sh)
    # extrusion
    for i in range(depth, 0, -1):
        c = tuple(int(v * (0.45 + 0.35 * (1 - i / depth))) for v in outer)
        d.text((ox + i, oy + i), text, font=f, fill=c + (255,), stroke_width=stroke + 2, stroke_fill=c + (255,))
    # dark outer rim then red outline
    d.text((ox, oy), text, font=f, fill=outline + (255,), stroke_width=stroke + 2, stroke_fill=outer + (255,))
    d.text((ox, oy), text, font=f, fill=outline + (255,), stroke_width=stroke, stroke_fill=outline + (255,))
    # gold fill with gradient
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text((ox, oy), text, font=f, fill=255)
    gh = b - t
    grad = gold_gradient(gh).resize((w, gh))
    gfull = Image.new('RGB', (w, h), (255, 220, 80))
    gfull.paste(grad, (0, t + oy))
    img.paste(gfull, (0, 0), mask)
    # bevel highlight: top-left edge lighter
    m_shift = Image.new('L', (w, h), 0); m_shift.paste(mask, (-3, -3))
    edge = np.clip(np.asarray(mask, int) - np.asarray(m_shift, int), 0, 255).astype(np.uint8)
    img.paste((255, 255, 235, 255), (0, 0), Image.fromarray(edge))
    m_shift2 = Image.new('L', (w, h), 0); m_shift2.paste(mask, (3, 4))
    edge2 = np.clip(np.asarray(mask, int) - np.asarray(m_shift2, int), 0, 255).astype(np.uint8)
    img.paste((170, 80, 0, 255), (0, 0), Image.fromarray((edge2 * 0.8).astype(np.uint8)))
    img.info['anchor'] = (ox, oy)  # where text origin (left, top of bbox?) is
    img.info['bbox'] = (l, t, r, b)
    _text_cache[key] = img
    return img

def paste_center(im, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0, sx=None):
    if scale <= 0.01 or alpha <= 0: return
    sx = scale if sx is None else sx
    if sx <= 0.01: return
    s = spr
    if abs(sx - 1) > 1e-3 or abs(scale - 1) > 1e-3:
        s = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        s = s.copy(); a = s.getchannel('A').point(lambda v: int(v * alpha)); s.putalpha(a)
    im.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

def text_center(im, text, cx, cy, size, scale=1.0, rot=0.0, alpha=1.0, sx=None, **kw):
    paste_center(im, gold_text_img(text, size, **kw), cx, cy, scale, rot, alpha, sx)

def plain_text(im, text, xy, size, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), anchor='mm'):
    ImageDraw.Draw(im).text(xy, text, font=font(size), fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor=anchor)

# ---------------- mascots ----------------
def _layer(size):
    return Image.new('RGBA', (size, size), (0, 0, 0, 0))

def watermelon(size=420, expr='happy', arms='up', look=(0, 0), mouth_open=0.0, shades=False, tilt=0.0, legs=True):
    """Original cartoon watermelon mascot. Drawn on a transparent square."""
    S = size; CW = int(S * 1.4); L = Image.new('RGBA', (CW, CW), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx, cy = CW / 2, CW / 2 + S * 0.02; R = S * 0.36
    lw = max(3, int(S * 0.018))
    # legs & shoes
    if legs:
        for sgn in (-1, 1):
            lx = cx + sgn * R * 0.42
            d.line([(lx, cy + R * 0.85), (lx + sgn * R * 0.05, cy + R * 1.18)], fill=(30, 30, 30), width=int(S * 0.035))
            d.ellipse([lx - R * 0.30 + sgn * R * 0.08, cy + R * 1.08, lx + R * 0.30 + sgn * R * 0.08, cy + R * 1.30], fill=(230, 40, 50), outline=(60, 0, 0), width=lw)
            d.ellipse([lx - R * 0.15 + sgn * R * 0.08, cy + R * 1.11, lx + R * 0.02 + sgn * R * 0.08, cy + R * 1.17], fill=(255, 170, 170))
    # arms
    def arm(sgn, mode):
        sx0, sy0 = cx + sgn * R * 0.92, cy + R * 0.15
        if mode == 'up': ex, ey = cx + sgn * R * 1.35, cy - R * 0.75
        elif mode == 'wave': ex, ey = cx + sgn * R * 1.30, cy - R * 0.95
        elif mode == 'down': ex, ey = cx + sgn * R * 1.25, cy + R * 0.75
        elif mode == 'hips': ex, ey = cx + sgn * R * 1.30, cy + R * 0.25
        else: ex, ey = cx + sgn * R * 1.3, cy - R * 0.3
        mx, my = (sx0 + ex) / 2 + sgn * R * 0.15, (sy0 + ey) / 2
        d.line([(sx0, sy0), (mx, my), (ex, ey)], fill=(25, 90, 35), width=int(S * 0.045), joint='curve')
        hr = R * 0.17
        d.ellipse([ex - hr, ey - hr, ex + hr, ey + hr], fill=(255, 255, 255), outline=(30, 30, 30), width=lw)
    if arms == 'cheer':
        arm(-1, 'up'); arm(1, 'up')
    elif arms == 'wave':
        arm(-1, 'down'); arm(1, 'wave')
    elif arms == 'present':
        arm(-1, 'hips'); arm(1, 'side')
    else:
        arm(-1, 'down'); arm(1, 'down')
    # body: rind
    d.ellipse([cx - R - lw, cy - R - lw, cx + R + lw, cy + R + lw], fill=(20, 70, 25))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(70, 180, 70))
    # stripes
    stripes = Image.new('RGBA', (CW, CW), (0, 0, 0, 0)); sd = ImageDraw.Draw(stripes)
    for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
        x = cx + k * R
        wdt = R * 0.10
        sd.polygon([(x - wdt, cy - R * 1.05), (x + wdt, cy - R * 1.05), (x + wdt * 0.5 + k * R * 0.25, cy), (x + wdt + k * R * 0.3, cy + R * 1.05), (x - wdt + k * R * 0.3, cy + R * 1.05), (x - wdt * 0.5 + k * R * 0.25, cy)], fill=(20, 105, 40))
    mask = Image.new('L', (CW, CW), 0)
    ImageDraw.Draw(mask).ellipse([cx - R * 0.98, cy - R * 0.98, cx + R * 0.98, cy + R * 0.98], fill=255)
    L.paste(stripes, (0, 0), Image.fromarray(np.minimum(np.asarray(stripes.getchannel('A')), np.asarray(mask))))
    # highlight
    d.ellipse([cx - R * 0.70, cy - R * 0.82, cx - R * 0.30, cy - R * 0.52], fill=(170, 235, 150))
    # face
    ex_off = R * 0.36; ey0 = cy - R * 0.12
    lx, ly = look
    if shades:
        for sgn in (-1, 1):
            x = cx + sgn * ex_off
            d.rounded_rectangle([x - R * 0.30, ey0 - R * 0.22, x + R * 0.30, ey0 + R * 0.22], radius=R * 0.12, fill=(20, 20, 30), outline=(200, 200, 220), width=lw // 2 + 1)
            d.line([(x - R * 0.18, ey0 + R * 0.12), (x + R * 0.05, ey0 - R * 0.14)], fill=(160, 170, 220), width=lw)
        d.line([(cx - ex_off + R * 0.3, ey0 - R * 0.05), (cx + ex_off - R * 0.3, ey0 - R * 0.05)], fill=(20, 20, 30), width=lw * 2)
    else:
        for sgn in (-1, 1):
            x = cx + sgn * ex_off
            if expr == 'frazzled':
                d.ellipse([x - R * 0.22, ey0 - R * 0.22, x + R * 0.22, ey0 + R * 0.22], fill=(255, 255, 255), outline=(20, 20, 20), width=lw)
                pr = R * 0.06
                d.ellipse([x + lx * R * 0.1 - pr, ey0 + ly * R * 0.1 - pr, x + lx * R * 0.1 + pr, ey0 + ly * R * 0.1 + pr], fill=(10, 10, 10))
            elif expr == 'sleepy':
                d.arc([x - R * 0.22, ey0 - R * 0.15, x + R * 0.22, ey0 + R * 0.2], 200, 340, fill=(20, 20, 20), width=lw * 2)
            else:
                d.ellipse([x - R * 0.19, ey0 - R * 0.27, x + R * 0.19, ey0 + R * 0.27], fill=(255, 255, 255), outline=(20, 20, 20), width=lw // 2 + 1)
                px, py = x + lx * R * 0.07, ey0 + R * 0.03 + ly * R * 0.08
                d.ellipse([px - R * 0.11, py - R * 0.15, px + R * 0.11, py + R * 0.15], fill=(15, 15, 20))
                d.ellipse([px - R * 0.02, py - R * 0.11, px + R * 0.06, py - R * 0.03], fill=(255, 255, 255))
    # blush
    for sgn in (-1, 1):
        x = cx + sgn * R * 0.62
        d.ellipse([x - R * 0.15, cy + R * 0.12, x + R * 0.15, cy + R * 0.27], fill=(255, 110, 110))
    # mouth
    my = cy + R * 0.36
    if mouth_open > 0.05 or expr == 'shout':
        o = max(mouth_open, 0.6)
        d.ellipse([cx - R * 0.30, my - R * 0.10, cx + R * 0.30, my + R * (0.10 + 0.32 * o)], fill=(110, 10, 25), outline=(30, 0, 0), width=lw)
        d.chord([cx - R * 0.20, my + R * 0.08, cx + R * 0.20, my + R * (0.10 + 0.34 * o)], 0, 180, fill=(255, 90, 110))
        d.rectangle([cx - R * 0.24, my - R * 0.08, cx + R * 0.24, my - R * 0.01], fill=(255, 255, 255))
    elif expr == 'frazzled':
        pts = [(cx - R * 0.3 + i * R * 0.1, my + (R * 0.07 if i % 2 else -R * 0.05)) for i in range(7)]
        d.line(pts, fill=(40, 0, 0), width=lw * 2)
    else:
        d.pieslice([cx - R * 0.32, my - R * 0.28, cx + R * 0.32, my + R * 0.22], 15, 165, fill=(120, 10, 25), outline=(30, 0, 0), width=lw)
        d.chord([cx - R * 0.18, my + R * 0.0, cx + R * 0.18, my + R * 0.2], 0, 180, fill=(255, 100, 120))
    if tilt:
        L = L.rotate(tilt, resample=Image.BICUBIC)
    return L

def crow(size=380, wings='up', blink=False, look=(0, 0), tilt=0.0):
    """Original cartoon black crow mascot."""
    S = size; CW = int(S * 1.4); L = Image.new('RGBA', (CW, CW), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx, cy = CW / 2, CW / 2 + S * 0.04; R = S * 0.30
    lw = max(3, int(S * 0.016))
    BLACK = (28, 28, 38); EDGE = (8, 8, 14)
    # feet
    for sgn in (-1, 1):
        fx = cx + sgn * R * 0.38
        d.line([(fx, cy + R * 0.9), (fx, cy + R * 1.2)], fill=(240, 150, 30), width=int(S * 0.025))
        d.line([(fx - R * 0.18, cy + R * 1.24), (fx, cy + R * 1.18), (fx + R * 0.18, cy + R * 1.24)], fill=(240, 150, 30), width=int(S * 0.025))
    # tail
    d.polygon([(cx - R * 0.75, cy + R * 0.25), (cx - R * 1.55, cy + R * 0.55), (cx - R * 1.45, cy + R * 0.85), (cx - R * 0.7, cy + R * 0.7)], fill=BLACK, outline=EDGE)
    # wings
    for sgn in (-1, 1):
        if wings == 'up':
            pts = [(cx + sgn * R * 0.6, cy - R * 0.1), (cx + sgn * R * 1.6, cy - R * 0.95), (cx + sgn * R * 1.45, cy - R * 0.35), (cx + sgn * R * 1.7, cy - R * 0.2), (cx + sgn * R * 1.3, cy + R * 0.1), (cx + sgn * R * 0.7, cy + R * 0.45)]
        elif wings == 'flap':
            pts = [(cx + sgn * R * 0.6, cy - R * 0.1), (cx + sgn * R * 1.75, cy - R * 0.1), (cx + sgn * R * 1.6, cy + R * 0.25), (cx + sgn * R * 1.7, cy + R * 0.45), (cx + sgn * R * 1.2, cy + R * 0.55), (cx + sgn * R * 0.7, cy + R * 0.45)]
        else:
            pts = [(cx + sgn * R * 0.55, cy - R * 0.2), (cx + sgn * R * 1.05, cy + R * 0.25), (cx + sgn * R * 0.95, cy + R * 0.75), (cx + sgn * R * 0.5, cy + R * 0.6)]
        d.polygon(pts, fill=(45, 45, 62), outline=EDGE)
    # body
    d.ellipse([cx - R, cy - R * 0.95, cx + R, cy + R * 1.0], fill=BLACK, outline=EDGE, width=lw)
    # head tuft
    d.polygon([(cx - R * 0.25, cy - R * 0.85), (cx - R * 0.05, cy - R * 1.35), (cx + R * 0.1, cy - R * 0.9)], fill=BLACK, outline=EDGE)
    d.polygon([(cx + R * 0.05, cy - R * 0.9), (cx + R * 0.35, cy - R * 1.25), (cx + R * 0.3, cy - R * 0.8)], fill=BLACK, outline=EDGE)
    # beak
    d.polygon([(cx + R * 0.55, cy - R * 0.22), (cx + R * 1.45, cy + R * 0.02), (cx + R * 0.55, cy + R * 0.30)], fill=(255, 170, 30), outline=(120, 60, 0))
    d.line([(cx + R * 0.6, cy + R * 0.04), (cx + R * 1.3, cy + R * 0.03)], fill=(150, 80, 0), width=lw)
    # eye
    ex, ey = cx + R * 0.28, cy - R * 0.35
    if blink:
        d.arc([ex - R * 0.25, ey - R * 0.2, ex + R * 0.25, ey + R * 0.2], 200, 340, fill=(255, 255, 255), width=lw * 2)
    else:
        d.ellipse([ex - R * 0.26, ey - R * 0.28, ex + R * 0.26, ey + R * 0.28], fill=(255, 255, 255), outline=EDGE, width=lw // 2 + 1)
        px, py = ex + R * 0.06 + look[0] * R * 0.06, ey + look[1] * R * 0.06
        d.ellipse([px - R * 0.13, py - R * 0.16, px + R * 0.13, py + R * 0.16], fill=(10, 10, 15))
        d.ellipse([px - R * 0.02, py - R * 0.12, px + R * 0.07, py - R * 0.03], fill=(255, 255, 255))
    # belly sheen
    d.ellipse([cx - R * 0.55, cy + R * 0.25, cx + R * 0.25, cy + R * 0.8], fill=(48, 48, 66))
    if tilt: L = L.rotate(tilt, resample=Image.BICUBIC)
    return L
