"""PCB step 3: read Freerouting SES, write KiCad .kicad_pcb, check copper connectivity + clearances."""
import math, pickle, re, sys, copy, collections, uuid
sys.argv = [sys.argv[0], '1'] + sys.argv[1:]
src = open('/home/claude/ttl/sim/pcb_place.py').read()
exec(src[:src.index('# ---------------- feste Teile')])
from kiutils.board import Board
from symbols import eng
from kiutils.items.brditems import Segment, Via
from kiutils.items.common import Position, Net
SES = sys.argv[4] if len(sys.argv) > 4 else '/tmp/route/tennis.ses'
OUT = sys.argv[5] if len(sys.argv) > 5 else '/home/claude/ttl/kicad/project/tennis.kicad_pcb'
D = pickle.load(open('/tmp/pcb_place.pkl', 'rb'))
pos, HOLES, (BX0, BY0, BW, BH) = D['pos'], D['holes'], D['board']

# ---------- SES lesen ----------
s = open(SES).read()
res = re.search(r'\(resolution um (\d+)\)', s[s.index('(routes'):]); K = 1000.0 * int(res.group(1))
tracks, vias = [], []
for m in re.finditer(r'\(net\s+"?([^"\s()]+)"?\s*((?:\((?:wire|via)(?:[^()]|\([^()]*(?:\([^()]*\))*[^()]*\))*\)\s*)*)\)', s):
    net, body = m.group(1), m.group(2)
    for w in re.finditer(r'\(path\s+(\S+)\s+(\d+)\s+([-\d\s.]+)\)', body):
        lay, wd = w.group(1), int(w.group(2)) / K
        c = [float(v) for v in w.group(3).split()]
        pts = [(c[i] / K, -c[i + 1] / K) for i in range(0, len(c), 2)]
        for a, b in zip(pts, pts[1:]):
            if a != b: tracks.append((net, lay, wd, a, b))
    for v in re.finditer(r'\(via\s+"?[^"\s]+"?\s+([-\d.]+)\s+([-\d.]+)', body):
        vias.append((net, (float(v.group(1)) / K, -float(v.group(2)) / K)))
print('SES:', len(tracks), 'Segmente', len(vias), 'Vias')

# ---------- Pads (absolut) ----------
netnames = sorted({n for p in parts for n in p['pins'].values() if n})
NID = {n: i + 1 for i, n in enumerate(netnames)}
pads = []   # (ref, num, net, x, y, sx, sy, shape)
for p in parts:
    f = FPS[p['fp']]; x, y, a = pos[p['ref']]
    for pd in f.pads:
        if pd.type == 'np_thru_hole': continue
        num = str(pd.number); n = p['pins'].get(int(num)) if num.isdigit() else None
        dx, dy = rot(pd.position.X, pd.position.Y, a)
        sx, sy = pd.size.X, pd.size.Y
        if ((pd.position.angle or 0) + a) % 180 == 90: sx, sy = sy, sx
        pads.append((p['ref'], num, n or '', x + dx, y + dy, sx, sy, pd.shape))

# ---------- Board schreiben ----------
b = Board.create_new()
b.nets = [Net(number=0, name='')] + [Net(number=NID[n], name=n) for n in netnames]
from kiutils.items.gritems import GrLine
from kiutils.items.common import Property
corners = [(BX0, BY0), (BX0 + BW, BY0), (BX0 + BW, BY0 + BH), (BX0, BY0 + BH)]
for a_, b_ in zip(corners, corners[1:] + corners[:1]):
    b.graphicItems.append(GrLine(start=Position(*a_), end=Position(*b_), layer='Edge.Cuts', width=0.1))
def place_fp(f, ref, val, x, y, a, pinmap=None):
    f = copy.deepcopy(f); f.position = Position(X=x, Y=y, angle=a or None); f.layer = 'F.Cu'
    f.tstamp = str(uuid.uuid4())
    for g in f.graphicItems:
        if getattr(g, 'type', None) == 'reference': g.text = ref
        if getattr(g, 'type', None) == 'value': g.text = val
        if hasattr(g, 'position') and getattr(g, 'type', None) in ('reference', 'value', 'user'):
            g.position.angle = ((g.position.angle or 0) + a) % 360 or None
    for pd in f.pads:
        pd.position.angle = ((pd.position.angle or 0) + a) % 360 or None
        num = str(pd.number)
        if pinmap and num.isdigit() and pinmap.get(int(num)):
            n = pinmap[int(num)]; pd.net = Net(number=NID[n], name=n)
    b.footprints.append(f)
