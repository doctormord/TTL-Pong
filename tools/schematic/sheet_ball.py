"""Sheet 2: Ball position (hand placed)."""
from sheetlib import Sheet
from symbols import gate_sym, c161, c157, sw_spdt, ren
from sheet_takt import BP, FP
S161 = c161(); S157 = c157(); SWS = sw_spdt()
G = {v: gate_sym(v) for v in ('74LS00', '74HCT14', '74LS20', '74LS30', '74LS04', '74HCT32')}

def build(number=2, total=8):
    sh = Sheet('Ball Position', number=number, total=total)
    P = sh.P; W = sh.W
    cx = 116.84
    for r, y in (('U6', 60.96), ('U7', 111.76), ('U8', 175.26), ('U9', 226.06)):
        sh.place(S161, r, 'A', cx, y, '74LS161', FP(r), refpos=(-6.5, -16.4), valpos=(7.5, 19.0))
        sh.power('+5V', *P(r, 'A', 16), 'U'); sh.power('GND', *P(r, 'A', 8), 'D')
        for q in (14, 13, 12, 11):
            if r in ('U7', 'U9') or (r == 'U6' and q == 14) or (r == 'U8' and q in (14, 13)): sh.nc(*P(r, 'A', q))
    sh.place(G['74LS00'], 'U28', 'B', 66.04, 111.76, '74LS00', FP('U28'))
    sh.place(G['74HCT14'], 'U33', 'E', 86.36, 99.06, '74HCT14', FP('U33'))
    sh.place(G['74LS00'], 'U28', 'A', 170.18, 91.44, '74LS00', FP('U28'))
    sh.place(G['74LS20'], 'U25', 'B', 195.58, 73.66, '74LS20', FP('U25'))
    sh.place(G['74HCT14'], 'U33', 'F', 220.98, 73.66, '74HCT14', FP('U33'))
    sh.place(G['74LS30'], 'U18', 'A', 195.58, 142.24, '74LS30', FP('U18'))
    sh.place(G['74LS04'], 'U34', 'A', 220.98, 142.24, '74LS04', FP('U34'))
    sh.place(G['74LS00'], 'U28', 'C', 170.18, 210.82, '74LS00', FP('U28'))
    sh.place(G['74HCT32'], 'U31', 'C', 43.18, 203.2, '74HCT32', FP('U31'))
    sh.place(S157, 'U36', 'A', 73.66, 172.72, '74LS157', FP('U36'), refpos=(-6.5, -21.0), valpos=(7.5, 25.4))
    sh.power('+5V', *P('U36', 'A', 16), 'U'); sh.power('GND', *P('U36', 'A', 8), 'D')
    sh.place(SWS, 'SW1', 'A', 50.8, 187.96, 'fast/slow', FP('SW1'), refpos=(0, -4.6), valpos=(-4.0, 6.0))
    # ---------- horizontal ----------
    W((81.28, 73.66), P('U6', 'A', 2)); sh.glabel('OSC', 81.28, 73.66, 'L', 'input')
    W((101.6, 73.66), (101.6, 124.46), P('U7', 'A', 2))
    W((50.8, 50.8), P('U6', 'A', 3)); sh.glabel('M', 50.8, 50.8, 'L', 'input')
    W((55.88, 50.8), (55.88, 109.22), P('U28', 'B', 4))
    W((50.8, 114.3), P('U28', 'B', 5)); sh.glabel('RIGHT', 50.8, 114.3, 'L', 'input')
    W(P('U28', 'B', 6), (76.2, 111.76), (76.2, 99.06), P('U33', 'E', 11)); W((76.2, 109.22), P('U7', 'A', 6))
    sh.label('PD7', 79.0, 109.22, 'R')
    W(P('U33', 'E', 10), (93.98, 53.34)); W((93.98, 99.06), (93.98, 106.68))
    for r, pn in (('U6', 4), ('U6', 5), ('U6', 6), ('U7', 3), ('U7', 4), ('U7', 5)): W((93.98, P(r, 'A', pn)[1]), P(r, 'A', pn))
    sh.label('PD61', 94.5, 53.34, 'R')
    for r, pn in (('U6', 7), ('U6', 10), ('U6', 1), ('U7', 10), ('U7', 1)): sh.power('+5V', *P(r, 'A', pn), 'L')
    # RCO1 -> U7 ENP und Ladegatter
    W(P('U6', 'A', 15), (154.94, 66.04), (154.94, 88.9), P('U28', 'A', 1))
    W((129.54, 66.04), (129.54, 86.36), (106.68, 86.36), (106.68, 114.3), P('U7', 'A', 7))
    sh.label('RCO1', 131.0, 66.04, 'R')
    # RCO2
    W(P('U7', 'A', 15), (147.32, 116.84)); W((147.32, 116.84), (157.48, 116.84), (157.48, 93.98), P('U28', 'A', 2))
    W((147.32, 68.58), (147.32, 132.08), P('U18', 'A', 1)); W((147.32, 68.58), P('U25', 'B', 9))
    sh.label('RCO2', 126.0, 116.84, 'R')
    # BLOAD_n
    W(P('U28', 'A', 3), (180.34, 91.44), (180.34, 83.82), (99.06, 83.82)); W((99.06, 68.58), (99.06, 119.38))
    W((99.06, 68.58), P('U6', 'A', 9)); W((99.06, 119.38), P('U7', 'A', 9))
    sh.label('BLOAD_n', 160.0, 83.82, 'R')
    # BX1..3
    for q, vx, t4, t8, nm in ((13, 139.7, 13, 4, 'BX1'), (12, 142.24, 12, 3, 'BX2'), (11, 144.78, 10, 2, 'BX3')):
        src = P('U6', 'A', q); W(src, (vx, src[1]), (vx, P('U18', 'A', t8)[1]), P('U18', 'A', t8))
        W((vx, P('U25', 'B', t4)[1]), P('U25', 'B', t4)); sh.label(nm, src[0] + 1.27, src[1], 'R')
    # BH
    W(P('U25', 'B', 8), P('U33', 'F', 13)); W(P('U33', 'F', 12), (233.68, 73.66)); sh.glabel('BH', 233.68, 73.66, 'R', 'output')
    W((208.28, 73.66), (208.28, 66.04), (213.36, 66.04)); sh.glabel('BH_n', 213.36, 66.04, 'R', 'output')
    # ---------- vertikal ----------
    W((93.98, 187.96), P('U8', 'A', 2)); W((93.98, 187.96), (93.98, 238.76)); W((81.28, 238.76), P('U9', 'A', 2))
    sh.glabel('H6', 81.28, 238.76, 'L', 'input')
    W((96.52, 180.34), P('U8', 'A', 10)); W((96.52, 180.34), (96.52, 231.14)); W((81.28, 231.14), P('U9', 'A', 10))
    sh.glabel('VB_n', 81.28, 231.14, 'L', 'input')
    for r, pn in (('U8', 7), ('U8', 1), ('U9', 1)): sh.power('+5V', *P(r, 'A', pn), 'L')
    for r, pn in (('U8', 3), ('U9', 5), ('U9', 6)): sh.power('GND', *P(r, 'A', pn), 'L')
    # VRC1
    W(P('U8', 'A', 15), (132.08, 180.34), (132.08, 208.28), P('U28', 'C', 9))
    W((132.08, 203.2), (104.14, 203.2), (104.14, 228.6), P('U9', 'A', 7)); sh.label('VRC1', 126.0, 180.34, 'R')
    # VRC2
    W(P('U9', 'A', 15), (152.4, 231.14), (152.4, 144.78), P('U18', 'A', 5)); W((152.4, 213.36), P('U28', 'C', 10))
    sh.label('VRC2', 126.0, 231.14, 'R')
    # BY2, BY3
    W(P('U8', 'A', 12), (134.62, 170.18), (134.62, 149.86), P('U18', 'A', 11)); sh.label('BY2', 126.0, 170.18, 'R')
    W(P('U8', 'A', 11), (137.16, 172.72), (137.16, 147.32), P('U18', 'A', 6)); sh.label('BY3', 126.0, 172.72, 'R')
    # BVLOAD_n
    W(P('U28', 'C', 8), (182.88, 210.82), (182.88, 251.46), (99.06, 251.46), (99.06, 182.88), P('U8', 'A', 9))
    W((99.06, 233.68), P('U9', 'A', 9)); sh.label('BVLOAD_n', 140.0, 251.46, 'R')
    # PLAY, BALL
    W((177.8, 152.4), P('U18', 'A', 12)); sh.glabel('PLAY', 177.8, 152.4, 'L', 'input')
    W(P('U18', 'A', 8), P('U34', 'A', 1)); W(P('U34', 'A', 2), (233.68, 142.24)); sh.glabel('BALL', 233.68, 142.24, 'R', 'output')
    # Schalter / Steigung
    for u, pn in (('B', 4), ('C', 7), ('D', 10)): pass
    W(P('U36', 'A', 7), P('U8', 'A', 4))
    W(P('U36', 'A', 9), (86.36, 175.26), (86.36, 170.18), P('U8', 'A', 5))
    W(P('U36', 'A', 12), (88.9, 182.88), (88.9, 172.72), P('U8', 'A', 6))
    sh.label('VB1', 100.0, 167.64, 'R'); sh.label('VB2', 100.0, 170.18, 'R'); sh.label('VB3', 100.0, 172.72, 'R')
    px = P('U36', 'A', 4); W(px, (88.9, px[1])); sh.glabel('XM', 88.9, px[1], 'R', 'output')
    for pn in (2, 5, 15): sh.power('GND', *P('U36', 'A', pn), 'L')
    W((50.8, 160.02), P('U36', 'A', 3)); sh.glabel('V1', 50.8, 160.02, 'L', 'input')
    W((50.8, 167.64), P('U36', 'A', 6)); W((60.96, 167.64), (60.96, 172.72), P('U36', 'A', 11)); sh.glabel('STEEP_n', 50.8, 167.64, 'L', 'input')
    W(P('U31', 'C', 8), (58.42, 203.2), (58.42, 175.26), P('U36', 'A', 10)); W((58.42, 180.34), P('U36', 'A', 14)); sh.label('SD', 52.0, 203.2, 'R')
    W(P('SW1', 'A', 2), P('U36', 'A', 1)); sh.label('SWF', 59.5, 187.96, 'R') if False else None
    sh.power('+5V', *P('SW1', 'A', 3), 'L'); sh.power('GND', *P('SW1', 'A', 1), 'L')
    W((25.4, 200.66), P('U31', 'C', 9)); sh.glabel('STEEP', 25.4, 200.66, 'L', 'input')
    W((25.4, 215.9), P('U9', 'A', 3)); sh.glabel('DOWN', 25.4, 215.9, 'L', 'input')
    W((30.48, 215.9), (30.48, 205.74), P('U31', 'C', 10))
    W((62.23, 215.9), (62.23, 182.88), P('U36', 'A', 13))
    W((25.4, 218.44), P('U9', 'A', 4)); sh.glabel('DOWN_n', 25.4, 218.44, 'L', 'input')
    # Beschriftung
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Horizontal ball counter (preset counter)', 60, 30)
    T('Vertical ball counter (Pong slip counter)', 100, 145)
    T('Ball window', 185, 125)
    sh.text('The 8-bit counter is loaded at 255 with\nM, 6x PD61, PD7: speed and direction\nfollow from the load value.', 190, 30, 1.5)
    sh.text('Counts only visible lines (ENT = VB_n), clocked by H6.\nLoad value 32 ± d: d = 2/4 (slow) or 4/8 (fast)\nlines per frame. SW1 selects d via the 74LS157.', 30, 262, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/ball.pdf')
    print(verify_sheet(sh, list(BP.values()), ren))
