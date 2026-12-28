# Dựng lớp "quy hoạch vùng" từ GHEP.dxf (đã trích bằng ex_dxf.py -> geo.pkl):
#   - mặt đất tô theo sử dụng đất ở vùng chưa có ảnh vệ tinh
#   - mạng đường quy hoạch (khe giữa các lô đất)
#   - sông, hồ ngoài vùng ảnh
#   - nhà xưởng ở đất công nghiệp quy hoạch, cây xanh
#   - Cảng hàng không quốc tế Gia Bình (đường băng, đường lăn, sân đỗ, nhà ga, máy bay)
# python3 build_qh.py geo.pkl mask.pkl model.json out.json
import sys, json, math, pickle, random
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, box, Point, LineString
from shapely.ops import unary_union
from shapely.validation import make_valid
from shapely import affinity
random.seed(11); np.random.seed(11)
geo, maskf, modelf, outf = sys.argv[1:5]
G = pickle.load(open(geo, 'rb')); MASK = pickle.load(open(maskf, 'rb')); MD = json.load(open(modelf))

def cat(l):
    l = l.lower()
    if 'ngoaidothi' in l: return 'kt'
    for k, c in [('songsuoi', 'wat'), ('honuoc', 'wat'), ('mat nuoc', 'wat'),
                 ('congnghiep', 'ind'), ('logistic', 'ind'), ('sx_vatlieu', 'ind'), ('khai thac', 'ind'),
                 ('donvio', 'res'), ('honhop', 'res'), ('dancu', 'res'), ('noxh', 'res'),
                 ('cayxanh', 'grn'), ('rung', 'grn'), ('dulich', 'grn'), ('nghia', 'cem'),
                 ('nongnghiep', 'agr'), ('chuasudung', 'agr'),
                 ('dvcc', 'pub'), ('coquan', 'pub'), ('truong', 'pub'), ('yte', 'pub'), ('daotao', 'pub'),
                 ('vanhoa', 'pub'), ('ditich', 'pub'), ('thuongmai', 'pub'), ('anninh', 'pub'), ('quocphong', 'pub'),
                 ('baixe', 'kt'), ('htkhac', 'kt'), ('htkt', 'kt')]:
        if k in l: return c
    return None

def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    if hasattr(g, 'geoms'): return [p for x in g.geoms for p in polys(x)]
    return []

def ring(c): return [round(v, 1) for xy in c for v in xy]
def rec(p): return [ring(p.exterior.coords)] + [ring(i.coords) for i in p.interiors]

# ---- polygon sử dụng đất (chỉ HATCH, đã làm sạch) ----
LAND = []; seen = set()
for l, t, pts in G['P']:
    if t != 'H': continue
    c = cat(l)
    if not c: continue
    k = (c, round(pts[0][0], 1), round(pts[0][1], 1), len(pts))
    if k in seen: continue
    seen.add(k)
    p = Polygon(pts)
    if not p.is_valid: p = make_valid(p)
    for q in polys(p.buffer(0)):
        if q.area > 30: LAND.append((c, q))
print('land', len(LAND))
AIR = max((q for c, q in LAND if c == 'kt'), key=lambda q: q.area)   # đất cảng hàng không (1887 ha)
EXT = box(-10400, -12700, 14400, 7100)

# ---- đường quy hoạch = khe giữa các lô đất ----
U = unary_union([q for c, q in LAND])
DOM = U.buffer(70, join_style=2).buffer(-70, join_style=2).intersection(EXT)
gaps = DOM.difference(U)
blobs = gaps.buffer(-80, join_style=2).buffer(80, join_style=2)
roads = gaps.difference(blobs.buffer(2))
RANH = unary_union([Polygon(list(zip(r['r'][::2], r['r'][1::2]))).buffer(0) for r in MD['ranh']]).buffer(8)
EXTR = unary_union([Polygon(list(zip(L['r'][0][::2], L['r'][0][1::2]))).buffer(0)
                    for L in MD['layers'] if L['g'] == 3 and L['k'] in ('road', 'median', 'walk', 'conc')]).buffer(2)
roads = roads.difference(RANH).difference(EXTR).difference(AIR.buffer(-5))
roads = [p.simplify(0.8) for p in polys(roads) if p.area > 400]
print('roads', len(roads), round(sum(p.area for p in roads) / 1e6, 2), 'km2')

