"""Symbolbibliothek für die handgesetzten Blätter (KiCad-74xx-Stil)."""
from sheetlib import Sym, gate_unit, aoi_unit, box_unit, pwr_unit, Pin
from assign import GATEPKG
GKIND = {'NAND2': 'NAND', 'NAND3': 'NAND', 'NAND4': 'NAND', 'NAND8': 'NAND', 'NOR2': 'NOR', 'NOR5': 'NOR',
         'OR2': 'OR', 'XOR': 'XOR', 'INV': 'INV', 'SCHMITT': 'SCHMITT'}
PWRPINS = {14: (14, 7), 16: (16, 8)}
L = 'ABCDEFGH'
def gate_sym(value):
    k = next(k for k, v in GATEPKG.items() if v[0] == value)
    units = {}
    for i, (ins, o) in enumerate(GATEPKG[k][1]):
        if k == 'AOI':
            units[L[i]] = aoi_unit([[(x, '') for x in g] for g in ins], (o, 'Y'))
        else:
            prims, pins = gate_unit(GKIND[k], [(x, '') for x in ins], (o, 'Y'))
            if value == '74LS136': pins[-1].et = 'open_collector'
            units[L[i]] = (prims, pins)
    units[L[len(GATEPKG[k][1])]] = pwr_unit(14, 7)
    return Sym(value, units, 'U')

def c393():
    def u(clk, clr, q):
        return box_unit([(clk, 'CLK', -5.08, 'inverted_clock', 'input'), (clr, 'CLR', 2.54, 'line', 'input')],
                        [(q[0], 'Q0', -5.08, 'line', 'output'), (q[1], 'Q1', -2.54, 'line', 'output'),
                         (q[2], 'Q2', 0, 'line', 'output'), (q[3], 'Q3', 2.54, 'line', 'output')], w=10.16)
    return Sym('74LS393', {'A': u(1, 2, (3, 4, 5, 6)), 'B': u(13, 12, (11, 10, 9, 8)), 'C': pwr_unit(14, 7)})

