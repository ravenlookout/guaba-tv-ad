# Render all v2 frames to v2/frames/f%05d.png (v1 frames/ untouched).
import sys, os
sys.path.insert(0, 'src')
from multiprocessing import Pool
from v2_scenes import render_frame, DURATION, FPS
NF = int(round(DURATION * FPS))
def job(i):
    p = f'v2/frames/f{i:05d}.png'
    render_frame(i / FPS).save(p)
    return i
if __name__ == '__main__':
    os.makedirs('v2/frames', exist_ok=True)
    with Pool(7) as p:
        for n, _ in enumerate(p.imap_unordered(job, range(NF), chunksize=4)):
            if n % 100 == 0: print(n, flush=True)
    print('done', NF)
