"""Sheet 6: Score digits (hand placed)."""
from sheetlib import Sheet
from symbols import gate_sym, c4051, res, rot_sym, ren
from sheet_takt import BP, FP
G = {v: gate_sym(v) for v in ('74LS136', '74LS51', '74LS04', '74LS260')}
S4051 = c4051(); R0, R180 = res(), rot_sym(res(), 180)

def build(number=6, total=8):
    sh = Sheet('Score Digits', number=number, total=total)
    P = sh.P; W = sh.W; pl = sh.place
    for r, y in (('U16', 76.2), ('U17', 165.1)):
        pl(S4051, r, 'A', 101.6, y, '74HCT4051', FP(r), refpos=(-6.5, -14.0), valpos=(8.5, 26.2))
        sh.power('+5V', *P(r, 'A', 16), 'U'); sh.power('GND', *P(r, 'A', 8), 'D'); sh.power('GND', *P(r, 'A', 7), 'D')
    BX = 60.96
    sh.B((BX, 45.72), (BX, 172.72)); sh.B((BX, 45.72), (68.58, 45.72))
    sh.glabel('{La Lb Lc Ld Le Lf Lg Ra Rb Rc Rd Re Rf Rg}', 68.58, 45.72, 'R', 'input')
    xs = (13, 14, 15, 12, 1, 5, 2, 4)
    for r in ('U16', 'U17'):
        for pn in xs:
            pt = P(r, 'A', pn); nm = BP[r]['pins'][pn]
            W((BX + 2.54, pt[1]), pt); sh.entry(BX + 2.54, pt[1], -2.54, -2.54); sh.label(nm, BX + 3.81, pt[1], 'R')
    for r, pins in (('U16', ((11, 'V3'), (10, 'V4'), (9, 'H6'))), ('U17', ((11, 'V4'), (10, 'H2'), (9, 'H6')))):
        for pn, nm in pins:
            pt = P(r, 'A', pn); W((pt[0] - 12.7, pt[1]), pt); sh.glabel(nm, pt[0] - 12.7, pt[1], 'L', 'input')
    # Ausgänge mit Pull-down
    for r, rr, nm in (('U16', 'R23', 'DIGB'), ('U17', 'R24', 'DIGV')):
        pt = P(r, 'A', 3); pl(R0, rr, 'A', pt[0] + 7.62, pt[1] + 7.62, '10k', FP(rr), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
        W(pt, (pt[0] + 17.78, pt[1])); W((pt[0] + 7.62, pt[1]), P(rr, 'A', 1)); sh.power('GND', *P(rr, 'A', 2), 'D')
        sh.glabel(nm, pt[0] + 17.78, pt[1], 'R', 'output')
    # Balkenzeilen und Fenster
    pl(G['74LS136'], 'U32', 'C', 134.62, 124.46, '74LS136', FP('U32'))
    pl(R180, 'R21', 'A', 147.32, 116.84, '2k2', FP('R21'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    pl(G['74LS136'], 'U32', 'D', 165.1, 127.0, '74LS136', FP('U32'))
    pl(R180, 'R22', 'A', 177.8, 119.38, '2k2', FP('R22'), refpos=(-4.4, -0.4), valpos=(-4.4, 1.6))
    pl(G['74LS51'], 'U24', 'A', 203.2, 127.0, '74LS51', FP('U24'))
    for pn, nm in ((9, 'V3'), (10, 'V2')):
        pt = P('U32', 'C', pn); W((pt[0] - 7.62, pt[1]), pt); sh.glabel(nm, pt[0] - 7.62, pt[1], 'L', 'input')
    W(P('U32', 'C', 8), P('U32', 'D', 12)); W((147.32, 124.46), P('R21', 'A', 1)); sh.power('+5V', *P('R21', 'A', 2), 'U')
    sh.label('XV', 149.0, 124.46, 'R'); sh.power('+5V', *P('U32', 'D', 13), 'L')
    W(P('U32', 'D', 11), (180.34, 127.0)); W((177.8, 127.0), P('R22', 'A', 1)); sh.power('+5V', *P('R22', 'A', 2), 'U')
    W((180.34, 119.38), (180.34, 129.54)); W((180.34, 119.38), P('U24', 'A', 1)); W((180.34, 129.54), P('U24', 'A', 9))
    sh.label('XB', 170.5 + 3.0, 127.0, 'R') if False else None
    W((170.18, 109.22), (185.42, 109.22), (185.42, 121.92), P('U24', 'A', 13)); sh.glabel('H1', 170.18, 109.22, 'L', 'input')
    W((170.18, 139.7), (185.42, 139.7), (185.42, 132.08), P('U24', 'A', 10)); sh.glabel('H2', 170.18, 139.7, 'L', 'input')
    sh.power('+5V', *P('U24', 'A', 12), 'L'); sh.power('+5V', *P('U24', 'A', 11), 'L')
    W(P('U24', 'A', 8), (223.52, 127.0), (223.52, 106.68), (88.9, 106.68), (88.9, 96.52), P('U16', 'A', 6)); sh.label('DGB_n', 200.0, 106.68, 'R')
    # Zehner-Spalten
    pl(G['74LS04'], 'U34', 'E', 134.62, 203.2, '74LS04', FP('U34'))
    pl(G['74LS260'], 'U22', 'A', 172.72, 157.48, '74LS260', FP('U22'))
    pl(G['74LS260'], 'U22', 'B', 172.72, 182.88, '74LS260', FP('U22'))
    W((119.38, 203.2), P('U34', 'E', 11)); sh.glabel('H1', 119.38, 203.2, 'L', 'input')
    W(P('U34', 'E', 10), (162.56, 203.2), (162.56, 162.56), P('U22', 'A', 13)); W((162.56, 187.96), P('U22', 'B', 11))
    W((149.86, 203.2), (149.86, 208.28), (86.36, 208.28), (86.36, 185.42), P('U17', 'A', 6)); sh.label('H1_n', 143.0, 203.2, 'R')
    for u, pins in (('A', ((1, 'TL_n'), (2, 'nYH4'), (3, 'nYV3'), (12, 'H2'))), ('B', ((4, 'TR_n'), (8, 'nYH8'), (9, 'nYV3'), (10, 'H2')))):
        for pn, nm in pins:
            pt = P('U22', u, pn); W((pt[0] - 7.62, pt[1]), pt); sh.glabel(nm, pt[0] - 7.62, pt[1], 'L', 'input')
    for u, pn, nm in (('A', 5, 'TENVL'), ('B', 6, 'TENVR')):
        pt = P('U22', u, pn); W(pt, (pt[0] + 7.62, pt[1])); sh.glabel(nm, pt[0] + 7.62, pt[1], 'R', 'output')
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Segment multiplexers (bars a/g/d and verticals f/e/b/c)', 40, 30); T('Bar rows and bar window', 125, 100)
    T('Tens column "1"', 125, 145)
    sh.text('U16 selects a bar segment (a, g, d) by row V3/V4 and side H6,\nonly inside the bar window (DGB_n). U17 selects a vertical\nsegment (f, e, b, c) by V4/H2/H6 in the column window H1_n.\nDIGB and DIGV are added in the video mix: the corners fill in.', 200, 30, 1.5)
    sh.text('XB = V3 xnor V2: rows 0–3, 12–19, 28–31 of the digit cell.\nXV and XB are open collector (74LS136) with pull-ups.', 200, 160 - 10, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/dig.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
