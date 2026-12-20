"""v15: grid prep for router2 (1.27 mm), run, convert (45° chamfers) to SES-like file incl. rails."""
import math, pickle, sys, subprocess, collections
import numpy as np
ITER = sys.argv[1] if len(sys.argv) > 1 else '300'
CONV_ONLY = len(sys.argv) > 2 and sys.argv[2] == 'conv'
sys.argv = [sys.argv[0], '1']
src = open('/home/claude/ttl/sim/pcb_place.py').read()
exec(src[:src.index('# ---------------- feste Teile')])
import os, json
EXCL = set(filter(None, os.environ.get('EXCL', '').split(',')))      # Teile weglassen (alte Netzreihenfolge rekonstruieren)
parts = [p for p in parts if p['ref'] not in EXCL]
D = pickle.load(open('/tmp/pcb_place.pkl', 'rb'))
pos, HOLES, (BX0, BY0, BW, BH) = D['pos'], D['holes'], D['board']
RAILS, FVIAS = D['rails'], D['fvias']
P = 1.27; CLR = 0.3; HWS, HWP = 0.15, 0.3; VR = 0.55; EDGE = 0.5
PWR = {'+5V', 'GND'}
I0, J0 = round(BX0 / P), round(BY0 / P)
NX, NY = round(BW / P) + 1, round(BH / P) + 1
xs = (np.arange(NX) + I0) * P; ys = (np.arange(NY) + J0) * P
GX, GY = np.meshgrid(xs, ys)
netnames = sorted({n for p in parts for n in p['pins'].values() if n})
K = {n: i for i, n in enumerate(netnames)}
tzs = np.full((2, NY, NX), -1, np.int32); tzp = np.full((2, NY, NX), -1, np.int32); vz = np.full((NY, NX), -1, np.int32)
soft = np.zeros((NY, NX), np.float32)
def zone(arr, mask, owner):
    cur = arr[mask]; arr[mask] = np.where((cur == -1) | (cur == owner), owner, -2)
def both(mask, owner, hw_extra=0.0, d=None):
    pass
terms = collections.defaultdict(list); bad = []; rectp = []
for p in parts:
    f = FPS[p['fp']]; x, y, a = pos[p['ref']]
    for pd in f.pads:
        dx, dy = rot(pd.position.X, pd.position.Y, a); cx, cy = x + dx, y + dy
        if pd.type == 'np_thru_hole':
            m = np.hypot(GX - cx, GY - cy) < pd.drill.diameter / 2 + CLR + VR
            tzs[:, m] = -2; tzp[:, m] = -2; vz[m] = -2; continue
        num = str(pd.number); n = p['pins'].get(int(num)) if num.isdigit() else None
        owner = K[n] if n else -3
        sx, sy = pd.size.X, pd.size.Y
        if ((pd.position.angle or 0) + a) % 180 == 90: sx, sy = sy, sx
        if pd.shape in ('rect', 'roundrect') or abs(pd.size.X - 1.6) > 0.05 or abs(pd.size.Y - 1.6) > 0.05: rectp.append((n, cx, cy))
        if pd.shape in ('rect', 'roundrect'):
            d = np.hypot(np.maximum(np.abs(GX - cx) - sx / 2, 0), np.maximum(np.abs(GY - cy) - sy / 2, 0))
        else:
            r = min(sx, sy) / 2; L = (max(sx, sy) - min(sx, sy)) / 2
            d = (np.hypot(np.maximum(np.abs(GX - cx) - L, 0), GY - cy) if sx >= sy else np.hypot(GX - cx, np.maximum(np.abs(GY - cy) - L, 0))) - r
        offg = abs(cx / P - round(cx / P)) > 0.02 or abs(cy / P - round(cy / P)) > 0.02
        if offg: d = d - 0.16
        for l in (0, 1):
            zone(tzs[l], d < CLR + HWS, owner); zone(tzp[l], d < CLR + HWP, owner)
        zone(vz, d < CLR + VR, owner)
        soft[(d < 0.8 + HWS) & (d >= CLR + HWS)] += 0.3
        if n:
            i, j = int(round(cx / P)) - I0, int(round(cy / P)) - J0
            if not (0 <= i < NX and 0 <= j < NY) or d[j, i] > 0: bad.append((p['ref'], num))
            terms[n].append(j * NX + i)