def c154():
    outs = [(i + 1 if i < 11 else i + 2, str(i), -20.32 + 2.54 * i, 'inverted', 'output') for i in range(16)]
    ins = [(23, 'A', -20.32, 'line', 'input'), (22, 'B', -17.78, 'line', 'input'), (21, 'C', -15.24, 'line', 'input'),
           (20, 'D', -12.7, 'line', 'input'), (18, '~{G1}', 12.7, 'inverted', 'input'), (19, '~{G2}', 15.24, 'inverted', 'input')]
    pr, pins = box_unit(ins, outs, top=[(24, 'VCC', 0, 'line', 'power_in')], bottom=[(12, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS154', {'A': (pr, pins)})

def c42():
    outs = [(i + 1 if i < 7 else i + 2, str(i), -12.7 + 2.54 * i, 'inverted', 'output') for i in range(10)]
    ins = [(15, 'A', -12.7, 'line', 'input'), (14, 'B', -10.16, 'line', 'input'), (13, 'C', -7.62, 'line', 'input'), (12, 'D', -5.08, 'line', 'input')]
    pr, pins = box_unit(ins, outs, top=[(16, 'VCC', 0, 'line', 'power_in')], bottom=[(8, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS42', {'A': (pr, pins)})

def osc():
    pr, pins = box_unit([(1, 'NC', 0, 'line', 'no_connect')], [(8, 'OUT', 0, 'line', 'output')],
                        top=[(14, 'VCC', 0, 'line', 'power_in')], bottom=[(7, 'GND', 0, 'line', 'power_in')], w=15.24, ystart=-5.08)
    pr = [('rect', -7.62, -5.08, 7.62, 5.08, 1)]
    for p in pins:
        if p.name == 'VCC': p.y = -7.62
        if p.name == 'GND': p.y = 7.62
    return Sym('OSC_2MHz', {'A': (pr, pins)}, 'X')

def sw_um(poles):
    """Umschalter, Gemeinsamer rechts, Wurf 'B' (3k+3) oben, 'A' (3k+2) unten"""
    units = {}
    for k in range(poles):
        P = [('line', [(-2.54, -2.54), (-1.8, -2.54)]), ('line', [(-2.54, 2.54), (-1.8, 2.54)]),
             ('circ', -1.5, -2.54, 0.3, 0), ('circ', -1.5, 2.54, 0.3, 0), ('circ', 1.6, 0, 0.3, 0),
             ('line', [(1.6, 0), (-1.3, -1.6)]), ('line', [(1.9, 0), (2.54, 0)])]
        pins = [Pin(3 * k + 1, 'C', 5.08, 0, 'R', 2.54, 'passive'), Pin(3 * k + 3, 'B', -5.08, -2.54, 'L', 2.54, 'passive'),
                Pin(3 * k + 2, 'A', -5.08, 2.54, 'L', 2.54, 'passive')]
        units[L[k]] = (P, pins)
    return Sym(f'SW_UM_{poles}', units, 'SW', pin_names=False)

def ren(n):
    import re
    m = re.match(r'^Y([HV])(\d+)_n$', n)
    return f'nY{m.group(1)}{m.group(2)}' if m else n

# ---------------- weitere Symbole ----------------
import copy
from sheetlib import ell

def rot_sym(sym, r):
    """Gedrehte Kopie (r = 90/180/270, im Uhrzeigersinn auf dem Blatt) als eigenes Bibliothekssymbol."""
    if r == 0: return sym
    def rp(x, y):
        for _ in range(r // 90): x, y = -y, x
        return x, y
    RD = {'L': 'U', 'U': 'R', 'R': 'D', 'D': 'L'}
    units = {}
    for k, (prims, pins) in sym.units.items():
        P2 = []
        for q in prims:
            if q[0] in ('line', 'poly'): P2.append((q[0], [rp(a, b) for a, b in q[1]]) + q[2:])
            elif q[0] == 'rect':
                a = rp(q[1], q[2]); b = rp(q[3], q[4])
                P2.append(('rect', min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), q[5]))
            elif q[0] == 'circ': x, y = rp(q[1], q[2]); P2.append(('circ', x, y, q[3], q[4]))
            elif q[0] == 'text': x, y = rp(q[1], q[2]); P2.append(('text', x, y) + q[3:])
        pins2 = []
        for p in pins:
            p2 = copy.copy(p); p2.x, p2.y = rp(p.x, p.y); d = p.d
            for _ in range(r // 90): d = RD[d]
            p2.d = d; pins2.append(p2)
        units[k] = (P2, pins2)
    return Sym(f'{sym.name}_R{r}', units, sym.refp, sym.pin_names, sym.pin_numbers)

def res():
    return Sym('R', {'A': ([('rect', -1.016, -2.54, 1.016, 2.54, 0)],
                           [Pin(1, '~', 0, -3.81, 'U', 1.27, 'passive', hide_name=True), Pin(2, '~', 0, 3.81, 'D', 1.27, 'passive', hide_name=True)])},
               'R', pin_names=False, pin_numbers=False)
def cap(pol=False):
    P = [('line', [(-2.032, -0.762), (2.032, -0.762)]), ('line', [(-2.032, 0.762), (2.032, 0.762)])]
    if pol:
        P = [('rect', -2.286, -1.016, 2.286, -0.508, 0), ('line', [(-2.286, 0.762), (2.286, 0.762)]),
             ('line', [(-1.8, -2.3), (-0.8, -2.3)]), ('line', [(-1.3, -2.8), (-1.3, -1.8)])]
    pins = [Pin(1, '~', 0, -3.81, 'U', 3.81 - (1.016 if pol else 0.762), 'passive', hide_name=True),
            Pin(2, '~', 0, 3.81, 'D', 3.81 - 0.762, 'passive', hide_name=True)]
    return Sym('CP' if pol else 'C', {'A': (P, pins)}, 'C', pin_names=False, pin_numbers=False)
def diode():
    P = [('poly', [(1.27, -1.27), (1.27, 1.27), (-1.27, 0), (1.27, -1.27)], 0), ('line', [(-1.27, -1.27), (-1.27, 1.27)]),
         ('line', [(-1.27, 0), (1.27, 0)])]
    pins = [Pin(1, 'K', -3.81, 0, 'L', 2.54, 'passive', hide_name=True), Pin(2, 'A', 3.81, 0, 'R', 2.54, 'passive', hide_name=True)]
    return Sym('D_Schottky', {'A': (P, pins)}, 'D', pin_names=False, pin_numbers=False)
def npn():
    P = [('circ', 0.635, 0, 2.794, 0), ('line', [(-0.635, -1.905), (-0.635, 1.905)]),
         ('line', [(-0.635, -0.635), (2.54, -2.54)]), ('line', [(-0.635, 0.635), (2.54, 2.54)]),
         ('poly', [(1.778, 2.286), (2.286, 1.524), (1.27, 1.27), (1.778, 2.286)], 0)]
    pins = [Pin(2, 'B', -5.08, 0, 'L', 4.445, 'input', hide_name=True), Pin(1, 'C', 2.54, -5.08, 'U', 2.54, 'passive', hide_name=True),
            Pin(3, 'E', 2.54, 5.08, 'D', 2.54, 'passive', hide_name=True)]
    return Sym('BC547', {'A': (P, pins)}, 'Q', pin_names=False, pin_numbers=True)
def pot_unit(a, w, b):
    P = [('rect', -1.016, -2.54, 1.016, 2.54, 0), ('line', [(2.54, 0), (1.3, 0)]), ('poly', [(1.016, 0), (1.9, -0.5), (1.9, 0.5), (1.016, 0)], 0)]
    return (P, [Pin(a, '1', 0, -3.81, 'U', 1.27, 'passive', hide_name=True), Pin(b, '3', 0, 3.81, 'D', 1.27, 'passive', hide_name=True),
                Pin(w, '2', 5.08, 0, 'R', 2.54, 'passive', hide_name=True)])
def pot(): return Sym('R_POT', {'A': pot_unit(1, 2, 3)}, 'RV', pin_names=False)
def pot_dual(): return Sym('R_POT_Dual', {'A': pot_unit(1, 2, 3), 'B': pot_unit(4, 5, 6)}, 'RV', pin_names=False)
def button(poles=1):
    units = {}
    for k in range(poles):
        P = [('circ', -1.778, 0, 0.5, 0), ('circ', 1.778, 0, 0.5, 0), ('line', [(-2.54, -1.27), (2.54, -1.27)]),
             ('line', [(0, -1.27), (0, -3.0)]), ('line', [(-1.0, -3.0), (1.0, -3.0)])]
        units[L[k]] = (P, [Pin(2 * k + 1, '1', -5.08, 0, 'L', 2.794, 'passive', hide_name=True),
                           Pin(2 * k + 2, '2', 5.08, 0, 'R', 2.794, 'passive', hide_name=True)])
    return Sym(f'SW_Push_{poles}', units, 'S', pin_names=False)
def rca():
    P = [('circ', 0, 0, 0.508, 2), ('circ', 0, 0, 1.778, 0), ('line', [(0, 1.778), (0, 2.54)])]
    return Sym('Conn_Coaxial', {'A': (P, [Pin(1, 'In', -5.08, 0, 'L', 4.572, 'passive', hide_name=True),
                                          Pin(2, 'Ext', 0, 5.08, 'D', 2.54, 'passive', hide_name=True)])}, 'J', pin_names=False)
def barrel():
    P = [('rect', -2.54, -3.81, 5.08, 3.81, 0), ('rect', 1.27, -2.0, 4.6, -1.0, 2), ('line', [(-2.54, 2.54), (2.0, 2.54), (2.0, 1.0)])]
    return Sym('Barrel_Jack', {'A': (P, [Pin(1, '+', 7.62, -2.54, 'R', 2.54, 'power_out', hide_name=True),
                                         Pin(2, '-', 7.62, 2.54, 'R', 2.54, 'power_out', hide_name=True),
                                         Pin(3, '-', 7.62, 5.08, 'R', 2.54, 'passive', hide_name=True)])}, 'J', pin_names=False)

def c161():
    left = [(3, 'D0', -10.16, 'line', 'input'), (4, 'D1', -7.62, 'line', 'input'), (5, 'D2', -5.08, 'line', 'input'),
            (6, 'D3', -2.54, 'line', 'input'), (7, 'ENP', 2.54, 'line', 'input'), (10, 'ENT', 5.08, 'line', 'input'),
            (9, '~{LOAD}', 7.62, 'inverted', 'input'), (1, '~{CLR}', 10.16, 'inverted', 'input'), (2, 'CLK', 12.7, 'clock', 'input')]
    right = [(14, 'Q0', -10.16, 'line', 'output'), (13, 'Q1', -7.62, 'line', 'output'), (12, 'Q2', -5.08, 'line', 'output'),
             (11, 'Q3', -2.54, 'line', 'output'), (15, 'RCO', 5.08, 'line', 'output')]
    pr, pins = box_unit(left, right, top=[(16, 'VCC', 0, 'line', 'power_in')], bottom=[(8, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS161', {'A': (pr, pins)})
def ff_unit(d, clk, pre, clr, q, qn):
    P = [('rect', -5.08, -5.08, 5.08, 5.08, 1)]
    return (P, [Pin(d, 'D', -7.62, -2.54, 'L', 2.54, 'input'), Pin(clk, 'CLK', -7.62, 2.54, 'L', 2.54, 'input', 'clock'),
                Pin(pre, '~{PRE}', 0, -7.62, 'U', 2.54, 'input', 'inverted'), Pin(clr, '~{CLR}', 0, 7.62, 'D', 2.54, 'input', 'inverted'),
                Pin(q, 'Q', 7.62, -2.54, 'R', 2.54, 'output'), Pin(qn, '~{Q}', 7.62, 2.54, 'R', 2.54, 'output')])
def c74(): return Sym('74LS74', {'A': ff_unit(2, 3, 4, 1, 5, 6), 'B': ff_unit(12, 11, 10, 13, 9, 8), 'C': pwr_unit(14, 7)})
def jk_unit(j, clk, k, clr, q, qn):
    P = [('rect', -5.08, -5.08, 5.08, 5.08, 1)]
    return (P, [Pin(j, 'J', -7.62, -2.54, 'L', 2.54, 'input'), Pin(clk, 'CLK', -7.62, 0, 'L', 2.54, 'input', 'inverted_clock'),
                Pin(k, 'K', -7.62, 2.54, 'L', 2.54, 'input'), Pin(clr, '~{CLR}', 0, 7.62, 'D', 2.54, 'input', 'inverted'),
                Pin(q, 'Q', 7.62, -2.54, 'R', 2.54, 'output'), Pin(qn, '~{Q}', 7.62, 2.54, 'R', 2.54, 'output')])
def c107(): return Sym('74LS107', {'A': jk_unit(1, 12, 4, 13, 3, 2), 'B': jk_unit(8, 9, 11, 10, 5, 6), 'C': pwr_unit(14, 7)})
def sr_unit(ss, r, q):
    P = [('rect', -5.08, -5.08, 5.08, 5.08, 1)]
    pins = []
    for i, s in enumerate(ss): pins.append(Pin(s, '~{S}' if len(ss) == 1 else f'~{{S{i + 1}}}', -7.62, -2.54 + 2.54 * i, 'L', 2.54, 'input', 'inverted'))
    pins.append(Pin(r, '~{R}', -7.62, 2.54 if len(ss) == 1 else 2.54, 'L', 2.54, 'input', 'inverted'))
    if len(ss) == 2: pins[-1].y = 2.54; pins[1].y = 0
    pins.append(Pin(q, 'Q', 7.62, -2.54, 'R', 2.54, 'output'))
    return (P, pins)
def c279(): return Sym('74LS279', {'A': sr_unit((2, 3), 1, 4), 'B': sr_unit((6,), 5, 7), 'C': sr_unit((10, 11), 12, 9),
                                   'D': sr_unit((14,), 15, 13), 'E': pwr_unit(16, 8)})
def c4026():
    left = [(1, 'CLK', -7.62, 'clock', 'input'), (2, 'CI', -5.08, 'line', 'input'), (15, 'RST', -2.54, 'line', 'input'),
            (3, 'DEI', 2.54, 'line', 'input')]
    right = [(10, 'a', -10.16, 'line', 'output'), (12, 'b', -7.62, 'line', 'output'), (13, 'c', -5.08, 'line', 'output'),
             (9, 'd', -2.54, 'line', 'output'), (11, 'e', 0, 'line', 'output'), (6, 'f', 2.54, 'line', 'output'),
             (7, 'g', 5.08, 'line', 'output'), (5, 'CO', 7.62, 'line', 'output'), (4, 'DEO', 10.16, 'line', 'output'),
             (14, 'UCS', 12.7, 'line', 'output')]
    pr, pins = box_unit(left, right, top=[(16, 'VDD', 0, 'line', 'power_in')], bottom=[(8, 'VSS', 0, 'line', 'power_in')], w=10.16)
    return Sym('CD4026', {'A': (pr, pins)})
def c4051():
    xs = (13, 14, 15, 12, 1, 5, 2, 4)
    left = [(xs[i], f'X{i}', -10.16 + 2.54 * i, 'line', 'passive') for i in range(8)] + \
           [(11, 'A', 12.7, 'line', 'input'), (10, 'B', 15.24, 'line', 'input'), (9, 'C', 17.78, 'line', 'input'), (6, '~{E}', 20.32, 'inverted', 'input')]
    right = [(3, 'X', -10.16, 'line', 'passive')]
    pr, pins = box_unit(left, right, top=[(16, 'VCC', 0, 'line', 'power_in')],
                        bottom=[(8, 'GND', -2.54, 'line', 'power_in'), (7, 'VEE', 2.54, 'line', 'power_in')], w=10.16)
    return Sym('74HC4051', {'A': (pr, pins)})
def comp_unit(plus, minus, out):
    P = [('poly', [(-5.08, -5.08), (5.08, 0), (-5.08, 5.08), (-5.08, -5.08)], 1), ('text', -4.2, -2.1, '+', 1.4, 'l'), ('text', -4.2, 3.0, '−', 1.4, 'l')]
    return (P, [Pin(plus, '+', -7.62, -2.54, 'L', 2.54, 'input', hide_name=True), Pin(minus, '-', -7.62, 2.54, 'L', 2.54, 'input', hide_name=True),
                Pin(out, 'Y', 7.62, 0, 'R', 2.54, 'open_collector', hide_name=True)])
def lm339(): return Sym('LM339', {'A': comp_unit(5, 4, 2), 'B': comp_unit(7, 6, 1), 'C': comp_unit(9, 8, 14), 'D': comp_unit(11, 10, 13),
                                  'E': pwr_unit(3, 12)})

ENG = {'Quarzoszillator 2,000 MHz': '2.000 MHz', 'DC-Buchse 5,5/2,1 mm (5521), 5 V': 'DC 5.5/2.1 mm, 5 V',
       'Tandempoti 2x470k lin': '2x470k lin', 'Empfindlichkeit 10k lin': '10k lin', 'Cinch-Buchse Video (gelb)': 'RCA video (yellow)',
       'Cinch-Buchse Ton (weiß)': 'RCA audio (white)', '4xUM schnell/langsam': 'fast/slow', 'UM 2/4 Winkel': '2/4 angles',
       'UM Auto/Hand': 'auto/manual serve', 'UM Schlägergröße': 'paddle size', 'Taster Aufschlag': 'SERVE',
       'Taster Reset 2-polig': 'RESET', '470µ/10V': '470µ/10V'}
def eng(v): return ENG.get(v, v)

# ---------------- v14 ----------------
def sw_spdt():
    """Schiebeschalter 1P2T, Pad 2 = Mitte (OS102011MS2Q). Gemeinsamer rechts, B (3) oben, A (1) unten."""
    P = [('line', [(-2.54, -2.54), (-1.8, -2.54)]), ('line', [(-2.54, 2.54), (-1.8, 2.54)]),
         ('circ', -1.5, -2.54, 0.3, 0), ('circ', -1.5, 2.54, 0.3, 0), ('circ', 1.6, 0, 0.3, 0),
         ('line', [(1.6, 0), (-1.3, -1.6)]), ('line', [(1.9, 0), (2.54, 0)])]
    pins = [Pin(2, 'C', 5.08, 0, 'R', 2.54, 'passive'), Pin(3, 'B', -5.08, -2.54, 'L', 2.54, 'passive'),
            Pin(1, 'A', -5.08, 2.54, 'L', 2.54, 'passive')]
    return Sym('SW_SPDT', {'A': (P, pins)}, 'SW', pin_names=False)
def c157():
    left = [(2, '1A', -15.24, 'line', 'input'), (3, '1B', -12.7, 'line', 'input'), (5, '2A', -7.62, 'line', 'input'),
            (6, '2B', -5.08, 'line', 'input'), (11, '3A', 0, 'line', 'input'), (10, '3B', 2.54, 'line', 'input'),
            (14, '4A', 7.62, 'line', 'input'), (13, '4B', 10.16, 'line', 'input'), (1, 'S', 15.24, 'line', 'input'),
            (15, '~{G}', 17.78, 'inverted', 'input')]
    right = [(4, '1Y', -13.97 + 1.27, 'line', 'output'), (7, '2Y', -6.35 + 1.27, 'line', 'output'),
             (9, '3Y', 1.27 + 1.27, 'line', 'output'), (12, '4Y', 8.89 + 1.27, 'line', 'output')]
    pr, pins = box_unit(left, right, top=[(16, 'VCC', 0, 'line', 'power_in')], bottom=[(8, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS157', {'A': (pr, pins)})
def lm393():
    from symbols import comp_unit
    return Sym('LM393', {'A': comp_unit(3, 2, 1), 'B': comp_unit(5, 6, 7), 'C': pwr_unit(8, 4)})
def conn3(name='Conn_01x03', labels=('1', '2', '3')):
    P = [('rect', -2.54, -3.81, 1.27, 3.81, 1)]
    pins = [Pin(i + 1, labels[i], -5.08, -2.54 + 2.54 * i, 'L', 2.54, 'passive') for i in range(3)]
    return Sym(name, {'A': (P, pins)}, 'J', pin_names=True)
def jack3():
    P = [('rect', -2.54, -3.81, 1.27, 3.81, 1), ('line', [(-1.0, -2.54), (0.3, -3.2), (0.3, -1.9)])]
    pins = [Pin(2, 'T', -5.08, -2.54, 'L', 2.54, 'passive'), Pin(3, 'R', -5.08, 0, 'L', 2.54, 'passive'),
            Pin(1, 'S', -5.08, 2.54, 'L', 2.54, 'passive')]
    return Sym('AudioJack3', {'A': (P, pins)}, 'J', pin_names=True)
ENG.update({'fast/slow': 'fast/slow', 'UM 2/4 Winkel': '2/4 angles', 'UM Auto/Hand': 'auto/manual serve',
            'UM Schlägergröße': 'paddle size', 'Taster Reset': 'RESET', 'BNC video': 'BNC video',
            'Audio 3.5 mm': 'audio 3.5 mm jack', 'Power 3-pin': 'power 3-pin (GND/+5V/GND)',
            'Paddle L (10k lin)': 'paddle L (ext. 10k lin)', 'Paddle R (10k lin)': 'paddle R (ext. 10k lin)'})
def conn3r(name='Conn_01x03_Right', labels=('1', '2', '3')):
    P = [('rect', -1.27, -3.81, 2.54, 3.81, 1)]
    pins = [Pin(i + 1, labels[i], 5.08, -2.54 + 2.54 * i, 'R', 2.54, 'passive') for i in range(3)]
    return Sym(name, {'A': (P, pins)}, 'J', pin_names=True)
def c174():
    ds = [(3, 2), (4, 5), (6, 7), (11, 10), (13, 12), (14, 15)]
    left = [(d, f'D{i + 1}', -7.62 + 2.54 * i, 'line', 'input') for i, (d, q) in enumerate(ds)]
    left += [(9, 'CLK', 10.16, 'clock', 'input'), (1, '~{CLR}', 12.7, 'inverted', 'input')]
    right = [(q, f'Q{i + 1}', -7.62 + 2.54 * i, 'line', 'output') for i, (d, q) in enumerate(ds)]
    pr, pins = box_unit(left, right, top=[(16, 'VCC', 0, 'line', 'power_in')], bottom=[(8, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS174', {'A': (pr, pins)})
def c175():
    ds = [(4, 2, 3), (5, 7, 6), (12, 10, 11), (13, 15, 14)]
    left = [(d, f'D{i + 1}', -7.62 + 5.08 * i, 'line', 'input') for i, (d, q, qn) in enumerate(ds)]
    left += [(9, 'CLK', 12.7, 'clock', 'input'), (1, '~{CLR}', 15.24, 'inverted', 'input')]
    right = []
    for i, (d, q, qn) in enumerate(ds):
        right += [(q, f'Q{i + 1}', -7.62 + 5.08 * i, 'line', 'output'), (qn, f'~{{Q{i + 1}}}', -5.08 + 5.08 * i, 'line', 'output')]
    pr, pins = box_unit(left, right, top=[(16, 'VCC', 0, 'line', 'power_in')], bottom=[(8, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS175', {'A': (pr, pins)})

def c138():
    outs = [(15 - i if i < 7 else 7, f'Y{i}', -7.62 + 2.54 * i, 'inverted', 'output') for i in range(8)]
    ins = [(1, 'A', -7.62, 'line', 'input'), (2, 'B', -5.08, 'line', 'input'), (3, 'C', -2.54, 'line', 'input'),
           (6, 'G1', 2.54, 'line', 'input'), (4, '~{G2A}', 5.08, 'inverted', 'input'), (5, '~{G2B}', 7.62, 'inverted', 'input')]
    pr, pins = box_unit(ins, outs, top=[(16, 'VCC', 0, 'line', 'power_in')], bottom=[(8, 'GND', 0, 'line', 'power_in')], w=10.16)
    return Sym('74LS138', {'A': (pr, pins)})
def din5r(name='DIN5_180'):
    P = [('rect', -1.27, -3.81, 2.54, 11.43, 1)]
    order = [(1, '+5V', -2.54), (3, 'W', 0.0), (2, 'GND', 2.54), (4, 'BTN', 5.08), (5, 'NC', 7.62), (6, 'SH', 10.16)]
    pins = [Pin(n, lab, 5.08, y, 'R', 2.54, 'passive') for n, lab, y in order]
    return Sym(name, {'A': (P, pins)}, 'J', pin_names=True)
def led():
    P = [('poly', [(1.27, -1.27), (1.27, 1.27), (-1.27, 0), (1.27, -1.27)], 0), ('line', [(-1.27, -1.27), (-1.27, 1.27)]),
         ('line', [(-1.27, 0), (1.27, 0)]), ('line', [(-0.3, -1.6), (0.6, -2.5)]), ('line', [(0.6, -1.6), (1.5, -2.5)])]
    pins = [Pin(1, 'K', -3.81, 0, 'L', 2.54, 'passive', hide_name=True), Pin(2, 'A', 3.81, 0, 'R', 2.54, 'passive', hide_name=True)]
    return Sym('LED', {'A': (P, pins)}, 'D', pin_names=False, pin_numbers=False)
