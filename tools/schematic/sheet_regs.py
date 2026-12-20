"""Sheet: Registers (v16). All picture signals and a few control signals are clocked into
74LS174/175 flip-flops at the rising OSC edge, so decoder glitches never reach the video mix
or the asynchronous flip-flop inputs. VRST is registered as well (clean 500 ns counter reset)."""
from sheetlib import Sheet
from symbols import c174, c175, ren
from sheet_takt import BP, FP
S174, S175 = c174(), c175()

def build(number=9, total=9):
    sh = Sheet('Registers', number=number, total=total)
    P = sh.P; W = sh.W
    def regs(ref, sym, x, y, value):
        sh.place(sym, ref, 'A', x, y, value, FP(ref), refpos=(-6.5, -13.5 if value == '74LS174' else -14.8), valpos=(6.5, 19.0 if value == '74LS174' else 21.6))
        pins = BP[ref]['pins']
        for p in sym.units['A'][1]:
            n = int(p.num); net = ren(pins.get(n, '')); pt = (x + p.x, y + p.y)
            if p.name in ('VCC',): sh.power('+5V', *pt, 'U'); continue
            if p.name == 'GND': sh.power('GND', *pt, 'D'); continue
            if p.name == '~{CLR}': W(pt, (pt[0] - 5.08, pt[1])); sh.power('+5V', pt[0] - 5.08, pt[1], 'L'); continue
            if not net: sh.nc(*pt); continue
            if net == 'GND': W(pt, (pt[0] - 5.08, pt[1])); sh.power('GND', pt[0] - 5.08, pt[1], 'L'); continue
            if p.x < 0: W(pt, (pt[0] - 10.16, pt[1])); sh.glabel(net, pt[0] - 10.16, pt[1], 'L', 'input')
            else: W(pt, (pt[0] + 10.16, pt[1])); sh.glabel(net, pt[0] + 10.16, pt[1], 'R', 'output')
    regs('U38', S174, 101.6, 88.9, '74LS174')
    sh.text('Why a register: the line/frame counters ripple (74LS393), so decoded signals show short\n'
            'glitches of 10-50 ns at counter transitions. Signals that clock or set flip-flops are sampled\n'
            'at the rising OSC edge (the counters change on the falling edge and have settled by then):\n'
            'PL/PR (hit zone, direction J/K), HB (miss strobe), WT_n/WB_n (wall set/reset of DOWN) and\n'
            'VRST (line 312: a clean 500 ns counter reset instead of a self-clearing pulse that could be\n'
            'too short). HIT_n and MISSR_n are gated with OSC_n, the low half of the clock.\n'
            'Picture spikes of the remaining signals are smoothed by C48 (470p) at the video mix.\n'
            'Verified with an event-driven simulation with LS delays (typ/max/12 random corners).', 150, 70, 1.5)
    T = lambda t, x, y: sh.text(t, x, y, 2.0, True, 'title')
    T('Control register', 70, 60)
    return sh

if __name__ == '__main__':
    from sheetlib import render_pdf, verify_sheet
    sh = build(); render_pdf([sh], '/tmp/regs.pdf')
    for e in verify_sheet(sh, list(BP.values()), ren): print(e)
