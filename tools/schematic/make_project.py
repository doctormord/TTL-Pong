"""Builds all sheets: global checks, KiCad 8 hierarchical project, PDF."""
import re, json, collections, os, uuid
import sheetlib
from sheetlib import Sheet, render_pdf, verify_sheet, kicad_sheet, U
from symbols import ren
from sheet_takt import BP
import sheet_takt, sheet_ball, sheet_paddle, sheet_hit, sheet_score, sheet_digits, sheet_av, sheet_power, sheet_regs, sheet_fx

OUT = '/home/claude/ttl/kicad/project/'
os.makedirs(OUT, exist_ok=True)
SHEETS = [('Clock & Timebase', 'clock_timebase.kicad_sch', sheet_takt), ('Ball Position', 'ball.kicad_sch', sheet_ball),
          ('Paddles & Spin', 'paddles_spin.kicad_sch', sheet_paddle), ('Hit, Walls & Direction', 'hit_direction.kicad_sch', sheet_hit),
          ('Serve & Score Counters', 'serve_score.kicad_sch', sheet_score), ('Score Digits', 'score_digits.kicad_sch', sheet_digits),
          ('Video & Sound Output', 'video_sound.kicad_sch', sheet_av), ('Power', 'power.kicad_sch', sheet_power),
          ('Registers', 'registers.kicad_sch', sheet_regs), ('Effects', 'effects.kicad_sch', sheet_fx)]
TOTAL = len(SHEETS) + 1
subs = [mod.build(i + 2, TOTAL) for i, (_, _, mod) in enumerate(SHEETS)]

# ---------------- Prüfungen ----------------
errs = []
for sh in subs:
    for e in verify_sheet(sh, list(BP.values()), ren): errs.append((sh.title, e))
placed = collections.Counter()
for sh in subs:
    for it in sh.inst:
        for p in it['sym'].units[it['unit']][1]: placed[(it['ref'], int(p.num))] += 1
want = {(p['ref'], int(k)) for p in BP.values() for k in p['pins']}
miss = want - set(placed); extra = set(placed) - want; dup = [k for k, v in placed.items() if v > 1]
def busnames(lbl):
    out = set()
    for tok in lbl.strip('{}').split():
        m = re.match(r'^(\w+)\[(\d+)\.\.(\d+)\]$', tok)
        if m: out |= {f'{m.group(1)}{i}' for i in range(int(m.group(2)), int(m.group(3)) + 1)}
        else: out.add(tok)
    return out
# Netze je Blatt mit Labelarten
R = lambda p: (round(p[0] * 100), round(p[1] * 100))
sheetnets = []
for sh in subs:
    par = {}
    def find(a):
        while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
        return a
    def uni(a, b): par[find(a)] = find(b)
    pts = []
    for it in sh.inst:
        for p in it['sym'].units[it['unit']][1]: pts.append((R((it['x'] + p.x, it['y'] + p.y)), ('pin', it['ref'], int(p.num))))
    for n, x, y, side in sh.labels: pts.append((R((x, y)), ('L', n)))
    for n, x, y, d, shape in sh.glabels:
        if not n.startswith('{'): pts.append((R((x, y)), ('G', n)))
    for n, x, y, d in sh.powers: pts.append((R((x, y)), ('P', n)))
    allp = {p for p, _ in pts} | {R(q) for w in sh.wires for q in w}
    for p, t in pts: uni(p, t)
    for a, b in sh.wires:
        a, b = R(a), R(b); uni(a, b)
        for q in allp:
            if (a[0] == b[0] == q[0] and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])) or (a[1] == b[1] == q[1] and min(a[0], b[0]) <= q[0] <= max(a[0], b[0])): uni(q, a)
    gb = set()
    for n, *_ in sh.glabels:
        if n.startswith('{'): gb |= busnames(n)
    tags = collections.defaultdict(set); nets = collections.defaultdict(set)
    for p, t in pts:
        g = find(t)
        if t[0] == 'pin':
            net = ren(BP[t[1]]['pins'].get(t[2], ''))
            if net: nets[net].add(g)
        else: tags[g].add(t)
    info = {}
    for net, gs in nets.items():
        info[net] = [tags[g] for g in gs]
    sheetnets.append((sh.title, info, gb))
span = collections.defaultdict(list)
for title, info, gb in sheetnets:
    for net in info: span[net].append(title)
for title, info, gb in sheetnets:
    for net, taglist in info.items():
        if net in ('+5V', 'GND') or len(span[net]) < 2: continue
        for tg in taglist:
            ok = ('G', net) in tg or (('L', net) in tg and net in gb)
            if not ok: errs.append((title, 'nicht global verbunden', net, span[net]))
