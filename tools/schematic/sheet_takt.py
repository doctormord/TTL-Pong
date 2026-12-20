"""Blatt 1: Takt und Zeitbasis (von Hand gesetzt)."""
from sheetlib import Sheet
from symbols import gate_sym, c393, c138, c42, osc, sw_um, ren
from board import board

BP = {p['ref']: p for p in board()}
FP = lambda r: BP[r]['fp']
S393, S138, S42, SOSC = c393(), c138(), c42(), osc()
from symbols import res, rot_sym
R270 = rot_sym(res(), 270)
SW4 = sw_um(4)
G = {v: gate_sym(v) for v in ('74LS20', '74LS10', '74HCT14', '74LS260', '74LS136', '74LS04', '74LS51')}
used = {}
for p in BP.values():
    for n in p['pins'].values():
        if n: used[n] = used.get(n, 0) + 1

def build(number=1, total=1):
    sh = Sheet('Clock & Timebase', number=number, total=total)
    P = sh.P; W = sh.W
    # ---------- Bauteile ----------
    sh.place(SOSC, 'X1', 'A', 27.94, 45.72, '2.000 MHz', FP('X1'), refpos=(-7.6, -6.2), valpos=(0, 12.5))
    for ref, unit, y in (('U1', 'A', 50.8), ('U1', 'B', 76.2), ('U2', 'A', 101.6), ('U2', 'B', 127.0)):
        sh.place(S393, ref, unit, 66.04, y, '74LS393', FP(ref))
    sh.place(S138, 'U3', 'A', 137.16, 53.34, '74LS138', FP('U3'), refpos=(-6.5, -12.5), valpos=(7.0, 13.5))
    sh.place(S138, 'U39', 'A', 137.16, 88.9, '74LS138', FP('U39'), refpos=(-6.5, -12.5), valpos=(7.0, 13.5))
    sh.place(S42, 'U4', 'A', 137.16, 132.08, '74LS42', FP('U4'), refpos=(-6.5, -16.4), valpos=(7.0, 17.4))
    sh.place(G['74LS20'], 'U25', 'A', 116.84, 157.48, '74LS20', FP('U25'))
    sh.place(G['74LS51'], 'U24', 'B', 139.7, 165.1, '74LS51', FP('U24'))
    gx = 185.42
    sh.place(G['74LS20'], 'U26', 'B', gx, 50.8, '74LS20', FP('U26'))
    sh.place(G['74LS260'], 'U20', 'B', gx, 71.12, '74LS260', FP('U20'))
    sh.place(G['74LS20'], 'U26', 'A', gx, 93.98, '74LS20', FP('U26'))
    sh.place(G['74LS10'], 'U27', 'A', gx, 114.3, '74LS10', FP('U27'))
    sh.place(G['74LS260'], 'U21', 'A', gx, 134.62, '74LS260', FP('U21'))
    sh.place(G['74LS260'], 'U19', 'A', gx, 157.48, '74LS260', FP('U19'))
    hx = 213.36
    sh.place(G['74HCT14'], 'U33', 'C', hx, 50.8, '74HCT14', FP('U33'))
    sh.place(G['74LS04'], 'U34', 'B', hx, 93.98, '74LS04', FP('U34'))
    sh.place(G['74HCT14'], 'U33', 'D', hx, 114.3, '74HCT14', FP('U33'))
    sh.place(G['74LS136'], 'U32', 'A', hx, 154.94, '74LS136', FP('U32'))

    # ---------- Takt ----------
    sh.place(R270, 'R53', 'A', 45.72, 45.72, '33', FP('R53'), refpos=(0, -1.6), valpos=(0, 3.3))
    W(P('X1', 'A', 8), P('R53', 'A', 1)); W(P('R53', 'A', 2), P('U1', 'A', 1))
    W((53.34, 45.72), (53.34, 38.1), (60.96, 38.1)); sh.glabel('OSC', 60.96, 38.1, 'R', 'output')
    sh.nc(*P('X1', 'A', 1))
    sh.power('+5V', *P('X1', 'A', 14), 'U'); sh.power('GND', *P('X1', 'A', 7), 'D')
    W(P('U1', 'A', 2), (55.88, 53.34)); sh.power('GND', 55.88, 53.34, 'D')
    # Zählerkette (Ripple)
    for (ra, ua), (rb, ub), qa, clkb, yy in ((('U1', 'A'), ('U1', 'B'), 6, 13, 60.96), (('U1', 'B'), ('U2', 'A'), 8, 1, 86.36),
                                            (('U2', 'A'), ('U2', 'B'), 6, 13, 111.76)):
        q = P(ra, ua, qa); c = P(rb, ub, clkb)
        W((78.74, q[1]), (78.74, yy), (53.34, yy), (53.34, c[1]), c)
    # VRST an die Rücksetzeingänge
    for ref, unit, pn in (('U1', 'B', 12), ('U2', 'A', 2), ('U2', 'B', 12)):
        W(P(ref, unit, pn), (50.8, P(ref, unit, pn)[1]))
    W((50.8, 78.74), (50.8, 203.2), (58.42, 203.2)); sh.glabel('VRST', 58.42, 203.2, 'R', 'input')
    W(P('U24', 'B', 6), (152.4, 165.1), (152.4, 185.42), (157.48, 185.42)); sh.glabel('VRST_d', 157.48, 185.42, 'R', 'output')
    # ---------- Bus ----------
    BX1, BX2, BY0 = 99.06, 157.48, 33.02
    sh.B((88.9, BY0), (BX2, BY0)); sh.B((BX1, BY0), (BX1, 165.1)); sh.B((BX2, BY0), (BX2, 170.18))
    sh.glabel('{H[1..6] V[0..8] nYH[0..15] nYV[0..9]}', 88.9, BY0, 'L', 'bidirectional')
    def tobus_left(pt, name, bx):          # Leitung von links an den Bus
        x, y = pt; W(pt, (bx - 2.54, y)); sh.entry(bx - 2.54, y, 2.54, -2.54); sh.label(name, x + 1.27, y, 'R')
    def frombus_right(pt, name, bx):       # Leitung vom Bus nach rechts an einen Eingang
        x, y = pt; W((bx + 2.54, y), pt); sh.entry(bx + 2.54, y, -2.54, -2.54); sh.label(name, bx + 3.81, y, 'R')
    # Zählerausgänge
    sh.nc(*P('U1', 'A', 3))
    for ref, unit, pins, names in (('U1', 'A', (4, 5, 6), ('H1', 'H2', 'H3')), ('U1', 'B', (11, 10, 9, 8), ('H4', 'H5', 'H6', 'V0')),
                                   ('U2', 'A', (3, 4, 5, 6), ('V1', 'V2', 'V3', 'V4')), ('U2', 'B', (11, 10, 9, 8), ('V5', 'V6', 'V7', 'V8'))):
        for pn, nm in zip(pins, names): tobus_left(P(ref, unit, pn), nm, BX1)
    # Dekoder-Eingänge
    for pn, nm in zip((1, 2, 3, 4), ('H3', 'H4', 'H5', 'H6')): frombus_right(P('U3', 'A', pn), nm, BX1)
    for pn, nm in zip((1, 2, 3, 6), ('H3', 'H4', 'H5', 'H6')): frombus_right(P('U39', 'A', pn), nm, BX1)
    for pn, nm in zip((15, 14, 13, 12), ('V5', 'V6', 'V7', 'V8')): frombus_right(P('U4', 'A', pn), nm, BX1)
    sh.power('+5V', *P('U3', 'A', 6), 'L'); sh.power('GND', *P('U3', 'A', 5), 'L')
    sh.power('GND', *P('U39', 'A', 4), 'L'); sh.power('GND', *P('U39', 'A', 5), 'L')
    for r in ('U3', 'U39', 'U4'):
        pv = {'U3': (16, 8), 'U39': (16, 8), 'U4': (16, 8)}[r]
        sh.power('+5V', *P(r, 'A', pv[0]), 'U'); sh.power('GND', *P(r, 'A', pv[1]), 'D')
    # Dekoder-Ausgänge
    for r, n_ in (('U3', 8), ('U39', 8), ('U4', 10)):
        for i in range(n_):
            pn = (15 - i if i < 7 else 7) if r in ('U3', 'U39') else (i + 1 if i < 7 else i + 2)
            net = BP[r]['pins'][pn]
            if used.get(net, 0) < 2: sh.nc(*P(r, 'A', pn)); continue
            tobus_left(P(r, 'A', pn), ren(net), BX2)
    # VRST-Erzeugung
    for pn, nm in zip((1, 2, 4, 5), ('V8', 'V5', 'V4', 'V3')): frombus_right(P('U25', 'A', pn), nm, BX1)
    W(P('U25', 'A', 6), P('U24', 'B', 2))
    sh.power('+5V', *P('U24', 'B', 3), 'L'); sh.power('GND', *P('U24', 'B', 4), 'L'); sh.power('+5V', *P('U24', 'B', 5), 'L')
    sh.label('VRST_n', 124.46 + 0.3, 157.48, 'R') if False else None
    # XM vom Umschalter-Multiplexer (Blatt Ball Position)
    pxm = P('U19', 'A', 13); W((170.18, pxm[1]), pxm); sh.glabel('XM', 170.18, pxm[1], 'L', 'input')
    # ---------- Gatter: Eingänge vom Bus ----------
    for ref, unit, pins, names in (('U26', 'B', (9, 10, 12), ('nYH0', 'nYH14', 'nYH15')), ('U20', 'B', (4, 8, 9), ('nYV2', 'V4', 'V3')),
                                   ('U26', 'A', (1, 2, 4), ('V8', 'V4', 'V3')), ('U27', 'A', (1, 2, 13), ('nYV0', 'nYV1', 'nYV9')),
                                   ('U21', 'A', (1, 2, 3, 12), ('nYH7', 'H2', 'H1', 'V3')), ('U19', 'A', (1, 2, 3, 12), ('nYV0', 'V4', 'V3', 'V2'))):
        for pn, nm in zip(pins, names): frombus_right(P(ref, unit, pn), nm, BX2)
    sh.power('+5V', *P('U26', 'B', 13), 'L'); sh.power('GND', *P('U20', 'B', 11), 'L')
    # HB
    hb = P('U26', 'B', 8); W(hb, P('U33', 'C', 5))
    W((198.12, hb[1]), (198.12, 60.96), (170.18, 60.96), (170.18, P('U20', 'B', 10)[1]), P('U20', 'B', 10))
    W((198.12, hb[1]), (198.12, 43.18), (203.2, 43.18)); sh.glabel('HB', 203.2, 43.18, 'R', 'output')
    hbn = P('U33', 'C', 6); W(hbn, (231.14, hbn[1])); sh.glabel('HB_n', 231.14, hbn[1], 'R', 'output')
    W((226.06, hbn[1]), (226.06, 83.82), (167.64, 83.82), (167.64, P('U26', 'A', 5)[1]), P('U26', 'A', 5))
    # BART
    bt = P('U20', 'B', 6); W(bt, (203.2, bt[1])); sh.glabel('BART', 203.2, bt[1], 'R', 'output')
    # BARB
    W(P('U26', 'A', 6), P('U34', 'B', 3)); bb = P('U34', 'B', 4); W(bb, (231.14, bb[1])); sh.glabel('BARB', 231.14, bb[1], 'R', 'output')
    # VB
    vb = P('U27', 'A', 12); W(vb, P('U33', 'D', 9))
    W((198.12, vb[1]), (198.12, 121.92), (170.18, 121.92), (170.18, P('U21', 'A', 13)[1]), P('U21', 'A', 13))
    W((198.12, vb[1]), (198.12, 106.68), (203.2, 106.68)); sh.glabel('VB', 203.2, 106.68, 'R', 'output')
    vbn = P('U33', 'D', 8); W(vbn, (231.14, vbn[1])); sh.glabel('VB_n', 231.14, vbn[1], 'R', 'output')
    # NET
    nt = P('U21', 'A', 5); W(nt, (203.2, nt[1])); sh.glabel('NET', 203.2, nt[1], 'R', 'output')
    # M und SYNC
    m = P('U19', 'A', 5); W(m, P('U32', 'A', 2))
    W((198.12, m[1]), (198.12, 170.18), (203.2, 170.18)); sh.glabel('M', 203.2, 170.18, 'R', 'output')
    W((BX2 + 2.54, 147.32), (200.66, 147.32), (200.66, P('U32', 'A', 1)[1]), P('U32', 'A', 1)); sh.entry(BX2 + 2.54, 147.32, -2.54, -2.54)
    sh.label('nYH15', BX2 + 3.81, 147.32, 'R')
    sy = P('U32', 'A', 3); W(sy, (231.14, sy[1])); sh.glabel('SYNC_n', 231.14, sy[1], 'R', 'output')
    # ---------- Beschriftung ----------
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('2 MHz clock', 18, 30)
    T('Line and frame counter', 50, 26.5)
    T('Decoders', 125, 26.5)
    T('Blanking, sync, playfield', 168, 26.5)
    sh.text('128 clocks = 1 line (64 µs)\nH7 of the line counter = V0\n312 lines = 1 frame (50.08 Hz)\nVRST_d (line 312) is registered (sheet Registers);\nthe registered VRST resets the counters for one clock', 18, 215, 1.5)
    sh.text('Bus: H1–H6, V0–V8 and the decoder outputs nYH0–15, nYV0–9 (active low).\nThe global bus label carries them to the other sheets.', 105, 215, 1.5)
    sh.text('HB  = cells 0, 14, 15 (horizontal blanking)\nVB  = blocks 0, 1, 9 (vertical blanking)\nBART = lines 64–71, BARB = lines 280–287\nNET = centre line (cell 7), M = vertical sync window', 168, 215, 1.5)
    sh.text('Power units of the multi-unit ICs and decoupling: sheet "Power"', 18, 245, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf
    sh = build()
    render_pdf([sh], '/tmp/takt.pdf')
    print('ok', len(sh.wires), 'Leitungen')
