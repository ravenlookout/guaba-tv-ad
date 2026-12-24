# Cartoon props drawn in code: retro CRT computer, magnifying glass, notebook, browser window, bed + sleeper, spider web.
import math
from PIL import Image, ImageDraw
from gfx import font, W, H

def _L(w, h): return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))

BEIGE = (226, 214, 180); BEIGE_D = (170, 156, 124); OUT = (50, 40, 30)

def crt(w=460, face='happy', t=0.0, screen=(20, 40, 90), label=None, sweat=False, arms=True, tilt=0.0, crawl=False, look=(0, 0)):
    """Retro CRT computer with a cartoon face. Returns RGBA."""
    w = int(w); h = int(w * 1.02)
    L = _L(w * 1.5, h * 1.35); d = ImageDraw.Draw(L)
    ox, oy = w * 0.25, h * 0.08
    lw = max(3, int(w * 0.012))
    # arms
    if arms:
        for sgn in (-1, 1):
            ax = ox + (w if sgn > 0 else 0); ay = oy + h * 0.55
            if crawl:
                # legs/arms reaching like crawling
                ph = math.sin(t * 14 + (0 if sgn > 0 else math.pi))
                ex, ey = ax + sgn * w * 0.2, ay + h * 0.25 + ph * h * 0.08
            elif face == 'frazzled':
                ex, ey = ax + sgn * w * 0.18, ay - h * (0.35 + 0.05 * math.sin(t * 20))
            else:
                ex, ey = ax + sgn * w * 0.16, ay + h * 0.12
            d.line([(ax, ay), (ex, ey)], fill=(90, 80, 60), width=int(w * 0.035))
            d.ellipse([ex - w * 0.05, ey - w * 0.05, ex + w * 0.05, ey + w * 0.05], fill=(255, 245, 230), outline=OUT, width=lw)
    if crawl:
        for i, sgn in enumerate((-1, 1)):
            fx = ox + w * (0.35 + 0.3 * i)
            ph = math.sin(t * 14 + i * math.pi)
            d.line([(fx, oy + h * 0.86), (fx + sgn * w * 0.06, oy + h * 1.02 + ph * h * 0.04)], fill=(90, 80, 60), width=int(w * 0.035))
    # stand
    d.polygon([(ox + w * 0.36, oy + h * 0.86), (ox + w * 0.64, oy + h * 0.86), (ox + w * 0.72, oy + h * 0.97), (ox + w * 0.28, oy + h * 0.97)], fill=BEIGE_D, outline=OUT)
    # body
    d.rounded_rectangle([ox, oy, ox + w, oy + h * 0.88], radius=w * 0.06, fill=BEIGE, outline=OUT, width=lw + 1)
    d.rounded_rectangle([ox + w * 0.05, oy + h * 0.05, ox + w * 0.95, oy + h * 0.12], radius=w * 0.02, fill=(240, 232, 205))
    # screen bezel
    sx0, sy0, sx1, sy1 = ox + w * 0.09, oy + h * 0.09, ox + w * 0.91, oy + h * 0.70
    d.rounded_rectangle([sx0 - w * 0.02, sy0 - w * 0.02, sx1 + w * 0.02, sy1 + w * 0.02], radius=w * 0.05, fill=(120, 110, 90))
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=w * 0.045, fill=screen)
    scx, scy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    sw = sx1 - sx0; sh = sy1 - sy0
    # screen scanlines
    for yy in range(int(sy0) + 4, int(sy1) - 2, 7):
        d.line([(sx0 + 6, yy), (sx1 - 6, yy)], fill=tuple(min(255, c + 18) for c in screen), width=1)
    # face on screen
    G = (120, 255, 160) if face != 'frazzled' else (255, 230, 120)
    for sgn in (-1, 1):
        ex = scx + sgn * sw * 0.2; ey = scy - sh * 0.1
        if face == 'happy':
            d.arc([ex - sw * 0.09, ey - sh * 0.1, ex + sw * 0.09, ey + sh * 0.12], 200, 340, fill=G, width=lw + 3)
        elif face == 'sleepy':
            d.line([(ex - sw * 0.08, ey), (ex + sw * 0.08, ey)], fill=G, width=lw + 3)
        elif face == 'wow':
            d.ellipse([ex - sw * 0.08, ey - sh * 0.13, ex + sw * 0.08, ey + sh * 0.13], fill=G)
            d.ellipse([ex - sw * 0.03 + look[0] * sw * 0.03, ey - sh * 0.04, ex + sw * 0.03 + look[0] * sw * 0.03, ey + sh * 0.06], fill=(10, 20, 30))
        elif face == 'frazzled':
            d.ellipse([ex - sw * 0.1, ey - sh * 0.14, ex + sw * 0.1, ey + sh * 0.14], outline=G, width=lw + 2)
            rr = sw * 0.025
            px = ex + math.sin(t * 25 + sgn) * sw * 0.04; py = ey + math.cos(t * 21 + sgn) * sh * 0.05
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=G)
            # eyebags
            d.arc([ex - sw * 0.1, ey + sh * 0.08, ex + sw * 0.1, ey + sh * 0.22], 20, 160, fill=G, width=lw)
    my = scy + sh * 0.22
    if face == 'frazzled':
        pts = [(scx - sw * 0.2 + i * sw * 0.066, my + (sh * 0.05 if i % 2 else -sh * 0.05)) for i in range(7)]
        d.line(pts, fill=G, width=lw + 2)
    elif face == 'wow':
        d.ellipse([scx - sw * 0.07, my - sh * 0.08, scx + sw * 0.07, my + sh * 0.1], outline=G, width=lw + 2)
    else:
        d.arc([scx - sw * 0.16, my - sh * 0.14, scx + sw * 0.16, my + sh * 0.1], 20, 160, fill=G, width=lw + 3)
    # glass glare
    d.polygon([(sx0 + sw * 0.06, sy0 + sh * 0.08), (sx0 + sw * 0.26, sy0 + sh * 0.08), (sx0 + sw * 0.12, sy0 + sh * 0.5), (sx0 + sw * 0.03, sy0 + sh * 0.5)], fill=(255, 255, 255, 40))
    # bottom panel: floppy slot, vents, power led
    d.rectangle([ox + w * 0.12, oy + h * 0.76, ox + w * 0.42, oy + h * 0.80], fill=(90, 80, 60))
    for i in range(5):
        xx = ox + w * (0.55 + i * 0.06)
        d.line([(xx, oy + h * 0.75), (xx, oy + h * 0.82)], fill=BEIGE_D, width=lw)
    d.ellipse([ox + w * 0.85, oy + h * 0.765, ox + w * 0.885, oy + h * 0.80], fill=(80, 255, 90) if int(t * 3) % 2 == 0 else (30, 120, 40))
    if sweat:
        for i, (px, py) in enumerate([(0.98, 0.18), (1.05, 0.36), (-0.02, 0.25)]):
            yy = oy + h * py + ((t * 60 + i * 20) % 30)
            xx = ox + w * px
            d.polygon([(xx, yy - w * 0.04), (xx - w * 0.025, yy + w * 0.01), (xx + w * 0.025, yy + w * 0.01)], fill=(120, 210, 255))
            d.ellipse([xx - w * 0.025, yy - w * 0.005, xx + w * 0.025, yy + w * 0.04], fill=(120, 210, 255), outline=(30, 90, 160))
    if tilt: L = L.rotate(tilt, resample=Image.BICUBIC)
    return L