# ---- vùng không có ảnh vệ tinh ----
OUT = EXT.difference(MASK.buffer(-150))
OUTSOFT = EXT.difference(MASK.buffer(-400))
Q = {k: [] for k in ('lu_res', 'lu_ind', 'lu_grn', 'lu_agr', 'lu_pub', 'lu_kt', 'lu_cem', 'water', 'apt', 'qroad', 'rwy0', 'twy', 'apron', 'park')}
KMAP = {'res': 'lu_res', 'ind': 'lu_ind', 'grn': 'lu_grn', 'agr': 'lu_agr', 'pub': 'lu_pub', 'kt': 'lu_kt', 'cem': 'lu_cem', 'wat': 'water'}
for c, q in LAND:
    if q is AIR: continue
    g = q.intersection(OUT).difference(RANH)
    for p in polys(g):
        if p.area > 60: Q[KMAP[c]].append(rec(p.simplify(0.5)))
# nền đất trống còn lại ngoài vùng ảnh (khe hở) -> ruộng
fill = OUT.difference(U.buffer(1)).difference(unary_union(roads).buffer(1) if roads else Point(0, 0).buffer(0))
for p in polys(fill):
    if p.area > 500: Q['lu_agr'].append(rec(p.simplify(1)))
for p in roads: Q['qroad'].append(rec(p))

# ---- Cảng hàng không quốc tế Gia Bình ----
TH = math.radians(18.647); u = np.array([math.cos(TH), math.sin(TH)]); n = np.array([-math.sin(TH), math.cos(TH)])
T = np.array([5620.0, -9330.0])   # khu nhà ga (lô ở giữa đất sân bay)
AIRI = AIR.buffer(-70)
def orect(c, L, W, ang=None):
    a = u if ang is None else np.array([math.cos(ang), math.sin(ang)]); b = np.array([-a[1], a[0]])
    c = np.array(c); h1, h2 = a * L / 2, b * W / 2
    return Polygon([tuple(c - h1 - h2), tuple(c + h1 - h2), tuple(c + h1 + h2), tuple(c - h1 + h2)])
RW = []; best = None
for L in (4000, 3800, 3600):
    for sh in range(-1500, 1501, 50):
        ok = {}
        for side in (-1, 1):
            for so in range(800, 1500, 25):
                if AIRI.contains(orect(T + n * so * side + u * sh, L + 300, 300)): ok[side] = so; break
        if len(ok) == 2:
            cand = (-abs(ok[1] - ok[-1]), -abs(sh), sh, ok)
            if best is None or cand > best: best = cand
    if best: break
_, _, sh, ok = best
for side in (-1, 1):
    c = T + n * ok[side] * side + u * sh; RW.append((c, L, ok[side] * side)); print('runway', side, L, ok[side], sh)
APT = {'rwy': [], 'planes': [], 'tower': None}
for c, L, s in RW:
    APT['rwy'].append([round(c[0], 1), round(c[1], 1), round(math.degrees(TH), 3), L, 60])
    sg = -1 if s < 0 else 1
    tc = c - n * sg * 190                                     # đường lăn song song (về phía nhà ga)
    Q['twy'].append(rec(orect(tc, L, 23)))
    for k in range(6):                                        # đường lăn nối
        t = -L / 2 + 120 + k * (L - 240) / 5
        Q['twy'].append(rec(orect(c + u * t - n * sg * 95, 23, 190 - 0, ang=TH + math.pi / 2)))
# sân đỗ + nhà ga
Q['apron'].append(rec(orect(T, 2300, 720)))
TERM = [orect(T, 700, 140)]
for k in (-2, -1, 1, 2):
    for sg in (-1, 1):
        TERM.append(orect(T + u * k * 230 + n * sg * 175, 40, 220))
BLD = []
BLD.append({'g': 8, 't': 'svc', 'h': 26, 'r': rec(TERM[0])})
for p in TERM[1:]: BLD.append({'g': 8, 't': 'svc', 'h': 14, 'r': rec(p)})
# khu nhà ga phía mặt đất (landside): bãi đỗ xe, đường vào
for sg in (-1, 1):
    Q['park'].append(rec(orect(T + u * sg * 900, 450, 300)))
APT['tower'] = [round(v, 1) for v in (T + u * 520 + n * 250)]
# nhà ga hàng hoá + hangar ở 2 đầu sân đỗ
for sg in (-1, 1):
    for k in range(3):
        c = T + u * sg * (1350 + k * 170) + n * (-200 if k % 2 else 180)
        BLD.append({'g': 8, 't': 'ind', 'h': 22 if k == 1 else 16, 'r': rec(orect(c, 150, 95))})
    Q['apron'].append(rec(orect(T + u * sg * 1520, 650, 680)))
# máy bay đỗ tại cửa ra máy bay + trên đường lăn
for k in (-2, -1, 1, 2):
    for sg in (-1, 1):
        for d in (-1, 1):
            c = T + u * (k * 230 + d * 70) + n * sg * 330
            APT['planes'].append([round(c[0], 1), round(c[1], 1), round(math.degrees(TH) + (-90 if sg > 0 else 90), 1), 1.0 if abs(k) == 1 else 0.85])
