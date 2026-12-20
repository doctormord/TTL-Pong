"""Reads the written KiCad project back (kiutils) and checks every pin's net against board.py."""
import re, collections, sys
from kiutils.schematic import Schematic
from board import board
from symbols import ren
D = '/home/claude/ttl/kicad/project/'
root = Schematic.from_file(D + 'tennis.kicad_sch')
files = [s.fileName.value for s in root.sheets]
par = {}
def find(a):
    while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
    return a
def uni(a, b): par[find(a)] = find(b)
R = lambda v: round(v * 100)
def busnames(lbl):
    out = set()
    for tok in lbl.strip('{}').split():
        m = re.match(r'^(\w+)\[(\d+)\.\.(\d+)\]$', tok)
        out |= {f'{m.group(1)}{i}' for i in range(int(m.group(2)), int(m.group(3)) + 1)} if m else {tok}
    return out
pinkey = {}
for fn in files:
    sch = Schematic.from_file(D + fn)
    lib = {}
    for ls in sch.libSymbols:
        for u in ls.units:
            m = re.match(r'.*_(\d+)_1$', u.entryName if hasattr(u, 'entryName') else '')
        lib[ls.libId] = ls
    def pins_of(libid, unit):
        ls = lib[libid]; out = []
        for u in ls.units:
            if u.unitId in (unit, 0):
                for p in u.pins: out.append(p)
        return out
    pts = []
    gbus = set()
    for g in sch.globalLabels:
        if g.text.startswith('{'): gbus |= busnames(g.text)
    for s in sch.schematicSymbols:
        ref = next(p.value for p in s.properties if p.key == 'Reference')
        val = next(p.value for p in s.properties if p.key == 'Value')
        X, Y = s.position.X, s.position.Y
        if lib[s.libId].isPower:
            pts.append(((fn, R(X), R(Y)), 'NET:' + val)); continue
        assert (s.position.angle or 0) == 0, ref
        for p in pins_of(s.libId, s.unit):
            k = (fn, R(X + p.position.X), R(Y - p.position.Y))
            pts.append((k, ('pin', ref, int(p.number)))); pinkey[(ref, int(p.number))] = k
    for l in sch.labels:
        nm = 'NET:' + l.text if l.text in gbus else f'LOC:{fn}:{l.text}'
        pts.append(((fn, R(l.position.X), R(l.position.Y)), nm))
    for g in sch.globalLabels:
        if not g.text.startswith('{'): pts.append(((fn, R(g.position.X), R(g.position.Y)), 'NET:' + g.text))
    wires = [((fn, R(w.points[0].X), R(w.points[0].Y)), (fn, R(w.points[1].X), R(w.points[1].Y))) for w in sch.graphicalItems if getattr(w, 'type', '') == 'wire']
    for k, t in pts: uni(k, t)
    allp = {k for k, _ in pts} | {q for w in wires for q in w}
    for a, b in wires:
        uni(a, b)
        for q in allp:
            if (a[1] == b[1] == q[1] and min(a[2], b[2]) <= q[2] <= max(a[2], b[2])) or (a[2] == b[2] == q[2] and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])):
                uni(q, a)
errs = 0; grp = collections.defaultdict(set); netg = collections.defaultdict(set)
for p in board():
    for pn, net in p['pins'].items():
        key = ('pin', p['ref'], int(pn))
        if key not in par: print('fehlt', key); errs += 1; continue
        net = ren(net)
        if not net: continue
        g = find(key); grp[g].add(net); netg[net].add(g)
names = collections.defaultdict(set)
for k in list(par):
    if isinstance(k, str) and k.startswith('NET:'): names[find(k)].add(k[4:])
for g, ns in grp.items():
    if len(ns) > 1: print('Kurzschluss', ns); errs += 1
    if names[g] and not ns <= names[g] and ns - {'+5V', 'GND'}:
        print('Name passt nicht', ns, names[g]); errs += 1
for n, gs in netg.items():
    if len(gs) > 1: print('getrennt', n, len(gs)); errs += 1
print('Dateien', len(files), 'Netze', len(netg), 'Fehler', errs)
