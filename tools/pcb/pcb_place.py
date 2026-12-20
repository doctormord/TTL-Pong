"""PCB step 1: footprint geometry and placement on 160 x 100 mm (2 layers, THT)."""
import math, random, copy, pickle, sys, collections
import numpy as np
from kiutils.footprint import Footprint
from board import board
from symbols import ren

FPDIR = '/home/claude/tools/fp/'
BX0, BY0, BW, BH = 100.0, 50.0, float(sys.argv[2]) if len(sys.argv) > 2 else 160.0, float(sys.argv[3]) if len(sys.argv) > 3 else 100.0
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)

def load_fp(name):
    lib, fp = name.split(':')
    if lib == 'Tennis' and fp.startswith('Jack_3.5mm'):
        f = Footprint.from_file(FPDIR + 'Connector_Audio.pretty/Jack_3.5mm_CUI_SJ1-3533NG_Horizontal.kicad_mod')
        for p in f.pads: p.number = {'S': '1', 'T': '2', 'R': '3'}[str(p.number)]
        f.libId = name; f.entryName = fp
        return f
    f = Footprint.from_file(FPDIR + f'{lib}.pretty/{fp}.kicad_mod'); f.libId = name
    return f

def crt_bbox(f):
    xs, ys = [], []
    for g in f.graphicItems:
        if getattr(g, 'layer', '') != 'F.CrtYd': continue
        if type(g).__name__ == 'FpCircle':
            r = math.hypot(g.end.X - g.center.X, g.end.Y - g.center.Y); xs += [g.center.X - r, g.center.X + r]; ys += [g.center.Y - r, g.center.Y + r]
            continue
        for a in ('start', 'end', 'center', 'mid'):
            p = getattr(g, a, None)
            if p is not None: xs.append(p.X); ys.append(p.Y)
        for p in getattr(g, 'coordinates', []) or []: xs.append(p.X); ys.append(p.Y)
    for p in f.pads:
        xs += [p.position.X - p.size.X / 2, p.position.X + p.size.X / 2]; ys += [p.position.Y - p.size.Y / 2, p.position.Y + p.size.Y / 2]
    return min(xs), min(ys), max(xs), max(ys)

