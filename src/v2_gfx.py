# v2 look: deliberately cheap. Rainbow WordArt lettering, clip-art decorations, cartoon people,
# document mock-ups, rough white cut-out halos, third-generation VHS filter.
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from gfx import font, lerp, clamp, ease_out, ease_back, W, H, paste_center, star_poly

# ---------------- rainbow WordArt lettering ----------------
RAINBOW = [(255, 40, 200), (255, 60, 40), (255, 200, 0), (60, 230, 60), (0, 200, 255), (120, 60, 255)]
_rb_cache = {}
def _hue_cycle(cols, shift):
    n = len(cols)
    out = []
    for i in range(n + 1):
        a = cols[i % n]; b = cols[(i + 1) % n]
        out.append((a, b))
    return out
def rainbow_gradient(h, shift=0.0):
    key = (h, round(shift, 2))
    if key in _rb_cache: return _rb_cache[key]
    n = len(RAINBOW)
    col = np.zeros((h, 3), np.uint8)
    for y in range(h):
        f = ((y / max(1, h - 1)) * 2.0 + shift) % n
        i = int(f); u = f - i
        a = RAINBOW[i % n]; b = RAINBOW[(i + 1) % n]
        col[y] = [int(lerp(a[k], b[k], u)) for k in range(3)]
    im = Image.fromarray(np.repeat(col[:, None, :], 4, axis=1), 'RGB')
    _rb_cache[key] = im
    return im

_wa_cache = {}
def wordart(text, size, shift=0.0, stretch=1.28, outline=(20, 0, 60), depth_col=(255, 255, 255)):
    key = (text, int(size), round(shift, 2), stretch, outline)
    if key in _wa_cache: return _wa_cache[key]
    size = int(size)
    stroke = max(5, int(size * 0.09))
    depth = max(6, int(size * 0.13))
    f = font(size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = stroke + depth + 16
    w = r - l + pad * 2; h = b - t + pad * 2
    ox, oy = pad - l, pad - t
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # hard offset shadow (cheap WordArt shadow)
    d.text((ox + depth + 8, oy + depth + 8), text, font=f, fill=(0, 0, 0, 150), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 150))
    # extrusion in white/pale to look like cheap 3D
    for i in range(depth, 0, -1):
        c = (250, 250, 255) if i % 2 == 0 else (170, 170, 200)
        d.text((ox + i, oy + i), text, font=f, fill=c + (255,), stroke_width=stroke + 3, stroke_fill=outline + (255,))
    d.text((ox, oy), text, font=f, fill=outline + (255,), stroke_width=stroke + 3, stroke_fill=outline + (255,))
    d.text((ox, oy), text, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(255, 255, 255, 255))
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).text((ox, oy), text, font=f, fill=255)
    gh = b - t
    grad = rainbow_gradient(gh, shift).resize((w, gh))
    gfull = Image.new('RGB', (w, h), (255, 255, 255)); gfull.paste(grad, (0, t + oy))
    img.paste(gfull, (0, 0), mask)
    # WordArt "inflate": slight horizontal stretch
    img = img.resize((int(w * stretch), h), Image.BICUBIC)
    _wa_cache[key] = img
    return img

def wa_center(im, text, cx, cy, size, shift=0.0, scale=1.0, rot=0.0, alpha=1.0, sy=1.0, sx=1.0):
    if scale <= 0.01: return
    spr = wordart(text, size, shift)
    if sy != 1.0 or sx != 1.0:
        spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BICUBIC)
    paste_center(im, spr, cx, cy, scale, rot, alpha)

def wa_width(text, size, stretch=1.28):
    return wordart(text, size, 0.0).width