for c, L, s in RW:
    sg = -1 if s < 0 else 1
    for t in (-0.3, 0.25):
        p = c - n * sg * 190 + u * L * t
        APT['planes'].append([round(p[0], 1), round(p[1], 1), round(math.degrees(TH) + (180 if t < 0 else 0), 1), 1.0])
# cỏ sân bay = phần đất sân bay
Q['apt'].append(rec(AIR.simplify(1)))

# ---- nhà xưởng trong đất công nghiệp quy hoạch (ngoài vùng ảnh, ngoài KCN đã dựng) ----
def pack(poly, hmin=10, hmax=16):
    r = poly.minimum_rotated_rectangle; c = list(r.exterior.coords)
    e1 = np.subtract(c[1], c[0]); e2 = np.subtract(c[2], c[1])
    if np.linalg.norm(e1) < np.linalg.norm(e2): e1, e2 = e2, e1
    ang = math.atan2(e1[1], e1[0]); a = e1 / np.linalg.norm(e1); b = np.array([-a[1], a[0]])
    inner = poly.buffer(-22)
    if inner.is_empty: return []
    cx, cy = poly.centroid.x, poly.centroid.y; R = math.hypot(*e1) / 2 + math.hypot(*e2) / 2
    out = []; CL, CW = 150, 110
    for i in np.arange(-R, R, CL):
        for j in np.arange(-R, R, CW):
            if random.random() < 0.12: continue
            L = CL * random.uniform(.55, .82); W = CW * random.uniform(.5, .72)
            c = np.array([cx, cy]) + a * (i + CL / 2) + b * (j + CW / 2)
            p = orect(c, L, W, ang)
            if inner.contains(p): out.append({'g': 8, 't': 'ind', 'h': round(random.uniform(hmin, hmax), 1), 'r': rec(p)})
    return out
nind = 0
for c, q in LAND:
    if c != 'ind' or q.area < 30000: continue
    g = q.intersection(OUTSOFT).difference(RANH.buffer(30))
    for p in polys(g):
        if p.area > 30000:
            b = pack(p); BLD += b; nind += len(b)
print('factories', nind)

# ---- cây xanh ----
TR = []
for c, q in LAND:
    if c not in ('grn', 'cem'): continue
    g = q.intersection(OUTSOFT)
    for p in polys(g):
        nt = int(p.area / (700 if c == 'grn' else 1500))
        if nt == 0: continue
        x0, y0, x1, y1 = p.bounds; k = 0; tries = 0
        from shapely.prepared import prep
        pp = prep(p.buffer(-3))
        while k < nt and tries < nt * 4:
            tries += 1; x = random.uniform(x0, x1); y = random.uniform(y0, y1)
            if pp.contains(Point(x, y)): TR += [round(x, 1), round(y, 1)]; k += 1
if len(TR) > 2 * 90000:
    idx = np.random.choice(len(TR) // 2, 90000, replace=False); TR = [v for i in sorted(idx) for v in TR[2 * i:2 * i + 2]]
TS = [round(random.uniform(.75, 1.2), 2) for _ in range(len(TR) // 2)]
print('trees', len(TR) // 2)

# ---- nhãn ----
LBL = [['Cảng HKQT Gia Bình', round(T[0] + 600, 0), round(T[1] - 300, 0)]]
out = {'qh': {k: v for k, v in Q.items() if v}, 'bld': BLD, 'apt': APT, 'trees': TR, 'tscale': TS, 'labels': LBL}
json.dump(out, open(outf, 'w'), separators=(',', ':'))
print({k: len(v) for k, v in Q.items()}, 'bld', len(BLD))

# ---- chuyển công trình hình chữ nhật -> instance [cx,cy,góc°,L,W,h,loại] để vẽ nhanh ----
INST = []
for b in BLD:
    r = b['r'][0]; pts = list(zip(r[::2], r[1::2]))[:4]
    cx = sum(p[0] for p in pts) / 4; cy = sum(p[1] for p in pts) / 4
    L = math.dist(pts[0], pts[1]); W = math.dist(pts[1], pts[2])
    ang = math.degrees(math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]))
    INST.append([round(cx, 1), round(cy, 1), round(ang, 2), round(L, 1), round(W, 1), b['h'], 0 if b['t'] == 'svc' else 1 + random.randrange(4)])
out['fac'] = INST; del out['bld']
json.dump(out, open(outf, 'w'), separators=(',', ':'))
print('inst', len(INST))
