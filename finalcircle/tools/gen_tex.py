# ファイナルサークルの写実寄りテクスチャを生成する（すべて継ぎ目なしで繰り返せる）
# 使い方: python3 tools/gen_tex.py  → tex/*.jpg, tex/*.png を出力
import numpy as np, cv2, os
R = np.random.default_rng(2026)
OUT = os.path.join(os.path.dirname(__file__), '..', 'tex')
os.makedirs(OUT, exist_ok=True)
N = 512

def fnoise(n=N, beta=2.0, lo=1, hi=None, aniso=(1, 1), seed=None):
    """1/f^beta のフラクタルノイズ（FFTなので自然に継ぎ目なし）。0..1"""
    g = np.random.default_rng(seed) if seed is not None else R
    w = g.standard_normal((n, n))
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(n)[:, None] * n * aniso[1]
    fx = np.fft.fftfreq(n)[None, :] * n * aniso[0]
    f = np.sqrt(fx ** 2 + fy ** 2)
    f[0, 0] = 1
    amp = 1 / f ** (beta / 2)
    amp[f < lo] = 0
    if hi: amp[f > hi] = 0
    r = np.real(np.fft.ifft2(F * amp))
    r = (r - r.min()) / (r.max() - r.min() + 1e-9)
    return r

def lerp(a, b, t): return a + (b - a) * t
def col(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], float) / 255
def mix3(cs, t):
    """t(0..1)でcsの色をなめらかに補間"""
    t = np.clip(t, 0, 1) * (len(cs) - 1)
    i = np.minimum(t.astype(int), len(cs) - 2)
    f = (t - i)[..., None]
    C = np.array([col(c) for c in cs])
    return C[i] * (1 - f) + C[i + 1] * f

