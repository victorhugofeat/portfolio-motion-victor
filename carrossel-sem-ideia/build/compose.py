"""Compõe os quadros: liquid glass (S+M) + frente (T) + cor + grão. Gera PNGs finais e MP4s."""
import cv2, numpy as np, sys, os, glob, subprocess
sys.path.insert(0, '/root/.claude/skills/synced/a8ca55a7-e3c3-488d-a6e4-bffe47ea385b_8c39e71f-7e79-4723-8141-6cd371a43123/liquid-glass-vhbom/scripts')
from lgsglass import compose as glass
src, out = sys.argv[1], sys.argv[2]; fps = 30
os.makedirs(out, exist_ok=True)
grain = cv2.imread(os.path.join(os.path.dirname(__file__), '..', 'assets', 'render', 'grain.png'), 0).astype(np.float32) / 255 - 0.5
rng = np.random.default_rng(1)

def grade(img, k=0):
    x = img.astype(np.float32) / 255
    x = x * x * (3 - 2 * x) * 0.35 + x * 0.65                 # contraste em S
    sh = np.array([0.030, 0.012, 0.022], np.float32)           # sombras puxadas pro violeta (BGR)
    x = x + sh * (1 - x) ** 3
    g = np.roll(grain, (int(rng.integers(0, 1440)), int(rng.integers(0, 1080))), (0, 1)) if k else grain
    x = x + g[..., None] * 0.085
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)

GLASS = {'anim_1': dict(refThickness=38, refDistance=0.032, refDispersion=3, shadowFactor=0.5, shadowExpand=30, glareFactor=1.0, fresnelFactor=0.35),
         'anim_7': dict(refThickness=40, refDistance=0.022, refDispersion=2.5, blurRadius=1, shadowFactor=0.3)}

for f in sorted(glob.glob(f'{src}/static_*.png')):
    cv2.imwrite(f'{out}/{os.path.basename(f).replace("static_", "slide_")}', grade(cv2.imread(f)))

for d in ['anim_1', 'anim_7']:
    frames = sorted(glob.glob(f'{src}/{d}/S_*.png')); fd = f'{out}/{d}_frames'; os.makedirs(fd, exist_ok=True)
    for i, fS in enumerate(frames):
        S = cv2.imread(fS); M = cv2.imread(fS.replace('/S_', '/M_'), 0).astype(np.float32) / 255
        T = cv2.imread(fS.replace('/S_', '/T_'), -1)
        ys, xs = np.where(M > 0.5); p = 90
        y0, y1, x0, x1 = max(ys.min() - p, 0), min(ys.max() + p, 1440), max(xs.min() - p, 0), min(xs.max() + p, 1080)
        kw = dict(GLASS[d]); kw['glareAngle'] = 25 * np.sin(2 * np.pi * i / len(frames))
        G = S.copy(); G[y0:y1, x0:x1] = glass(S[y0:y1, x0:x1].astype(np.float32) / 255, M[y0:y1, x0:x1], **kw)
        a = T[..., 3:].astype(np.float32) / 255
        C = (G * (1 - a) + T[..., :3] * a).astype(np.uint8)
        cv2.imwrite(f'{fd}/{i:03d}.png', grade(C, k=i))
    n = d.split('_')[1]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{fd}/%03d.png', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', '-movflags', '+faststart', f'{out}/slide_{n}.mp4'], check=True)
    cv2.imwrite(f'{out}/slide_{n}.png', cv2.imread(f'{fd}/000.png'))
print('ok')
