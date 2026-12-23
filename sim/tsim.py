"""Build timing simulator tables from a design netlist and run corners."""
import sys, subprocess, importlib, collections
mod = sys.argv[1] if len(sys.argv) > 1 else 'design_v13'
nl = importlib.import_module(mod).design()
TYPES = ['NAND', 'AND', 'NOR', 'OR', 'RMIX', 'RMIXN', 'INV', 'BUF', 'XOR', 'AOI', 'SWMUX', 'DEC154', 'DEC138', 'DEC42', 'MUX4051',
         'C393', 'C161', 'D74', 'D174', 'JK107', 'SR279', 'C4026', 'MONO556', 'SPIN', 'SCHMITT']
# (typ, max) delays in ns, per output kind
import os
HCT = os.environ.get('HCT')          # Mischbestückung: untere Grenze LS, obere Grenze HCT-Maximum (4,5 V, 85 °C)
DL = {'NAND': (9.5, 15), 'AND': (10, 15), 'NOR': (10, 15), 'OR': (14, 22), 'INV': (9.5, 15), 'BUF': (10, 15),
      'XOR': (25, 50), 'AOI': (12, 20), 'SWMUX': (9, 14), 'DEC154': (23, 36), 'DEC138': (22, 41), 'DEC42': (17, 30), 'MUX4051': (40, 100),
      'RMIX': (0.1, 0.1), 'RMIXN': (0.1, 0.1), 'SCHMITT': (15, 30), 'C393': (12, 20), 'C161': (14, 24), 'D74': (19, 32), 'D174': (21, 30),
      'JK107': (17, 25), 'SR279': (12, 22), 'C4026': (400, 900), 'MONO556': (200, 500), 'SPIN': (25, 50)}
HMAX = {'C393': 20, 'NAND': 30, 'NOR': 24, 'OR': 30, 'XOR': 50, 'SWMUX': 34, 'DEC138': 44, 'DEC42': 44, 'MUX4051': 100, 'C161': 54, 'D74': 44, 'D174': 44, 'JK107': 45}
HSET = set(HMAX) if HCT in ('1', 'all') else set((HCT or '').split(','))   # HCT=all oder Liste der Typen, z. B. HCT=NOR,D74
if HCT:
    for k, v in HMAX.items():
        if k in HSET: DL[k] = (DL[k][0], max(v, DL[k][1]))
def base(t):
    if t == 'D175': return 'D174'
    if t == 'DEC138B': return 'DEC138'
    if t in TYPES: return t
    b = t.rstrip('0123456789')
    return {'DAND': 'AND', 'DOR': 'OR', 'XNOR': 'XOR'}.get(b, b)
