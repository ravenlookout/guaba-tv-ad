# v2 voice takes for the revised 5-line script. Male zh-TW-YunJheNeural gets at most
# 4 tries per clip; after that the clip goes to zh-TW-HsiaoChenNeural.
import asyncio, edge_tts, os, json, sys
M, F = 'zh-TW-YunJheNeural', 'zh-TW-HsiaoChenNeural'
T = 'v2/audio/takes/'
CLIPS = [
 # key, planned voice, text, existing reusable file (or None)
 ('L1a', M, '瓜霸瓜霸頂呱呱！', None),
 ('L1b', F, '阿公阿嬤笑哈哈！', T + 'L1b_zh-TW-HsiaoChenNeural.mp3'),
 ('L2a', M, '不用問你爸，', T + 'L2a_zh-TW-YunJheNeural.mp3'),
 ('L2b', F, '不用問你媽，', T + 'L2b_zh-TW-HsiaoChenNeural.mp3'),
 ('L2c', M, '資料丟給它！', None),
 ('L3a', M, '做筆記，', None),
 ('L3b', F, '去開會，', None),
 ('L3c', M, '刷網頁，', None),
 ('L3d', F, '都是它！', None),
 ('L4a', M, '別人養一隻，', T + 'L5a_zh-TW-YunJheNeural.mp3'),
 ('L4b', F, '你能養一打！', None),
 ('L5a', M, '家有瓜霸，', None),
 ('L5b', F, '公司稱霸！', None),
 ('L5m', M, '家有瓜霸，公司稱霸！', None),
 ('L5f', F, '家有瓜霸，公司稱霸！', None),
]
RATE = '+15%'
log = json.load(open('v2/audio/takes_v2.json')) if os.path.exists('v2/audio/takes_v2.json') else {}
async def gen(text, voice, out):
    c = edge_tts.Communicate(text, voice, rate=RATE, boundary='WordBoundary')
    audio = b''; marks = []
    async for ch in c.stream():
        if ch['type'] == 'audio': audio += ch['data']
        elif ch['type'] == 'WordBoundary': marks.append((ch['offset'] / 1e7, ch['duration'] / 1e7, ch['text']))
    if len(audio) < 1000: raise RuntimeError('empty')
    open(out, 'wb').write(audio)
    open(out[:-4] + '.words.txt', 'w').write(''.join(f'{a:.3f}\t{b:.3f}\t{t}\n' for a, b, t in marks))
def have(p): return p and os.path.exists(p) and os.path.getsize(p) > 1000
async def main():
    only = sys.argv[1:]
    for k, voice, text, reuse in CLIPS:
        if only and k not in only: continue
        if reuse and have(reuse):
            log[k] = {'text': text, 'planned': voice, 'file': reuse, 'male_tries': 0, 'reused': True}
            print(k, text, 'reuse', reuse); continue
        used = None; tries = 0
        order = [M, F] if voice == M else [F]
        for v in order:
            out = T + f'{k}_{v}.mp3'
            if have(out): used = out; break
            for i in range(4):
                if v == M: tries += 1
                try:
                    await asyncio.wait_for(gen(text, v, out), 40); used = out; break
                except Exception as e:
                    print('fail', k, v, i + 1, type(e).__name__, str(e)[:80]); await asyncio.sleep(1.0)
            if used: break
        log[k] = {'text': text, 'planned': voice, 'file': used, 'male_tries': tries}
        print(k, text, used, 'male_tries', tries, flush=True)
    json.dump(log, open('v2/audio/takes_v2.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main())
