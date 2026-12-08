"""Um fundo diferente por slide (1080x1440). Saída: ../assets/render/bg_1.png … bg_7.png"""
import cv2, numpy as np, os
W, H = 1080, 1440
out = os.path.join(os.path.dirname(__file__), '..', 'assets', 'render')
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def fbm(octaves=7, base=5, ridged=False, w=W, h=H):
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = rng.random((max(2, int(base * 2**o * h / w)), max(2, int(base * 2**o)))).astype(np.float32)
        n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        if ridged: n = 1 - np.abs(n * 2 - 1)
        acc += n * amp; tot += amp; amp *= 0.55
    return acc / tot

def relief(h, k=18):
    gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.0))
    return np.clip(0.5 + (-gx * 0.7 - gy * 0.9) * k, 0, 1)

def save(i, bgr):
    cv2.imwrite(os.path.join(out, f'bg_{i}.png'), (np.clip(bgr, 0, 1) * 255).astype(np.uint8))

def tint(l, c):  # c = BGR
    return l[..., None] * np.array(c, np.float32)

# 1 e 7: recortes da caverna panorâmica
strip = cv2.imread(os.path.join(out, 'bg_strip.png')).astype(np.float32) / 255
save(1, strip[:, 0:W])
glow = np.exp(-(((xx - 540) / 480) ** 2 + ((yy - 1000) / 420) ** 2))
save(7, strip[:, 6 * W:7 * W] * (0.8 + 0.6 * glow[..., None]) + tint(glow, (0.20, 0.06, 0.16)) * 0.5)

# 2: calcário claro com luz de janela recortada
h = fbm(base=4) * 0.6 + fbm(octaves=4, base=60) * 0.4
l = 0.80 + 0.10 * (h - 0.5) + 0.06 * (relief(h, 10) - 0.5)
pores = (fbm(octaves=2, base=140) > 0.72).astype(np.float32); l -= cv2.GaussianBlur(pores, (0, 0), 1.2) * 0.025
u = (xx * 0.8 + yy * 0.6); v = (-xx * 0.6 + yy * 0.8)
blinds = ((np.sin(u / 26) > -0.2) & (v > 150) & (v < 1150)).astype(np.float32)
light = cv2.GaussianBlur(blinds, (0, 0), 16) * np.exp(-((u - 900) / 700) ** 2)
l = l * (0.88 + 0.18 * light)
save(2, tint(l, (0.90, 0.93, 0.96)) + tint(light, (0.00, 0.02, 0.04)) * 0.4)

# 3: vazio violeta com feixes de luz e poeira
base = np.exp(-(((xx - 560) / 700) ** 2 + ((yy - 300) / 900) ** 2))
ang = np.arctan2(xx - 600, yy + 300)
rays = np.clip(np.sin(ang * 23) * 0.5 + np.sin(ang * 41 + 1.3) * 0.5, 0, 1) ** 3
rays = cv2.GaussianBlur(rays, (0, 0), 16) * np.exp(-((yy) / 1100) ** 2) * np.exp(-((xx - 600) / 520) ** 2)
img = tint(base, (0.30, 0.08, 0.20)) + tint(rays, (0.75, 0.62, 0.70)) * 0.38 + np.array([0.05, 0.015, 0.03])
img += (fbm(octaves=4, base=30)[..., None] - 0.5) * 0.04
save(3, img)

# 4: pedra escura molhada com brilhos (bokeh)
h = fbm(ridged=True, base=4) * 0.7 + fbm(octaves=5, base=35) * 0.3
l = 0.05 + 0.07 * h + 0.10 * (relief(h, 22) - 0.5)
spec = np.clip(relief(h, 30) - 0.75, 0, 1) * 1.8 * np.exp(-(((xx - 700) / 500) ** 2 + ((yy - 380) / 600) ** 2))
img = tint(l, (0.95, 0.85, 0.98)) + tint(spec, (1.0, 0.9, 0.95)) * 0.5
bok = np.zeros((H, W), np.float32)
for _ in range(14):
    x, y, r = rng.integers(0, W), rng.integers(0, H), rng.integers(30, 90)
    cv2.circle(bok, (int(x), int(y)), int(r), float(rng.uniform(0.1, 0.45)), -1, cv2.LINE_AA)
bok = cv2.GaussianBlur(bok, (0, 0), 9)
img += tint(bok, (1.0, 0.78, 0.92)) * 0.35
save(4, img)

# 5: cascalho granulado lilás-acinzentado (células = pedrinhas)
seeds = np.ones((H, W), np.uint8)
pts = rng.integers(0, [W, H], (5200, 2))
seeds[pts[:, 1], pts[:, 0]] = 0
dist, lab = cv2.distanceTransformWithLabels(seeds, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
hgt = np.clip(dist / 9, 0, 1); hgt = np.sqrt(np.clip(1 - hgt ** 2, 0, 1))  # domo por pedrinha
cellv = rng.random(lab.max() + 1).astype(np.float32)[lab]
l = 0.34 + 0.24 * cellv + 0.25 * (relief(hgt, 6) - 0.5) - 0.10 * (1 - hgt)
lightp = np.exp(-(((xx - 480) / 650) ** 2 + ((yy - 250) / 800) ** 2))
img = tint(l * (0.55 + 0.75 * lightp), (0.80, 0.68, 0.76))
save(5, img)

# 6: concreto claro com sombra de janela (4 vidros)
h = fbm(octaves=5, base=8) * 0.5 + fbm(octaves=3, base=180) * 0.5
l = 0.84 + 0.06 * (h - 0.5)
spk = (rng.random((H, W)) > 0.996).astype(np.float32); l -= cv2.GaussianBlur(spk, (0, 0), 0.7) * 0.25
wx, wy = (xx - 120) * 0.95 + (yy - 180) * 0.25, (yy - 180) * 0.9 - (xx - 120) * 0.12
pane = ((wx % 300 > 22) & (wy % 360 > 22) & (wx > 0) & (wx < 900) & (wy > 0) & (wy < 1080)).astype(np.float32)
win = cv2.GaussianBlur(pane, (0, 0), 13)
l = l * (0.84 + 0.18 * win)
save(6, tint(l, (0.88, 0.91, 0.95)) + tint(win, (0.0, 0.02, 0.05)) * 0.35)
print('ok')