def magnifier(size=300, angle=-40):
    S = int(size * 1.6); L = _L(S, S); d = ImageDraw.Draw(L)
    c = S / 2; R = size * 0.36; lw = max(4, int(size * 0.05))
    # handle
    a = math.radians(angle + 90)
    hx, hy = c + math.cos(a) * R * 0.95, c + math.sin(a) * R * 0.95
    hx2, hy2 = c + math.cos(a) * R * 2.1, c + math.sin(a) * R * 2.1
    d.line([(hx, hy), (hx2, hy2)], fill=(40, 20, 10), width=int(size * 0.16))
    d.line([(hx, hy), (hx2, hy2)], fill=(150, 80, 30), width=int(size * 0.11))
    d.ellipse([c - R - lw, c - R - lw, c + R + lw, c + R + lw], fill=(90, 90, 110))
    d.ellipse([c - R - lw * 0.5, c - R - lw * 0.5, c + R + lw * 0.5, c + R + lw * 0.5], fill=(210, 215, 230))
    d.ellipse([c - R, c - R, c + R, c + R], fill=(190, 235, 255, 70))
    d.arc([c - R * 0.75, c - R * 0.75, c + R * 0.75, c + R * 0.75], 190, 250, fill=(255, 255, 255), width=lw)
    return L

