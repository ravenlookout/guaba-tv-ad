# v2 scenes for the revised five-line script. render_frame(t) -> RGB image.
import math, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from gfx import *
from props import *
from v2_gfx import *

TL = json.load(open(__file__.rsplit('/', 1)[0] + '/../v2/audio/timeline_v2.json'))
EV = json.load(open(__file__.rsplit('/', 1)[0] + '/../v2/audio/sfx_events_v2.json'))
LINES = TL['lines']; CL = TL['clips']; DURATION = TL['duration']; CUT = TL['music_cut']
FPS = 30
BEAT = 60 / 132

SCRIPT = {
 'L1': '瓜霸瓜霸頂呱呱！阿公阿嬤笑哈哈！',
 'L2': '不用問你爸，不用問你媽，資料丟給它！',
 'L3': '做筆記，去開會，刷網頁，都是它！',
 'L4': '別人養一隻，你能養一打！',
 'L5': '家有瓜霸，公司稱霸！',
}

def line_at(t):
    for i, L in enumerate(LINES):
        if L['start'] <= t < L['end'] or i == len(LINES) - 1:
            return i, L
    return 0, LINES[0]
def ws(k, i=0): return CL[k]['words'][i]['start']
def cs(k): return CL[k]['start']
def ce(k): return CL[k]['start'] + CL[k]['dur']

# halos cached
_hc = {}
def H_(key, spr, px=12):
    if key not in _hc: _hc[key] = halo(spr, px, seed=abs(hash(key)) % 1000)
    return _hc[key]

def blank_melon(size=420):
    """crowned watermelon staring blankly: straight mouth, no smile."""
    L = watermelon(size, arms='down').copy(); d = ImageDraw.Draw(L)
    S = size; CW = L.width; cx, cy = CW / 2, CW / 2 + S * 0.02; R = S * 0.36
    lw = max(3, int(S * 0.018))
    my = cy + R * 0.36
    d.ellipse([cx - R * 0.38, my - R * 0.32, cx + R * 0.38, my + R * 0.28], fill=(70, 180, 70))
    d.line([(cx - R * 0.26, my), (cx + R * 0.26, my)], fill=(60, 5, 15), width=lw * 2)
    return L

def sad_melon(size=380):
    """v1 watermelon with a sad face drawn over: droopy brows, frown, tear."""
    L = watermelon(size, arms='down').copy(); d = ImageDraw.Draw(L)
    S = size; CW = L.width; cx, cy = CW / 2, CW / 2 + S * 0.02; R = S * 0.36
    lw = max(3, int(S * 0.018))
    my = cy + R * 0.36
    # cover smile with rind colour then frown
    d.ellipse([cx - R * 0.36, my - R * 0.32, cx + R * 0.36, my + R * 0.26], fill=(70, 180, 70))
    d.arc([cx - R * 0.30, my - R * 0.05, cx + R * 0.30, my + R * 0.40], 200, 340, fill=(60, 5, 15), width=lw * 2)
    ey0 = cy - R * 0.12
    for sgn in (-1, 1):
        x = cx + sgn * R * 0.36
        d.line([(x - sgn * R * 0.24, ey0 - R * 0.42), (x + sgn * R * 0.2, ey0 - R * 0.30)], fill=(20, 60, 25), width=lw * 2)
    tx, ty = cx + R * 0.50, ey0 + R * 0.30
    d.polygon([(tx, ty - R * 0.16), (tx - R * 0.08, ty + R * 0.04), (tx + R * 0.08, ty + R * 0.04)], fill=(90, 180, 255))
    d.ellipse([tx - R * 0.08, ty - R * 0.02, tx + R * 0.08, ty + R * 0.14], fill=(90, 180, 255), outline=(20, 60, 140), width=lw)
    return L

def HD_(key, spr, px=10):
    return halo(spr, px, seed=sum(map(ord, key)) % 1000)

def beat_bounce(t, amp=10):
    ph = (t % BEAT) / BEAT
    return -amp * math.exp(-ph * 5) * math.cos(ph * 6)

def pop_in(dt, dur=0.18):
    if dt < 0: return 0.0
    return ease_back(dt / dur, 2.2) if dt < dur else 1.0

