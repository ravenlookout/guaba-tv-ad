# v2 soundtrack: cheap electronic-keyboard night-market dance beat (original, synthesized),
# drum/cymbal hit on every rhyme, canned laugh after 笑哈哈, music cut dead after the last echo.
import numpy as np, json, subprocess, wave
SR = 48000
TL = json.load(open('v2/audio/timeline_v2.json'))
DUR = TL['duration']; N = int(DUR * SR); CUT = TL['music_cut']
rng = np.random.default_rng(11)
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def save(f, a):
    a = np.clip(a, -1, 1)
    with wave.open(f, 'wb') as w:
        w.setnchannels(a.shape[1] if a.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)
def place(buf, y, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    if i < 0: y = y[-i:]; i = 0
    j = min(len(buf), i + len(y))
    if j > i: buf[i:j] += y[:j - i] * g
def env(n, a=0.004, d=0.2, sus=0.0, rel=0.03):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * (sus + (1 - sus) * np.exp(-np.maximum(t - a, 0) / d))
    r = int(rel * SR)
    if r > 0 and n > r: e[-r:] *= np.linspace(1, 0, r)
    return e
def organ(freq, dur, g=1.0):
    """cheesy electronic organ: stacked square/sine harmonics"""
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * freq * t
    y = np.sign(np.sin(ph)) * 0.35 + np.sin(ph) * 0.5 + 0.25 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.1 * np.sign(np.sin(4 * ph))
    y *= 1 + 0.04 * np.sin(2 * np.pi * 5.5 * t)
    return y * env(n, 0.006, 0.5, 0.55, 0.04) * g
def brass(freq, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * freq * (t + 0.002 * np.sin(2 * np.pi * 6 * t))
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    return (saw * 0.6 + 0.3 * np.sin(ph)) * env(n, 0.02, 0.3, 0.6, 0.05)
def kick(dur=0.28):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 48 + 130 * np.exp(-t * 32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
def snare(dur=0.2):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(6) / 6, 'same')
    return (x * 0.6 + 0.45 * np.sin(2 * np.pi * 185 * t)) * np.exp(-t * 20)
def hat(dur=0.05, op=False):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.diff(rng.standard_normal(n), prepend=0)
    return x * np.exp(-t * (16 if op else 75))
def clap(dur=0.22):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(4) / 4, 'same')
    e = np.exp(-t * 16) + 0.6 * np.exp(-np.maximum(t - 0.012, 0) * 60) * (t > 0.012) + 0.5 * np.exp(-np.maximum(t - 0.024, 0) * 60) * (t > 0.024)
    return x * e
def crash(dur=1.1):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.diff(rng.standard_normal(n), prepend=0)
    ring = sum(np.sin(2 * np.pi * f * t) for f in (3100, 4700, 5900, 7300)) * 0.08
    return (x * 0.5 + ring) * np.exp(-t * 3.2)
def tom(f0=160, dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.5 * np.exp(-t * 20))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)

BPM = 132; beat = 60 / BPM; step = beat / 4   # sixteenth notes
music = np.zeros(N)
# Am - F - C - G, night-market keyboard
prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
bass_pat = [0, None, 0, 12, None, 0, 12, None, 0, None, 0, 12, None, 7, 12, 10]
mel = [69, 72, 76, 72, 69, None, 72, 76, 77, 76, 72, None, 69, 67, 69, None,
       65, 69, 72, 69, 65, None, 69, 72, 74, 72, 69, None, 65, 64, 65, None,
       67, 72, 76, 79, 76, 72, 76, None, 79, 76, 72, 76, 74, 72, 71, None,
       67, 71, 74, 79, 74, 71, 74, None, 76, 74, 71, 67, 69, 71, 74, None]