def notebook(w=360, t=0.0, lines=5):
    w = int(w); h = int(w * 1.2); L = _L(w * 1.2, h * 1.15); d = ImageDraw.Draw(L)
    ox, oy = w * 0.1, h * 0.06; lw = max(3, int(w * 0.014))
    d.rounded_rectangle([ox + 8, oy + 10, ox + w + 8, oy + h + 10], radius=w * 0.04, fill=(60, 20, 20, 120))
    d.rounded_rectangle([ox, oy, ox + w, oy + h], radius=w * 0.04, fill=(255, 252, 235), outline=(40, 40, 60), width=lw)
    d.rectangle([ox + w * 0.12, oy, ox + w * 0.15, oy + h], fill=(255, 120, 120))
    for i in range(lines):
        yy = oy + h * (0.2 + i * 0.14)
        frac = 1.0 if i < lines - 1 else (0.3 + 0.6 * (0.5 + 0.5 * math.sin(t * 9)))
        d.line([(ox + w * 0.22, yy), (ox + w * 0.22 + w * 0.66 * frac, yy)], fill=(60, 90, 200), width=lw + 1)
    for i in range(7):
        yy = oy + h * (0.08 + i * 0.13)
        d.ellipse([ox - w * 0.03, yy - w * 0.025, ox + w * 0.03, yy + w * 0.025], outline=(80, 80, 90), width=lw)
    # pencil
    px, py = ox + w * 0.86, oy + h * 0.12
    d.polygon([(px, py + h * 0.62), (px + w * 0.1, py + h * 0.66), (px + w * 0.32, py + h * 0.06), (px + w * 0.22, py + h * 0.02)], fill=(255, 205, 40), outline=(90, 60, 0))
    d.polygon([(px, py + h * 0.62), (px + w * 0.1, py + h * 0.66), (px + w * 0.04, py + h * 0.74)], fill=(250, 225, 190), outline=(90, 60, 0))
    return L

def browser(w=520, t=0.0, title='網頁'):
    w = int(w); h = int(w * 0.74); L = _L(w * 1.08, h * 1.1); d = ImageDraw.Draw(L)
    ox, oy = w * 0.03, h * 0.03; lw = max(3, int(w * 0.01))
    d.rounded_rectangle([ox + 10, oy + 12, ox + w + 10, oy + h + 12], radius=w * 0.03, fill=(20, 0, 40, 130))
    d.rounded_rectangle([ox, oy, ox + w, oy + h], radius=w * 0.03, fill=(250, 250, 255), outline=(40, 30, 70), width=lw)
    d.rounded_rectangle([ox, oy, ox + w, oy + h * 0.16], radius=w * 0.03, fill=(70, 90, 220))
    d.rectangle([ox, oy + h * 0.1, ox + w, oy + h * 0.16], fill=(70, 90, 220))
    for i, c in enumerate([(255, 90, 90), (255, 210, 60), (90, 220, 110)]):
        xx = ox + w * (0.04 + i * 0.045)
        d.ellipse([xx, oy + h * 0.045, xx + w * 0.03, oy + h * 0.045 + w * 0.03], fill=c)
    d.rounded_rectangle([ox + w * 0.2, oy + h * 0.035, ox + w * 0.95, oy + h * 0.125], radius=w * 0.02, fill=(255, 255, 255))
    pass  # address bar left blank on purpose (no URL that could be a real site)
    # content blocks scrolling
    sc = (t * 80) % (h * 0.2)
    for i in range(6):
        yy = oy + h * 0.22 + i * h * 0.16 - sc
        if yy < oy + h * 0.18 or yy > oy + h * 0.95: continue
        d.rounded_rectangle([ox + w * 0.05, yy, ox + w * 0.32, yy + h * 0.11], radius=6, fill=(255, 190, 80))
        d.line([(ox + w * 0.37, yy + h * 0.03), (ox + w * 0.92, yy + h * 0.03)], fill=(120, 120, 150), width=lw + 2)
        d.line([(ox + w * 0.37, yy + h * 0.08), (ox + w * 0.8, yy + h * 0.08)], fill=(170, 170, 190), width=lw + 2)
    return L

