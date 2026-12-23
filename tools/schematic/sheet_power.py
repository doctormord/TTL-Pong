"""Sheet 8: Power (supply, power units of the multi-unit ICs, decoupling)."""
from sheetlib import Sheet
from symbols import gate_sym, c393, c74, c107, c279, lm339, lm393, cap, barrel, conn3r, ren, res, led, rot_sym
from sheet_takt import BP, FP
LIB = {'74LS393': c393(), '74LS74': c74(), '74LS107': c107(), '74LS279': c279(), 'LM339': lm339(), 'LM393': lm393()}
for v in ('74LS30', '74LS260', '74LS51', '74LS20', '74LS10', '74LS00', '74LS02', '74HCT32', '74LS136', '74HCT14', '74LS04'):
    LIB[v] = gate_sym(v)
LIB['74HCT107'] = LIB['74LS107']; LIB['74HCT02'] = LIB['74LS02']                    # v21: U30 als HCT
C0, CP0, BJ = cap(), cap(True), barrel(); RV0 = res(); LED270 = rot_sym(led(), 270); PH = conn3r('Conn_Power3', ('GND', '+5V', 'GND'))

def build(number=8, total=8):
    sh = Sheet('Power', number=number, total=total)
    P = sh.P; W = sh.W; pl = sh.place
    pl(BJ, 'J1', 'A', 35.56, 55.88, 'DC 5.5/2.1 mm, 5 V', FP('J1'), refpos=(0, -5.5), valpos=(0, 7.5))
    W(P('J1', 'A', 1), (55.88, 53.34)); sh.power('+5V', 55.88, 53.34, 'U')
    W(P('J1', 'A', 2), (50.8, 58.42)); W(P('J1', 'A', 3), (50.8, 60.96)); W((50.8, 58.42), (50.8, 60.96), (50.8, 63.5)); sh.power('GND', 50.8, 63.5, 'D')
    pl(PH, 'J6', 'A', 30.48, 78.74, 'power 3-pin', FP('J6'), refpos=(0, -5.0), valpos=(0, 6.8))
    sh.power('GND', *P('J6', 'A', 1), 'R'); sh.power('GND', *P('J6', 'A', 3), 'R'); W(P('J6', 'A', 2), (43.18, 78.74)); sh.power('+5V', 43.18, 78.74, 'U')
    pl(CP0, 'C1', 'A', 66.04, 55.88, '470µ/10V', FP('C1'), refpos=(3.0, -0.4), valpos=(3.0, 1.6))
    sh.power('+5V', *P('C1', 'A', 1), 'U'); sh.power('GND', *P('C1', 'A', 2), 'D')
    sh.text('5 V regulated supply: DC jack (centre +) or 3-pin header J6\n(GND / +5V / GND, polarity-safe if reversed). Typ. 0.5 A, max. 0.8 A.', 120, 55, 1.5)
    pl(RV0, 'R54', 'A', 86.36, 55.88, '1k', FP('R54'), refpos=(2.0, -0.4), valpos=(2.0, 1.6))
    sh.power('+5V', *P('R54', 'A', 1), 'U')
    pl(LED270, 'D3', 'A', 86.36, 68.58, 'LED 5 mm red', FP('D3'), refpos=(3.0, -0.4), valpos=(3.0, 1.6))
    W(P('R54', 'A', 2), P('D3', 'A', 2)); sh.power('GND', *P('D3', 'A', 1), 'D')
    sh.text('power LED\n(front, right angle)', 92, 75, 1.2)
    ics = [p for p in BP.values() if p['ref'].startswith('U')]
    ics.sort(key=lambda p: int(p['ref'][1:]))
    caps = sorted([p for p in BP.values() if p['group'] == 'Abblock'], key=lambda p: int(p['ref'][1:]))
    x0, y0, dx, dy = 30.48, 106.68, 35.56, 40.64
    for i, (ic, c) in enumerate(zip(ics, caps)):
        col, row = i % 10, i // 10
        x, y = x0 + dx * col, y0 + dy * row
        sym = LIB.get(ic['value'])
        if sym:
            pu = list(sym.units)[-1]
            pl(sym, ic['ref'], pu, x, y, ic['value'], FP(ic['ref']), refpos=(0, -10.2), valpos=(0, 12.0))
            prims, pins = sym.units[pu]
            for p in pins:
                pt = (x + p.x, y + p.y)
                sh.power('+5V' if p.name == 'VCC' else 'GND', *pt, 'U' if p.name == 'VCC' else 'D')
            sh.place(C0, c['ref'], 'A', x + 10.16, y, '100n', FP(c['ref']), refpos=(3.0, -0.4), valpos=(3.0, 1.6))
        else:
            sh.place(C0, c['ref'], 'A', x + 10.16, y, '100n', FP(c['ref']), refpos=(3.0, -0.4), valpos=(3.0, 1.6))
            sh.text(f'{ic["ref"]}\n{ic["value"]}\n(power pins\non its sheet)', x - 6.0, y - 3.0, 1.2)
        sh.power('+5V', *P(c['ref'], 'A', 1), 'U'); sh.power('GND', *P(c['ref'], 'A', 2), 'D')
        sh.text(f'for {ic["ref"]}', x + 8.0, y + 9.5, 1.1)
    sh.text('One 100n ceramic capacitor per IC, placed directly at its VCC/GND pins.\n'
            'Multi-unit ICs (gates, flip-flops, comparators) have their supply pins in a separate unit, shown here.', 25, 245, 1.5)
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Supply input', 25, 38); T('IC power units and decoupling', 25, 92)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/pwr.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
