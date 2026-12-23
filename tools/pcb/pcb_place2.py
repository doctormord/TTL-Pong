"""PCB v15 placement: classic matrix. ICs in rows/columns (25.4 mm pitch), all pin 1 bottom-left,
100n directly left of each IC, +5V/GND rails per row, lying resistors in the channels.
usage: pcb_place2.py W H seed NIT"""
import math, random, pickle, sys, collections
import numpy as np
W, H = float(sys.argv[1]), float(sys.argv[2])
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
NIT = int(sys.argv[4]) if len(sys.argv) > 4 else 200000
_argv = sys.argv; sys.argv = [sys.argv[0], '1']
src = open('/home/claude/ttl/sim/pcb_place.py').read()
exec(src[:src.index('# ---------------- feste Teile')])
sys.argv = _argv; random.seed(seed)
BX0, BY0, BW, BH = 101.6, 50.8, W, H
X = lambda v: BX0 + v; Y = lambda v: BY0 + v
byref = {p['ref']: p for p in parts}
def padsabs(ref, x, y, a):
    f = FPS[byref[ref]['fp']]; out = []
    for pd in f.pads:
        if pd.type == 'np_thru_hole': continue
        dx, dy = rot(pd.position.X, pd.position.Y, a)
        sx, sy = pd.size.X, pd.size.Y
        if ((pd.position.angle or 0) + a) % 180 == 90: sx, sy = sy, sx
        out.append((str(pd.number), x + dx, y + dy, sx, sy))
    return out
# ---------- feste Randteile, automatisch nach innen geschoben ----------
TOP = {'J4': (14 * 1.27 / 1.27, 0), 'J5': (33.02, 180), 'J1': (52.07, 270), 'J6': (64.77, 0)}
TOP = {'J4': (13.97, 0), 'J5': (33.02, 180), 'J1': (52.07, 270), 'J6': (64.77, 0)}
BOTC = {'J2': 18.5, 'SW1': 37.0, 'SW2': 49.0, 'SW3': 61.0, 'SW4': 73.0, 'S1': 86.0, 'S2': 99.0, 'RV1': 112.0, 'D3': 123.0, 'J3': BW - 18.5}
pos = {}
MINE = 1.0   # Kupfer zum Rand
HOLES = [(X(3.5), Y(3.5)), (X(BW - 3.5), Y(3.5)), (X(3.5), Y(BH - 3.5)), (X(BW - 3.5), Y(BH - 3.5))]
HOLE_R = 4.0   # Schraubenkopf/Abstandsbolzen 5,5 mm + Luft
def hole_hit(ref, x, y, a):
    b = rbbox(byref[ref]['fp'], a); x0, y0, x1, y1 = x + b[0], y + b[1], x + b[2], y + b[3]
    return any(math.hypot(max(x0 - hx, 0, hx - x1), max(y0 - hy, 0, hy - y1)) < HOLE_R for hx, hy in HOLES)
for ref, (x, a) in TOP.items():
    y = -20.0
    while True:
        ps = padsabs(ref, X(x), Y(y), a)
        if min(py - sy / 2 for _, _, py, _, sy in ps) - BY0 >= MINE: break
        y += 0.635
    while hole_hit(ref, X(x), Y(y), a): x += 0.635
    pos[ref] = (X(x), Y(y), a)
for ref, cx in BOTC.items():
    b = rbbox(byref[ref]['fp'], 0); x = cx - (b[0] + b[2]) / 2
    if ref.startswith('SW'): x = round(x / 1.27) * 1.27            # äußere Pins (1, 3) ins 1,27-mm-Raster
    if ref in ('J2', 'J3'): y = BH - 2.5                      # DIN-Front bündig mit der Kante
    elif ref == 'D3': y = BH - 9.0                             # LED-Kuppe ragt 1 mm über die Kante (Frontplatte)
    else:
        y = BH + 20.0
        while True:
            ps = padsabs(ref, X(x), Y(y), 0)
            if BY0 + BH - max(py + sy / 2 for _, _, py, _, sy in ps) >= MINE + (2.4 if ref.startswith('SW') else 0.5): break   # Schiebeschalter: Platz für Leitungen unter den 2-mm-Pins
            y -= 0.635
    if hole_hit(ref, X(x), Y(y), 0): print('WARNUNG Loch:', ref)
    pos[ref] = (X(x), Y(y), 0)
BOT = BOTC
FIXED = set(pos)
def cbox(ref, x, y, a):
    b = rbbox(byref[ref]['fp'], a); m = 1.0 if ref.startswith('JP') else 0.0   # Jumper: Platz zum Herausführen der Mittelpins
    return (x + b[0] - m, y + b[1] - m, x + b[2] + m, y + b[3] + m)