s = 0
while s * step < CUT:
    at = s * step
    bar = (s // 16) % 4; root, chord = prog[bar]
    b = bass_pat[s % 16]
    if b is not None:
        n = int(step * 0.9 * SR); t = np.arange(n) / SR
        f = midi(root - 12 + b)
        y = (2 * ((f * t) % 1) - 1) * 0.6 + 0.4 * np.sin(2 * np.pi * f * t)
        place(music, y * env(n, 0.004, 0.12, 0.3), at, 0.22)
    if s % 4 == 0:
        place(music, kick(), at, 0.75)
    if s % 8 == 4:
        place(music, snare(), at, 0.42); place(music, clap(), at, 0.3)
    if s % 2 == 0 or s % 4 == 3:
        place(music, hat(0.05, op=(s % 8 == 6)), at, 0.10)
    if s % 4 == 2:  # offbeat organ chord stab
        for c in chord:
            place(music, organ(midi(c), step * 1.6), at, 0.055)
    m = mel[s % 32]
    if m is not None:
        place(music, organ(midi(m + 12), step * 1.8), at, 0.07)
    s += 1

# ---------------- voice ----------------
voice = load('v2/audio/voice_track.wav'); echo = load('v2/audio/echo_track.wav')
def fit(a):
    if len(a) < N: a = np.concatenate([a, np.zeros(N - len(a))])
    return a[:N]
voice = fit(voice); echo = fit(echo)
vt = voice + echo
vt *= 0.86 / max(1e-6, np.abs(vt).max())

# ---------------- sfx ----------------
sfx = np.zeros(N)
C = TL['clips']
def wstart(k, idx=0): return C[k]['words'][idx]['start']
rhymes = []
# rhyme words: last syllable of each line
def last_word(k): return C[k]['words'][-1]
for L in TL['lines']:
    rhymes.append(last_word(L['clips'][-1])['start'])
for i, rt in enumerate(rhymes):
    place(sfx, crash(1.0 if i < 4 else 1.4), rt, 0.42)
    place(sfx, tom(120, 0.35), rt, 0.5)
    place(sfx, kick(0.3), rt, 0.5)
# canned laugh after 笑哈哈 (and its echo): synthesized "ha-ha-ha" bursts, pitched up, band-limited
def laugh(n_ha=5):
    out = np.zeros(int((n_ha * 0.17 + 0.3) * SR))
    for i in range(n_ha):
        d = 0.12; n = int(d * SR); t = np.arange(n) / SR
        f0 = 330 * (1 - 0.25 * i / n_ha) * (1 - 0.3 * t / d)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        src = sum(np.sin(k * ph) / k for k in range(1, 9))
        # formant-ish: crude filtering by emphasizing via modulation
        wob = 0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)
        y = src * wob * np.sin(np.pi * t / d) ** 1.5
        o = int(i * 0.17 * SR); out[o:o + n] += y * (1 - 0.08 * i)
    # tinny band limit
    out = out - np.convolve(out, np.ones(40) / 40, 'same')
    return out / np.abs(out).max()
L1 = TL['lines'][0]
place(sfx, laugh(6), L1['echo'] + 0.42, 0.34)
# whoosh/zip on hard cuts between scenes
def zip_(dur=0.25, up=True):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 300 * (6 ** (t / dur)) if up else 1800 * (0.15 ** (t / dur))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 2
for L in TL['lines'][1:]:
    place(sfx, zip_(0.22, True), L['start'] - 0.1, 0.22)
def thud(dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 30)) / SR) + 0.3 * rng.standard_normal(n) * np.exp(-t * 60)) * np.exp(-t * 12)
def pop(dur=0.1):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 800 * np.exp(-t * 22) + 250
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
def boing(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 280 + 480 * np.exp(-t * 8) * np.sin(2 * np.pi * 9 * t) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
def ding(dur=0.6, f=1760):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t)) * np.exp(-t * 6)
EV = {}
# scene 2: papers thrown (three paper thwacks) then table ding
L2 = TL['lines'][1]
t_throw = wstart('L2c', 1) - 0.05
for i in range(3):
    n = int(0.08 * SR); x = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 50)
    place(sfx, x, t_throw + i * 0.11, 0.18)
t_table = C['L2c']['start'] + C['L2c']['dur'] - 0.05
place(sfx, ding(0.5, 2093), t_table, 0.22); EV['table'] = round(t_table, 3)
# scene 3: arrow stamp on 都是它
t_stamp = wstart('L3d', 0)
place(sfx, thud(), t_stamp, 0.6); EV['stamp'] = round(t_stamp, 3)
# scene 4: pops as bots multiply, boing for crow
t_mult = wstart('L4b', 2)
for i in range(12):
    place(sfx, pop(), t_mult + i * 0.06, 0.22)
t_crow = last_word('L4b')['start'] + 0.25
place(sfx, boing(), t_crow, 0.4); EV['crow'] = round(t_crow, 3)
EV['mult'] = round(t_mult, 3); EV['throw'] = round(t_throw, 3)
EV['rhymes'] = [round(r, 3) for r in rhymes]

# ---------------- ducking ----------------
envv = np.abs(vt)
win = int(0.03 * SR)
envv = np.convolve(envv, np.ones(win) / win, mode='same')
active = envv > 0.02
g = 1.0; duck = np.ones(N)
att = np.exp(-1 / (0.02 * SR)); rel = np.exp(-1 / (0.22 * SR))
for i in range(N):
    tg = 0.34 if active[i] else 1.0
    g = (att * g + (1 - att) * tg) if tg < g else (rel * g + (1 - rel) * tg)
    duck[i] = g
# dead cut
gate = np.ones(N); ci = int(CUT * SR); fd = int(0.012 * SR)
gate[ci - fd:ci] = np.linspace(1, 0, fd); gate[ci:] = 0
music_d = music * duck * gate
sfx_d = sfx * gate * (0.65 + 0.35 * duck)
mix = vt * 1.0 + music_d * 0.85 + sfx_d
peak = np.abs(mix).max()
mix = mix / peak * 0.9
mix = np.tanh(mix * 1.15) / np.tanh(1.15) * 0.95
# enforce silence after cut (voice/echo already ended before cut)
mix[ci + int(0.02 * SR):] = 0.0
st = np.stack([mix, mix], 1)
save('v2/audio/mix_v2.wav', st)
json.dump(EV, open('v2/audio/sfx_events_v2.json', 'w'), indent=1)
print('peak', round(float(np.abs(mix).max()), 3), EV, 'cut', CUT, 'dur', DUR)
