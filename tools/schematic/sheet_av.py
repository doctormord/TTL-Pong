"""Sheet 7: Video & sound output (hand placed)."""
from sheetlib import Sheet
from symbols import gate_sym, c279, res, cap, rot_sym, npn, rca, jack3, ren
from sheet_takt import BP, FP
G = {v: gate_sym(v) for v in ('74LS00',)}
S279 = c279(); R0, R180, R270 = res(), rot_sym(res(), 180), rot_sym(res(), 270)
CP270 = rot_sym(cap(True), 270); Q = npn(); J = rca(); JA = jack3()

def build(number=7, total=8):
    sh = Sheet('Video & Sound Output', number=number, total=total)
    P = sh.P; W = sh.W; pl = sh.place
    # ---- Video-Mischung ----
    mix = [('R25', 'PLr'), ('R26', 'PRr'), ('R27', 'NET'), ('R28', 'BALL'), ('R29', 'BART'), ('R30', 'BARB'),
           ('R31', 'DIGB'), ('R32', 'DIGV'), ('R33', 'TENVL'), ('R34', 'TENVR')]
    VX = 88.9
    for i, (r, nm) in enumerate(mix):
        y = 50.8 + 7.62 * i
        pl(R270, r, 'A', 76.2, y, BP[r]['value'], FP(r), refpos=(0, -1.6), valpos=(0, 3.3))
        W((60.96, y), P(r, 'A', 1)); sh.glabel(nm, 60.96, y, 'L', 'input'); W(P(r, 'A', 2), (VX, y))
    ys = 137.16
    pl(R270, 'R35', 'A', 76.2, ys, '1k', FP('R35'), refpos=(0, -1.6), valpos=(0, 3.3))
    W((53.34, ys), P('R35', 'A', 1)); sh.glabel('SYNC_n', 53.34, ys, 'L', 'input'); W(P('R35', 'A', 2), (VX, ys))
    pl(R180, 'R20', 'A', 30.48, 149.86, '2k2', FP('R20'), refpos=(-4.4, -0.4), valpos=(-4.4, 1.6))
    W(P('R20', 'A', 1), (30.48, 157.48), (38.1, 157.48)); sh.glabel('SYNC_n', 38.1, 157.48, 'R', 'input'); sh.power('+5V', *P('R20', 'A', 2), 'U')
    sh.text('R20: pull-up for the open-collector SYNC_n (74LS136)', 22.0, 161.5, 1.2)
    pl(R0, 'R36', 'A', VX, 144.78, '470', FP('R36'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    W((VX, 50.8), (VX, 124.46), (83.82, 124.46)); sh.glabel('VPIC', 83.82, 124.46, 'L', 'passive')   # v18: Bildsumme, JP6 (Effects)
    W((VX, 137.16), P('R36', 'A', 1)); sh.power('GND', *P('R36', 'A', 2), 'D')
    C0 = cap(); pl(C0, 'C48', 'A', VX + 10.16, 144.78, '470p', FP('C48'), refpos=(3.0, -0.4), valpos=(3.0, 1.6))
    W(P('R36', 'A', 1), (VX + 10.16, P('R36', 'A', 1)[1]), P('C48', 'A', 1)); sh.power('GND', *P('C48', 'A', 2), 'D')
    sh.label('VMIX', VX + 0.5, 91.44 + 2.54, 'R') if False else None
    pl(Q, 'Q1', 'A', 106.68, 93.98, 'BC547', FP('Q1'), refpos=(5.5, -1.0), valpos=(5.5, 1.0))
    W(P('Q1', 'A', 2), (101.6, 137.16), (VX, 137.16)); W((101.6, 129.54), (106.68, 129.54)); sh.glabel('VMIX', 106.68, 129.54, 'R', 'passive')
    sh.power('+5V', *P('Q1', 'A', 1), 'U')
    pl(R0, 'R37', 'A', 109.22, 111.76, '150', FP('R37'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    W(P('Q1', 'A', 3), P('R37', 'A', 1)); sh.power('GND', *P('R37', 'A', 2), 'D')
    pl(R270, 'R38', 'A', 119.38, 104.14, '75', FP('R38'), refpos=(0, -1.6), valpos=(0, 3.3))
    W((109.22, 104.14), P('R38', 'A', 1)); sh.label('VEM', 110.0, 104.14, 'R')
    pl(J, 'J4', 'A', 134.62, 104.14, 'BNC video', FP('J4'), refpos=(0, -3.0), valpos=(0, 9.0))
    W(P('R38', 'A', 2), P('J4', 'A', 1)); sh.power('GND', *P('J4', 'A', 2), 'D'); sh.label('VIDOUT', 123.8, 104.14, 'R')
    # ---- Ton ----
    pl(S279, 'U12', 'B', 190.5, 55.88, '74LS279', FP('U12'), refpos=(-3.0, -6.4))
    pl(S279, 'U12', 'A', 190.5, 81.28, '74LS279', FP('U12'), refpos=(-3.0, -6.4))
    pl(S279, 'U12', 'C', 190.5, 106.68, '74LS279', FP('U12'), refpos=(-3.0, -6.4))
    for u, y in (('B', 50.8), ('C', 76.2), ('D', 101.6)): pl(G['74LS00'], 'U29', u, 226.06, y, '74LS00', FP('U29'))
    W(P('U12', 'B', 7), P('U29', 'B', 5)); _f = P('U12', 'B', 7); W((_f[0] + 2.54, _f[1]), (_f[0] + 2.54, _f[1] - 5.08), (_f[0] + 7.62, _f[1] - 5.08)); sh.glabel('FHIT', _f[0] + 7.62, _f[1] - 5.08, 'R', 'output')  # v18: auch zu den Effekten
    W(P('U12', 'A', 4), P('U29', 'C', 10)); W(P('U12', 'C', 9), P('U29', 'D', 13))
    sh.label('FHIT', 200.0, 53.34, 'R'); sh.label('FWALL', 200.0, 78.74, 'R'); sh.label('FSCORE', 200.0, 104.14, 'R')
    for u, pn, nm in (('B', 4, 'V3'), ('C', 9, 'V4'), ('D', 12, 'V2')):
        pt = P('U29', u, pn); W((pt[0] - 7.62, pt[1]), pt); sh.glabel(nm, pt[0] - 7.62, pt[1], 'L', 'input')
    for u, pn, nm in (('B', 6, 'HIT_n'), ('A', 2, 'WT_n'), ('A', 3, 'WB_n'), ('C', 10, 'MISSR_n')):
        pt = P('U12', u, pn); W((pt[0] - 12.7, pt[1]), pt); sh.glabel(nm, pt[0] - 12.7, pt[1], 'L', 'input')
    sh.power('+5V', *P('U12', 'C', 11), 'L')
    rs = [P('U12', 'B', 5), P('U12', 'A', 1), P('U12', 'C', 12)]
    W((177.8, rs[0][1]), (177.8, rs[2][1]))
    for pt in rs: W((177.8, pt[1]), pt)
    W((177.8, rs[0][1]), (165.1, rs[0][1])); sh.glabel('nYV9', 165.1, rs[0][1], 'L', 'input')
    SX = 254.0
    for u, pn, r, y in (('B', 6, 'R39', 50.8), ('C', 8, 'R40', 76.2), ('D', 11, 'R41', 101.6)):
        pl(R270, r, 'A', 243.84, y, '10k', FP(r), refpos=(0, -1.6), valpos=(0, 3.3))
        W(P('U29', u, pn), P(r, 'A', 1)); W(P(r, 'A', 2), (SX, y))
    for nm, y in (('T1_n', 50.8), ('T2_n', 76.2), ('T3_n', 101.6)):     # v19: auch zum Ton-Auslöser (Effects)
        W((236.22, y), (236.22, y - 3.81), (238.76, y - 3.81)); sh.glabel(nm, 238.76, y - 3.81, 'R', 'output')
    W((SX, 50.8), (SX, 114.3)); pl(CP270, 'C43', 'A', 260.35, 114.3, '10µ', FP('C43'), refpos=(0, -3.4), valpos=(0, 4.4))
    W((SX, 114.3), P('C43', 'A', 1)); sh.label('SMIX', SX + 0.5, 112.0, 'R') if False else None
    pl(R0, 'R42', 'A', 269.24, 121.92, '10k', FP('R42'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    W(P('C43', 'A', 2), (276.86, 114.3)); W((269.24, 114.3), P('R42', 'A', 1)); sh.power('GND', *P('R42', 'A', 2), 'D')
    pl(JA, 'J5', 'A', 281.94, 116.84, 'audio 3.5 mm', FP('J5'), refpos=(0, -5.0), valpos=(0, 6.8))
    W(P('J5', 'A', 2), P('J5', 'A', 3)); W(P('J5', 'A', 1), (274.32, 119.38)); sh.power('GND', 274.32, 119.38, 'D')
    sh.label('AUDIO', 265.0, 114.3, 'R')
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Video: resistor mix (as in Pong)', 40, 32); T('Sound: event flags and tone gates', 170, 32)
    sh.text('All picture signals are active high and summed by 1k2 into VPIC (PL/PR come registered).\nJP6 on the Effects sheet joins VPIC to VMIX (normal) or makes a negative. C48 (470p) smooths\ndecoder spikes. SYNC_n pulls the mix down. Q1 is an emitter follower; R38 gives\nabout 75 ohm source impedance for the composite video input (BNC).', 40, 165, 1.5)
    sh.text('Each flag is set by its event and cleared at line 288 (nYV9).\nThe NAND gates key the flag with a line-counter bit:\nV3 = hit tone, V4 = wall tone, V2 = score tone.', 170, 140, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/av.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