top_res = max(cbox(r, *pos[r])[3] for r in TOP) - BY0
bot_res = BY0 + BH - min(cbox(r, *pos[r])[1] for r in BOT)
# ---------- Reihen/Spalten ----------
SP = 25.4; XS = 6.35
NC = int((BW - XS - 5.08 - 20.32) // SP) + 1
ics = [p for p in parts if p['kind'] == 'ic' and p['value'] != 'NE555'] + [byref['X1']]   # v18: NE555 frei platziert
decaps = sorted([p for p in parts if p['group'] == 'Abblock'], key=lambda p: int(p['ref'][1:]))
icsU = sorted([p for p in parts if p['ref'].startswith('U')], key=lambda p: int(p['ref'][1:]))
DEC = {ic['ref']: c['ref'] for ic, c in zip(icsU, decaps)}
units = len(ics)
NR = math.ceil(units / NC)
avail = BH - top_res - bot_res - 2.54
fixed_h = NR * 12.7
C = 2.54 * math.floor((avail - fixed_h) / max(NR - 1, 1) / 2.54)
C = float(__import__('os').environ.get('CHAN', C))   # v20: Kanalbreite festhalten
print(f'Spalten {NC} Reihen {NR} Kanal {C:.2f} mm (top {top_res:.1f}, bottom {bot_res:.1f})')
if C < 5.08: print('passt nicht'); sys.exit(1)
EXTRA = float(__import__('os').environ.get('EXTRA', '0'))   # v18: zusätzlicher Streifen hinten (Jumperleiste)
y = BY0 + 2.54 * math.ceil((top_res + 1.27) / 2.54) + EXTRA
rows = []   # (y_rail+, y_top_pins, y_bot_pins, y_rail-)
for r in range(NR):
    hh = 12.7
    rows.append((y, y + 2.54, y + 10.16 if r else y + 10.16, y + hh)); y += hh + C
slots = [(r, c) for r in range(NR) for c in range(NC)]
def slotx(c): return X(XS + c * SP)
# ---------- Startbelegung ----------
U3 = byref['U3']
content = {s: None for s in slots}
u3c = 0
free = [s for s in slots if content[s] is None]
others = [p['ref'] for p in ics]
random.shuffle(free)
import os
PREV = os.environ.get('PREV')
if PREV:   # v18: bestehende Platzierung übernehmen, nur neue Teile setzen
    pv = pickle.load(open(PREV, 'rb'))
    for s_, v_ in pv['content'].items(): content[s_] = v_
    newics = [r for r in others if r not in pv['content'].values()]
    for r_, s_ in zip(newics, [s_ for s_ in slots if content[s_] in (None, '#')]): content[s_] = r_
else:
    for ref, s in zip(others, free): content[s] = ref
def place_slot(s):
    ref = content[s]
    if ref in (None, '#'): return
    r, c = s; x0 = slotx(c); yr = rows[r]
    p = byref[ref]
    if ref == 'X1': pos[ref] = (x0 + 2.54, yr[2], 0)
    else:            pos[ref] = (x0 + 2.54, yr[2], 90)
    if ref in DEC: pos[DEC[ref]] = (x0 - 1.27, yr[1], 270)
for s in slots: place_slot(s)
if PREV:
    for r_, v_ in pv['pos'].items():
        if r_ in byref and r_ not in pos:
            _sp = float(os.environ.get('PSPLIT', '-1e9'))   # v20: Teile vor dieser y-Linie (hinterer Streifen) bleiben stehen
            pos[r_] = (v_[0], v_[1] + (0.0 if v_[1] < _sp else float(os.environ.get('PSHIFT', EXTRA))), v_[2])
mov = [p for p in parts if p['ref'] not in pos and p['ref'] not in FIXED]
NEWREFS = {p['ref'] for p in mov}
print('ICs', len(ics), 'frei zu platzieren', len(mov))
# ---------- Belegungsraster ----------
G = 0.254
NX, NY = int(BW / G) + 1, int(BH / G) + 1
occ = np.zeros((NY, NX), np.int16)
padb = np.zeros((NY, NX), np.int16)   # Sperrband für Pads (Schienen)
def cells(rc):
    x0, y0, x1, y1 = rc
    return (max(0, int((y0 - BY0) / G)), min(NY, int(math.ceil((y1 - BY0) / G))),
            max(0, int((x0 - BX0) / G)), min(NX, int(math.ceil((x1 - BX0) / G))))
def mark(arr, rc, v):
    a, b, c, d = cells(rc); arr[a:b, c:d] += v
EDGE = 2.5
CUM = None
if __import__('os').environ.get('PREVSES'):   # v19 inkrementell: Pads neuer Teile nur auf freies oder netzgleiches Kupfer
    import cv2, re as _re
    CUM = np.full((int(BH / 0.254) + 2, int(BW / 0.254) + 2), -1, np.int32); NID = {}
    def _put(img_mask, nid):
        cur = CUM[img_mask]; CUM[img_mask] = np.where((cur == -1) | (cur == nid), nid, -2)
    for L in open(__import__('os').environ['PREVSES']):
        m = _re.match(r'\(net "([^"]+)" \(wire \(path \S+ (\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+)', L)
        m2 = None if m else _re.match(r'\(net "([^"]+)" \(via "V" (-?\d+) (-?\d+)', L)
        if not (m or m2): continue
        nm = (m or m2).group(1); nid = NID.setdefault(nm, len(NID)); tmp = np.zeros(CUM.shape, np.uint8)
        px = lambda v: int(round((v / 1e4 - BX0) / 0.254)); py = lambda v: int(round((-v / 1e4 - BY0) / 0.254))
        if m:
            w, x1, y1, x2, y2 = (int(v) for v in m.groups()[1:]); cv2.line(tmp, (px(x1), py(y1)), (px(x2), py(y2)), 1, max(1, int(round((w / 1e4) / 0.254))))
        else:
            x_, y_ = (int(v) for v in m2.groups()[1:]); cv2.circle(tmp, (px(x_), py(y_)), int(round(0.55 / 0.254)), 1, -1)
        _put(tmp > 0, nid)
def legal(ref, x, y, a):
    x0, y0, x1, y1 = cbox(ref, x, y, a)
    if CUM is not None and ref in NEWREFS:
        for pn_, px_, py_, sx_, sy_ in padsabs(ref, x, y, a):
            r_ = max(sx_, sy_) / 2 + 0.32; i0, i1 = int((px_ - r_ - BX0) / 0.254), int((px_ + r_ - BX0) / 0.254) + 1
            j0, j1 = int((py_ - r_ - BY0) / 0.254), int((py_ + r_ - BY0) / 0.254) + 1
            reg = CUM[max(j0, 0):j1, max(i0, 0):i1]; own_ = NID.get(byref[ref]['pins'].get(int(pn_), ''), -9) if pn_.isdigit() else -9
            if ((reg != -1) & (reg != own_)).any(): return False
    if ref in NEWREFS and ref.startswith(os.environ.get('NEWYPFX', '')) and y1 > float(__import__('os').environ.get('NEWYMAX', '1e9')): return False   # v20: neue Teile in den hinteren Streifen
    if ref.startswith('JP') and y1 > BY0 + 112 + EXTRA: return False      # Jumper nicht unter dem Bedienfeld (Höhe ~9 mm)
    if x0 < BX0 + EDGE or y0 < BY0 + EDGE or x1 > BX0 + BW - EDGE or y1 > BY0 + BH - EDGE: return False
    a_, b_, c_, d_ = cells((x0, y0, x1, y1))
    if occ[a_:b_, c_:d_].any(): return False
    for _, px, py, sx, sy in padsabs(ref, x, y, a):
        r = max(sx, sy) / 2
        a_, b_, c_, d_ = cells((px - r, py - r, px + r, py + r))
        if padb[a_:b_, c_:d_].any(): return False
    return True
# Slots komplett reservieren (DIP-16-Länge + Kondensator)
for r, c in slots:
    x0 = slotx(c); yr = rows[r]
    mark(occ, (x0 - 1.27 - 1.1, yr[1] - 1.6, x0 + 2.54 + 17.78 + 1.6, yr[2] + 1.6), 1)
for r in FIXED:
    b_ = cbox(r, *pos[r]); mark(occ, (b_[0] - 1.5, b_[1] - 2.5, b_[2] + 1.5, b_[3] + 2.5), 1)   # Zugang zu Randteilen frei halten
for hx, hy in HOLES: mark(occ, (hx - HOLE_R, hy - HOLE_R, hx + HOLE_R, hy + HOLE_R), 1)
if PREV:
    for r_ in pos:
        if r_ not in FIXED and byref[r_]['kind'] != 'ic' and r_ not in DEC.values(): mark(occ, cbox(r_, *pos[r_]), 1)
XL, XR = X(2.54), X(BW - 2.54)
for yr in rows:
    for yy in (yr[0], yr[3]): mark(padb, (BX0, yy - 0.81, BX0 + BW, yy + 0.81), 1)
mark(padb, (XL - 0.81, BY0, XL + 0.81, BY0 + BH), 1); mark(padb, (XR - 0.81, BY0, XR + 0.81, BY0 + BH), 1)
mark(occ, (XL - 1.0, rows[0][0] - 1, XL + 1.0, rows[-1][3] + 1), 1); mark(occ, (XR - 1.0, rows[0][0] - 1, XR + 1.0, rows[-1][3] + 1), 1)
# ---------- Netze / HPWL ----------
PW = {'+5V', 'GND'}
nets = collections.defaultdict(list)
for p in parts:
    for pn, n in p['pins'].items():
        if n and n not in PW: nets[n].append((p['ref'], str(pn)))
GEOP = {name: {str(pd.number): (pd.position.X, pd.position.Y) for pd in f.pads} for name, f in FPS.items()}
def padxy(ref, num):
    x, y, a = pos[ref]; px, py = GEOP[byref[ref]['fp']][num]; dx, dy = rot(px, py, a); return x + dx, y + dy
VIDC = [p['ref'] for p in parts if p['group'] == 'Video'] + ['J4']
nets['#VIDEO'] = [(r, '1') for r in VIDC]
for ic, c in DEC.items():
    if ic not in content.values(): nets['#DEC_' + c] = [(c, '1'), (ic, '8' if byref[ic]['npins'] == 8 else '14')]
WT = {'NBTN_P': 10.0, 'PAD_L': 8.0, 'PAD_R': 8.0, '#VIDEO': 2.0, 'OSC': 4.0, 'VMIX': 12.0, '#DEC_C52': 8.0, 'T1_n': 6.0, 'T2_n': 6.0, 'T3_n': 6.0, 'TONE_n': 6.0, 'SYNC_n': 3.0}
def hpwl(n):
    xs, ys = zip(*(padxy(*k) for k in nets[n])); return WT.get(n, 1.0) * ((max(xs) - min(xs)) + (max(ys) - min(ys)))
pnets = collections.defaultdict(set)
for n, ks in nets.items():
    for r, _ in ks: pnets[r].add(n)
ROTS = {}
for p in mov:
    fp = p['fp']
    ROTS[p['ref']] = [0, 180] if ('R_Axial' in fp or ('D_DO-35' in fp and not __import__('os').environ.get('PREVSES'))) else [0, 90, 180, 270]
def find_free(ref, x, y):
    x, y = round(x / 1.27) * 1.27, round(y / 1.27) * 1.27
    for rad in range(0, 200):
        cand = [(x + dx * 1.27, y + dy * 1.27) for dx in range(-rad, rad + 1) for dy in (-rad, rad)] + \
               [(x + dx * 1.27, y + dy * 1.27) for dy in range(-rad + 1, rad) for dx in (-rad, rad)]
        random.shuffle(cand)
        for cx, cy in cand:
            for a in ROTS[ref]:
                if legal(ref, cx, cy, a): return cx, cy, a
    return None
# Start: jedes Teil nahe dem Schwerpunkt seiner IC-Partner
order = sorted(mov, key=lambda p: (not p['ref'].startswith('RV'), -len(p['pins'])))   # Trimmer zuerst (passt nicht in die 5-mm-Kanäle)
fail = []
for p in order:
    pts = [padxy(r, k) for n in pnets[p['ref']] for r, k in nets[n] if r in pos]
    cx, cy = (np.mean([q[0] for q in pts]), np.mean([q[1] for q in pts])) if pts else (X(BW / 2), Y(BH / 2))
    r = find_free(p['ref'], cx, cy)
    if r is None: fail.append(p['ref']); continue
    pos[p['ref']] = r; mark(occ, cbox(p['ref'], *r), 1)
print('nicht platzierbar:', fail)
if fail: sys.exit(1)
cost = sum(hpwl(n) for n in nets); print('Start', round(cost))
T0, T1 = 20.0, 0.05
movrefs = [p['ref'] for p in mov]
def slot_nets(s):
    ref = content[s]; return pnets[ref] if ref not in (None, '#') else set()
for it in range(NIT):
    T = T0 * (T1 / T0) ** (it / NIT)
    u = random.random()
    if u < 0.15 and PREV: continue
    if u < 0.15:   # zwei IC-Plätze tauschen
        s1, s2 = random.sample(slots, 2)
        if content[s1] == content[s2]: continue
        aff = slot_nets(s1) | slot_nets(s2)
        old = sum(hpwl(n) for n in aff)
        bk = dict(pos)
        content[s1], content[s2] = content[s2], content[s1]; place_slot(s1); place_slot(s2)
        new = sum(hpwl(n) for n in aff)
        if new - old < 0 or random.random() < math.exp(-(new - old) / T): cost += new - old
        else:
            content[s1], content[s2] = content[s2], content[s1]; pos.clear(); pos.update(bk)
        continue
    if False:   # (U3-Sonderfall entfällt)
        c2 = random.randrange(0, NC - 1)
        if c2 == u3c: continue
        A, B = [(0, u3c), (0, u3c + 1)], [(0, c2), (0, c2 + 1)]
        if set(A) & set(B): continue
        aff = set().union(*(slot_nets(s) for s in A + B))
        old = sum(hpwl(n) for n in aff); bk = dict(pos); bkc = dict(content)
        for a_, b_ in zip(A, B): content[a_], content[b_] = content[b_], content[a_]
        for s in A + B: place_slot(s)
        # Reservierung bleibt gleich (alle Slots reserviert); U3 ragt tiefer: prüfen, dass kein Teil dort liegt
        x0 = slotx(c2); rc = (x0 - 1.3, rows[0][2] + 1.3, x0 + 2.54 + 27.94 + 1.3, rows[0][1] + 15.24 + 1.3)
        a_, b_, c_, d_ = cells(rc); x1 = slotx(u3c)
        mark(occ, (x1 - 1.3, rows[0][2] + 1.3, x1 + 2.54 + 27.94 + 1.3, rows[0][1] + 15.24 + 1.3), -1)
        ok = not occ[a_:b_, c_:d_].any()
        new = sum(hpwl(n) for n in aff)
        if ok and (new - old < 0 or random.random() < math.exp(-(new - old) / T)):
            cost += new - old; mark(occ, rc, 1); u3c = c2
        else:
            mark(occ, (x1 - 1.3, rows[0][2] + 1.3, x1 + 2.54 + 27.94 + 1.3, rows[0][1] + 15.24 + 1.3), 1)
            content.clear(); content.update(bkc); pos.clear(); pos.update(bk)
        continue
    ref = random.choice(movrefs); x, y, a = pos[ref]
    if u < 0.27:   # gleiche Bauform tauschen
        q = random.choice(movrefs)
        if q == ref or byref[q]['fp'] != byref[ref]['fp']: continue
        aff = pnets[ref] | pnets[q]; old = sum(hpwl(n) for n in aff)
        pos[ref], pos[q] = pos[q], pos[ref]; new = sum(hpwl(n) for n in aff)
        if new - old < 0 or random.random() < math.exp(-(new - old) / T): cost += new - old
        else: pos[ref], pos[q] = pos[q], pos[ref]
        continue
    rad = max(1.27, 40 * (T / T0) ** 0.5)
    nx, ny = round((x + random.uniform(-rad, rad)) / 1.27) * 1.27, round((y + random.uniform(-rad, rad)) / 1.27) * 1.27
    na = random.choice(ROTS[ref]) if random.random() < 0.2 else a
    mark(occ, cbox(ref, x, y, a), -1)
    if not legal(ref, nx, ny, na): mark(occ, cbox(ref, x, y, a), 1); continue
    aff = pnets[ref]; old = sum(hpwl(n) for n in aff)
    pos[ref] = (nx, ny, na); new = sum(hpwl(n) for n in aff)
    if new - old < 0 or random.random() < math.exp(-(new - old) / T): cost += new - old; mark(occ, cbox(ref, nx, ny, na), 1)
    else: pos[ref] = (x, y, a); mark(occ, cbox(ref, x, y, a), 1)
print('Ende', round(cost))
# ---------- Schienen ----------
xend = slotx(NC - 1) + 2.54 + 17.78 + 1.27
rails = []   # (net, layer, x1, y1, x2, y2, width)
fvias = []
for yr in rows:
    rails.append(('+5V', 'F.Cu', XL, yr[0], xend, yr[0], 1.0)); fvias.append(('+5V', XL, yr[0]))
    rails.append(('GND', 'F.Cu', slotx(0) - 1.27, yr[3], XR, yr[3], 1.0)); fvias.append(('GND', XR, yr[3]))
rails.append(('+5V', 'B.Cu', XL, rows[0][0], XL, rows[-1][0], 1.0))
rails.append(('GND', 'B.Cu', XR, rows[0][3], XR, rows[-1][3], 1.0))
pickle.dump(dict(pos=pos, holes=HOLES, board=(BX0, BY0, BW, BH), rails=rails, fvias=fvias, rows=rows,
                 content=content, NC=NC), open('/tmp/pcb_place.pkl', 'wb'))
print('ok')