def caption(im, pieces, cx, cy, size, t, shift=0.0, bounce=True):
    """pieces: [(text, appear_time)]. Laid out as one line; each pops in at its time; bounces on beats."""
    sprs = [wordart(p[0], size, shift) for p in pieces]
    total = sum(s.width for s in sprs)
    # keep inside frame
    maxw = W - 70
    k = min(1.0, maxw / total)
    x = cx - total * k / 2
    by = beat_bounce(t, 9) if bounce else 0
    for (txt, ta), s in zip(pieces, sprs):
        sc = pop_in(t - ta)
        if sc > 0:
            extra = math.sin(clamp((t - ta) / 0.25) * math.pi) * -22 if 0 <= t - ta < 0.25 else 0
            paste_center(im, s, x + s.width * k / 2, cy + by + extra, scale=sc * k, rot=0)
        x += s.width * k

def deco(im, t, seed=0, n_stars=4, n_coins=3, n_roses=2):
    rng = np.random.default_rng(seed)
    for i in range(n_roses):
        x = 70 + i * (W - 140); y = 880 if i % 2 == 0 else 90
        paste_center(im, rose(120, (230, 20, 60) if i % 2 == 0 else (255, 60, 160)), x, y + 6 * math.sin(t * 2 + i), rot=8 * math.sin(t * 1.5 + i))
    for i in range(n_stars):
        x = 110 + (i * 331) % (W - 200); y = 80 + (i * 197) % 300
        paste_center(im, star5(70 + 20 * (i % 3)), x, y, rot=t * (1.5 + 0.4 * i) * (1 if i % 2 else -1))
    for i in range(n_coins):
        x = 180 + (i * 421) % (W - 300); y = 120 + (i * 113) % 200
        paste_center(im, coin(70, t * 4 + i), x, y + 20 * math.sin(t * 3 + i))

def marquee_dots(im, t):
    d = ImageDraw.Draw(im)
    cols = [(255, 255, 0), (255, 0, 200), (0, 255, 255), (255, 120, 0)]
    pts = []
    for x in range(16, W, 40): pts.append((x, 14)); pts.append((x, H - 14))
    for y in range(14, H, 40): pts.append((14, y)); pts.append((W - 14, y))
    for i, (x, y) in enumerate(pts):
        c = cols[(i + int(t * 6)) % 4]
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=c, outline=(255, 255, 255))

def crash_zoom(im, p, amount=0.45, cx=W / 2, cy=H / 2):
    """sudden zoom that settles: p 0..1"""
    if p >= 1 or p < 0: return im
    z = 1 + amount * (1 - p) ** 2
    w, h = int(W / z), int(H / z)
    x0 = int(clamp(cx - w / 2, 0, W - w)); y0 = int(clamp(cy - h / 2, 0, H - h))
    return im.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BICUBIC)

# ---------------- scene 1 ----------------
def scene1(t, L):
    im = neon_bg(t, 0.10, 0.0)
    deco(im, t, 1)
    lt = t - L['start']
    laugh = 0.0  # straight-faced delivery: the canned laugh is audio only
    # watermelon centre, straight-faced-ish but smiling; hops on beats
    hop = beat_bounce(t, 16)
    ms = ease_back(lt / 0.3, 2.5) if lt < 0.3 else 1
    paste_center(im, H_('melon_cheer', watermelon(470, arms='cheer', tilt=0), 14), 640, 470 + hop, scale=ms * (1.0 if lt > 0.3 else 1))
    # grandpa and grandma beside, badly scaled cut-outs (grandpa too big, grandma too small)
    g_in = pop_in(t - ws('L1b', 0) + 0.1, 0.2)
    paste_center(im, H_('gp_laugh' if laugh > 0.3 else 'gp', person('grandpa', 470, laugh=laugh), 12), 215, 600, scale=g_in, rot=-4)
    paste_center(im, H_('gm_laugh' if laugh > 0.3 else 'gm', person('grandma', 300, laugh=laugh), 12), 1075, 640, scale=pop_in(t - ws('L1b', 1) + 0.1, 0.2), rot=5)
    sh = t * 0.35
    caption(im, [('瓜霸瓜霸頂呱呱！', cs('L1a'))], 640, 130, 120, t, sh)
    caption(im, [('阿公阿嬤笑哈哈！', cs('L1b'))], 640, 850, 120, t, sh + 1.5)
    marquee_dots(im, t)
    im = crash_zoom(im, lt / 0.25, 0.6)
    return im

