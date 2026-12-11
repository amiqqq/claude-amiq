# ファイナルサークル専用の島（PUBG風）を作る：本島＋南の軍事基地の島（海峡を2本の橋で渡る）
# 5mマスごとに 地域番号(R) と 海岸までの距離m(C, 陸が正) を持たせ、index.html に埋め込む文字列を出力する
import numpy as np, cv2, base64, json, sys, os
CS = 5
X0, Z0, NX, NZ = -660, -640, 264, 268          # x: -660..660, z: -640..700
xs = X0 + (np.arange(NX) + .5) * CS
zs = Z0 + (np.arange(NZ) + .5) * CS
X, Z = np.meshgrid(xs, zs)

def vnoise(seed, sc):
    """なめらかなノイズ（平均0・標準偏差1）。sc が大きいほど細かい"""
    g = np.random.default_rng(seed)
    k = 6 * sc
    n = g.standard_normal((k, k)).astype(np.float32)
    n = cv2.resize(n, (NX, NZ), interpolation=cv2.INTER_CUBIC)
    return (n - n.mean()) / (n.std() + 1e-9)

n1 = vnoise(1, 1); n2 = vnoise(2, 1)
# 本島：角の丸い四角に近い形（指数2.6）。海岸を波打たせる。南側（海峡の近く）は揺らさない
calm = np.clip((330 - Z) / 80, 0, 1)
n3 = vnoise(5, 4); n4 = vnoise(6, 4)
wx = X + (n1 * 38 + n3 * 13) * calm; wz = Z + (n2 * 38 + n4 * 13) * calm
main = (np.abs(wx) / 560) ** 2.6 + (np.abs(wz + 70) / 450) ** 2.6 < 1
# 入り江（西と東）
for cx, cz, r in [(-575, -40, 70), (560, -150, 55), (-300, 395, 60), (330, 380, 50)]:
    main &= np.hypot(X - cx, Z - cz) > r
# 南の島：軍事基地
mil = (np.abs(X + n3 * 10) / 285) ** 3 + (np.abs(Z - 548 + n4 * 8 * (Z > 548)) / 112) ** 3 < 1
land = main | mil
# 海峡の幅を確認（本島と南の島の最短距離）
dm = cv2.distanceTransform((~main).astype(np.uint8), cv2.DIST_L2, 5) * CS
gap = dm[mil].min()
print('channel min gap m', gap, file=sys.stderr)

# 海岸までの距離（陸が正）
m8 = land.astype(np.uint8)
din = cv2.distanceTransform(m8, cv2.DIST_L2, 5) * CS
dout = cv2.distanceTransform(1 - m8, cv2.DIST_L2, 5) * CS
C = np.where(land, din - CS / 2, -(dout - CS / 2))
C = np.clip(np.round(C), -127, 127).astype(np.int8)

# 地域：種の近い順（境目を少し揺らす）。南の島はすべて軍事基地
SEEDS = [(-380, -260), (-60, -400), (330, -300), (10, -60), (-400, 90), (390, 60), (-80, 250), (None, None), (190, 250)]
wx2 = X + vnoise(3, 2) * 45; wz2 = Z + vnoise(4, 2) * 45
best = np.full(X.shape, 1e9); R = np.zeros(X.shape, np.uint8)
for i, (sx, sz) in enumerate(SEEDS):
    if sx is None: continue
    d = np.hypot(wx2 - sx, wz2 - sz)
    m = d < best; best[m] = d[m]; R[m] = i + 1
R[~land] = 0
R[mil] = 8
# 飛び地（小さなかたまり）は周りの地域にくっつける
for i in range(1, 10):
    n, lab, st, _ = cv2.connectedComponentsWithStats((R == i).astype(np.uint8), connectivity=4)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 600:
            m = lab == k
            ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m & land
            vals = R[ring]; vals = vals[(vals != i) & (vals != 0)]
            if len(vals): R[m] = np.bincount(vals).argmax()

# 港：北の海岸、x=-60 付近で陸の端を探す
col = int((-60 - X0) / CS)
jz = np.where(land[:, col])[0][0]
coastZ = Z0 + jz * CS
print('harbor coast z', coastZ, file=sys.stderr)
# 橋：x=-150 と x=170。両岸で海岸から18m以上内側になる z を探す
br = []
for bx in (-150, 170):
    c = int((bx - X0) / CS)
    zz = zs; cc = C[:, c].astype(float)
    # 本島の南の端（陸→海）と南の島の北の端（海→陸）
    jm = max(j for j in range(NZ) if main[j, c] and zz[j] < 450)
    jn = min(j for j in range(NZ) if mil[j, c])
    za = max(z for z, v in zip(zz, cc) if z < zz[jm] + 1 and v >= 18)
    zb = min(z for z, v in zip(zz, cc) if z > zz[jn] - 1 and v >= 18)
    br.append([bx, round(float(za)), round(float(zb))])
print('bridges', br, file=sys.stderr)

b64 = lambda a: base64.b64encode(a.tobytes()).decode()
js = ("const GR=(()=>{const dec=b=>Uint8Array.from(atob(b),c=>c.charCodeAt(0));return{nx:%d,nz:%d,x0:%d,z0:%d,cs:%d,R:dec('%s'),C:new Int8Array(dec('%s').buffer)};})();"
      % (NX, NZ, X0, Z0, CS, b64(R), b64(C.view(np.uint8))))
open(os.path.join(os.path.dirname(__file__), 'map_gr.js'), 'w').write(js)
json.dump({'coastZ': int(coastZ), 'bridges': br}, open(os.path.join(os.path.dirname(__file__), 'map_info.json'), 'w'))
# 確認用の絵
img = np.zeros((NZ, NX, 3), np.uint8)
pal = [(90, 60, 30), (90, 140, 120), (150, 150, 150), (60, 90, 140), (90, 120, 150), (40, 100, 40), (80, 110, 130), (110, 150, 170), (50, 70, 90), (90, 150, 140)]
for i in range(10): img[R == i] = pal[i]
img[(C > 0) & (C < 8)] = (150, 190, 210)
cv2.imwrite('/tmp/map.png', cv2.resize(img, (NX * 3, NZ * 3), interpolation=cv2.INTER_NEAREST))