print('Fehler', len(errs), 'fehlend', sorted(miss)[:10], 'zuviel', sorted(extra)[:10], 'doppelt', dup[:10])
for e in errs[:40]: print(e)

# ---------------- Übersicht ----------------
root = Sheet('Overview', number=1, total=TOTAL)
W_, H_ = 78.0, 38.0
pos = {'Clock & Timebase': (25, 40), 'Ball Position': (135, 40), 'Paddles & Spin': (245, 40),
       'Hit, Walls & Direction': (135, 112), 'Serve & Score Counters': (245, 112), 'Score Digits': (245, 184),
       'Video & Sound Output': (135, 184), 'Power': (25, 184), 'Registers': (335, 184), 'Effects': (335, 112)}
DESC = {'Clock & Timebase': '2 MHz oscillator, line/frame counters\n2x 74LS138 and 74LS42 decoders\nblanking, sync, bars, centre line\nOut: H/V bus, decoder bus, HB, VB, M,\nSYNC_n, BART, BARB, NET',
        'Ball Position': 'Horizontal preset counter (2x 74LS161)\nvertical slip counter (2x 74LS161)\nspeed select 74LS157 (SW1), ball window\nOut: BALL, BH, BH_n, XM',
        'Paddles & Spin': 'External paddle pots via DIN-5 (J2, J3)\nramp comparators (LM393), paddle counters\nspin window comparators (LM339)\nOut: PL, PR, PL1/2, PR1/2, XQ',
        'Hit, Walls & Direction': 'Hit and wall detection, hit zone -> angle\nDOWN/STEEP flip-flops, RIGHT JK flip-flop\nOut: HIT_n, WT_n, WB_n, DOWN, STEEP,\nRIGHT (and inverted)',
        'Serve & Score Counters': '2x CD4026 counter/decoder, tens flip-flops\nserve and game-over logic, reset\nOut: PLAY, MISSR_n, segments La..Rg,\nTL_n, TR_n',
        'Score Digits': '2x 74HCT4051 segment multiplexers\nbar window, tens column\nOut: DIGB, DIGV, TENVL, TENVR',
        'Video & Sound Output': 'Resistor video mix, emitter follower\nBNC video; sound flags (74LS279)\nand tone gates, 3.5 mm audio jack',
        'Power': 'DC jack or 3-pin header, 5 V\nbulk capacitor, power units of the\nmulti-unit ICs, 42x 100n decoupling',
        'Registers': '74LS174 at the rising OSC edge\nglitch-free hit/wall/miss signals\nregistered line-312 reset\nOut: PLr, PRr, HBr, WT_n, WB_n, VRST',
        'Effects': 'Jumper effects: checkerboard/stripes\n(74LS86), moire NE555, hit flicker,\nnegative (Q2), smear, tone sync glitch;\nRV2. In: H3-H6, V2-V5, HB, VB, FHIT,\nVPIC, T1_n-T3_n, SYNC_n'}
sheet_uuids = {}
for i, (name, fn, _) in enumerate(SHEETS):
    x, y = pos[name]; root.subsheets.append((name, fn, x, y, W_, H_, DESC[name], i + 2)); sheet_uuids[name] = U()
A = root.arrows
def mid(n): x, y = pos[n]; return x, y
A.append(([(103, 52), (135, 52)], 'timing bus', 108, 50))
A.append(([(64, 78), (64, 130), (135, 130)], 'H, V, decoder\nlines, OSC', 66, 120))
A.append(([(213, 52), (245, 52)], 'M, VB_n, H6', 218, 50))
A.append(([(284, 78), (284, 100), (180, 100), (180, 112)], 'PL, PR, P1/P2', 238, 98))
A.append(([(174, 78), (174, 112)], 'BALL, BH', 160, 96))
A.append(([(213, 130), (245, 130)], 'HIT_n, RIGHT,\nWT_n/WB_n', 216, 124))
A.append(([(284, 150), (284, 184)], 'segments,\nTL_n, TR_n', 286, 170))
A.append(([(245, 205), (213, 205)], 'DIGB, DIGV,\nTENVx', 216, 199))
A.append(([(374, 184), (374, 160), (213, 160), (213, 150)], 'PLr, PRr, HBr, WT_n, WB_n', 300, 158))
A.append(([(64, 78), (64, 100), (110, 100), (110, 200), (135, 200)], 'BART, BARB, NET,\nSYNC_n, PL, PR', 112, 168))
root.text('TTL Tennis — the AY-3-8500 "Tennis" game rebuilt from 74LS/4000 logic', 25, 255, 2.4, True, 'title')
root.text('42 ICs (39 game, 3 effects), no programmable parts. Logic simulated at gate level with LS gate delays (typ/max/random corners).\n'
          'Features: auto serve, reset, speed fast/slow, 2/4 angles, paddle size, spin, Pong-style score digits, jumper video effects.\n'
          'Signals between sheets use global labels; the timing and segment signals travel as global buses.\n'
          'Active-low signals end in _n; decoder outputs are nYH0..15 / nYV0..9. Check the 74LS260/74LS51 pinouts before layout.', 25, 262, 1.5)