def bed_scene(w=600, t=0.0):
    """A person flopped face-down on a bed, with floating Zzz."""
    w = int(w); h = int(w * 0.8); L = _L(w, h); d = ImageDraw.Draw(L)
    lw = max(3, int(w * 0.008))
    # headboard
    d.rounded_rectangle([w * 0.04, h * 0.18, w * 0.16, h * 0.72], radius=w * 0.03, fill=(150, 80, 40), outline=(60, 30, 10), width=lw)
    d.rounded_rectangle([w * 0.86, h * 0.34, w * 0.96, h * 0.72], radius=w * 0.03, fill=(150, 80, 40), outline=(60, 30, 10), width=lw)
    # mattress
    d.rounded_rectangle([w * 0.06, h * 0.56, w * 0.95, h * 0.80], radius=w * 0.03, fill=(255, 250, 240), outline=(90, 70, 60), width=lw)
    # blanket
    d.rounded_rectangle([w * 0.30, h * 0.50, w * 0.95, h * 0.80], radius=w * 0.03, fill=(90, 140, 240), outline=(30, 50, 120), width=lw)
    for i in range(4):
        xx = w * (0.40 + i * 0.14)
        d.line([(xx, h * 0.53), (xx - w * 0.03, h * 0.78)], fill=(140, 180, 255), width=lw + 1)
    # pillow
    d.rounded_rectangle([w * 0.10, h * 0.47, w * 0.36, h * 0.60], radius=w * 0.04, fill=(255, 255, 255), outline=(150, 140, 140), width=lw)
    # legs/feet sticking out at right
    d.ellipse([w * 0.90, h * 0.46, w * 0.97, h * 0.56], fill=(255, 215, 180), outline=(120, 70, 40), width=lw)
    # body under blanket bump
    # head on pillow, face turned to side, asleep
    hx, hy = w * 0.25, h * 0.47
    br = math.sin(t * 2.2) * h * 0.006
    d.ellipse([hx - w * 0.085, hy - w * 0.08 + br, hx + w * 0.085, hy + w * 0.075 + br], fill=(255, 215, 180), outline=(120, 70, 40), width=lw)
    # hair
    d.pieslice([hx - w * 0.09, hy - w * 0.10 + br, hx + w * 0.09, hy + w * 0.05 + br], 180, 360, fill=(50, 35, 30))
    d.arc([hx - w * 0.05, hy + w * 0.0 + br, hx - w * 0.005, hy + w * 0.035 + br], 200, 340, fill=(60, 40, 30), width=lw)
    d.arc([hx + w * 0.01, hy + w * 0.0 + br, hx + w * 0.055, hy + w * 0.035 + br], 200, 340, fill=(60, 40, 30), width=lw)
    d.ellipse([hx - w * 0.02, hy + w * 0.04 + br, hx + w * 0.02, hy + w * 0.06 + br], fill=(230, 110, 110))
    # arm hanging off the bed
    d.line([(w * 0.36, h * 0.60), (w * 0.40, h * 0.86)], fill=(255, 215, 180), width=int(w * 0.035))
    d.ellipse([w * 0.38, h * 0.84, w * 0.425, h * 0.89], fill=(255, 215, 180), outline=(120, 70, 40), width=lw)
    # bed legs
    d.rectangle([w * 0.08, h * 0.80, w * 0.12, h * 0.92], fill=(120, 60, 30))
    d.rectangle([w * 0.88, h * 0.80, w * 0.92, h * 0.92], fill=(120, 60, 30))
    # Zzz
    for i, s in enumerate([0.05, 0.065, 0.08]):
        ph = (t * 0.6 + i * 0.33) % 1.0
        zx = hx + w * 0.08 + i * w * 0.05 + ph * w * 0.03
        zy = hy - w * 0.10 - ph * h * 0.22
        a = int(255 * (1 - ph))
        d.text((zx, zy), 'Z', font=font(int(w * s * 1.3)), fill=(255, 255, 255, a), anchor='mm', stroke_width=lw, stroke_fill=(40, 40, 120, a))
    return L

def spiderweb(im, cx, cy, R, spokes=12, rings=6, color=(255, 255, 255), alpha=200, rot=0.0, width=3):
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(spokes):
        a = rot + i * 2 * math.pi / spokes
        d.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=color + (alpha,), width=width)
    for k in range(1, rings + 1):
        rr = R * k / rings
        pts = []
        for i in range(spokes):
            a0 = rot + i * 2 * math.pi / spokes; a1 = rot + (i + 1) * 2 * math.pi / spokes
            sag = 0.90
            pts.append((cx + rr * math.cos(a0), cy + rr * math.sin(a0)))
            am = (a0 + a1) / 2
            pts.append((cx + rr * sag * math.cos(am), cy + rr * sag * math.sin(am)))
        d.line(pts + [pts[0]], fill=color + (alpha,), width=width)
    im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))