def save(name, rgb, q=88):
    im = np.clip(rgb * 255, 0, 255).astype(np.uint8)[..., ::-1]
    cv2.imwrite(os.path.join(OUT, name + '.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, q])

def save_png(name, rgba):
    im = np.clip(rgba * 255, 0, 255).astype(np.uint8)
    im = im[..., [2, 1, 0, 3]]
    cv2.imwrite(os.path.join(OUT, name + '.png'), im)

def normal(hgt, s=4.0, name=None):
    """高さから法線マップ（継ぎ目なし）"""
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * s
    dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * s
    n = np.stack([-dx, dy, np.ones_like(hgt)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    out = n * .5 + .5
    if name: save(name, out, 90)
    return out

def tile_blur(a, k):
    p = int(np.ceil(k * 3)) + 1
    b = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), mode='wrap')
    b = cv2.GaussianBlur(b, (0, 0), k)
    return b[p:-p, p:-p]

yy, xx = np.mgrid[0:N, 0:N] / N

# ---------- 地面：草原（細かい草の筋＋乾いた所＋土が少し見える） ----------
m1 = fnoise(beta=2.6, seed=1)
m2 = fnoise(beta=1.2, lo=40, seed=2)
blades = fnoise(beta=1.0, lo=60, aniso=(3, .6), seed=3)
base = mix3([0x2f4a1c, 0x3f5e24, 0x56702e, 0x7d7a3e], m1 * .7 + m2 * .3)
dry = np.clip((fnoise(beta=2.4, seed=4) - .62) * 4, 0, 1)[..., None]
base = lerp(base, mix3([0x6e6a3a, 0x8b7f4c], m2), dry * .55)
soilv = np.clip((fnoise(beta=2.0, seed=5) - .78) * 6, 0, 1)[..., None] * (m2[..., None] > .55)
base = lerp(base, col(0x4f3e2a) * (.8 + .4 * m2[..., None]), soilv * .7)
shade = (.72 + .5 * blades)[..., None]
grass = base * shade
save('grass', grass)
normal(blades * .6 + m2 * .4, 3.0, 'grass_n')

# ---------- 土の道・地面（小石つき） ----------
d1 = fnoise(beta=2.2, seed=10)
d2 = fnoise(beta=1.1, lo=50, seed=11)
dirt = mix3([0x4a3a2a, 0x6b5640, 0x8a7458], d1 * .7 + d2 * .3)
hgt = d1 * .4 + d2 * .3
for i in range(900):
    x, y, r = R.integers(0, N), R.integers(0, N), R.uniform(1.5, 5)
    c = R.uniform(.75, 1.25)
    cv2.circle(dirt, (int(x), int(y)), int(r), tuple((col(0x8f8070) * c).tolist()), -1, cv2.LINE_AA)
    cv2.circle(hgt, (int(x), int(y)), int(r), 1.0, -1, cv2.LINE_AA)
dirt = tile_blur(dirt, 0.7) * (.85 + .3 * d2[..., None])
save('dirt', dirt)
normal(tile_blur(hgt, 1.2), 3.0, 'dirt_n')

# ---------- 岩肌（割れ目と地衣類） ----------
r1 = fnoise(beta=2.3, seed=20)
rid = 1 - np.abs(fnoise(beta=1.8, lo=3, seed=21) * 2 - 1)
cr = np.clip((rid - .86) * 9, 0, 1)
rock = mix3([0x55524c, 0x75716a, 0x96918a], r1 * .8 + fnoise(beta=1, lo=60, seed=22) * .2)
rock *= (1 - cr * .6)[..., None]
lic = np.clip((fnoise(beta=2.5, seed=23) - .7) * 5, 0, 1)[..., None]
rock = lerp(rock, col(0x7d8250), lic * .45)
save('rock', rock)
normal(r1 * .6 - cr * .4 + fnoise(beta=1, lo=60, seed=22) * .2, 5.0, 'rock_n')

# ---------- 砂浜 ----------
s1 = fnoise(beta=2.4, seed=30)
sand = mix3([0x9c8a64, 0xbca983, 0xcfbf9a], s1 * .6 + fnoise(beta=.8, lo=100, seed=31) * .4)
save('sand', sand)

# ---------- 漆喰の壁（色あせ・下からの汚れ・雨だれ） ----------
p1 = fnoise(beta=2.5, seed=40)
drip = fnoise(beta=1.6, lo=4, aniso=(1, 8), seed=41)
pl = (.78 + .14 * p1 + .05 * fnoise(beta=1, lo=80, seed=42))
pl = pl - np.clip((drip - .6) * 1.2, 0, .25)
pl = np.stack([pl * 1.0, pl * .985, pl * .955], -1)
save('plaster', pl)

# ---------- れんが ----------
bh, bw = N // 8, N // 4
br = np.zeros((N, N, 3))
bv = fnoise(beta=1.2, lo=40, seed=50)
for r in range(8):
    off = (bw // 2) * (r % 2)
    for c in range(-1, 5):
        x0 = c * bw + off
        cc = mix3([0x6e3424, 0x8a4430, 0x9a5a3c], np.array(R.uniform(0, 1)))
        cc *= R.uniform(.8, 1.1)
        xs = np.arange(x0 + 3, x0 + bw - 3) % N
        br[r * bh + 3:r * bh + bh - 3][:, xs] = cc
mortar = (br.sum(-1) == 0)
br[mortar] = col(0x9a948a)
br *= (.82 + .3 * bv)[..., None]
save('brick', tile_blur(br, .6))

# ---------- 木の板（横張り・色あせ） ----------
w = np.zeros((N, N))
gr = fnoise(beta=1.3, lo=20, aniso=(.12, 2.5), seed=60)
for r in range(8):
    y0 = r * N // 8
    w[y0:y0 + N // 8] = .78 + .1 * R.uniform(-1, 1)
    w[y0:y0 + 4] *= .55
    w[y0 + N // 8 - 3:y0 + N // 8] *= .8
w = w * (.85 + .25 * gr) * (.9 + .15 * fnoise(beta=2.5, seed=61))
save('wood', np.stack([w, w * .93, w * .85], -1))

# ---------- 木箱（枠つき板） ----------
cb = np.ones((N, N)) * .72
g2 = fnoise(beta=1.3, lo=20, aniso=(2.5, .12), seed=62)
for k in range(6):
    x0 = k * N // 6; cb[:, x0:x0 + 4] *= .55
e = np.minimum.reduce([xx, yy, 1 - xx, 1 - yy])
cb[e < .09] = .82
cb[(e > .085) & (e < .095)] *= .6
dg = (np.abs(xx - yy) < .06)
cb[dg & (e >= .09)] = .8
cb *= (.85 + .25 * g2)
save('crate', np.stack([cb * 1.0, cb * .86, cb * .66], -1))

# ---------- 屋根（くすんだ瓦） ----------
rf = np.zeros((N, N))
rows = 8
for r in range(rows):
    y0 = r * N // rows
    off = (N // 16) * (r % 2)
    for c in range(8):
        v = R.uniform(.55, .8)
        xs = (np.arange(c * N // 8, (c + 1) * N // 8) + off) % N
        grad = np.linspace(1.0, .7, N // rows)[:, None]
        rf[y0:y0 + N // rows][:, xs] = v * grad
        rf[y0:y0 + N // rows][:, xs[:3]] *= .5
    rf[y0 + N // rows - 5:y0 + N // rows] *= .45
rf *= (.85 + .3 * fnoise(beta=2, seed=70))
save('shingle', np.stack([rf, rf * .96, rf * .92], -1))

# ---------- コンクリート（しみ・型枠の目地） ----------
c1 = fnoise(beta=2.4, seed=80)
c2 = fnoise(beta=1, lo=90, seed=81)
cn = .74 + .14 * c1 + .06 * c2
cn -= np.clip((fnoise(beta=1.7, lo=3, aniso=(1, 6), seed=82) - .62) * .8, 0, .2)
cn[:3, :] -= .18; cn[:, :3] -= .18
for i in range(60):
    x, y = R.integers(0, N, 2)
    cv2.circle(cn, (int(x), int(y)), int(R.uniform(1, 3)), float(cn[y, x] - .15), -1)
save('concrete', np.stack([cn, cn * .99, cn * .965], -1))

# ---------- 波板（さびの筋） ----------
wv = np.sin(xx * np.pi * 2 * 12) * .5 + .5
co = .62 + .25 * wv + .08 * fnoise(beta=2, seed=90)
rust = np.clip((fnoise(beta=1.6, lo=3, aniso=(1, 5), seed=91) - .58) * 3, 0, 1)
cor = np.stack([co, co, co * 1.02], -1)
cor = lerp(cor, col(0x7a4a2c) * (.7 + .4 * co[..., None]), rust[..., None] * .7)
save('corr', cor)
normal(wv * .5, 6.0, 'corr_n')

# ---------- 石積み ----------
st = np.zeros((N, N, 3))
for r in range(4):
    off = (N // 4) * (r % 2)
    for c in range(-1, 3):
        cc = mix3([0x7d766a, 0x9b9283, 0xaea58f], np.array(R.uniform(0, 1))) * R.uniform(.85, 1.1)
        xs = (np.arange(c * N // 2 + off + 5, (c + 1) * N // 2 + off - 5)) % N
        st[r * N // 4 + 5:(r + 1) * N // 4 - 5][:, xs] = cc
m = st.sum(-1) == 0
st[m] = col(0x4f4a42)
st *= (.75 + .4 * fnoise(beta=2, seed=100))[..., None]
st *= (.9 + .2 * fnoise(beta=1, lo=70, seed=101))[..., None]
save('stone', np.clip(tile_blur(st, .8) * 1.4, 0, 1))

# ---------- アスファルト（ひび割れ） ----------
a1 = fnoise(beta=.6, lo=100, seed=110)
asp = .34 + .16 * a1 + .08 * fnoise(beta=2.2, seed=111)
crk = 1 - np.abs(fnoise(beta=1.9, lo=2, seed=112) * 2 - 1)
asp -= np.clip((crk - .93) * 6, 0, .2)
save('asphalt', np.stack([asp, asp, asp * 1.03], -1))

# ---------- 敷石 ----------
pv = np.zeros((N, N))
for i in range(4):
    for j in range(4):
        pv[i * N // 4 + 4:(i + 1) * N // 4 - 4, j * N // 4 + 4:(j + 1) * N // 4 - 4] = R.uniform(.62, .78)
pv[pv == 0] = .35
pv *= .85 + .3 * fnoise(beta=2, seed=120)
save('paving', np.stack([pv, pv * .98, pv * .94], -1))

# ---------- 土のう（布袋） ----------
sb = np.zeros((N, N))
for r in range(4):
    for c in range(-1, 3):
        off = (N // 4) * (r % 2)
        y = np.arange(N // 4) / (N // 4)
        x = np.arange(N // 2) / (N // 2)
        b = (np.sin(y * np.pi)[:, None] * np.sin(x * np.pi)[None, :] ** .4)
        xs = (np.arange(c * N // 2, (c + 1) * N // 2) + off) % N
        sb[r * N // 4:(r + 1) * N // 4][:, xs] = np.maximum(sb[r * N // 4:(r + 1) * N // 4][:, xs], b)
weave = (np.sin(xx * np.pi * 2 * 128) * np.sin(yy * np.pi * 2 * 128)) * .04
sbc = (.35 + .55 * sb + weave) * (.9 + .2 * fnoise(beta=2, seed=130))
save('sandbag', np.stack([sbc, sbc * .9, sbc * .7], -1))

# ---------- 畑の土 ----------
so = .5 + .2 * np.sin(yy * np.pi * 2 * 6) + .25 * fnoise(beta=2, seed=140) + .1 * fnoise(beta=.8, lo=80, seed=141)
save('soil', np.stack([so * .78, so * .62, so * .45], -1))

# ---------- 金属板 ----------
mt = .66 + .12 * fnoise(beta=2.2, seed=150) + .05 * fnoise(beta=.5, lo=100, aniso=(1, .1), seed=151)
fu = (xx * 2) % 1; fv = (yy * 2) % 1
mt[(fu < .01) | (fv < .01)] -= .2
mt = mt - np.clip((fnoise(beta=1.6, lo=3, aniso=(1, 5), seed=152) - .65) * .8, 0, .15)
save('metal', np.stack([mt, mt * 1.0, mt * 1.03], -1))

# ---------- 平屋根（防水シート） ----------
rm = .6 + .15 * fnoise(beta=2.2, seed=160)
rm[((yy * 3) % 1) < .012] -= .15
save('roofm', np.stack([rm, rm, rm * 1.02], -1))

# ---------- 樹皮 ----------
bk = fnoise(beta=1.4, lo=6, aniso=(1, .1), seed=170)
bk = .35 + .45 * bk * (.8 + .3 * fnoise(beta=2, seed=171))
save('bark', np.stack([bk * .92, bk * .82, bk * .7], -1))

# ---------- 葉っぱのかたまり（透過PNG） ----------
def leaf_sheet(name, seed, conifer=False):
    g = np.random.default_rng(seed)
    S = 512
    img = np.zeros((S, S, 4), np.float32)
    if conifer:
        # 針葉樹の枝：中央の枝から斜めに針葉がのびる
        for b in range(5):
            y0 = 40 + b * 95
            cv2.line(img, (20, y0 + 40), (S - 20, y0), (.18, .22, .28, 1), 4, cv2.LINE_AA)
            for k in range(260):
                t = g.uniform(0, 1); x = int(20 + t * (S - 40)); y = int(y0 + 40 - t * 40)
                L = g.uniform(14, 34) * (1 - .5 * t)
                s = 1 if g.uniform() < .5 else -1
                a = g.uniform(.5, 1.1)
                x2 = int(x + L * np.cos(a)); y2 = int(y + s * L * np.sin(a))
                cc = mix3([0x1d3a22, 0x2a4f2c, 0x3d6438], np.array(g.uniform()))
                cv2.line(img, (x, y), (x2, y2), (float(cc[2]), float(cc[1]), float(cc[0]), 1), 2, cv2.LINE_AA)
    else:
        # 広葉樹：小さな枝ごとの葉のかたまりを散らし、すき間から向こうが見えるようにする
        cl = [(S/2 + np.cos(a)*r, S/2 + np.sin(a)*r, g.uniform(55, 95)) for a, r in
              [(g.uniform(0, 6.28), np.sqrt(g.uniform())*S*.3) for _ in range(9)]]
        for (cx, cy, cr) in cl:
            cv2.line(img, (int(S/2), int(S*.95)), (int(cx), int(cy)), (.12, .17, .22, 1), 3, cv2.LINE_AA)
        for k in range(1700):
            cx, cy, cr = cl[g.integers(len(cl))]
            r = np.sqrt(g.uniform()) * cr
            a = g.uniform(0, 2 * np.pi)
            x = cx + np.cos(a) * r; y = cy + np.sin(a) * r
            L = g.uniform(9, 16); W = L * .5
            ang = g.uniform(0, 180)
            cc = mix3([0x223f17, 0x35591f, 0x4d6f2a, 0x6d7d34], np.array(g.uniform() * .6 + (1 - r / cr) * .4))
            cc = cc * g.uniform(.75, 1.1)
            cv2.ellipse(img, (int(x), int(y)), (int(L), int(W)), ang, 0, 360, (float(cc[2]), float(cc[1]), float(cc[0]), 1), -1, cv2.LINE_AA)
    img = img[..., [2, 1, 0, 3]]  # BGRA→RGBA並びで描いたので戻す
    save_png(name, img)

leaf_sheet('leaves', 7)
leaf_sheet('pine', 8, True)

# ---------- 迷彩の布（FPSの腕・袖） ----------
cm1 = fnoise(beta=3.2, seed=180); cm2 = fnoise(beta=3.2, seed=181)
camo = np.where(cm1[..., None] > .6, col(0x3b3a2a), np.where(cm2[..., None] > .55, col(0x5b5a3e), col(0x76704f)))
camo = tile_blur(camo.astype(np.float64), 1.5)
weave = (np.sin(xx * np.pi * 2 * 160) * np.sin(yy * np.pi * 2 * 160))[..., None] * .03
save('camo', camo * (.9 + .15 * fnoise(beta=2, seed=182))[..., None] + weave)

# ---------- 遠景の草地ムラ（地形全体に薄く掛ける大きな模様） ----------
macro = fnoise(n=256, beta=2.8, seed=190)
save('macro', np.stack([macro] * 3, -1))
print('done', sorted(os.listdir(OUT)))

# ---------- 水面の法線（小さな波） ----------
wv1 = fnoise(beta=2.2, lo=3, seed=200); wv2 = fnoise(beta=1.6, lo=8, aniso=(1, .6), seed=201)
normal(wv1 * .6 + wv2 * .4, 6.0, 'water_n')
