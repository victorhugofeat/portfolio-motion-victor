"""Fundo de caverna contínuo (7 slides lado a lado) + grão. Saída: ../assets/render/bg_strip.png, grain.png"""
import cv2, numpy as np, os
rng = np.random.default_rng(42)
N, W, H = 7, 1080, 1440
SW = N * W
out = os.path.join(os.path.dirname(__file__), '..', 'assets', 'render')

def fbm(w, h, octaves=7, base=6, ridged=False):
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        cw, ch = max(2, int(base * 2**o * w / h)), max(2, int(base * 2**o))
        n = rng.random((ch, cw)).astype(np.float32)
        n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        if ridged: n = 1 - np.abs(n * 2 - 1)
        acc += n * amp; tot += amp; amp *= 0.55
    return acc / tot

rock = fbm(SW, H, ridged=True)
detail = fbm(SW, H, octaves=5, base=40)
rock = np.clip((rock - 0.35) * 1.8, 0, 1) * 0.75 + detail * 0.25
# relief shading from height
gy, gx = np.gradient(cv2.GaussianBlur(rock, (0, 0), 1.2))
shade = np.clip(0.5 + (-gx * 0.7 - gy * 0.9) * 18, 0, 1)
lum = 0.05 + 0.10 * rock + 0.12 * (shade - 0.5)

yy, xx = np.mgrid[0:H, 0:SW].astype(np.float32)
light = np.zeros_like(lum)
# poças de luz: uma por slide, posições variadas (fresta de luz vindo de cima)
pools = [(0.62, 0.30, 1.0), (1.45, 0.22, 0.9), (2.55, 0.35, 0.7), (3.40, 0.25, 0.8), (4.6, 0.30, 0.7), (5.5, 0.28, 0.8), (6.55, 0.30, 1.0)]
for cx, cy, s in pools:
    cxp, cyp = cx * W, cy * H
    d = np.sqrt(((xx - cxp) / 520) ** 2 + ((yy - cyp) / 700) ** 2)
    light += s * np.exp(-d ** 2 * 1.6)
    # feixe diagonal
    t = (xx - cxp) * 0.94 + (yy - cyp) * 0.34
    beam = np.exp(-(t / 120) ** 2) * np.clip((yy - cyp * 0.2) / H, 0, 1) ** 0.6 * np.exp(-np.maximum(yy - cyp - 600, 0) / 500)
    light += s * 0.35 * beam
lum = lum * (0.55 + 1.6 * light) + 0.04 * light

# cor: sombras violeta frias, luz levemente quente-neutra
sh = np.array([0.075, 0.035, 0.06], np.float32)  # BGR sombra (violeta escuro)
hi = np.array([0.80, 0.78, 0.86], np.float32)    # BGR luz (off-white levemente quente)
img = sh * (1 - np.clip(light[..., None], 0, 1)) + hi * np.clip(light[..., None], 0, 1) * 0.35
img = img * 0.4 + lum[..., None] * np.array([1.05, 0.92, 1.0], np.float32)
img = np.clip(img, 0, 1)
cv2.imwrite(os.path.join(out, 'bg_strip.png'), (img ** (1 / 1.1) * 255).astype(np.uint8))

g = rng.normal(0.5, 0.18, (H, W)).astype(np.float32)
g = cv2.GaussianBlur(g, (0, 0), 0.6)
cv2.imwrite(os.path.join(out, 'grain.png'), np.clip(g * 255, 0, 255).astype(np.uint8))

# dust particles (alpha PNG)
dust = np.zeros((H, SW, 4), np.float32)
for _ in range(900):
    x, y = rng.integers(0, SW), rng.integers(0, H); r = rng.uniform(0.6, 2.6); a = rng.uniform(0.15, 0.7)
    cv2.circle(dust, (int(x), int(y)), int(np.ceil(r)), (1, 1, 1, a), -1, cv2.LINE_AA)
dust[..., 3] = cv2.GaussianBlur(dust[..., 3], (0, 0), 0.9)
dust[..., :3] = 1
cv2.imwrite(os.path.join(out, 'dust_strip.png'), (dust * 255).astype(np.uint8))
print('ok')