for arr in (tzs, tzp): arr[arr == -3] = -2
vz[vz == -3] = -2
# Schienen + feste Vias
fixed = collections.defaultdict(set)
def segd(x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1; L = vx * vx + vy * vy
    t = np.clip(((GX - x1) * vx + (GY - y1) * vy) / L, 0, 1) if L else 0
    return np.hypot(GX - x1 - t * vx, GY - y1 - t * vy)
for net, lay, x1, y1, x2, y2, w in RAILS:
    l = 0 if lay == 'F.Cu' else 1; d = segd(x1, y1, x2, y2) - w / 2
    zone(tzs[l], d < CLR + HWS, K[net]); zone(tzp[l], d < CLR + HWP, K[net]); zone(vz, d < CLR + VR, K[net])
    on = np.argwhere(segd(x1, y1, x2, y2) < 0.01)
    for j, i in on: fixed[net].add(l * NX * NY + j * NX + i); tzs[l, j, i] = K[net]; tzp[l, j, i] = K[net]
for net, x, y in FVIAS:
    d = np.hypot(GX - x, GY - y) - VR
    for l in (0, 1): zone(tzs[l], d < CLR + HWS, K[net]); zone(tzp[l], d < CLR + HWP, K[net])
    zone(vz, d < CLR + VR, K[net])
    i, j = int(round(x / P)) - I0, int(round(y / P)) - J0
    for l in (0, 1): fixed[net].add(l * NX * NY + j * NX + i); tzs[l, j, i] = K[net]; tzp[l, j, i] = K[net]
# Rand, Löcher
ed = np.minimum.reduce([GX - BX0, BX0 + BW - GX, GY - BY0, BY0 + BH - GY])
for arr in (tzs, tzp): arr[:, ed < EDGE + HWP] = -2
vz[ed < EDGE + VR] = -2
for hx, hy in HOLES:
    m = np.hypot(GX - hx, GY - hy) < 1.6 + 0.4 + VR; tzs[:, m] = -2; tzp[:, m] = -2; vz[m] = -2
# Signal-Sperrzone 3 mm am Rand (nur +5V/GND dürfen dort laufen)
tzs[:, ed < 3.0] = -2
for n, ts in terms.items():
    for c in ts:
        j, i = divmod(c, NX)
        for arr in (tzs, tzp): arr[:, j, i] = K[n]
        vz[j, i] = K[n]
print('Gitter', NX, 'x', NY, 'Terminals außerhalb Pad:', bad[:6])
order = sorted(netnames, key=lambda n: (n in PWR, len(terms[n])))
json.dump(order, open('/tmp/route/order.json', 'w'))
# Inkrementell: altes Routing (Pfade + alte Netzreihenfolge) als feste Kupferbäume übernehmen, nur Neues routen
INCR = os.environ.get('INCR_PATHS'); oldp = collections.defaultdict(list)
if INCR:
    oord = json.load(open(os.environ['INCR_ORDER'])); curn = None
    for line in open(INCR):
        t = line.split()
        if t[0] == 'N': curn = oord[int(t[1])]; continue
        oldp[curn].append(list(map(int, t[1:])))
    NC_ = NX * NY
    for nm, pl in oldp.items():
        if nm not in K: continue
        for nodes in pl:
            for nd in nodes:
                l, c = divmod(nd, NC_); j, i = divmod(c, NX)
                fixed[nm].add(nd); tzs[l, j, i] = K[nm]; tzp[l, j, i] = K[nm]
                vz[j, i] = K[nm] if vz[j, i] in (-1, K[nm]) else -2
    print('inkrementell: feste Netze', len(oldp))
with open('/tmp/route/grid2.txt', 'w') as f:
    f.write(f'{NX} {NY} {len(order)}\n')
    for arr in (tzs, tzp): f.write(' '.join(map(str, arr.ravel())) + '\n')
    f.write(' '.join(map(str, vz.ravel())) + '\n')
    f.write(' '.join(f'{v:.2f}' for v in soft.ravel()) + '\n')
    for n in order:
        cs = sorted(set(terms[n])); fx = sorted(fixed.get(n, ()))
        f.write(f'{K[n]} {int(n in PWR)} {len(cs)} ' + ' '.join(map(str, cs)) + f' {len(fx)} ' + ' '.join(map(str, fx)) + '\n')
r = subprocess.run(['true'] if CONV_ONLY else ['/tmp/route/router2', '/tmp/route/grid2.txt', '/tmp/route/paths2.txt', ITER, __import__('os').environ.get('VIAOPT', '0')], capture_output=True, text=True)
log = r.stderr.strip().splitlines() or ['conv']; open('/tmp/route/router_full.log', 'w').write(r.stderr); print('\n'.join(log[:2] + ['...'] + [l for l in log if l.startswith(('repair', 'viaopt', 'FAILNET'))] + [l for l in log if l.startswith('it ')][-1:] + ['OVERNODES %d' % sum(1 for l in log if l.startswith('OVERNODE'))]), 'rc', r.returncode)
last = log[-1] if log else ''
if INCR and not CONV_ONLY:
    newp = collections.defaultdict(list); curn = None
    for line in open('/tmp/route/paths2.txt'):
        t = line.split()
        if t[0] == 'N': curn = order[int(t[1])]; continue
        newp[curn].append(t[1:])
    with open('/tmp/route/paths2.txt', 'w') as f:
        for k_, nm in enumerate(order):
            f.write(f'N {k_}\n')
            for nodes in oldp.get(nm, []): f.write('P ' + ' '.join(map(str, nodes)) + '\n')
            for nodes in newp.get(nm, []): f.write('P ' + ' '.join(nodes) + '\n')
    print('neu geroutete Netze:', sorted(n for n in newp if newp[n]))
# ---------- Pfade -> Kanten ----------
NC = NX * NY
def cxy(c): return ((c % NX + I0) * P, (c // NX + J0) * P)
edges = collections.defaultdict(set); vias = collections.defaultdict(set); cur = None
for line in open('/tmp/route/paths2.txt'):
    t = line.split()
    if t[0] == 'N': cur = order[int(t[1])]; continue
    nodes = list(map(int, t[1:]))
    for a, b in zip(nodes, nodes[1:]):
        if a // NC != b // NC: vias[cur].add(a % NC)
        else: edges[(cur, a // NC)].add((min(a, b) % NC, max(a, b) % NC))
# Schienenknoten nicht als Router-Kanten doppeln
railcells = {(net, c // NC, c % NC) for net, cs in fixed.items() for c in cs}
padcells = {(n, c) for n, ts in terms.items() for c in ts}
import os
CHS = pickle.load(open('/tmp/route/chs.pkl', 'rb')) if os.path.exists('/tmp/route/chs.pkl') else {}
CORN = {}
out = ['(session tennis (routes (resolution um 10) (network_out']
def seg(n, lay, w, p1, p2):
    out.append(f'(net "{n}" (wire (path {lay} {round(w * 10000)} {round(p1[0] * 10000)} {round(-p1[1] * 10000)} {round(p2[0] * 10000)} {round(-p2[1] * 10000)})))')
nseg = 0
for (n, l), es in edges.items():
    lay = ('F.Cu', 'B.Cu')[l]; w = 0.6 if n in PWR else 0.3
    adj = collections.defaultdict(set)
    for a, b in es: adj[a].add(b); adj[b].add(a)
    # Ecken (Grad 2, rechtwinklig, kein Pad/Via/Schiene) -> Fase
    corner = {}
    for c, nb in adj.items():
        if len(nb) == 2 and (n, c) not in padcells and c not in vias[n] and (n, l, c) not in railcells:
            a, b = sorted(nb)
            if (a - c) + (b - c) != 0:
                if CHS.get((n, l, c), 0.635) <= 0: continue
                corner[c] = (a, b)
    # gerade Ketten zwischen "Knoten" (Grad != 2, Ecke, Pad, Via) zusammenfassen
    def bent(c):
        a, b = sorted(adj[c]); return (a - c) + (b - c) != 0
    def is_node(c): return len(adj[c]) != 2 or bent(c) or (n, c) in padcells or c in vias[n]
    used = set()
    for c0 in list(adj):
        if not is_node(c0): continue
        for nb in adj[c0]:
            if (min(c0, nb), max(c0, nb)) in used: continue
            path = [c0, nb]; used.add((min(c0, nb), max(c0, nb)))
            while not is_node(path[-1]):
                nx_ = [q for q in adj[path[-1]] if q != path[-2]][0]
                used.add((min(path[-1], nx_), max(path[-1], nx_))); path.append(nx_)
            p1, p2 = cxy(path[0]), cxy(path[-1])
            def shrink(pa, pb, c):
                if c not in corner: return pa
                CH = CHS.get((n, l, c), 0.635)
                L = math.hypot(pb[0] - pa[0], pb[1] - pa[1]); return (pa[0] + (pb[0] - pa[0]) * CH / L, pa[1] + (pb[1] - pa[1]) * CH / L)
            q1 = shrink(p1, p2, path[0]); q2 = shrink(p2, p1, path[-1])
            seg(n, lay, w, q1, q2); nseg += 1
    for c, (a, b) in corner.items():
        pc, pa, pb = cxy(c), cxy(a), cxy(b); CH = CHS.get((n, l, c), 0.635)
        u1 = ((pa[0] - pc[0]) / P * CH + pc[0], (pa[1] - pc[1]) / P * CH + pc[1])
        u2 = ((pb[0] - pc[0]) / P * CH + pc[0], (pb[1] - pc[1]) / P * CH + pc[1])
        seg(n, lay, w, u1, u2); nseg += 1; CORN[(n, l, c)] = ((u1[0] + u2[0]) / 2, (u1[1] + u2[1]) / 2, CH)
for net, lay, x1, y1, x2, y2, w in RAILS: seg(net, lay, w, (x1, y1), (x2, y2))
nv = 0
layers_at = collections.defaultdict(set)
for (n_, l_), es in edges.items():
    for a_, b_ in es: layers_at[(n_, a_)].add(l_); layers_at[(n_, b_)].add(l_)
for n_, cs in fixed.items():
    for c_ in cs: layers_at[(n_, c_ % NC)].add(c_ // NC)
dropped = 0
for n in list(vias):
    keep = {c for c in vias[n] if len(layers_at[(n, c)]) == 2 and (n, c) not in padcells}
    dropped += len(vias[n]) - len(keep); vias[n] = keep
print('überflüssige Vias entfernt:', dropped)
for n, vs in vias.items():
    for c in vs:
        x, y = cxy(c); out.append(f'(net "{n}" (via "V" {round(x * 10000)} {round(-y * 10000)}))'); nv += 1
for net, x, y in FVIAS: out.append(f'(net "{net}" (via "V" {round(x * 10000)} {round(-y * 10000)}))'); nv += 1
out.append(')))')
open('/tmp/route/grid2.ses', 'w').write('\n'.join(out))
print('Segmente', nseg, 'Vias', nv, 'Fasen', len(CORN))
pickle.dump(CORN, open('/tmp/route/corn.pkl', 'wb'))