for p in parts:
    x, y, a = pos[p['ref']]
    place_fp(FPS[p['fp']], p['ref'], eng(p['value']), x, y, a, p['pins'])
for i, (hx, hy) in enumerate(HOLES):
    place_fp(MH, f'H{i + 1}', 'M3', hx, hy, 0)
for net, lay, wd, a_, b_ in tracks:
    b.traceItems.append(Segment(start=Position(*a_), end=Position(*b_), width=wd, layer=lay, net=NID[net], tstamp=str(uuid.uuid4())))
for net, (x, y) in vias:
    b.traceItems.append(Via(position=Position(x, y), size=1.1, drill=0.5, layers=['F.Cu', 'B.Cu'], net=NID[net], tstamp=str(uuid.uuid4())))
b.to_file(OUT)
# GND-Flächen (ungefüllt, KiCad: Taste B füllt) auf beiden Lagen
txt = open(OUT).read().rstrip()
assert txt.endswith(')')
zones = ''
for lay in ('B.Cu', 'F.Cu'):
    m = 0.5
    zones += f'''  (zone (net {NID['GND']}) (net_name "GND") (layer "{lay}") (tstamp {uuid.uuid4()}) (hatch edge 0.5)
    (connect_pads (clearance 0.3)) (min_thickness 0.25) (filled_areas_thickness no)
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts (xy {BX0 + m} {BY0 + m}) (xy {BX0 + BW - m} {BY0 + m}) (xy {BX0 + BW - m} {BY0 + BH - m}) (xy {BX0 + m} {BY0 + BH - m}))))
'''
txt = txt[:-1] + zones + ')\n'
open(OUT, 'w').write(txt)
print('geschrieben', OUT)

# ---------- Prüfung: Kupfer-Konnektivität + Abstände ----------
def segdist(p, q, r, s_):
    def pd(a, b, c):
        bx, by = c[0] - b[0], c[1] - b[1]; L = bx * bx + by * by
        t = 0 if L == 0 else max(0, min(1, ((a[0] - b[0]) * bx + (a[1] - b[1]) * by) / L))
        return math.hypot(a[0] - b[0] - t * bx, a[1] - b[1] - t * by)
    def inter(a, b, c, d):
        def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        d1, d2, d3, d4 = cr(c, d, a), cr(c, d, b), cr(a, b, c), cr(a, b, d)
        return d1 * d2 < 0 and d3 * d4 < 0
    if inter(p, q, r, s_): return 0.0
    return min(pd(p, r, s_), pd(q, r, s_), pd(r, p, q), pd(s_, p, q))
def rectdist(seg, rc):
    (x0, y0), (x1, y1) = rc; p, q = seg
    def inside(pt): return x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1
    if inside(p) or inside(q): return 0.0
    cs = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return min(segdist(p, q, cs[i], cs[(i + 1) % 4]) for i in range(4))
def odist(A, B):
    ra, rb = len(A) > 5, len(B) > 5
    if ra and rb:
        (a0, a1), (b0, b1) = A[3], B[3]
        dx = max(b0[0] - a1[0], a0[0] - b1[0], 0); dy = max(b0[1] - a1[1], a0[1] - b1[1], 0)
        return math.hypot(dx, dy)
    if ra: return rectdist(B[3], A[3]) - B[4]
    if rb: return rectdist(A[3], B[3]) - A[4]
    return segdist(*A[3], *B[3]) - A[4] - B[4]