# ---------------- scene 2 ----------------
def scene2(t, L):
    im = neon_bg(t, 0.11, 0.3)
    deco(im, t, 2, n_roses=2, n_stars=3)
    lt = t - L['start']
    # dad and mum on the left, crossed out as each is named
    paste_center(im, H_('dad', person('dad', 330), 12), 170, 470, scale=pop_in(lt, 0.15), rot=-3)
    paste_center(im, H_('mum', person('mum', 250), 12), 330, 560, scale=pop_in(lt - 0.05, 0.15), rot=4)
    if t >= ws('L2a', 3) - 0.05:
        cross_out(im, 170, 450, 120, (t - ws('L2a', 3) + 0.05) / 0.25)
    if t >= ws('L2b', 3) - 0.05:
        cross_out(im, 330, 540, 100, (t - ws('L2b', 3) + 0.05) / 0.25)
    # CRT on the right
    t_tab = EV['table']
    face = 'happy'
    paste_center(im, H_('crt_happy', crt(430, face='happy', t=t), 12), 880, 480, scale=pop_in(lt, 0.2))
    # papers thrown at the CRT
    t_throw = EV['throw']
    if t_throw - 0.25 <= t < t_tab + 0.05:
        for i in range(4):
            p = clamp((t - (t_throw - 0.25) - i * 0.08) / 0.35)
            if p <= 0: continue
            x = lerp(380, 860, p); y = lerp(760, 470, p) - 160 * math.sin(p * math.pi)
            paste_center(im, paper_sheet(120, rot=p * 360 + i * 40), x, y, scale=1.0 - 0.3 * p)
    # neat finished table comes out of the CRT
    if t >= t_tab:
        p = clamp((t - t_tab) / 0.3)
        sc = ease_back(p, 2.0) if p < 1 else 1
        paste_center(im, H_('doc_table', document('table', 270), 10), lerp(880, 600, ease_out(p)), lerp(560, 540, p), scale=sc, rot=lerp(0, -4, p))
    sh = t * 0.35
    caption(im, [('不用問你爸，', cs('L2a')), ('不用問你媽，', cs('L2b'))], 640, 120, 96, t, sh)
    caption(im, [('資料丟給它！', cs('L2c'))], 640, 855, 120, t, sh + 1.0)
    marquee_dots(im, t)
    if t_tab <= t < t_tab + 0.22:
        im = crash_zoom(im, (t - t_tab) / 0.22, 0.5, 880, 560)
    return im