nets = nl.nets
def N(x): return nets[x] if x is not None else -1
rows = []
for typ, ref, unit, pins, params in nl.insts:
    b = base(typ); par = [0, 0, 0, 0, 0]
    if b in ('NAND', 'AND', 'NOR', 'OR', 'RMIX', 'RMIXN', 'INV', 'BUF', 'XOR', 'SCHMITT'):
        ins = pins['I']; outs = [pins['Y']]
        if typ.startswith('XNOR'): raise SystemExit('XNOR')
    elif b == 'AOI':
        ins = [x for g in pins['G'] for x in g]; par = [len(pins['G'])] + [len(g) for g in pins['G']] + [0] * (4 - len(pins['G'])); outs = [pins['Y']]
    elif b == 'SWMUX': ins = [pins['S'], pins['A'], pins['B']]; outs = [pins['Y']]
    elif b == 'DEC154': ins = [pins[k] for k in 'ABCD'] + [pins['G1n'], pins['G2n']]; outs = [pins.get(f'Y{i}n') for i in range(16)]
    elif b == 'DEC138': ins = [pins[k] for k in 'ABC'] + [pins['G1'], pins['G2An'], pins['G2Bn']]; outs = [pins.get(f'Y{i}n') for i in range(8)]
    elif b == 'DEC42': ins = [pins[k] for k in 'ABCD']; outs = [pins.get(f'Y{i}n') for i in range(10)]
    elif b == 'MUX4051': ins = [pins[k] for k in 'ABC'] + [pins['En']] + [pins[f'D{i}'] for i in range(8)]; outs = [pins['Y']]
    elif b == 'C393': ins = [pins['CLK'], pins['CLR']]; outs = [pins.get(f'Q{i}') for i in range(4)]
    elif b == 'C161': ins = [pins['CLK'], pins['CLRn'], pins['LOADn'], pins['ENP'], pins['ENT']] + [pins.get(f'D{i}', 'GND') for i in range(4)]; outs = [pins.get(f'Q{i}') for i in range(4)] + [pins.get('RCO')]
    elif b == 'D74': ins = [pins['D'], pins['CLK'], pins['PREn'], pins['CLRn']]; outs = [pins.get('Q'), pins.get('Qn')]
    elif b == 'D174': ins = [pins['D'], pins['CLK'], 'VCC', pins['CLRn']]; outs = [pins.get('Q'), pins.get('Qn')]
    elif b == 'JK107': ins = [pins['J'], pins['K'], pins['CLK'], pins['CLRn']]; outs = [pins.get('Q'), pins.get('Qn')]
    elif b == 'SR279': ins = [pins['Rn']] + pins['S']; outs = [pins['Q']]
    elif b == 'C4026': ins = [pins['CLK'], pins['CI'], pins['RST'], pins['DEI']]; outs = [pins.get(k) for k in 'abcdefg'] + [pins.get('CO')]
    elif b == 'MONO556': ins = [pins['TRIG']]; outs = [pins['OUT']]; par[0] = params['k']
    elif b == 'SPIN': ins = [pins['XQ'], pins['RIGHT'], pins['ML'], pins['MR']]; outs = [pins['Y']]
    else: raise SystemExit('type ' + typ)
    d = DL[b]
    dl = [d] * len(outs)
    if b == 'C161': dl[-1] = (23, 60 if 'C161' in HSET else 35)
    if b == 'C393' and 'C393' in HSET: dl = [(12, 46)] + [(12, 20)] * 3
    if HCT and typ == 'NOR5': dl = [(10, 15)]                     # 74LS260 bleibt LS
    rows.append((TYPES.index(b), [N(x) for x in ins], [N(x) for x in outs], par, dl, f'{ref}{unit or ""}:{typ}'))
segs = {'a': [0,2,3,5,6,7,8,9], 'b': [0,1,2,3,4,7,8,9], 'c': [0,1,3,4,5,6,7,8,9], 'd': [0,2,3,5,6,8,9], 'e': [0,2,6,8], 'f': [0,4,5,6,8,9], 'g': [2,3,4,5,6,8,9]}
names = sorted(nets, key=lambda k: nets[k])
h = [f'#define NNET {len(nets)}', f'#define NINST {len(rows)}', f'#define NOUTS {sum(len(r[2]) for r in rows)}']
h += [f'#define T_{t} {i}' for i, t in enumerate(TYPES)]
def arr(name, typ, vals): return f'static const {typ} {name}[] = {{{",".join(map(str, vals)) or "0"}}};'
io, ii, oo, oi = [0], [], [0], []
for r in rows: ii += r[1]; io.append(len(ii)); oi += r[2]; oo.append(len(oi))
h.append(arr('ityp', 'int', [r[0] for r in rows])); h.append(arr('iin_off', 'int', io)); h.append(arr('iin', 'int', ii))
h.append(arr('iout_off', 'int', oo)); h.append(arr('iout', 'int', oi))
h.append('static const int ipar[][5] = {' + ','.join('{' + ','.join(map(str, r[3])) + '}' for r in rows) + '};')
h.append(arr('dtyp', 'float', [d[0] for r in rows for d in r[4]])); h.append(arr('dmax', 'float', [d[1] for r in rows for d in r[4]]))
h.append(arr('seg4026', 'int', [sum(1 << x for x in segs[k]) for k in 'abcdefg']))
h.append('static const char *netname[] = {' + ','.join(f'"{n}"' for n in names) + '};')
h.append('static const char *instname[] = {' + ','.join(f'"{r[5]}"' for r in rows) + '};')
open('build/tsim_tab.h', 'w').write('\n'.join(h) + '\n')
r = subprocess.run(['gcc', '-O2', '-Ibuild', '-o', 'build/tsim', 'tsim_core.c', '-lm'], capture_output=True, text=True)
if r.returncode: print(r.stderr[:3000]); sys.exit(1)
print('built', len(rows), 'Instanzen', len(nets), 'Netze')
