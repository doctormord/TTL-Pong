"""Sheet 4: Hit, walls & direction (hand placed)."""
from sheetlib import Sheet
from symbols import gate_sym, c74, c107, sw_spdt, res, diode, rot_sym, ren
from sheet_takt import BP, FP
G = {v: gate_sym(v) for v in ('74HCT32', '74LS10', '74LS04', '74LS00', '74LS51', '74LS136', '74HCT14')}
S74, S107, SW1 = c74(), c107(), sw_spdt()
R90, D90 = rot_sym(res(), 90), rot_sym(diode(), 90)

def build(number=4, total=8):
    sh = Sheet('Hit, Walls & Direction', number=number, total=total)
    P = sh.P; W = sh.W
    pl = lambda *a, **k: sh.place(*a, **k)
    pl(G['74HCT32'], 'U31', 'D', 55.88, 48.26, '74HCT32', FP('U31'))
    pl(G['74LS10'], 'U27', 'B', 93.98, 50.8, '74LS10', FP('U27'))
    pl(G['74LS04'], 'U34', 'C', 114.3, 50.8, '74LS04', FP('U34'))
    pl(G['74LS00'], 'U28', 'D', 93.98, 76.2, '74LS00', FP('U28'))
    pl(G['74LS00'], 'U29', 'A', 93.98, 96.52, '74LS00', FP('U29'))
    pl(G['74LS51'], 'U23', 'A', 93.98, 137.16, '74LS51', FP('U23'))
    pl(G['74LS51'], 'U23', 'B', 93.98, 167.64, '74LS51', FP('U23'))
    pl(G['74LS136'], 'U32', 'B', 127.0, 152.4, '74LS136', FP('U32'))
    pl(S74, 'U10', 'A', 190.5, 104.14, '74LS74', FP('U10'), refpos=(-3.0, -9.6), valpos=(9.5, 9.5))
    pl(S74, 'U10', 'B', 190.5, 160.02, '74LS74', FP('U10'), refpos=(-3.0, -9.6), valpos=(9.5, 9.5))
    pl(S107, 'U11', 'B', 190.5, 213.36, '74HCT107', FP('U11'), refpos=(-3.0, -6.4), valpos=(9.5, 9.5))
    pl(S107, 'U11', 'A', 190.5, 246.38, '74HCT107', FP('U11'), refpos=(-3.0, -6.4), valpos=(9.5, 9.5))
    pl(SW1, 'SW2', 'A', 213.36, 134.62, '2/4 angles', FP('SW2'), refpos=(0, -4.6), valpos=(0, 6.0))
    # PL / PR Verteilung
    W((25.4, 45.72), P('U31', 'D', 12)); sh.glabel('PLr', 25.4, 45.72, 'L', 'input')
    W((25.4, 50.8), P('U31', 'D', 13)); sh.glabel('PRr', 25.4, 50.8, 'L', 'input')
    W((40.64, 45.72), (40.64, 165.1), P('U23', 'B', 3)); W((40.64, 132.08), P('U23', 'A', 13))
    W((43.18, 50.8), (43.18, 175.26), P('U23', 'B', 5)); W((43.18, 142.24), P('U23', 'A', 10))
    for u, pn, nm in (('A', 1, 'PL2'), ('A', 9, 'PR2'), ('B', 2, 'PL1'), ('B', 4, 'PR1')):
        pt = P('U23', u, pn); W((pt[0] - 7.62, pt[1]), pt); sh.glabel(nm, pt[0] - 7.62, pt[1], 'L', 'input')
    sh.power('+5V', *P('U23', 'A', 12), 'L'); sh.power('+5V', *P('U23', 'A', 11), 'L')
    # Treffer
    W(P('U31', 'D', 11), (76.2, 48.26), (76.2, 50.8), P('U27', 'B', 4)); sh.label('PANY', 64.5, 48.26, 'R')
    W((71.12, 40.64), (81.28, 40.64), (81.28, 93.98), P('U29', 'A', 1)); sh.glabel('BALL', 71.12, 40.64, 'L', 'input')
    W((81.28, 48.26), P('U27', 'B', 3)); W((81.28, 73.66), P('U28', 'D', 12))
    W((73.66, 53.34), P('U27', 'B', 5)); sh.glabel('OSC_n', 73.66, 53.34, 'L', 'input')
    W(P('U27', 'B', 6), P('U34', 'C', 5))
    W((104.14, 50.8), (104.14, 60.96), (165.1, 60.96), (165.1, 213.36), P('U11', 'B', 9))
    W((165.1, 60.96), (175.26, 60.96)); sh.glabel('HIT_n', 175.26, 60.96, 'R', 'output')
    W(P('U34', 'C', 6), (170.18, 50.8), (170.18, 162.56), P('U10', 'B', 11)); W((170.18, 106.68), P('U10', 'A', 3))
    sh.label('HIT', 123.0, 50.8, 'R')
    # Wände
    W((73.66, 78.74), P('U28', 'D', 13)); sh.glabel('BART', 73.66, 78.74, 'L', 'input')
    W((73.66, 99.06), P('U29', 'A', 2)); sh.glabel('BARB', 73.66, 99.06, 'L', 'input')
    W(P('U28', 'D', 11), (106.68, 76.2), (106.68, 71.12), (111.76, 71.12)); sh.glabel('WTd_n', 111.76, 71.12, 'R', 'output')
    W(P('U10', 'A', 1), (190.5, 116.84), (180.34, 116.84)); sh.glabel('WT_n', 180.34, 116.84, 'L', 'input')
    W(P('U29', 'A', 3), (106.68, 96.52), (106.68, 88.9), (111.76, 88.9)); sh.glabel('WBd_n', 111.76, 88.9, 'R', 'output')
    W(P('U10', 'A', 4), (190.5, 91.44), (180.34, 91.44)); sh.glabel('WB_n', 180.34, 91.44, 'L', 'input')
    # Winkel
    W(P('U23', 'A', 8), (114.3, 137.16)); W((114.3, 137.16), (114.3, 101.6), P('U10', 'A', 2))
    W((114.3, 137.16), (114.3, 149.86), P('U32', 'B', 4)); sh.label('Q3M_n', 105.0, 137.16, 'R')
    W(P('U23', 'B', 6), (116.84, 167.64), (116.84, 154.94), P('U32', 'B', 5)); sh.label('Q2M_n', 105.0, 167.64, 'R')
    W(P('U32', 'B', 6), (149.86, 152.4), (149.86, 157.48), P('U10', 'B', 12))
    W((142.24, 152.4), (142.24, 144.78), (147.32, 144.78)); sh.glabel('XQ', 147.32, 144.78, 'R', 'bidirectional')
    # Flipflops
    for pn, nm in ((5, 'DOWN_n'), (6, 'DOWN')):
        pt = P('U10', 'A', pn); W(pt, (pt[0] + 7.62, pt[1])); sh.glabel(nm, pt[0] + 7.62, pt[1], 'R', 'output')
    for pn, nm in ((9, 'STEEP_n'), (8, 'STEEP')):
        pt = P('U10', 'B', pn); W(pt, (pt[0] + 7.62, pt[1])); sh.glabel(nm, pt[0] + 7.62, pt[1], 'R', 'output')
    W(P('SW2', 'A', 2), (223.52, 134.62), (223.52, 147.32), (190.5, 147.32), P('U10', 'B', 10)); sh.label('ANG4', 200.0, 147.32, 'R')
    sh.power('GND', *P('SW2', 'A', 3), 'L'); sh.power('+5V', *P('SW2', 'A', 1), 'L')
    sh.power('+5V', *P('U10', 'B', 13), 'D')
    for pn, nm in ((8, 'PLr'), (11, 'PRr')):
        pt = P('U11', 'B', pn); W((177.8, pt[1]), pt); sh.glabel(nm, 177.8, pt[1], 'L', 'input')
    sh.power('+5V', *P('U11', 'B', 10), 'D')
    for pn, nm in ((5, 'RIGHT'), (6, 'RIGHT_n')):
        pt = P('U11', 'B', pn); W(pt, (pt[0] + 7.62, pt[1])); sh.glabel(nm, pt[0] + 7.62, pt[1], 'R', 'output')
    sh.gin(P('U11', 'A', 1), 'PLAY'); sh.gin(P('U11', 'A', 12), 'PLr'); sh.power('GND', *P('U11', 'A', 4), 'L')
    pc = P('U11', 'A', 13); yb = pc[1] + 15.24
    # v22: ESD-Schutz: 1k in Reihe, BAT85 nach +5V und GND
    pl(R90, 'R65', 'A', 215.9, yb, '1k', FP('R65'), refpos=(0, -2.0), valpos=(0, 3.4))
    pl(D90, 'D7', 'A', 203.2, yb - 6.35, 'BAT85', FP('D7'), refpos=(5.4, -0.4), valpos=(5.4, 1.6))
    pl(D90, 'D8', 'A', 203.2, yb + 6.35, 'BAT85', FP('D8'), refpos=(5.4, -0.4), valpos=(5.4, 1.6))
    xs = sorted((P('R65', 'A', 1), P('R65', 'A', 2)))
    W(pc, (pc[0], yb), (203.2, yb)); W((203.2, yb), xs[0]); W(P('D7', 'A', 2), (203.2, yb)); W((203.2, yb), P('D8', 'A', 1)); sh.label('NBTN_P', 191.5, yb, 'R')
    sh.power('+5V', *P('D7', 'A', 1), 'U'); sh.power('GND', *P('D8', 'A', 2), 'D')
    W(xs[1], (228.6, yb)); sh.glabel('NBTN', 228.6, yb, 'R', 'input')
    sh.gout(P('U11', 'A', 3), 'SREQ_n'); sh.nc(*P('U11', 'A', 2))
    pl(G['74LS04'], 'U34', 'F', 140.0, 246.38, '74LS04', FP('U34'))
    pf = P('U34', 'F', 13); W(pf, (pf[0] - 7.62, pf[1])); sh.glabel('OSC', pf[0] - 7.62, pf[1], 'L', 'input')
    po = P('U34', 'F', 12); W(po, (po[0] + 7.62, po[1])); sh.glabel('OSC_n', po[0] + 7.62, po[1], 'R', 'output')
    sh.text('U34F: OSC_n for the strobes (low half of the clock).', 120.0, 256.0, 1.5)
    pl(G['74HCT14'], 'U33', 'B', 140.0, 228.6, '74HCT14', FP('U33'))
    sh.power('GND', *P('U33', 'B', 3), 'L'); sh.nc(*P('U33', 'B', 4))
    sh.text('U33B unused, input tied low.', 120.0, 238.0, 1.5)
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Hit detection', 40, 30); T('Wall bounce', 40, 70); T('Hit zone → angle', 40, 122); T('Direction and angle flip-flops', 160, 30)
    sh.text('HIT_n only in the OSC-high half of the clock:\nthe ripple counter has settled by then.', 40, 200, 1.5)
    sh.text('Q3M_n/Q2M_n = paddle segment that was hit.\nXQ (open collector, pull-up R19 on sheet 3) = steep;\nthe LM339 spin comparators also pull XQ low.', 40, 215, 1.5)
    sh.text('U11A = serve request: the SERVE button (NBTN low) clears it\nasynchronously, the next PLr edge with PLAY sets it back.\nA short tap is enough; the ball comes at the next centre pass.\nR65, D7, D8: ESD protection for the hand controller cable.', 240, 246, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/hit.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