# Objekte: (net, layers, kind, geom, radius[, 'R'])
objs = []
for net, lay, wd, a_, b_ in tracks: objs.append((net, {lay}, 'T', (a_, b_), wd / 2))
for net, (x, y) in vias: objs.append((net, {'F.Cu', 'B.Cu'}, 'V', ((x, y), (x, y)), 0.55))
for ref, num, n, x, y, sx, sy, sh in pads:
    # Pad als Stadion/Kreis angenähert (konservativ für Rechteck: Innenkreis + Achse)
    if sh in ('rect', 'roundrect'):
        objs.append((n, {'F.Cu', 'B.Cu'}, 'P' + ref + '.' + num, ((x - sx / 2, y - sy / 2), (x + sx / 2, y + sy / 2)), 0.0, 'R'))
        continue
    r = min(sx, sy) / 2; L = (max(sx, sy) - min(sx, sy)) / 2
    g = ((x - L, y), (x + L, y)) if sx >= sy else ((x, y - L), (x, y + L))
    objs.append((n, {'F.Cu', 'B.Cu'}, 'P' + ref + '.' + num, g, r))
# Gitter-Index
cell = 3.0; grid = collections.defaultdict(list)
for i, o in enumerate(objs):
    (x1, y1), (x2, y2) = o[3]; r = o[4] + 0.3
    for gx in range(int((min(x1, x2) - r) // cell), int((max(x1, x2) + r) // cell) + 1):
        for gy in range(int((min(y1, y2) - r) // cell), int((max(y1, y2) + r) // cell) + 1):
            grid[(gx, gy)].append(i)
parent = list(range(len(objs)))
def find(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
viol = []; near = []; seen = set()
for cellk, idx in grid.items():
    for ii in range(len(idx)):
        for jj in range(ii + 1, len(idx)):
            i, j = idx[ii], idx[jj]
            if (i, j) in seen: continue
            seen.add((i, j))
            A, B = objs[i], objs[j]
            if not (A[1] & B[1]): continue
            d = odist(A, B)
            if A[0] == B[0] and A[0]:
                if d <= 0.01: parent[find(i)] = find(j)
            elif A[2][0] == 'P' and B[2][0] == 'P' and A[2].split('.')[0] == B[2].split('.')[0]:
                continue
            elif d < 0.8 - 0.005:
                near.append(d)
                if d >= 0.3 - 0.005: continue
                viol.append((round(d, 3), A[0], A[2][:10], B[0], B[2][:10], A[3][0], A[3], B[3]))
# Rand- und Bohrlochabstand
edge_bad = []
for o in objs:
    if o[2][0] == 'P': continue
    for (x, y) in o[3]:
        m = min(x - BX0, BX0 + BW - x, y - BY0, BY0 + BH - y) - o[4]
        if m < 0.5 - 1e-3: edge_bad.append((o[0], round(m, 3), (x, y)))
        for hx, hy in HOLES:
            if math.hypot(x - hx, y - hy) - o[4] - 1.6 < 0.3: edge_bad.append((o[0], 'Loch', (x, y)))
pad_out = [(r, nm, round(min(x - sx / 2 - BX0, BX0 + BW - x - sx / 2, y - sy / 2 - BY0, BY0 + BH - y - sy / 2), 2)) for r, nm, n, x, y, sx, sy, sh in pads if min(x - sx / 2 - BX0, BX0 + BW - x - sx / 2, y - sy / 2 - BY0, BY0 + BH - y - sy / 2) < 0.5]
print('Pads näher als 0.5 mm am Rand / außerhalb:', pad_out)
print('Rand/Loch-Verletzungen:', len(edge_bad), edge_bad[:5])
groups = collections.defaultdict(set)
for i, o in enumerate(objs):
    if o[2][0] == 'P' and o[0]: groups[o[0]].add(find(i))
padnets = collections.Counter(o[0] for o in objs if o[2][0] == 'P' and o[0])
open_nets = {n: len(g) for n, g in groups.items() if len(g) > 1 and padnets[n] > 1}
print('Netze offen:', len(open_nets), sorted(open_nets.items())[:30])
print('Abstandsverletzungen (<0.3 mm):', len(viol), '| Stellen 0.3-0.8 mm:', sum(1 for d in near if d >= 0.295))
for v in sorted(viol)[:15]: print('  ', v)
pickle.dump(dict(open=open_nets, viol=viol, tracks=tracks, vias=vias, pads=pads), open('/tmp/pcb_check.pkl', 'wb'))
