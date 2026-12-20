"""PCB step 2: Specctra DSN export, Freerouting (headless), SES import."""
import math, pickle, subprocess, re, sys, os, collections
sys.argv = [sys.argv[0]] + ['1'] + sys.argv[1:]
src = open('/home/claude/ttl/sim/pcb_place.py').read()
src = src[:src.index('# ---------------- feste Teile')]
exec(src)
D = pickle.load(open('/tmp/pcb_place.pkl', 'rb'))
pos, HOLES, (BX0, BY0, BW, BH) = D['pos'], D['holes'], D['board']
byref = {p['ref']: p for p in parts}
OUTD = '/tmp/route/'; os.makedirs(OUTD, exist_ok=True)
U = lambda v: round(v * 1000, 1)          # mm -> um
def pin_names(f):
    cnt = collections.Counter(); out = []
    for i, pd in enumerate(f.pads):
        n = str(pd.number)
        if n == '': out.append(f'@mp{i}'); continue
        k = cnt[n]; cnt[n] += 1
        out.append(n if k == 0 else f'{n}@{k}')
    return out
pstacks = {}
def padstack(pd):
    sx, sy = pd.size.X, pd.size.Y; a = (pd.position.angle or 0) % 180
    if a == 90: sx, sy = sy, sx
    sh = pd.shape
    if sh == 'circle' or (sh == 'oval' and abs(sx - sy) < 1e-6):
        name = f'Round[A]Pad_{U(sx):.0f}_um'
        body = ''.join(f'(shape (circle {l} {U(sx):.0f})) ' for l in ('F.Cu', 'B.Cu'))
    elif sh == 'oval':
        w = min(sx, sy); L = (max(sx, sy) - w) / 2
        seg = (-L, 0, L, 0) if sx > sy else (0, -L, 0, L)
        name = f'Oval[A]Pad_{U(sx):.0f}x{U(sy):.0f}_um'
        body = ''.join(f'(shape (path {l} {U(w):.0f} {U(seg[0])} {U(seg[1])} {U(seg[2])} {U(seg[3])})) ' for l in ('F.Cu', 'B.Cu'))
    else:
        name = f'Rect[A]Pad_{U(sx):.0f}x{U(sy):.0f}_um'
        body = ''.join(f'(shape (rect {l} {U(-sx / 2)} {U(-sy / 2)} {U(sx / 2)} {U(sy / 2)})) ' for l in ('F.Cu', 'B.Cu'))
    pstacks[name] = f'(padstack "{name}" {body}(attach off))'
    return name
images = {}
def img_for(p):
    f = FPS[p['fp']]; x, y, a = pos[p['ref']]; pins = []
    for pd, pn in zip(f.pads, pin_names(f)):
        if pd.type == 'np_thru_hole': continue
        sx, sy = pd.size.X, pd.size.Y
        pa = ((pd.position.angle or 0) + a) % 180
        class P: pass
        q = P(); q.size = type('S', (), {'X': sx, 'Y': sy})(); q.position = type('Q', (), {'angle': pa})(); q.shape = pd.shape
        ps = padstack(q)
        dx, dy = rot(pd.position.X, pd.position.Y, a)
        pins.append(f'(pin "{ps}" "{pn}" {U(dx)} {U(-dy)})')
    name = 'IMG_' + p['ref']
    images[name] = f'(image "{name}" ' + ' '.join(pins) + ')'
    return name
# Netze
netpins = collections.defaultdict(list)
for p in parts:
    f = FPS[p['fp']]
    for pd, pn in zip(f.pads, pin_names(f)):
        n = p['pins'].get(int(pd.number)) if str(pd.number).isdigit() else None
        if n: netpins[n].append(f'{p["ref"]}-{pn}')
nets = {n: v for n, v in netpins.items() if len(v) > 1}
place = []
for p in parts:
    x, y, a = pos[p['ref']]
    place.append(f'(component "{img_for(p)}" (place "{p["ref"]}" {U(x)} {U(-y)} front 0))')
holes = ''.join(f'(keepout "" (circle signal 7000 {U(hx)} {U(-hy)})) ' for hx, hy in HOLES)
bnd = f'(boundary (path pcb 0 {U(BX0)} {U(-BY0)} {U(BX0 + BW)} {U(-BY0)} {U(BX0 + BW)} {U(-BY0 - BH)} {U(BX0)} {U(-BY0 - BH)} {U(BX0)} {U(-BY0)}))'
via = '(padstack "Via[0-1]_800:400_um" (shape (circle F.Cu 800)) (shape (circle B.Cu 800)) (attach off))'
pw = ['+5V', 'GND']
dsn = f'''(pcb tennis.dsn
 (parser (string_quote ") (space_in_quoted_tokens on) (host_cad "KiCad's Pcbnew") (host_version "8.0"))
 (resolution um 10) (unit um)
 (structure (layer F.Cu (type signal) (property (index 0))) (layer B.Cu (type signal) (property (index 1)))
  {bnd} {holes}
  (via "Via[0-1]_800:400_um")
  (rule (width 250) (clearance 200) (clearance 200 (type default_smd)) (clearance 50 (type smd_smd))))
 (placement {' '.join(place)})
 (library {' '.join(images.values())} {' '.join(pstacks.values())} {via})
 (network {' '.join('(net "' + n + '" (pins ' + ' '.join(v) + '))' for n, v in nets.items())}
  (class kicad_default {' '.join('"' + n + '"' for n in nets if n not in pw)} (circuit (use_via "Via[0-1]_800:400_um")) (rule (width 250) (clearance 200)))
  (class power {' '.join('"' + n + '"' for n in pw)} (circuit (use_via "Via[0-1]_800:400_um")) (rule (width 600) (clearance 200))))
 (wiring))
'''
open(OUTD + 'tennis.dsn', 'w').write(dsn)
print('DSN', len(nets), 'Netze', len(parts), 'Bauteile')
