"""Sheet 3: Paddles & spin (hand placed)."""
from sheetlib import Sheet
from symbols import gate_sym, c393, sw_spdt, res, cap, diode, pot, rot_sym, lm339, lm393, conn3, ren
import symbols as _S
from sheet_takt import BP, FP
S393 = c393(); SW1 = sw_spdt(); CMP2 = lm393(); CONN = _S.din5r('DIN5_Paddle')
G = {v: gate_sym(v) for v in ('74HCT14', '74HCT32', '74LS260')}
R0, R90, R180, R270 = res(), rot_sym(res(), 90), rot_sym(res(), 180), rot_sym(res(), 270)
C0, C270 = cap(), rot_sym(cap(), 270)
D270 = rot_sym(diode(), 270)
RV = pot()
CMP = lm339()
RV_T = {'A': 'vertical side', 'B': 'vertical side'}

def paddle(sh, y0, side):
    P = sh.P; W = sh.W
    s = side
    j, r, c, d, cu, ra, rb_, rc_, rp, cnt_u, orr, nor = (
        ('J2', 'R1', 'C37', 'D1', 'A', 'R45', 'R46', 'R47', 'R48', ('U5', 'A'), ('U31', 'A'), ('U19', 'B')) if s == 'L' else
        ('J3', 'R4', 'C39', 'D2', 'B', 'R49', 'R50', 'R51', 'R52', ('U5', 'B'), ('U31', 'B'), ('U20', 'A')))
    yp = y0 - 10.16
    sh.place(CONN, j, 'A', 30.48, yp, f'paddle {s}', FP(j), refpos=(-1.0, -5.0), valpos=(-1.0, 13.0))
    sh.text('DIN-5 180°: hand controller\n10k lin + serve button', 18.0, yp + 15.5, 1.2)
    W(P(j, 'A', 1), (38.1, yp - 2.54)); sh.power('+5V', 38.1, yp - 2.54, 'U')
    W(P(j, 'A', 2), (40.64, yp + 2.54)); sh.power('GND', 40.64, yp + 2.54, 'R')
    W(P(j, 'A', 4), (45.72, yp + 5.08)); sh.glabel('NBTN', 45.72, yp + 5.08, 'R', 'passive')
    sh.nc(*P(j, 'A', 5))
    W(P(j, 'A', 6), (40.64, yp + 10.16)); sh.power('GND', 40.64, yp + 10.16, 'R')
    sh.place(R270, ra, 'A', 50.8, yp, '150k', FP(ra), refpos=(0, -2.0), valpos=(0, 3.4))
    W(P(j, 'A', 3), P(ra, 'A', 1)); sh.label(f'PAD_{s}', 36.0, yp, 'R')
    ce = 'C57' if s == 'L' else 'C58'                        # v22: ESD-Ladung am Schleifer auffangen
    sh.place(C0, ce, 'A', 50.8, yp - 11.43, '1µ', FP(ce), refpos=(4.4, -1.4), valpos=(4.4, 0.8))
    W((44.45, yp), (44.45, P(ce, 'A', 1)[1] - 2.54), (50.8, P(ce, 'A', 1)[1] - 2.54), P(ce, 'A', 1)); sh.power('GND', *P(ce, 'A', 2), 'D')
    sh.place(R0, rb_, 'A', 58.42, yp - 7.62, '180k', FP(rb_), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    sh.place(R0, rc_, 'A', 58.42, yp + 7.62, '68k', FP(rc_), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    sh.power('+5V', *P(rb_, 'A', 1), 'U'); sh.power('GND', *P(rc_, 'A', 2), 'D')
    W(P(ra, 'A', 2), (58.42, yp)); W(P(rb_, 'A', 2), (58.42, yp)); W((58.42, yp), P(rc_, 'A', 1))
    sh.place(CMP2, 'U37', cu, 86.36, y0, 'LM393', FP('U37'))
    pin_p, pin_m, pin_o = (3, 2, 1) if cu == 'A' else (5, 6, 7)
    W((58.42, yp), (76.2, yp), (76.2, P('U37', cu, pin_p)[1]), P('U37', cu, pin_p)); sh.label(f'PV_{s}', 62.0, yp, 'R')
    # Rampe
    sh.place(R0, r, 'A', 68.58, y0 - 1.27, '330k', FP(r), refpos=(-4.6, -0.4), valpos=(-4.6, 1.6))
    sh.power('+5V', *P(r, 'A', 1), 'U')
    sh.place(C0, c, 'A', 68.58, y0 + 10.16, '100n 5%', FP(c), refpos=(-5.4, -0.4), valpos=(-7.6, 1.6))
    W(P(r, 'A', 2), P('U37', cu, pin_m)); W(P(r, 'A', 2), P(c, 'A', 1)); sh.power('GND', *P(c, 'A', 2), 'D')
    sh.place(D270, d, 'A', 73.66, y0 + 10.16, 'BAT85', FP(d), refpos=(2.2, -0.4), valpos=(2.2, 1.6))
    W((73.66, y0 + 2.54), P(d, 'A', 2)); W(P(d, 'A', 1), (73.66, y0 + 16.51), (78.74, y0 + 16.51)); sh.glabel('nYV9', 78.74, y0 + 16.51, 'R', 'input')
    sh.label(f'RC_{s}', 69.2, y0 + 2.54, 'R')
    # Komparator-Ausgang mit Pull-up
    sh.place(R180, rp, 'A', 96.52, y0 - 7.62, '4k7', FP(rp), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    sh.power('+5V', *P(rp, 'A', 2), 'U'); W(P(rp, 'A', 1), (96.52, y0))
    sch = None
    cu_ = cnt_u[1]
    clk, clr, q0, q1, q2, q3 = (1, 2, 3, 4, 5, 6) if cu_ == 'A' else (13, 12, 11, 10, 9, 8)
    o1, o2, o3 = (1, 2, 3) if orr[1] == 'A' else (4, 5, 6)
    nin = (4, 8, 9, 10, 11) if nor[1] == 'B' else (1, 2, 3, 12, 13)
    nout = 6 if nor[1] == 'B' else 5
    sh.place(S393, cnt_u[0], cu_, 129.54, y0 + 7.62, '74LS393', FP(cnt_u[0]))
    sh.place(G['74HCT32'], orr[0], orr[1], 111.76, y0 - 12.7, '74HCT32', FP(orr[0]))
    sh.place(G['74LS260'], nor[0], nor[1], 175.26, y0 + 20.32, '74LS260', FP(nor[0]))
    po = P('U37', cu, pin_o)
    W(po, (116.84, po[1]), (116.84, P(cnt_u[0], cu_, clr)[1]), P(cnt_u[0], cu_, clr)); sh.label(f'OUT_{s}', 99.0, po[1], 'R')
    W((116.84, P(cnt_u[0], cu_, clr)[1]), (116.84, y0 + 22.86), P(nor[0], nor[1], nin[3]))
    cu = cu_
    # OR -> CLK
    pc = P(orr[0], orr[1], o3); W(pc, (pc[0] + 2.54, pc[1]), (pc[0] + 2.54, P(cnt_u[0], cu, clk)[1]), P(cnt_u[0], cu, clk))
    sh.label(f'PCK_{s}', pc[0] + 3.0, P(cnt_u[0], cu, clk)[1] - 0.0, 'R') if False else None
    # P3 Rückführung
    q3p = P(cnt_u[0], cu, q3)
    W(q3p, (142.24, q3p[1]), (142.24, y0 - 20.32), (104.14, y0 - 20.32) if False else (101.6, y0 - 20.32), (101.6, P(orr[0], orr[1], o2)[1]), P(orr[0], orr[1], o2))
    W((142.24, q3p[1]), (142.24, P(nor[0], nor[1], nin[2])[1]), P(nor[0], nor[1], nin[2])); sh.label(f'P{s}3', q3p[0] + 1.27, q3p[1], 'R')
    # P1, P2 global, P0 offen
    sh.nc(*P(cnt_u[0], cu, q0))
    for qq, nm in ((q1, f'P{s}1'), (q2, f'P{s}2')):
        pq = P(cnt_u[0], cu, qq); W(pq, (160.02, pq[1])); sh.glabel(nm, 160.02, pq[1], 'R', 'output')
    # PCLK
    pp = P(orr[0], orr[1], o1)
    # NOR-Eingänge
    for pn, nm in zip((nin[0], nin[1], nin[4]), ((f'nYH2' if s == 'L' else 'nYH12'), 'H2', 'VB')):
        pt = P(nor[0], nor[1], pn); W((pt[0] - 7.62, pt[1]), pt); sh.glabel(nm, pt[0] - 7.62, pt[1], 'L', 'input')
    pn_ = P(nor[0], nor[1], nout); W(pn_, (pn_[0] + 5.08, pn_[1])); sh.glabel(f'P{s}', pn_[0] + 5.08, pn_[1], 'R', 'output')
    return pp

def build(number=3, total=8):
    sh = Sheet('Paddles & Spin', number=number, total=total)
    P = sh.P; W = sh.W
    y0, y1 = 60.96, 132.08
    ppL = paddle(sh, y0, 'L'); ppR = paddle(sh, y1, 'R')
    # Schlägergröße
    sh.place(SW1, 'SW4', 'A', 88.9, y0 - 27.94, 'paddle size', FP('SW4'), refpos=(0, -4.6), valpos=(0, 6.0))
    W(P('SW4', 'A', 2), (99.06, y0 - 27.94), (99.06, ppL[1]))
    sh.label('PCLK', 99.6, y0 - 20.0, 'R') if False else None
    sh.label('PCLK', 100.0, ppL[1], 'R')
    W(P('SW4', 'A', 3), (78.74, P('SW4', 'A', 3)[1])); sh.glabel('V1', 78.74, P('SW4', 'A', 3)[1], 'L', 'input')
    W(P('SW4', 'A', 1), (78.74, P('SW4', 'A', 1)[1])); sh.glabel('V0', 78.74, P('SW4', 'A', 1)[1], 'L', 'input')
    W((99.06, ppR[1]), ppR); sh.label('PCLK', 99.06, ppR[1], 'L')
    W((99.06, ppL[1]), ppL)
    # ---------------- Anschnibbeln ----------------
    rail = {'VHI': 228.6, 'VLO': 231.14, 'RD': 233.68, 'RDN': 238.76}
    ra1, ra2, rb, node, cin, cx = 241.3, 248.92, 245.11, 254.0, 264.16, 271.78
    yA, yB, yC, yD = 60.96, 81.28, 121.92, 142.24
    for u, y in (('A', yA), ('B', yB), ('C', yC), ('D', yD)): sh.place(CMP, 'U35', u, cx, y, 'LM339', FP('U35'))
    # (ref, row, from rail, to node of comp input)
    rows = [('R11', yA - 2.54, 'VHI', yA - 2.54), ('R12', yA - 10.16, 'RD', yA - 2.54),
            ('R13', yB + 2.54, 'VLO', yB + 2.54), ('R14', yB + 10.16, 'RDN', yB + 2.54),
            ('R15', yC - 2.54, 'VHI', yC - 2.54), ('R16', yC - 10.16, 'RDN', yC - 2.54),
            ('R17', yD + 2.54, 'VLO', yD + 2.54), ('R18', yD + 10.16, 'RD', yD + 2.54)]
    for ref, row, rl, nrow in rows:
        sh.place(R270, ref, 'A', rb, row, BP[ref]['value'], FP(ref), refpos=(0, -1.6), valpos=(0, 3.3))
        W((rail[rl], row), P(ref, 'A', 1))
        if row == nrow: W(P(ref, 'A', 2), (cin, row))
        else: W(P(ref, 'A', 2), (node, row), (node, nrow))
    for nm, y in (('TH_LU', yA - 2.54), ('TH_LD', yB + 2.54), ('TH_RU', yC - 2.54), ('TH_RD', yD + 2.54)): sh.label(nm, node + 0.6, y, 'R')
    # Schwellen VHI/VLO
    sh.place(R0, 'R7', 'A', rail['VHI'], 30.48, '22k', FP('R7'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    sh.power('+5V', *P('R7', 'A', 1), 'U'); W(P('R7', 'A', 2), (rail['VHI'], yC - 2.54))
    sh.place(RV, 'RV1', 'A', 213.36, 40.64, '10k lin', FP('RV1'), refpos=(-3.0, -5.0), valpos=(-9.0, 6.4))
    W(P('RV1', 'A', 1), (213.36, 36.83)); W((213.36, 36.83), (rail['VHI'], 36.83))
    W(P('RV1', 'A', 3), (213.36, 46.99), (rail['VLO'], 46.99), (rail['VLO'], 160.02))
    W(P('RV1', 'A', 2), (220.98, 40.64), (220.98, 46.99))
    sh.place(R0, 'R8', 'A', rail['VLO'], 163.83, '22k', FP('R8'), refpos=(-4.2, -0.4), valpos=(-4.2, 1.6))
    sh.power('GND', *P('R8', 'A', 2), 'D')
    sh.label('VHI', rail['VHI'] + 0.4, 36.83 - 0.0, 'R') if False else None
    # RD / RDN
    sh.place(R270, 'R9', 'A', 220.98, 175.26, '10k', FP('R9'), refpos=(0, -1.6), valpos=(0, 3.3))
    W((208.28, 175.26), P('R9', 'A', 1)); sh.glabel('RIGHT', 208.28, 175.26, 'L', 'input')
    W(P('R9', 'A', 2), (rail['RD'], 175.26)); W((rail['RD'], yA - 10.16), (rail['RD'], 177.8))
    sh.place(C0, 'C41', 'A', rail['RD'], 181.61, '100n', FP('C41'), refpos=(2.8, -0.4), valpos=(2.8, 1.6)); sh.power('GND', *P('C41', 'A', 2), 'D')
    sh.place(R270, 'R10', 'A', 220.98, 193.04, '10k', FP('R10'), refpos=(0, -1.6), valpos=(0, 3.3))
    W((208.28, 193.04), P('R10', 'A', 1)); sh.glabel('RIGHT_n', 208.28, 193.04, 'L', 'input')
    W(P('R10', 'A', 2), (rail['RDN'], 193.04)); W((rail['RDN'], yB + 10.16), (rail['RDN'], 195.58))
    sh.place(C0, 'C42', 'A', rail['RDN'], 199.39, '100n', FP('C42'), refpos=(2.8, -0.4), valpos=(2.8, 1.6)); sh.power('GND', *P('C42', 'A', 2), 'D')
    for nm, r_, y in (('VHI', 'VHI', 33.0), ('VLO', 'VLO', 50.0), ('RD', 'RD', 56.0), ('RDN', 'RDN', 112.0)): pass
    sh.label('VHI', rail['VHI'] - 0.4, 36.83, 'L'); sh.label('VLO', rail['VLO'] + 3.0, 46.99, 'R')
    sh.label('RD', rail['RD'] - 4.0, 175.26, 'L') if False else sh.label('RD', 225.5, 175.26 - 0.0, 'R') if False else None
    # HP_L / HP_R
    for rvr, cc, rup, rdn, y, nm, ins in (('RV1', 'C38', 'R2', 'R3', yA + 2.54, 'HP_L', ((yA + 2.54), (yB - 2.54))),
                                          ('RV2', 'C40', 'R5', 'R6', yC + 2.54, 'HP_R', ((yC + 2.54), (yD - 2.54)))):

        sh.place(C270, cc, 'A', 201.93, y, '1µ', FP(cc), refpos=(0, -3.2), valpos=(0, 4.6))
        W((187.96, y), P(cc, 'A', 1)); sh.label(f'PAD_{nm[-1]}', 188.5, y, 'R')
        sh.place(R180, rup, 'A', 210.82, y - 7.62, '100k', FP(rup), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
        sh.place(R0, rdn, 'A', 210.82, y + 7.62, '100k', FP(rdn), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
        sh.power('+5V', *P(rup, 'A', 2), 'U'); sh.power('GND', *P(rdn, 'A', 2), 'D')
        W(P(rup, 'A', 1), (210.82, y)); W((210.82, y), P(rdn, 'A', 1))
        W(P(cc, 'A', 2), (259.08, y)); W((259.08, ins[0]), (259.08, ins[1]))
        W((259.08, ins[0]), (cin, ins[0])); W((259.08, ins[1]), (cin, ins[1]))
        sh.label(nm, 213.5, y, 'R')
        sh.label(f'SPW_{nm[-1]}', 196.0, y, 'R') if False else None
    # Ausgänge -> XQ
    sh.place(R180, 'R19', 'A', 284.48, 45.72, '2k2', FP('R19'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    sh.power('+5V', *P('R19', 'A', 2), 'U'); W(P('R19', 'A', 1), (284.48, yD))
    for u, y in (('A', yA), ('B', yB), ('C', yC), ('D', yD)):
        out = {'A': 2, 'B': 1, 'C': 14, 'D': 13}[u]; W(P('U35', u, out), (284.48, y))
    W((284.48, 101.6), (292.1, 101.6)); sh.glabel('XQ', 292.1, 101.6, 'R', 'bidirectional')
    # Texte
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Paddle timers and paddle counters', 30, 26)
    T('Spin (moving paddle at the hit makes the ball steep)', 190, 22)
    sh.text('External 10k pot via DIN-5 (J2/J3). R45-R47 map its 0-5 V wiper to 1.03-2.27 V.\nThe ramp C37 (330k/100n, reset by nYV9 at line 288) meets that level\nbetween line 70 and 263: OUT goes low and the paddle starts.\nThe 393 counts the paddle height (PCLK = V0 or V1); P3 ends it.', 30, 175, 1.5)
    sh.text('The same wiper (PAD_x) also feeds C38/C40: moving the paddle gives a pulse\nat HP_x. Window comparators: outside VLO..VHI pulls XQ low = steep.\nRD/RDN shift the windows so only the hitting side counts.', 190, 215, 1.5)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/pad.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
