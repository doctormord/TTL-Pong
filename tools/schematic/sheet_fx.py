"""Sheet 10: Effects (v18). Pattern generator from the line/column counters, moiré oscillator,
hit flicker, negative picture and smear - all selected with jumpers."""
from sheetlib import Sheet, Sym, gate_unit, box_unit, pwr_unit, Pin
from symbols import gate_sym, res, cap, pot, npn, rot_sym, ren, diode
from sheet_takt import BP, FP

Q4 = [((1, 2), 3), ((4, 5), 6), ((9, 10), 8), ((12, 13), 11)]
def c86():
    u = {}
    for i, (ins, o) in enumerate(Q4):
        prims, pins = gate_unit('XOR', [(x, '') for x in ins], (o, 'Y')); u['ABCD'[i]] = (prims, pins)
    u['E'] = pwr_unit(14, 7)
    return Sym('74LS86', u, 'U')
def ne555():
    return Sym('NE555', {'A': box_unit([(2, 'TR', -5.08, 'line', 'input'), (6, 'THR', -2.54, 'line', 'input'), (7, 'DIS', 0, 'line', 'input'),
                                         (5, 'CV', 2.54, 'line', 'input'), (4, 'R', 5.08, 'line', 'input')],
                                        [(3, 'Q', -5.08, 'line', 'output')],
                                        top=[(8, 'VCC', 0, 'line', 'power_in')], bottom=[(1, 'GND', 0, 'line', 'power_in')], w=12.7)}, 'U')
def header(rows, cols, name):
    h = rows * 2.54
    P = [('rect', -2.54 if cols == 2 else -1.27, -h / 2 - 1.27 + 1.27, 2.54 if cols == 2 else 1.27, h / 2 + 1.27 - 1.27, 1)]
    pins = []
    for r in range(rows):
        y = -h / 2 + 1.27 + 2.54 * r
        if cols == 2:
            pins.append(Pin(2 * r + 1, str(2 * r + 1), -5.08, y, 'L', 2.54, 'passive'))
            pins.append(Pin(2 * r + 2, str(2 * r + 2), 5.08, y, 'R', 2.54, 'passive'))
        else:
            pins.append(Pin(r + 1, str(r + 1), -3.81, y, 'L', 2.54, 'passive'))
    return Sym(name, {'A': (P, pins)}, 'JP', pin_names=False)

S86, S02, S555 = c86(), gate_sym('74LS02'), ne555()
H24, H23, H12, H13 = header(4, 2, 'Conn_02x04'), header(3, 2, 'Conn_02x03'), header(2, 1, 'Conn_01x02'), header(3, 1, 'Conn_01x03')
RH, RV_, CV, POT, QN = rot_sym(res(), 270), res(), cap(), pot(), npn()
GLOBAL = {'H3', 'H4', 'H5', 'H6', 'V2', 'V3', 'V4', 'V5', 'HB', 'VB', 'FHIT', 'VMIX', 'VPIC', 'T1_n', 'T2_n', 'T3_n', 'SYNC_n'}