# ---------------- scene 3 ----------------
def scene3(t, L):
    t_meet = cs('L3b') - 0.04
    t_web = cs('L3c') - 0.04
    t_all = cs('L3d') - 0.02
    sh = t * 0.35
    if t < t_meet:
        im = neon_bg(t, 0.12, 0.55)
        deco(im, t, 3, n_roses=0, n_stars=4, n_coins=2)
        p = t - L['start']
        # CRT scribbling notes with a pencil arm
        paste_center(im, H_('crt_notes', crt(380, face='happy', t=t), 12), 400, 520, rot=-3)
        prog = clamp((t - cs('L3a')) / 0.4)
        paste_center(im, HD_('doc_notes', document('notes', 330, progress=prog), 10), 850, 520, rot=4)
        # pencil
        d = ImageDraw.Draw(im)
        px = 470 + 14 * math.sin(t * 30); py = 690 + 8 * math.cos(t * 37)
        d.polygon([(px, py), (px + 70, py - 90), (px + 88, py - 76), (px + 18, py + 14)], fill=(255, 210, 40), outline=(90, 60, 0))
        d.polygon([(px, py), (px + 8, py - 10), (px + 16, py - 3)], fill=(40, 30, 20))
        caption(im, [('做筆記，', cs('L3a'))], 640, 140, 140, t, sh)
        im = crash_zoom(im, p / 0.2, 0.6)
    elif t < t_web:
        im = neon_bg(t, 0.12, 0.7)
        deco(im, t, 4, n_roses=0, n_stars=3, n_coins=3)
        p = t - t_meet
        # meeting table with CRT in a necktie
        d = ImageDraw.Draw(im)
        d.ellipse([180, 640, 1100, 800], fill=(150, 90, 40), outline=(60, 30, 10), width=6)
        paste_center(im, H_('crt_meet', crt(360, face='happy', t=t), 12), 420, 480)
        paste_center(im, necktie(46), 420, 672)
        # little attendees: two small CRTs
        paste_center(im, H_('crt_small1', crt(170, face='happy', t=t, arms=False), 8), 880, 640)
        paste_center(im, H_('crt_small2', crt(170, face='sleepy', t=t, arms=False), 8), 1060, 640)
        prog = clamp((t - cs('L3b')) / 0.55)
        paste_center(im, HD_('doc_summary', document('summary', 280, progress=prog), 10), 905, 420, rot=-5)
        caption(im, [('去開會，', cs('L3b'))], 640, 140, 140, t, sh)
        im = crash_zoom(im, p / 0.18, 0.6, 500, 480)
    elif t < t_all:
        im = neon_bg(t, 0.12, 0.85)
        deco(im, t, 5, n_roses=0, n_stars=4, n_coins=2)
        p = t - t_web
        paste_center(im, H_('browser', browser(520, t=t * 2.2), 12), 420, 520, rot=3)
        prog = clamp((t - cs('L3c')) / 0.55)
        paste_center(im, HD_('doc_find', document('findings', 320, progress=prog), 10), 900, 520, rot=-4)
        caption(im, [('刷網頁，', cs('L3c'))], 640, 140, 140, t, sh)
        im = crash_zoom(im, p / 0.18, 0.6, 420, 520)
    else:
        im = neon_bg(t, 0.12, 0.15)
        deco(im, t, 6, n_roses=2, n_stars=5, n_coins=3)
        p = t - t_all
        paste_center(im, H_('crt_happy', crt(430, face='happy', t=t), 12), 560, 520)
        # big arrow stamps onto it
        sp = clamp(p / 0.16)
        asc = 3.2 - 2.2 * ease_out(sp) if sp < 1 else 1.0
        paste_center(im, arrow(420), 1010 - 120 * ease_out(sp), 520, scale=asc, rot=180)
        caption(im, [('都是它！', cs('L3d'))], 640, 150, 170, t, sh)
        if p > 0.16:
            im = crash_zoom(im, (p - 0.16) / 0.2, 0.35, 640, 520)
    # running caption of whole line at bottom
    full = wordart(SCRIPT['L3'], 64, sh + 2)
    k = min(1.0, (W - 80) / full.width)
    paste_center(im, full, 640, 860 + beat_bounce(t, 6), scale=k)
    marquee_dots(im, t)
    return im

# ---------------- scene 4 ----------------
def scene4(t, L):
    im = neon_bg(t, 0.1, 0.45)
    deco(im, t, 7, n_roses=2, n_stars=3, n_coins=2)
    lt = t - L['start']
    t_mult = cs('L4b') - 0.02
    sh = t * 0.35
    if t < t_mult:
        # one sad bot, alone
        paste_center(im, H_('melon_sad', sad_melon(380), 14), 640, 520, scale=pop_in(lt, 0.2))
    else:
        # exactly twelve bots: 4 x 3 grid, badly scaled cut-outs of mixed sizes
        spots = []
        sizes = [230, 170, 260, 190, 210, 150, 240, 180, 200, 250, 160, 220]
        for idx in range(12):
            a = -math.pi / 2 + idx * 2 * math.pi / 12
            spots.append((640 + 440 * math.cos(a), 470 + 200 * math.sin(a), int(sizes[idx] * 0.72)))
        for i, (x, y, sz) in enumerate(spots):
            ta = t_mult + i * 0.06
            sc = ease_back((t - ta) / 0.22, 2.6) if t > ta else 0
            key = f'melon12_{i}'
            paste_center(im, H_(key, watermelon(sz, arms='cheer' if i % 2 else 'wave', shades=(i % 3 == 0)), 9), x, y + math.sin(t * 6 + i) * 6, scale=sc, rot=(i * 37) % 20 - 10)
        tc = EV['crow']
        if t > tc:
            sc = ease_back((t - tc) / 0.3, 2.8)
            paste_center(im, H_('crow_pop', crow(250, wings='up'), 12), 640, 470 - 10 * math.sin(t * 6), scale=sc)
    caption(im, [('別人養一隻，', cs('L4a'))], 640, 120, 120, t, sh)
    caption(im, [('你能養一打！', cs('L4b'))], 640, 860, 130, t, sh + 1.2)
    marquee_dots(im, t)
    if t_mult <= t < t_mult + 0.2:
        im = crash_zoom(im, (t - t_mult) / 0.2, 0.5)
    return im

