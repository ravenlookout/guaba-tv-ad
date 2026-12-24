# v2 voice: trim each clip, map word timings, apply loud/overdriven announcer FX,
# assemble the call-and-response track with audio-only echoes of each line's last two characters.
import subprocess, numpy as np, json, wave
SR = 48000
T = 'v2/audio/takes/'
CLIPS = {  # key: (file, speaker)
 'L1a': (T + 'L1a_zh-TW-YunJheNeural.mp3', 'M'),
 'L1b': (T + 'L1b_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L2a': (T + 'L2a_zh-TW-YunJheNeural.mp3', 'M'),
 'L2b': (T + 'L2b_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L2c': (T + 'L2c_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L3a': (T + 'L3a_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L3b': (T + 'L3b_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L3c': (T + 'L3c_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L3d': (T + 'L3d_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L4a': ('v2/audio/takes_old6/L4a_reuse_別人養一隻.mp3', 'M'),
 'L4b': (T + 'L4b_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L5a': (T + 'L5a_zh-TW-HsiaoChenNeural.mp3', 'F'),
 'L5b': (T + 'L5b_zh-TW-HsiaoChenNeural.mp3', 'F'),
}
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def save(f, a):
    a = np.clip(a, -1, 1)
    with wave.open(f, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
def segments(a, max_pause=0.12, thr_db=-38):
    hop = int(0.005 * SR); n = len(a) // hop
    rms = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms / rms.max()); voiced = db > thr_db
    idx = np.where(voiced)[0]; start = max(idx[0] - 4, 0); end = min(idx[-1] + 6, n)
    segs = []; i = start
    while i < end:
        j = i; v = voiced[i]
        while j < end and voiced[j] == v: j += 1
        keep = (j - i) if v else min(j - i, int(max_pause * SR) / hop)
        segs.append((i, i + keep)); i = j
    return start, segs, hop
trimmed = {}
for k, (f, spk) in CLIPS.items():
    a = load(f); start, segs, hop = segments(a)
    y = np.concatenate([a[int(s*hop):int(e*hop)] for s, e in segs])
    fd = int(0.006 * SR); y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd)
    def m(t):
        pos = t * SR / hop; o = 0
        for s, e in segs:
            if pos < s: return o * hop / SR
            if pos <= e: return (o + pos - s) * hop / SR
            o += e - s
        return o * hop / SR
    words = [l.split('\t') for l in open(f[:-4] + '.words.txt').read().strip().split('\n')]
    wl = [{'w': w, 'start': round(m(float(s)), 3), 'end': round(m(float(s) + float(d)), 3)} for s, d, w in words]
    trimmed[k] = {'y': y, 'dur': len(y) / SR, 'words': wl, 'spk': spk, 'src': f}
    print(k, spk, round(len(y) / SR, 3), ' '.join(f"{x['w']}@{x['start']}-{x['end']}" for x in wl))

# announcer FX: louder, slight overdrive, presence; echo added later per phrase ending
def fx(y):
    save('v2/audio/_tmp.wav', y / max(1e-6, np.abs(y).max()) * 0.8)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'v2/audio/_tmp.wav', '-af',
        'highpass=f=100,acompressor=threshold=-22dB:ratio=5:attack=3:release=80:makeup=5,'
        'equalizer=f=3000:t=q:w=1.1:g=4,volume=6dB,asoftclip=type=tanh:threshold=0.7:output=0.9',
        '-ar', str(SR), '-ac', '1', 'v2/audio/_tmpfx.wav'], check=True)
    return load('v2/audio/_tmpfx.wav')
for k in trimmed:
    trimmed[k]['fx'] = fx(trimmed[k]['y'])

# ---------------- timeline ----------------
GAP = 0.07
lines = {'L1': ['L1a', 'L1b'], 'L2': ['L2a', 'L2b', 'L2c'], 'L3': ['L3a', 'L3b', 'L3c', 'L3d'],
         'L4': ['L4a', 'L4b'], 'L5': ['L5a', 'L5b']}
ECHO_GAP = 0.10; ECHO_TAIL = 0.55
tl = {'clips': {}, 'lines': []}
t = 0.15
for li, (lk, ks) in enumerate(lines.items()):
    lstart = t if li == 0 else t
    scene_start = 0.0 if li == 0 else t - 0.12
    for k in ks:
        d = trimmed[k]
        tl['clips'][k] = {'start': round(t, 3), 'dur': round(d['dur'], 3), 'spk': d['spk'],
                          'words': [{'w': w['w'], 'start': round(t + w['start'], 3), 'end': round(t + w['end'], 3)} for w in d['words']]}
        t += d['dur'] + GAP
    t -= GAP
    line_end = t
    echo_start = line_end + ECHO_GAP
    tl['lines'].append({'k': lk, 'clips': ks, 'start': round(scene_start, 3), 'voice': round(lstart, 3),
                        'voice_end': round(line_end, 3), 'echo': round(echo_start, 3)})
    t = echo_start + ECHO_TAIL + 0.12
# scene ends
for i, L in enumerate(tl['lines']):
    L['end'] = tl['lines'][i + 1]['start'] if i + 1 < len(tl['lines']) else None
last = tl['lines'][-1]
music_cut = round(last['echo'] + ECHO_TAIL + 0.05, 3)
DUR = round(music_cut + 1.35, 3)
last['end'] = DUR
tl['music_cut'] = music_cut; tl['duration'] = DUR
print(json.dumps({k: v for k, v in tl.items() if k != 'clips'}, ensure_ascii=False))

N = int(DUR * SR)
voice = np.zeros(N); echo = np.zeros(N)
def place(buf, y, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(y))
    if j > i: buf[i:j] += y[:j - i] * g
for k, c in tl['clips'].items():
    place(voice, trimmed[k]['fx'], c['start'])

def tail_of(k, nchars=2):
    """audio of the last two characters: from the start of the word that contains them"""
    d = trimmed[k]; wl = d['words']
    txt = ''.join(w['w'] for w in wl)
    need = nchars; idx = len(wl) - 1; cnt = 0
    while idx >= 0 and cnt < need:
        cnt += len(wl[idx]['w']); idx -= 1
    w = wl[idx + 1]
    # if the word holds more than nchars chars, take proportional part
    extra = cnt - need
    st = w['start'] + (w['end'] - w['start']) * (extra / max(1, len(w['w'])))
    return d['fx'][int(max(0, st - 0.02) * SR):], txt[-nchars:]
echo_info = {}
for L in tl['lines']:
    k = L['clips'][-1]
    tail, chars = tail_of(k)
    tail = tail.copy(); fd = int(0.01 * SR)
    if len(tail) > fd: tail[-fd:] *= np.linspace(1, 0, fd)
    e = np.zeros(len(tail) + int(0.6 * SR)); e[:len(tail)] += tail
    for rep, (dl, g) in enumerate([(0.17, 0.55), (0.34, 0.32), (0.51, 0.18)]):
        o = int(dl * SR); e[o:o + len(tail)] += tail * g
    place(echo, e, L['echo'], 0.85)
    echo_info[L['k']] = {'chars': chars, 'at': L['echo'], 'tail_dur': round(len(tail) / SR, 3)}
    L['echo_chars'] = chars
print(echo_info)
# phrase-end echo on the last two characters of every clip (heavy echo)
for k, c in tl['clips'].items():
    tail, chars = tail_of(k)
    # find where the tail sits in the timeline
    d = trimmed[k]
    off = d['dur'] - len(tail) / SR
    for dl, g in [(0.16, 0.38), (0.32, 0.2)]:
        place(echo, tail, c['start'] + off + dl, g)
save('v2/audio/voice_track.wav', voice)
save('v2/audio/echo_track.wav', echo)
json.dump({'clips': tl['clips'], 'lines': tl['lines'], 'music_cut': music_cut, 'duration': DUR, 'echoes': echo_info},
          open('v2/audio/timeline_v2.json', 'w'), ensure_ascii=False, indent=1)
print('duration', DUR, 'music_cut', music_cut)