def build(number=10, total=10):
    sh = Sheet('Effects', number=number, total=total)
    W = sh.W
    def term(ref, unit, sym):
        """Jeden Pin der Einheit abschließen: Versorgung, globales/lokales Label oder n.c."""
        pins = BP[ref]['pins']
        for p in sym.units[unit][1]:
            pt = sh.P(ref, unit, p.num); x, y = pt; d = sh.pinpos_dir(pt)
            net = ren(pins.get(int(p.num), ''))
            if not net: sh.nc(x, y); continue
            if net in ('+5V', 'GND'):
                if d in ('U', 'D'): sh.power(net, x, y, d)
                else:
                    e = (x - 5.08, y) if d == 'L' else (x + 5.08, y); W(pt, e); sh.power(net, e[0], e[1], d)
                continue
            if d in ('L', 'R'):
                e = (x - 5.08, y) if d == 'L' else (x + 5.08, y); W(pt, e)
            else:
                e = (x, y - 2.54) if d == 'U' else (x, y + 2.54); W(pt, e); e2 = (e[0] + 2.54, e[1]); W(e, e2); e = e2; d = 'R'
            if net in GLOBAL: sh.glabel(net, e[0], e[1], d, 'passive')
            else: sh.label(net, e[0], e[1], d)
    def put(sym, ref, unit, x, y, value=None, rp=None, vp=None):
        sh.place(sym, ref, unit, x, y, value or BP[ref]['value'], FP(ref), refpos=rp, valpos=vp); term(ref, unit, sym)
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    # ---- Raster: Schachbrett / Streifen ----
    T('Raster (checkerboard / stripes)', 30, 32)
    put(H24, 'JP1', 'A', 60.96, 55.88, 'grid H', (0, -8.0), (0, 8.5)); put(H24, 'JP2', 'A', 60.96, 88.9, 'grid V', (0, -8.0), (0, 8.5))
    put(RV_, 'R57', 'A', 96.52, 50.8, None, (2.2, -0.5), (2.2, 1.5)); put(RV_, 'R58', 'A', 96.52, 83.82, None, (2.2, -0.5), (2.2, 1.5))
    put(S86, 'U40', 'A', 132.08, 63.5); put(S86, 'U40', 'B', 132.08, 96.52)
    sh.text('JP1 picks one column bit (H3 fine ... H6 coarse), JP2 one line bit (V2 ... V5).\n'
            'One jumper only = stripes or bars, both = checkerboard, none = off (R57/R58 pull up).', 30, 112, 1.4)
    # ---- Moiré-Oszillator ----
    T('Moire oscillator NE555 / hit flicker', 30, 132)
    put(S555, 'U42', 'A', 81.28, 170.18, None, (8.5, -10.0), (8.5, 12.0))
    put(RV_, 'R55', 'A', 35.56, 147.32, None, (2.2, -0.5), (2.2, 1.5)); put(POT, 'RV2', 'A', 35.56, 162.56, '10k', (-6.0, -0.5), (-6.0, 1.5))
    put(RV_, 'R56', 'A', 35.56, 180.34, None, (2.2, -0.5), (2.2, 1.5))
    put(CV, 'C53', 'A', 50.8, 195.58, None, (2.8, -0.5), (2.8, 1.5)); put(CV, 'C54', 'A', 63.5, 195.58, None, (2.8, -0.5), (2.8, 1.5))
    put(H23, 'JP3', 'A', 129.54, 167.64, 'off / 555 / hit', (0, -7.0), (0, 7.5))
    sh.text('RV2: 34 ... 145 kHz. Near a multiple of the 15.625 kHz line rate the stripes stand\n'
            'or drift slowly (moiré). JP3 rows: 1-2 off (keep a jumper here), 3-4 NE555, 5-6 FHIT\n'
            '(the whole pattern flips while the hit tone sounds).', 30, 212, 1.4)
    # ---- Verknüpfung + Austastung ----
    T('Mixing and blanking', 170, 32)
    put(S86, 'U40', 'C', 182.88, 63.5)
    put(S02, 'U41', 'A', 182.88, 96.52); put(S02, 'U41', 'B', 182.88, 119.38); put(S02, 'U41', 'C', 228.6, 63.5)
    put(RH, 'R59', 'A', 266.7, 63.5, None, (0, -1.8), (0, 3.3))
    sh.text('The pattern only appears inside the picture (ACT = not HB, not VB), so sync and\n'
            'black level stay clean. R59 (3k3) gives a grey of about 35 % of white.\n'
            'Pattern off: no jumper on JP1/JP2 and JP3 on "off".', 170, 135, 1.4)
    # ---- Negativ ----
    T('Negative (JP5)', 240, 160)
    put(H23, 'JP5', 'A', 254.0, 182.88, 'normal / negative', (0, -7.0), (0, 7.5))
    put(RH, 'R60', 'A', 281.94, 195.58, None, (0, -1.8), (0, 3.3)); put(RV_, 'R61', 'A', 300.99, 208.28, None, (2.2, -0.5), (2.2, 1.5))
    put(QN, 'Q2', 'A', 303.53, 187.96, None, (5.5, -1.0), (5.5, 1.0)); put(RV_, 'R62', 'A', 330.2, 177.8, None, (2.2, -0.5), (2.2, 1.5))
    put(RH, 'R63', 'A', 281.94, 218.44, None, (0, -1.8), (0, 3.3))
    put(S86, 'U40', 'D', 355.6, 195.58); put(S02, 'U41', 'D', 386.08, 195.58)
    sh.text('Both jumpers in column 1-3 / 2-4: normal (VPIC = VMIX).\n'
            'Both in 3-5 / 4-6: the picture sum drives Q2 (any element -> PICn low);\n'
            'NEG = inside picture AND no element -> white field, black ball/paddles/score.', 240, 236, 1.4)
    # ---- Schlieren ----
    T('Smear (JP4)', 170, 160)
    put(H13, 'JP4', 'A', 182.88, 185.42, 'light / strong', (0, -6.0), (0, 6.5))
    put(CV, 'C55', 'A', 200.66, 205.74, None, (2.8, -0.5), (2.8, 1.5)); put(CV, 'C56', 'A', 215.9, 205.74, None, (2.8, -0.5), (2.8, 1.5))
    sh.text('A capacitor at the video mix stretches every bright edge to the right\n'
            '(4n7 about 1.5 us, 15n about 5 us). No jumper = sharp picture.', 170, 228, 1.4)
    # ---- Ton als Auslöser (v19) ----
    if 'JP6' in BP:
        DH = rot_sym(diode(), 90)
        for i, d in enumerate(('D4', 'D5', 'D6')): put(DH, d, 'A', 45.72 + 22.86 * i, 251.46, None, (0, -2.5), (0, 3.5))
        put(H12, 'JP6', 'A', 129.54, 251.46, 'sync glitch', (0, -5.0), (0, 5.5))
        sh.text('D4-D6 form a diode AND of the three tone gates. JP6 joins it to SYNC_n (pull-up R20):\n'
                'every tone pulse pulls the video to sync level for 4-16 lines, so the monitor jumps,\n'
                'rolls and tears while a sound plays. Remove JP6 for a stable picture.\n'
                'Flash on hits: JP3 on 5-6 (FHIT) flips the pattern / flashes the field grey.', 30, 268, 1.4)
    # ---- Versorgung ----
    T('Supply', 340, 32)
    put(S86, 'U40', 'E', 350.52, 58.42)
    sh.text('U41, U42 supply and C50...C52 decoupling: see Power sheet.', 340, 80, 1.4)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/fx.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