# ---------------- scene 5 ----------------
_glow_cache = {}
def glow_text(im, text, cx, cy, size, glow, shift=0.0, scale=1.0):
    spr = wordart(text, size, shift)
    if glow > 0:
        a = spr.getchannel('A')
        g = Image.new('RGBA', spr.size, (255, 255, 120, 0))
        g.putalpha(a.filter(ImageFilter.GaussianBlur(int(18 + 10 * glow))).point(lambda v: int(min(255, v * 1.6 * glow))))
        paste_center(im, g, cx, cy, scale * (1 + 0.08 * glow))
    paste_center(im, spr, cx, cy, scale * (1 + 0.06 * glow))

def headline(im, t, y, size, a_in, glow, shift):
    """家有瓜霸， / 公司稱霸！ as single WordArt lines, both 霸 lit together"""
    f = font(size)
    rows = [('家有瓜霸，', '家有', cs('L5a')), ('公司稱霸！', '公司', cs('L5b'))]
    for r, (line, pre, ta) in enumerate(rows):
        s_in = pop_in(t - ta + 0.03)
        if s_in <= 0: continue
        yy = y + r * size * 1.22 + beat_bounce(t, 8)
        spr = wordart(line, size, shift)
        k = min(1.0, (W - 120) / spr.width)
        if glow > 0:
            # locate the 霸 character inside the line
            stroke = max(5, int(size * 0.09)); depth = max(6, int(size * 0.13))
            l, tp, rr, b = f.getbbox(line, stroke_width=stroke)
            pad = stroke + depth + 16
            x_ch = (pad - l + f.getlength(pre)) * 1.28
            w_ch = f.getlength('霸') * 1.28
            x0 = int(x_ch - size * 0.12); x1 = int(x_ch + w_ch + size * 0.12)
            piece = spr.crop((max(0, x0), 0, min(spr.width, x1), spr.height))
            a = piece.getchannel('A')
            g = Image.new('RGBA', piece.size, (255, 255, 90, 0))
            g.putalpha(a.filter(ImageFilter.GaussianBlur(int(16 + 12 * glow))).point(lambda v: int(min(255, v * 2.0 * glow))))
            pcx = 640 - spr.width * k / 2 + (x0 + piece.width / 2) * k
            paste_center(im, g, pcx, yy, s_in * k * (1 + 0.25 * glow))
            bright = Image.new('RGBA', piece.size, (255, 255, 200, 0)); bright.putalpha(a.point(lambda v: int(v * 0.55 * glow)))
            paste_center(im, piece, pcx, yy, s_in * k * (1 + 0.1 * glow))
            paste_center(im, bright, pcx, yy, s_in * k * (1 + 0.1 * glow))
        paste_center(im, spr, 640, yy, s_in * k)