def rot(px, py, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return px * c + py * s, -px * s + py * c

parts = board()
for p in parts: p['pins'] = {int(k): ren(v) for k, v in p['pins'].items()}
FPS = {}
for p in parts:
    if p['fp'] not in FPS: FPS[p['fp']] = load_fp(p['fp'])
MH = load_fp('MountingHole:MountingHole_3.2mm_M3')
GEO = {}
for name, f in FPS.items():
    GEO[name] = dict(bbox=crt_bbox(f), pads=[(str(pd.number), pd.position.X, pd.position.Y) for pd in f.pads])

def rbbox(name, a):
    x0, y0, x1, y1 = GEO[name]['bbox']
    pts = [rot(x, y, a) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)

# ---------------- feste Teile am Rand ----------------
X = lambda v: BX0 + v; Y = lambda v: BY0 + v
FIX = {  # ref: (x, y, angle)
    'J4': (X(14), Y(7.5), 0), 'J5': (X(33), Y(10.5), 180), 'J1': (X(52), Y(8.5), 270), 'J6': (X(64), Y(4.5), 0),
    'J2': (X(6), Y(BH - 5), 0), 'J3': (X(BW - 14), Y(BH - 5), 0),
    'SW1': (X(22), Y(BH - 4), 0), 'SW2': (X(34), Y(BH - 4), 0), 'SW3': (X(46), Y(BH - 4), 0), 'SW4': (X(58), Y(BH - 4), 0),
    'S1': (X(70), Y(BH - 9), 0), 'S2': (X(84), Y(BH - 9), 0), 'RV1': (X(100), Y(BH - 4), 0)}
HOLES = [(X(3.5), Y(3.5)), (X(BW - 3.5), Y(3.5)), (X(3.5), Y(BH - 3.5)), (X(BW - 3.5), Y(BH - 3.5))]
pos = {}
for r, v in FIX.items(): pos[r] = v
byref = {p['ref']: p for p in parts}
mov = [p for p in parts if p['ref'] not in FIX]

# ---------------- Belegung ----------------
G = 0.25
NX, NY = int(BW / G) + 1, int(BH / G) + 1
occ = np.zeros((NY, NX), np.int16)
MARG = {'ic': float(sys.argv[5]) if len(sys.argv) > 5 else 1.0, 'p': 0.5}
def frect(p, x, y, a):
    b = rbbox(p['fp'], a); m = MARG['ic'] if p['kind'] == 'ic' else MARG['p']
    return x + b[0] - m, y + b[1] - m, x + b[2] + m, y + b[3] + m
def cells(rc):
    i0 = max(0, int((rc[0] - BX0) / G)); i1 = min(NX, int(math.ceil((rc[2] - BX0) / G)))
    j0 = max(0, int((rc[1] - BY0) / G)); j1 = min(NY, int(math.ceil((rc[3] - BY0) / G)))
    return j0, j1, i0, i1
def legal(rc, edge=1.0):
    if rc[0] < BX0 + edge or rc[1] < BY0 + edge or rc[2] > BX0 + BW - edge or rc[3] > BY0 + BH - edge: return False
    j0, j1, i0, i1 = cells(rc); return not occ[j0:j1, i0:i1].any()
def mark(rc, v):
    j0, j1, i0, i1 = cells(rc); occ[j0:j1, i0:i1] += v
for r, (x, y, a) in FIX.items():
    b = rbbox(byref[r]['fp'], a)
    mark((x + b[0] - 0.5, y + b[1] - 0.5, x + b[2] + 0.5, y + b[3] + 0.5), 1)
for hx, hy in HOLES: mark((hx - 4.0, hy - 4.0, hx + 4.0, hy + 4.0), 1)

# ---------------- Netze ----------------
def padxy(ref, num):
    x, y, a = pos[ref]
    for n, px, py in GEO[byref[ref]['fp']]['pads']:
        if n == str(num):
            dx, dy = rot(px, py, a); return x + dx, y + dy
nets = collections.defaultdict(list)
for p in parts:
    for pn, n in p['pins'].items():
        if n: nets[n].append((p['ref'], pn))
W8 = {n: (0.15 if n in ('+5V', 'GND') else 1.0) for n in nets}
# Abblockkondensator <-> IC
ics = sorted([p for p in parts if p['ref'].startswith('U')], key=lambda p: int(p['ref'][1:]))
decs = sorted([p for p in parts if p['group'] == 'Abblock'], key=lambda p: int(p['ref'][1:]))
for ic, c in zip(ics, decs):
    vcc = next(k for k, v in ic['pins'].items() if v == '+5V')
    nets[f'~dec{ic["ref"]}'] = [(ic['ref'], vcc), (c['ref'], 1)]; W8[f'~dec{ic["ref"]}'] = 3.0
pnets = collections.defaultdict(list)
for n, ks in nets.items():
    for r, _ in ks:
        if n not in pnets[r]: pnets[r].append(n)
def hpwl(n):
    xs, ys = zip(*(padxy(*k) for k in nets[n]))
    return W8[n] * ((max(xs) - min(xs)) + (max(ys) - min(ys)))

# Startplatzierung: ICs in einem Raster, Rest dazwischen
ROTS = {'ic': [90, 270], 'p': [0, 90, 180, 270]}
def find_free(p, x, y, a):
    x, y = round(x / 0.635) * 0.635, round(y / 0.635) * 0.635
    for rad in range(0, 400):
        cand = [(x + dx * 1.27, y + dy * 1.27) for dx in range(-rad, rad + 1) for dy in (-rad, rad)] + \
               [(x + dx * 1.27, y + dy * 1.27) for dy in range(-rad + 1, rad) for dx in (-rad, rad)]
        random.shuffle(cand)
        for cx, cy in cand:
            for aa in [a] + ROTS[p['kind']]:
                if legal(frect(p, cx, cy, aa)): return cx, cy, aa
    return None
order = sorted(mov, key=lambda p: (p['kind'] != 'ic', -(GEO[p['fp']]['bbox'][2] - GEO[p['fp']]['bbox'][0]) * (GEO[p['fp']]['bbox'][3] - GEO[p['fp']]['bbox'][1])))
fail = []
for i, p in enumerate(order):
    cx, cy = (X(14), Y(16)) if p['kind'] == 'ic' else (X(BW / 2 + random.uniform(-30, 30)), Y(BH / 2 + random.uniform(-15, 15)))
    r = find_free(p, cx, cy, ROTS[p['kind']][0])
    if r is None: fail.append(p['ref']); continue
    pos[p['ref']] = r; mark(frect(p, *r), 1)
print('nicht platzierbar:', fail)
if fail: sys.exit(1)
cost = sum(hpwl(n) for n in nets)
print('Start', round(cost))
NIT = int(sys.argv[4]) if len(sys.argv) > 4 else 300000
T0, T1 = 30.0, 0.05
for it in range(NIT):
    T = T0 * (T1 / T0) ** (it / NIT)
    rad = max(1.27, 50 * (T / T0) ** 0.5)
    p = random.choice(mov); ref = p['ref']; x, y, a = pos[ref]
    if random.random() < 0.1:
        q = random.choice(mov)
        if q is p or q['fp'] != p['fp']: continue
        aff = set(pnets[ref]) | set(pnets[q['ref']])
        old = sum(hpwl(n) for n in aff)
        pos[ref], pos[q['ref']] = pos[q['ref']], pos[ref]
        new = sum(hpwl(n) for n in aff)
        if new - old < 0 or random.random() < math.exp(-(new - old) / T): cost += new - old
        else: pos[ref], pos[q['ref']] = pos[q['ref']], pos[ref]
        continue
    nx, ny = round((x + random.uniform(-rad, rad)) / 0.635) * 0.635, round((y + random.uniform(-rad, rad)) / 0.635) * 0.635
    na = random.choice(ROTS[p['kind']]) if random.random() < 0.25 else a
    mark(frect(p, x, y, a), -1)
    rc = frect(p, nx, ny, na)
    if not legal(rc): mark(frect(p, x, y, a), 1); continue
    aff = pnets[ref]; old = sum(hpwl(n) for n in aff)
    pos[ref] = (nx, ny, na); new = sum(hpwl(n) for n in aff)
    if new - old < 0 or random.random() < math.exp(-(new - old) / T): cost += new - old; mark(rc, 1)
    else: pos[ref] = (x, y, a); mark(frect(p, x, y, a), 1)
print('Ende', round(cost), 'Belegung %.0f %%' % (100 * (occ > 0).mean()))
pickle.dump(dict(pos=pos, holes=HOLES, board=(BX0, BY0, BW, BH)), open('/tmp/pcb_place.pkl', 'wb'))