# ---------------- PDF ----------------
pdf = '/home/claude/ttl/kicad/tennis_schematic.pdf'
render_pdf([root] + subs, pdf)

# ---------------- KiCad ----------------
ROOT = U(); pwr = [0]
for (name, fn, _), sh in zip(SHEETS, subs):
    txt = kicad_sheet(sh, ROOT, U(), f'/{ROOT}/{sheet_uuids[name]}', pwr)
    open(OUT + fn, 'w').write(txt)
def f(x): return sheetlib.f(x)
items = []
for name, fn, x, y, w, h, desc, page in root.subsheets:
    items.append(f'(sheet (at {f(x)} {f(y)}) (size {f(w)} {f(h)}) (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) '
                 f'(fill (color 0 0 0 0.0000)) (uuid "{sheet_uuids[name]}") '
                 f'(property "Sheetname" "{name}" (at {f(x)} {f(y - 0.7)} 0) (effects (font (size 1.8 1.8) bold) (justify left bottom))) '
                 f'(property "Sheetfile" "{fn}" (at {f(x)} {f(y + h + 0.6)} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
                 f'(instances (project "tennis" (path "/{ROOT}" (page "{page}")))))')
    d = desc.replace('"', "'").replace('\n', '\\n')
    items.append(f'(text "{d}" (exclude_from_sim no) (at {f(x + 2)} {f(y + 4.5)} 0) (effects (font (size 1.7 1.7)) (justify left top)) (uuid "{U()}"))')
for pts, label, lx, ly in root.arrows:
    items.append('(polyline (pts ' + ' '.join(f'(xy {f(a)} {f(b)})' for a, b in pts) + f') (stroke (width 0.35) (type solid) (color 0 132 0 1)) (uuid "{U()}"))')
    l2 = label.replace('\n', '\\n')
    items.append(f'(text "{l2}" (exclude_from_sim no) (at {f(lx)} {f(ly)} 0) (effects (font (size 1.25 1.25)) (justify left bottom)) (uuid "{U()}"))')
for t, x, y, size, bold, colr in root.texts:
    t2 = t.replace('"', "'").replace('\n', '\\n')
    items.append(f'(text "{t2}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left bottom)) (uuid "{U()}"))')
rootsch = ('(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0") (uuid "' + ROOT + '") (paper "A3")\n'
           '(title_block (title "TTL Tennis (discrete AY-3-8500) v22") (date "2026-12-23") (rev "v22") (company "Overview"))\n'
           '(lib_symbols)\n' + '\n'.join(items) + '\n(sheet_instances (path "/" (page "1")))\n)\n')
open(OUT + 'tennis.kicad_sch', 'w').write(rootsch)
json.dump({"meta": {"filename": "tennis.kicad_pro", "version": 1}, "schematic": {"drawing": {"default_line_thickness": 6.0}},
           "boards": [], "sheets": [[ROOT, "Root"]] + [[sheet_uuids[n], n] for n, _, _ in SHEETS]},
          open(OUT + 'tennis.kicad_pro', 'w'), indent=2)
from kiutils.schematic import Schematic
for fn in ['tennis.kicad_sch'] + [s[1] for s in SHEETS]:
    Schematic.from_file(OUT + fn)
print('KiCad ok', pwr[0], 'power symbols')

# ---------------- BOM / netlist ----------------
from symbols import eng
import csv
groups = collections.OrderedDict()
for p in sorted(BP.values(), key=lambda p: (re.match(r'[A-Z]+', p['ref']).group(), int(re.search(r'\d+', p['ref']).group()))):
    k = (eng(p['value']), p['fp']); groups.setdefault(k, []).append(p['ref'])
with open(OUT + 'tennis_bom.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['Qty', 'References', 'Value', 'Footprint'])
    for (v, fp), refs in groups.items(): w.writerow([len(refs), ' '.join(refs), v, fp])
nets = collections.defaultdict(list)
for p in BP.values():
    for pn, n in p['pins'].items():
        if n: nets[ren(n)].append(f"{p['ref']}.{pn}")
with open(OUT + 'tennis_netlist.txt', 'w') as fh:
    for n in sorted(nets): fh.write(f'{n}: ' + ' '.join(sorted(nets[n])) + '\n')
print('BOM', len(groups), 'lines;', len(nets), 'nets')