def scene5(t, L):
    im = neon_bg(t, 0.1, 0.08)
    deco(im, t, 8, n_roses=2, n_stars=5, n_coins=4)
    lt = t - L['start']
    sh = t * 0.35
    if t < CUT:
        # boss office: desk, skyscraper suggestion behind
        d = ImageDraw.Draw(im)
        for i, (x, w, h) in enumerate([(60, 150, 380), (230, 120, 300), (960, 130, 330), (1110, 140, 420)]):
            d.rectangle([x, 720 - h, x + w, 760], fill=(40, 30, 80), outline=(255, 220, 60), width=4)
            for wy in range(int(730 - h), 740, 36):
                for wx in range(x + 16, x + w - 20, 34):
                    d.rectangle([wx, wy, wx + 16, wy + 20], fill=(255, 240, 120) if (wx + wy) // 10 % 3 else (120, 220, 255))
        paste_center(im, desk(980), 640, 800)
        bob = math.sin(t * 4) * 6
        paste_center(im, cape(520), 640, 640 + bob)
        boss = H_('boss', watermelon(400, arms='hips', shades=True), 14)
        paste_center(im, boss, 640, 590 + bob, scale=pop_in(lt, 0.25))
        paste_center(im, crown(230), 640, 400 + bob, scale=pop_in(lt - 0.1, 0.25), rot=-6)
        paste_center(im, H_('crow_boss', crow(300, wings='flap' if int(t * 6) % 2 else 'up'), 12), 1010, 640, scale=pop_in(lt - 0.15, 0.25))
        # gold coins piled on desk
        for i in range(7):
            paste_center(im, coin(64, t * 3 + i * 0.7), 250 + i * 30, 700 - (i % 3) * 22)
        for i in range(5):
            paste_center(im, coin(64, t * 3 + i), 880 + i * 30, 705 - (i % 2) * 20)
        # both 霸 light up together on 稱霸
        tb = ws('L5b', 1)
        glow = 0.0
        if t >= tb:
            glow = clamp((t - tb) / 0.12) * (0.75 + 0.25 * math.sin((t - tb) * 10))
        headline(im, t, 130, 120, 1, glow, sh)
        # disclaimer
        plain_text(im, '粉絲自製，非官方廣告', (640, 915), 32, fill=(255, 255, 255), stroke=4, stroke_fill=(30, 0, 40))
    else:
        # dead silence: 阿公 and 阿嬤 stare blankly into the camera beside the crowned watermelon
        hold = t - CUT
        blink = 0.0
        b0 = 0.45
        if b0 <= hold <= b0 + 0.36:
            blink = math.sin((hold - b0) / 0.36 * math.pi)
        paste_center(im, cape(520), 640, 660)
        paste_center(im, H_('boss_stare', blank_melon(420), 14), 640, 610)
        paste_center(im, crown(240), 640, 405, rot=0)
        paste_center(im, H_('gp_stare', person('grandpa', 440, blink=blink, expr='blank'), 12), 230, 610, rot=-2)
        paste_center(im, H_('gm_stare', person('grandma', 400, blink=blink, expr='blank'), 12), 1050, 630, rot=2)
        headline(im, t, 130, 120, 1, 0.0, sh)
        plain_text(im, '粉絲自製，非官方廣告', (640, 915), 32, fill=(255, 255, 255), stroke=4, stroke_fill=(30, 0, 40))
    marquee_dots(im, t)
    if lt < 0.25:
        im = crash_zoom(im, lt / 0.25, 0.6)
    return im

RENDER = [scene1, scene2, scene3, scene4, scene5]

# ---------------- transitions ----------------
def page_flip(prev, nxt, p):
    """needless page flip: previous frame peels away to the left revealing next"""
    out = nxt.copy()
    w = int(W * (1 - p))
    if w > 2:
        piece = prev.crop((0, 0, w, H))
        # curl shading
        shade = Image.new('L', piece.size, 0); sd = ImageDraw.Draw(shade)
        cw = min(80, w)
        for i in range(cw):
            sd.line([(w - cw + i, 0), (w - cw + i, H)], fill=int(160 * (i / cw)))
        piece = Image.composite(Image.new('RGB', piece.size, (30, 30, 30)), piece, shade)
        out.paste(piece, (0, 0))
        # flipped back side
        bw = int(W * 0.25 * math.sin(p * math.pi))
        if bw > 2:
            back = prev.crop((0, 0, min(bw, W), H)).transpose(Image.FLIP_LEFT_RIGHT)
            back = Image.blend(back, Image.new('RGB', back.size, (240, 240, 230)), 0.55)
            out.paste(back, (w, 0))
    return out

def spiral(prev, nxt, p):
    """needless spiral wipe"""
    yy, xx = np.mgrid[0:H, 0:W]
    ang = (np.arctan2(yy - H / 2, xx - W / 2) + math.pi) / (2 * math.pi)
    rad = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / 800
    v = (ang * 0.6 + rad * 0.4)
    m = (v < p * 1.0).astype(np.uint8) * 255
    mask = Image.fromarray(m, 'L').filter(ImageFilter.GaussianBlur(3))
    return Image.composite(nxt, prev, mask)

TRANS = 0.22
def render_clean(t):
    i, L = line_at(t)
    return RENDER[i](t, L)

def render_frame(t):
    i, L = line_at(t)
    im = RENDER[i](t, L)
    if i > 0:
        lt = t - L['start']
        if 0 <= lt < TRANS:
            prev = RENDER[i - 1](L['start'] - 1 / FPS, LINES[i - 1])
            p = lt / TRANS
            im = page_flip(prev, im, p) if i % 2 == 1 else spiral(prev, im, p)
    im = vhs(im, int(round(t * FPS)), 1.0)
    return im
