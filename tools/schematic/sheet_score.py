"""Sheet 5: Serve & score counters (hand placed)."""
from sheetlib import Sheet
from symbols import gate_sym, c74, c4026, c279, sw_spdt, button, res, cap, rot_sym, ren
from sheet_takt import BP, FP
G = {v: gate_sym(v) for v in ('74LS02', '74LS260', '74LS04', '74LS10', '74HCT14')}
S74, S4026, S279, SW1 = c74(), c4026(), c279(), sw_spdt()
B90, B0 = rot_sym(button(1), 90), button(1)
R0, R180 = res(), rot_sym(res(), 180)
CP0, CP180 = cap(True), rot_sym(cap(True), 180)

def build(number=5, total=8):
    sh = Sheet('Serve & Score Counters', number=number, total=total)
    P = sh.P; W = sh.W; pl = sh.place
    for r, y in (('U13', 76.2), ('U14', 147.32)):
        pl(S4026, r, 'A', 76.2, y, 'CD4026', FP(r), refpos=(-6.5, -14.0), valpos=(7.5, 17.6))
        sh.power('+5V', *P(r, 'A', 16), 'U'); sh.power('GND', *P(r, 'A', 8), 'D'); sh.nc(*P(r, 'A', 4)); sh.nc(*P(r, 'A', 14))
    pl(G['74LS02'], 'U30', 'C', 38.1, 78.74, '74HCT02', FP('U30'))
    pl(G['74LS02'], 'U30', 'D', 38.1, 149.86, '74HCT02', FP('U30'))
    pl(S74, 'U15', 'A', 127.0, 83.82, '74LS74', FP('U15'), refpos=(-3.0, -9.6), valpos=(9.5, 9.5))
    pl(S74, 'U15', 'B', 127.0, 154.94, '74LS74', FP('U15'), refpos=(-3.0, -9.6), valpos=(9.5, 9.5))
    pl(G['74LS02'], 'U30', 'A', 157.48, 88.9, '74HCT02', FP('U30'))
    pl(G['74LS02'], 'U30', 'B', 157.48, 160.02, '74HCT02', FP('U30'))
    pl(G['74LS260'], 'U21', 'B', 198.12, 124.46, '74LS260', FP('U21'))
    pl(G['74LS04'], 'U34', 'D', 218.44, 124.46, '74LS04', FP('U34'))
    pl(S279, 'U12', 'D', 243.84, 127.0, '74LS279', FP('U12'), refpos=(-3.0, -6.4))
    pl(G['74LS10'], 'U27', 'C', 215.9, 149.86, '74LS10', FP('U27'))
    pl(SW1, 'SW3', 'A', 160.02, 124.46, 'auto/manual serve', FP('SW3'), refpos=(0, -4.6), valpos=(0, 6.0))
    pl(R180, 'R43', 'A', 147.32, 114.3, '4k7', FP('R43'), refpos=(-4.4, -0.4), valpos=(-4.4, 1.6))
    pl(B90, 'S1', 'A', 147.32, 129.54, 'SERVE', FP('S1'), refpos=(3.2, 2.6), valpos=(3.2, 4.6))
    # ---- Zählerstufen ----
    W((50.8, 68.58), P('U13', 'A', 1)); sh.glabel('RIGHT', 50.8, 68.58, 'L', 'input')
    W((50.8, 139.7), P('U14', 'A', 1)); sh.glabel('RIGHT_n', 50.8, 139.7, 'L', 'input')
    for u, a, b, nm in (('C', 8, 9, 'nYH5'), ('D', 11, 12, 'nYH9')):
        pa = P('U30', u, a); W((pa[0] - 2.54, pa[1]), pa); sh.glabel(nm, pa[0] - 2.54, pa[1], 'L', 'input')
        pb = P('U30', u, b); W((pb[0] - 2.54, pb[1]), pb); sh.glabel('nYV3', pb[0] - 2.54, pb[1], 'L', 'input')
    W(P('U30', 'C', 10), P('U13', 'A', 3)); sh.label('DEIL', 47.0, 78.74, 'R')
    W(P('U30', 'D', 13), P('U14', 'A', 3)); sh.label('DEIR', 47.0, 149.86, 'R')
    # Segmente auf den Bus
    BX = 99.06
    sh.B((BX, 50.8), (BX, 152.4)); sh.B((BX, 50.8), (106.68, 50.8))
    sh.glabel('{La Lb Lc Ld Le Lf Lg Ra Rb Rc Rd Re Rf Rg}', 106.68, 50.8, 'R', 'output')
    for r, pre in (('U13', 'L'), ('U14', 'R')):
        for pn, sg in ((10, 'a'), (12, 'b'), (13, 'c'), (9, 'd'), (11, 'e'), (6, 'f'), (7, 'g')):
            pt = P(r, 'A', pn); W(pt, (BX - 2.54, pt[1])); sh.entry(BX - 2.54, pt[1], 2.54, -2.54); sh.label(pre + sg, pt[0] + 1.27, pt[1], 'R')
    # Überträge -> Zehner
    W(P('U13', 'A', 5), (111.76, 83.82), (111.76, 86.36), P('U15', 'A', 3))
    W((111.76, 86.36), (111.76, 99.06), (144.78, 99.06), (144.78, 91.44), P('U30', 'A', 3)); sh.label('COL', 84.9, 83.82, 'R')
    W(P('U14', 'A', 5), (111.76, 154.94), (111.76, 157.48), P('U15', 'B', 11))
    W((111.76, 157.48), (111.76, 167.64), (142.24, 167.64), (142.24, 162.56), P('U30', 'B', 6)); sh.label('COR', 84.9, 154.94, 'R')
    for u, d, pre in (('A', 2, 4), ('B', 12, 10)):
        sh.power('+5V', *P('U15', u, d), 'L'); sh.power('+5V', *P('U15', u, pre), 'U')
    sh.nc(*P('U15', 'A', 5)); sh.nc(*P('U15', 'B', 9))
    W(P('U15', 'A', 6), P('U30', 'A', 2)); W((137.16, 86.36), (137.16, 73.66), (142.24, 73.66)); sh.glabel('TL_n', 142.24, 73.66, 'R', 'output')
    W(P('U15', 'B', 8), P('U30', 'B', 5)); W((137.16, 157.48), (137.16, 144.78), (142.24, 144.78)); sh.glabel('TR_n', 142.24, 144.78, 'R', 'output')
    # Spielende -> REL
    W(P('U30', 'A', 1), (182.88, 88.9), (182.88, 127.0), P('U21', 'B', 10)); sh.label('GOL', 166.0, 88.9, 'R')
    W(P('U30', 'B', 4), (185.42, 160.02), (185.42, 129.54), P('U21', 'B', 11)); sh.label('GOR', 166.0, 160.02, 'R')
    for pn, nm in ((4, 'BH_n'), (8, 'nYH7')):
        pt = P('U21', 'B', pn); W((177.8, pt[1]), pt); sh.glabel(nm, 177.8, pt[1], 'L', 'input')
    W(P('SW3', 'A', 2), P('U21', 'B', 9)); sh.label('NOTREADY', 186.0, 124.46 - 0.0, 'R') if False else None
    sh.power('GND', *P('SW3', 'A', 1), 'L')
    W(P('R43', 'A', 1), (147.32, 121.92)); W((147.32, 121.92), P('S1', 'A', 1)); W((147.32, 121.92), (142.24, 121.92))
    sh.power('+5V', *P('R43', 'A', 2), 'U'); sh.power('GND', *P('S1', 'A', 2), 'D'); sh.glabel('NBTN', 142.24, 121.92, 'L', 'passive')
    W(P('SW3', 'A', 3), (152.4, 121.92), (152.4, 114.3), (157.48, 114.3)); sh.glabel('SREQ_n', 157.48, 114.3, 'R', 'input')
    sh.text('manual: serve request latch U11A (sheet 4)', 150.0, 137.5, 1.27)
    W(P('U21', 'B', 6), P('U34', 'D', 9)); W(P('U34', 'D', 8), P('U12', 'D', 14))
    sh.label('REL', 206.5, 124.46, 'R') if False else None
    # MISSR_n
    for pn, nm in ((9, 'BH'), (10, 'HBr'), (11, 'OSC_n')):
        pt = P('U27', 'C', pn); W((200.66, pt[1]), pt); sh.glabel(nm, 200.66, pt[1], 'L', 'input')
    W(P('U27', 'C', 8), (231.14, 149.86), (231.14, 129.54), P('U12', 'D', 15))
    W((228.6, 149.86), (228.6, 157.48), (233.68, 157.48)); sh.glabel('MISSR_n', 233.68, 157.48, 'R', 'output')
    # PLAY
    W(P('U12', 'D', 13), (264.16, 124.46)); sh.glabel('PLAY', 264.16, 124.46, 'R', 'output')
    pl(R0, 'R64', 'A', 259.08, 104.14, '4k7', FP('R64'), refpos=(2.6, -0.6), valpos=(2.6, 1.6))   # v21: Pull-up PLAY (CMOS-Pegel)
    sh.power('+5V', *P('R64', 'A', 1), 'U'); W(P('R64', 'A', 2), (259.08, 124.46))
    W((254.0, 124.46), (254.0, 45.72), (60.96, 45.72), (60.96, 142.24), P('U14', 'A', 2)); W((60.96, 71.12), P('U13', 'A', 2))
    # Reset
    pl(B0, 'S2', 'A', 43.18, 190.5, 'RESET', FP('S2'), refpos=(0, -4.0), valpos=(0, 3.2))
    pl(G['74HCT14'], 'U33', 'A', 81.28, 215.9, '74HCT14', FP('U33'))
    pl(R0, 'R44', 'A', 55.88, 198.12, '10k', FP('R44'), refpos=(-4.4, -0.4), valpos=(-4.4, 1.6))
    pl(CP0, 'C44', 'A', 66.04, 186.69, '10µ', FP('C44'), refpos=(3.0, -0.4), valpos=(3.0, 1.6))
    sh.power('+5V', *P('S2', 'A', 1), 'L')
    W((66.04, 190.5), (68.58, 190.5), (68.58, 215.9), P('U33', 'A', 1)); W(P('U33', 'A', 2), (91.44, 215.9))
    W(P('S2', 'A', 2), (55.88, 190.5), (66.04, 190.5)); W((55.88, 73.66), (55.88, 190.5)); W((55.88, 190.5), P('R44', 'A', 1))
    W((55.88, 73.66), P('U13', 'A', 15)); W((55.88, 144.78), P('U14', 'A', 15)); sh.label('RST', 56.5, 190.5, 'R')
    sh.power('GND', *P('R44', 'A', 2), 'D'); sh.power('+5V', *P('C44', 'A', 1), 'U')
    W((91.44, 215.9), (139.7, 215.9), (139.7, 96.52), (127.0, 96.52), P('U15', 'A', 1))
    W((139.7, 172.72), (127.0, 172.72), P('U15', 'B', 13)); sh.label('RST_n', 100.0, 215.9, 'R')
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Score counters (CD4026 counts and decodes)', 30, 32); T('Tens (score 10–15)', 112, 64); T('Serve / game over', 160, 104)
    T('Reset', 30, 180)
    sh.text('A point is counted on the side that gets the serve:\nRIGHT clocks the left counter, RIGHT_n the right one.\nCI = PLAY: the counters only count when a rally ends.', 112, 235, 1.5)
    sh.text('Game over at 15 (tens set and units >= 5) or while\nwaiting for SERVE in manual mode (SW3).', 160, 185, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/score.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