# ---------------- cut-out halo ----------------
def halo(spr, px=14, rough=True, seed=0):
    """rough white cut-out halo around an RGBA sprite, like a badly cut magazine clipping."""
    pad = px * 3
    s = Image.new('RGBA', (spr.width + pad * 2, spr.height + pad * 2), (0, 0, 0, 0))
    s.paste(spr, (pad, pad), spr)
    a = s.getchannel('A').point(lambda v: 255 if v > 40 else 0)
    a = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    if rough:
        arr = np.asarray(a).astype(np.float32)
        rng = np.random.default_rng(seed)
        noise = rng.random((max(1, arr.shape[0] // 6), max(1, arr.shape[1] // 6))).astype(np.float32)
        noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((arr.shape[1], arr.shape[0]), Image.BILINEAR)).astype(np.float32) / 255
        edge = np.asarray(a.filter(ImageFilter.FIND_EDGES)).astype(np.float32) / 255
        edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(np.float32) / 255
        arr = np.where((edge > 0.2) & (noise < 0.35), 0, arr)
        a = Image.fromarray(arr.astype(np.uint8))
    out = Image.new('RGBA', s.size, (0, 0, 0, 0))
    out.paste((255, 255, 255, 255), (0, 0), a)
    # grey edge line
    out.paste(s, (0, 0), s)
    return out

# ---------------- clip-art decorations ----------------
def rose(size=120, col=(230, 20, 60)):
    S = int(size * 1.3); L = Image.new('RGBA', (S, int(S * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx = S / 2
    # stem and leaves
    d.line([(cx, size * 0.55), (cx + size * 0.05, size * 1.45)], fill=(20, 130, 40), width=max(3, int(size * 0.06)))
    d.ellipse([cx - size * 0.42, size * 0.85, cx - size * 0.02, size * 1.05], fill=(30, 160, 50), outline=(0, 70, 20), width=2)
    d.ellipse([cx + size * 0.06, size * 1.0, cx + size * 0.45, size * 1.2], fill=(30, 160, 50), outline=(0, 70, 20), width=2)
    R = size * 0.42; cy = size * 0.5
    dark = tuple(int(c * 0.55) for c in col)
    for i in range(7):
        a = i * 2 * math.pi / 7
        px, py = cx + math.cos(a) * R * 0.55, cy + math.sin(a) * R * 0.55
        d.ellipse([px - R * 0.55, py - R * 0.5, px + R * 0.55, py + R * 0.5], fill=col, outline=dark, width=2)
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.4
        px, py = cx + math.cos(a) * R * 0.25, cy + math.sin(a) * R * 0.25
        d.ellipse([px - R * 0.32, py - R * 0.3, px + R * 0.32, py + R * 0.3], fill=tuple(min(255, int(c * 1.2)) for c in col), outline=dark, width=2)
    d.ellipse([cx - R * 0.16, cy - R * 0.16, cx + R * 0.16, cy + R * 0.16], fill=dark)
    return L

def star5(size=100, fill=(255, 230, 0), outline=(255, 80, 0), rot=0.0):
    S = int(size * 1.2); L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pts = star_poly(S / 2, S / 2, size * 0.5, size * 0.22, 5, rot - math.pi / 2)
    d.polygon(pts, fill=fill, outline=outline, width=max(3, int(size * 0.05)))
    return L

def coin(size=90, spin=0.0):
    """gold coin; spin in radians -> horizontal squash"""
    S = int(size * 1.2); L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = S / 2; R = size * 0.46
    d.ellipse([c - R, c - R, c + R, c + R], fill=(255, 200, 30), outline=(170, 100, 0), width=max(3, int(size * 0.05)))
    d.ellipse([c - R * 0.72, c - R * 0.72, c + R * 0.72, c + R * 0.72], outline=(200, 130, 0), width=max(2, int(size * 0.03)))
    d.text((c, c), '$', font=font(int(size * 0.5)), fill=(190, 110, 0), anchor='mm')
    d.arc([c - R * 0.85, c - R * 0.85, c + R * 0.85, c + R * 0.85], 200, 250, fill=(255, 255, 210), width=max(2, int(size * 0.05)))
    sx = max(0.12, abs(math.cos(spin)))
    return L.resize((max(1, int(S * sx)), S), Image.BICUBIC)

# ---------------- cartoon people ----------------
SKIN = (255, 214, 180); SKINO = (150, 95, 60)
def person(kind='grandpa', h=420, laugh=0.0, blink=0.0, arms='down', expr=None):
    """kind: grandpa, grandma, dad, mum. laugh 0..1 opens mouth; blink 0..1 closes eyes."""
    h = int(h); Wd = int(h * 0.9)
    L = Image.new('RGBA', (Wd, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx = Wd / 2; lw = max(3, int(h * 0.012))
    hr = h * 0.19; hcy = h * 0.27
    # body
    body_top = hcy + hr * 0.85
    clothes = {'grandpa': (120, 110, 90), 'grandma': (200, 60, 140), 'dad': (40, 90, 180), 'mum': (240, 130, 40)}[kind]
    d.rounded_rectangle([cx - h * 0.24, body_top, cx + h * 0.24, h * 0.86], radius=h * 0.08, fill=clothes, outline=(30, 20, 20), width=lw)
    if kind == 'grandpa':  # vest buttons
        for i in range(3):
            yy = body_top + h * (0.12 + i * 0.1)
            d.ellipse([cx - h * 0.015, yy - h * 0.015, cx + h * 0.015, yy + h * 0.015], fill=(230, 220, 180))
        d.polygon([(cx - h * 0.07, body_top), (cx, body_top + h * 0.1), (cx + h * 0.07, body_top)], fill=(240, 240, 230))
    if kind == 'grandma':  # floral dots
        for i in range(9):
            xx = cx - h * 0.17 + (i % 3) * h * 0.17; yy = body_top + h * (0.1 + (i // 3) * 0.14)
            d.ellipse([xx - h * 0.025, yy - h * 0.025, xx + h * 0.025, yy + h * 0.025], fill=(255, 220, 80))
    if kind == 'dad':
        d.polygon([(cx - h * 0.06, body_top), (cx, body_top + h * 0.08), (cx + h * 0.06, body_top)], fill=(230, 240, 255))
        d.polygon([(cx - h * 0.025, body_top + h * 0.06), (cx + h * 0.025, body_top + h * 0.06), (cx + h * 0.035, body_top + h * 0.3), (cx, body_top + h * 0.35), (cx - h * 0.035, body_top + h * 0.3)], fill=(200, 30, 40))
    if kind == 'mum':
        d.polygon([(cx - h * 0.24, h * 0.62), (cx + h * 0.24, h * 0.62), (cx + h * 0.3, h * 0.86), (cx - h * 0.3, h * 0.86)], fill=(250, 200, 60), outline=(120, 80, 0))
    # legs
    for sgn in (-1, 1):
        lx = cx + sgn * h * 0.1
        d.rectangle([lx - h * 0.05, h * 0.84, lx + h * 0.05, h * 0.95], fill=(60, 50, 70) if kind in ('grandpa', 'dad') else (90, 40, 60))
        d.ellipse([lx - h * 0.08, h * 0.93, lx + h * 0.08, h * 0.985], fill=(40, 30, 25))
    # arms
    for sgn in (-1, 1):
        sx0, sy0 = cx + sgn * h * 0.22, body_top + h * 0.08
        if arms == 'belly' or laugh > 0.3:
            ex, ey = cx + sgn * h * 0.12, body_top + h * 0.26
        elif arms == 'hips':
            ex, ey = cx + sgn * h * 0.3, body_top + h * 0.3
        elif arms == 'up':
            ex, ey = cx + sgn * h * 0.36, body_top - h * 0.12
        else:
            ex, ey = cx + sgn * h * 0.32, body_top + h * 0.36
        d.line([(sx0, sy0), (ex, ey)], fill=clothes, width=int(h * 0.07))
        d.ellipse([ex - h * 0.045, ey - h * 0.045, ex + h * 0.045, ey + h * 0.045], fill=SKIN, outline=SKINO, width=lw)
    # head
    d.ellipse([cx - hr, hcy - hr, cx + hr, hcy + hr], fill=SKIN, outline=SKINO, width=lw)
    # hair
    if kind == 'grandpa':
        d.arc([cx - hr * 1.02, hcy - hr * 1.02, cx + hr * 1.02, hcy + hr * 1.02], 170, 250, fill=(220, 220, 220), width=int(hr * 0.28))
        d.arc([cx - hr * 1.02, hcy - hr * 1.02, cx + hr * 1.02, hcy + hr * 1.02], 290, 370, fill=(220, 220, 220), width=int(hr * 0.28))
    elif kind == 'grandma':
        d.pieslice([cx - hr * 1.08, hcy - hr * 1.1, cx + hr * 1.08, hcy + hr * 0.9], 180, 360, fill=(200, 200, 205))
        d.ellipse([cx - hr * 0.32, hcy - hr * 1.45, cx + hr * 0.32, hcy - hr * 0.85], fill=(200, 200, 205), outline=(120, 120, 130), width=lw)  # bun
        d.chord([cx - hr * 1.0, hcy - hr * 1.05, cx + hr * 1.0, hcy - hr * 0.2], 180, 360, fill=(200, 200, 205))
    elif kind == 'dad':
        d.chord([cx - hr * 1.02, hcy - hr * 1.05, cx + hr * 1.02, hcy + hr * 0.3], 180, 360, fill=(40, 30, 25))
    elif kind == 'mum':
        d.chord([cx - hr * 1.1, hcy - hr * 1.12, cx + hr * 1.1, hcy + hr * 0.9], 170, 370, fill=(90, 50, 30))
        d.pieslice([cx - hr * 1.12, hcy - hr * 0.6, cx - hr * 0.6, hcy + hr * 1.1], 90, 270, fill=(90, 50, 30))
        d.pieslice([cx + hr * 0.6, hcy - hr * 0.6, cx + hr * 1.12, hcy + hr * 1.1], 270, 90, fill=(90, 50, 30))
    # eyes
    ey = hcy + hr * 0.02; ex_off = hr * 0.4
    for sgn in (-1, 1):
        ex = cx + sgn * ex_off
        if laugh > 0.35 or blink > 0.6:
            d.arc([ex - hr * 0.22, ey - hr * 0.16, ex + hr * 0.22, ey + hr * 0.16], 200, 340, fill=(30, 20, 20), width=lw + 1)
        elif expr == 'blank':
            oh = hr * 0.24 * (1 - blink)
            d.ellipse([ex - hr * 0.2, ey - oh, ex + hr * 0.2, ey + oh], fill=(255, 255, 255), outline=(30, 20, 20), width=lw)
            if blink < 0.6:
                pr = hr * 0.075
                d.ellipse([ex - pr, ey - pr * (1 - blink), ex + pr, ey + pr * (1 - blink)], fill=(30, 20, 20))
        else:
            oh = hr * 0.24 * (1 - blink)
            d.ellipse([ex - hr * 0.2, ey - oh, ex + hr * 0.2, ey + oh], fill=(255, 255, 255), outline=(30, 20, 20), width=lw)
            if blink < 0.6:
                d.ellipse([ex - hr * 0.09, ey - hr * 0.1 * (1 - blink), ex + hr * 0.09, ey + hr * 0.1 * (1 - blink)], fill=(30, 20, 20))
        if kind == 'grandma':
            d.ellipse([ex - hr * 0.3, ey - hr * 0.3, ex + hr * 0.3, ey + hr * 0.3], outline=(80, 60, 40), width=lw)
    if kind == 'grandma':
        d.line([(cx - hr * 0.1, ey), (cx + hr * 0.1, ey)], fill=(80, 60, 40), width=lw)
    # glasses for grandpa
    if kind == 'grandpa':
        for sgn in (-1, 1):
            ex = cx + sgn * ex_off
            d.ellipse([ex - hr * 0.3, ey - hr * 0.28, ex + hr * 0.3, ey + hr * 0.28], outline=(50, 40, 30), width=lw + 1)
        d.line([(cx - hr * 0.1, ey), (cx + hr * 0.1, ey)], fill=(50, 40, 30), width=lw + 1)
    # cheeks
    for sgn in (-1, 1):
        if expr == 'blank': break
        d.ellipse([cx + sgn * hr * 0.62 - hr * 0.14, hcy + hr * 0.25 - hr * 0.08, cx + sgn * hr * 0.62 + hr * 0.14, hcy + hr * 0.25 + hr * 0.08], fill=(255, 150, 150))
    # mouth
    my = hcy + hr * 0.5
    if laugh > 0.15:
        mh = hr * (0.12 + 0.42 * laugh)
        d.pieslice([cx - hr * 0.36, my - mh * 0.6, cx + hr * 0.36, my + mh], 0, 180, fill=(140, 20, 30), outline=(60, 0, 0), width=lw)
        d.chord([cx - hr * 0.24, my + mh * 0.25, cx + hr * 0.24, my + mh * 1.1], 0, 180, fill=(240, 100, 110))
    elif expr == 'sad':
        d.arc([cx - hr * 0.3, my, cx + hr * 0.3, my + hr * 0.3], 200, 340, fill=(120, 40, 40), width=lw + 1)
    elif expr == 'blank':
        d.line([(cx - hr * 0.13, my + hr * 0.05), (cx + hr * 0.13, my + hr * 0.05)], fill=(120, 40, 40), width=lw + 1)
    else:  # straight-faced flat mouth
        d.line([(cx - hr * 0.26, my + hr * 0.05), (cx + hr * 0.26, my + hr * 0.05)], fill=(120, 40, 40), width=lw + 1)
    # wrinkles for elders
    if kind in ('grandpa', 'grandma'):
        for sgn in (-1, 1):
            d.arc([cx + sgn * hr * 0.4 - hr * 0.2, hcy - hr * 0.55, cx + sgn * hr * 0.4 + hr * 0.2, hcy - hr * 0.3], 200, 340, fill=(200, 150, 120), width=lw)
    # moustache grandpa
    if kind == 'grandpa':
        d.arc([cx - hr * 0.45, my - hr * 0.22, cx + hr * 0.05, my + hr * 0.05], 20, 160, fill=(210, 210, 210), width=int(hr * 0.12))
        d.arc([cx - hr * 0.05, my - hr * 0.22, cx + hr * 0.45, my + hr * 0.05], 20, 160, fill=(210, 210, 210), width=int(hr * 0.12))
    return L

# ---------------- documents ----------------
def paper_sheet(w=150, rot=0.0, lines=4):
    w = int(w); h = int(w * 1.3)
    L = Image.new('RGBA', (int(w * 1.5), int(h * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ox, oy = w * 0.25, h * 0.1
    d.rectangle([ox, oy, ox + w, oy + h], fill=(255, 255, 250), outline=(60, 60, 80), width=3)
    d.polygon([(ox + w * 0.78, oy), (ox + w, oy + h * 0.17), (ox + w * 0.78, oy + h * 0.17)], fill=(220, 220, 230), outline=(60, 60, 80))
    for i in range(lines):
        yy = oy + h * (0.3 + i * 0.15)
        d.line([(ox + w * 0.12, yy), (ox + w * (0.85 - 0.1 * (i % 2)), yy)], fill=(90, 90, 130), width=4)
    if rot: L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
    return L

def document(kind='table', w=380, progress=1.0):
    """generic mock document: 'table', 'notes', 'summary', 'findings'. No real names or figures."""
    w = int(w); h = int(w * 1.28)
    L = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ox, oy = 8, 8
    d.rectangle([ox + 8, oy + 10, ox + w + 8, oy + h + 10], fill=(0, 0, 0, 90))
    d.rectangle([ox, oy, ox + w, oy + h], fill=(255, 255, 252), outline=(40, 40, 60), width=4)
    titles = {'table': '整理表', 'notes': '筆記', 'summary': '會議摘要', 'findings': '重點整理'}
    d.rectangle([ox, oy, ox + w, oy + h * 0.13], fill=(40, 60, 160))
    d.text((ox + w / 2, oy + h * 0.065), titles[kind], font=font(int(w * 0.075)), fill=(255, 255, 255), anchor='mm')
    ink = (50, 50, 80)
    if kind == 'table':
        x0, y0 = ox + w * 0.07, oy + h * 0.2; x1, y1 = ox + w * 0.93, oy + h * 0.92
        rows, cols = 5, 3
        heads = ['項目', '內容', '狀態']
        vals = [['甲', '已整理', '完成'], ['乙', '已整理', '完成'], ['丙', '已整理', '完成'], ['丁', '已整理', '完成']]
        cw = (x1 - x0) / cols; rh = (y1 - y0) / rows
        d.rectangle([x0, y0, x1, y0 + rh], fill=(200, 225, 255))
        shown = int(rows * clamp(progress) + 0.001)
        for r in range(rows + 1):
            d.line([(x0, y0 + r * rh), (x1, y0 + r * rh)], fill=ink, width=3)
        for c in range(cols + 1):
            d.line([(x0 + c * cw, y0), (x0 + c * cw, y1)], fill=ink, width=3)
        for c in range(cols):
            d.text((x0 + cw * (c + 0.5), y0 + rh * 0.5), heads[c], font=font(int(w * 0.055)), fill=ink, anchor='mm')
        for r in range(min(4, shown)):
            for c in range(cols):
                col = (20, 140, 40) if c == 2 else ink
                d.text((x0 + cw * (c + 0.5), y0 + rh * (r + 1.5)), vals[r][c], font=font(int(w * 0.05)), fill=col, anchor='mm')
    elif kind == 'notes':
        items = ['重點一：先看資料', '重點二：整理分類', '重點三：寫下結論', '待辦：再檢查一次']
        n = int(len(items) * clamp(progress) + 0.001)
        for i in range(4):
            yy = oy + h * (0.25 + i * 0.17)
            d.ellipse([ox + w * 0.08, yy - w * 0.018, ox + w * 0.116, yy + w * 0.018], fill=(230, 60, 60))
            if i < n:
                d.text((ox + w * 0.15, yy), items[i], font=font(int(w * 0.062)), fill=ink, anchor='lm')
            d.line([(ox + w * 0.15, yy + h * 0.06), (ox + w * 0.9, yy + h * 0.06)], fill=(190, 200, 230), width=2)
    elif kind == 'summary':
        items = ['討論：本週進度', '決定：照計畫進行', '分工：各自負責', '下次：再確認']
        n = int(len(items) * clamp(progress) + 0.001)
        for i in range(4):
            yy = oy + h * (0.25 + i * 0.17)
            d.rectangle([ox + w * 0.07, yy - w * 0.03, ox + w * 0.13, yy + w * 0.03], outline=(40, 60, 160), width=3)
            if i < n:
                d.line([(ox + w * 0.08, yy), (ox + w * 0.1, yy + w * 0.025), (ox + w * 0.135, yy - w * 0.03)], fill=(20, 150, 40), width=4)
                d.text((ox + w * 0.17, yy), items[i], font=font(int(w * 0.062)), fill=ink, anchor='lm')
    elif kind == 'findings':
        items = ['找到：相關資料', '找到：可用範例', '找到：注意事項']
        n = int(len(items) * clamp(progress) + 0.001)
        for i in range(3):
            yy = oy + h * (0.28 + i * 0.22)
            d.rounded_rectangle([ox + w * 0.07, yy - h * 0.08, ox + w * 0.93, yy + h * 0.08], radius=10, fill=(255, 240, 190), outline=(200, 140, 20), width=3)
            if i < n:
                d.text((ox + w * 0.5, yy), items[i], font=font(int(w * 0.065)), fill=ink, anchor='mm')
    return L

def arrow(w=300, col=(255, 30, 30)):
    w = int(w); h = int(w * 0.6)
    L = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pts = [(15, 15 + h * 0.3), (15 + w * 0.55, 15 + h * 0.3), (15 + w * 0.55, 15), (15 + w, 15 + h * 0.5),
           (15 + w * 0.55, 15 + h), (15 + w * 0.55, 15 + h * 0.7), (15, 15 + h * 0.7)]
    d.polygon([(x + 10, y + 12) for x, y in pts], fill=(0, 0, 0, 120))
    d.polygon(pts, fill=col, outline=(90, 0, 0), width=6)
    return L

def necktie(w=60, col=(200, 20, 40)):
    w = int(w); h = int(w * 3)
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon([(w * 0.3, 0), (w * 0.7, 0), (w * 0.62, h * 0.15), (w * 0.38, h * 0.15)], fill=col, outline=(60, 0, 0))
    d.polygon([(w * 0.38, h * 0.15), (w * 0.62, h * 0.15), (w * 0.85, h * 0.85), (w * 0.5, h), (w * 0.15, h * 0.85)], fill=col, outline=(60, 0, 0))
    for i in range(4):
        yy = h * (0.3 + i * 0.15)
        d.line([(w * 0.25, yy), (w * 0.75, yy + h * 0.08)], fill=(255, 220, 80), width=max(2, int(w * 0.08)))
    return L

def crown(w=200):
    w = int(w); h = int(w * 0.62)
    L = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pts = [(5, 5 + h), (5, 5 + h * 0.3), (5 + w * 0.25, 5 + h * 0.6), (5 + w * 0.5, 5), (5 + w * 0.75, 5 + h * 0.6), (5 + w, 5 + h * 0.3), (5 + w, 5 + h)]
    d.polygon(pts, fill=(255, 210, 30), outline=(150, 90, 0), width=5)
    d.rectangle([5, 5 + h * 0.78, 5 + w, 5 + h], fill=(230, 170, 10), outline=(150, 90, 0), width=4)
    for i, c in enumerate([(230, 20, 60), (30, 90, 230), (230, 20, 60)]):
        xx = 5 + w * (0.25 + i * 0.25); yy = 5 + h * 0.88
        d.ellipse([xx - w * 0.05, yy - w * 0.05, xx + w * 0.05, yy + w * 0.05], fill=c, outline=(80, 40, 0), width=2)
    for (xx, yy) in [(5, 5 + h * 0.3), (5 + w * 0.5, 5), (5 + w, 5 + h * 0.3)]:
        d.ellipse([xx - w * 0.05, yy - w * 0.05, xx + w * 0.05, yy + w * 0.05], fill=(255, 240, 120), outline=(150, 90, 0), width=3)
    return L

def cape(w=420, col=(150, 20, 170)):
    w = int(w); h = int(w * 0.9)
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon([(w * 0.3, 0), (w * 0.7, 0), (w * 1.0, h), (w * 0.75, h * 0.88), (w * 0.5, h), (w * 0.25, h * 0.88), (0, h)], fill=col, outline=(60, 0, 80))
    d.polygon([(w * 0.3, 0), (w * 0.7, 0), (w * 0.66, h * 0.08), (w * 0.34, h * 0.08)], fill=(255, 210, 40))
    return L

def desk(w=900):
    w = int(w); h = int(w * 0.36)
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon([(w * 0.05, h * 0.2), (w * 0.95, h * 0.2), (w, h * 0.42), (0, h * 0.42)], fill=(170, 100, 40), outline=(70, 35, 10))
    d.rectangle([0, h * 0.42, w, h], fill=(130, 70, 25), outline=(70, 35, 10), width=4)
    for i in range(3):
        xx = w * (0.1 + i * 0.3)
        d.rectangle([xx, h * 0.52, xx + w * 0.2, h * 0.88], outline=(80, 40, 10), width=4)
        d.ellipse([xx + w * 0.09, h * 0.67, xx + w * 0.11, h * 0.73], fill=(240, 200, 80))
    return L

def cross_out(im, cx, cy, s, prog=1.0, col=(255, 0, 40)):
    d = ImageDraw.Draw(im)
    wdt = max(10, int(s * 0.09))
    p = clamp(prog)
    if p > 0:
        q = min(1, p * 2)
        d.line([(cx - s, cy - s), (cx - s + 2 * s * q, cy - s + 2 * s * q)], fill=col, width=wdt)
    if p > 0.5:
        q = (p - 0.5) * 2
        d.line([(cx + s, cy - s), (cx + s - 2 * s * q, cy - s + 2 * s * q)], fill=col, width=wdt)

# ---------------- backgrounds ----------------
def neon_bg(t, hue_speed=0.12, base=0.0, cx=W / 2, cy=H / 2, n=24):
    """clashing neon radial + rays, slowly cycling hue (gentle: well under 3 cycles/sec)."""
    import colorsys
    h1 = (base + t * hue_speed) % 1.0
    h2 = (h1 + 0.42) % 1.0
    inner = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h1, 0.85, 1.0))
    outer = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h2, 0.95, 0.55))
    rayc = tuple(int(c * 255) for c in colorsys.hsv_to_rgb((h1 + 0.18) % 1.0, 0.7, 1.0))
    y, x = np.mgrid[0:H, 0:W]
    dd = np.sqrt(((x - cx) / (W * 0.62)) ** 2 + ((y - cy) / (H * 0.62)) ** 2)
    dd = np.clip(dd, 0, 1)
    a = np.array(inner, float); b = np.array(outer, float)
    img = a[None, None, :] * (1 - dd[..., None]) + b[None, None, :] * dd[..., None]
    im = Image.fromarray(img.astype(np.uint8), 'RGB')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    step = 2 * math.pi / n; rot = t * 0.25
    for i in range(n):
        a0 = rot + i * step; a1 = a0 + step / 2
        d.polygon([(cx, cy), (cx + 1500 * math.cos(a0), cy + 1500 * math.sin(a0)), (cx + 1500 * math.cos(a1), cy + 1500 * math.sin(a1))], fill=rayc + (95,))
    im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))
    return im

# ---------------- VHS third generation ----------------
_rng_cache = {}
def vhs(im, frame_idx, strength=1.0):
    arr = np.asarray(im).astype(np.float32)
    h, w, _ = arr.shape
    rng = np.random.default_rng(frame_idx * 7919 + 3)
    # chroma bleed: shift chroma channels horizontally
    ycc = np.asarray(im.convert('YCbCr')).astype(np.float32)
    sh = int(5 * strength)
    ycc[..., 1] = np.roll(ycc[..., 1], sh, axis=1)
    ycc[..., 2] = np.roll(ycc[..., 2], -sh + 2, axis=1)
    # chroma smear (horizontal blur on chroma)
    for c in (1, 2):
        ch = ycc[..., c]
        ycc[..., c] = (np.roll(ch, 3, 1) + np.roll(ch, -3, 1) + ch + np.roll(ch, 6, 1)) / 4
    arr = np.asarray(Image.fromarray(ycc.astype(np.uint8), 'YCbCr').convert('RGB')).astype(np.float32)
    # horizontal jitter per line (tracking wobble), stronger near bottom band
    shifts = (rng.standard_normal(h) * 1.2 * strength).astype(int)
    band_y = int((frame_idx * 7) % (h + 160)) - 80
    for y in range(h):
        s = shifts[y]
        if band_y <= y < band_y + 46:
            s += int(10 * strength * math.sin((y - band_y) / 46 * math.pi)) + int(rng.integers(-3, 4))
        if s: arr[y] = np.roll(arr[y], s, axis=0)
    # noise
    noise = rng.standard_normal((h, w, 1)).astype(np.float32) * 11 * strength
    cnoise = rng.standard_normal((h // 2, w // 2, 3)).astype(np.float32) * 7 * strength
    cnoise = np.repeat(np.repeat(cnoise, 2, 0), 2, 1)[:h, :w]
    arr = arr + noise + cnoise
    # scanlines
    arr[1::3] *= 0.86
    # slight colour fade / contrast loss of copies
    arr = 128 + (arr - 128) * 0.94 + 6
    # bottom tracking band
    if band_y > h - 40:
        arr[h - 26:] = arr[h - 26:] * 0.6 + rng.standard_normal((26, w, 1)) * 50 + 60
    # dropouts: short white streaks
    for k in range(3):
        if rng.random() < 0.5:
            yy = int(rng.integers(0, h - 3)); xx = int(rng.integers(0, w - 60)); ln = int(rng.integers(20, 90))
            arr[yy:yy + 2, xx:xx + ln] = 235
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
