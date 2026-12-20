"""Swap logically equivalent gate inputs so that the schematic has fewer wire crossings."""
import json, itertools, importlib, sys, time
import swaps
swaps.SWAP.clear()
from board import board
from sheetlib import verify_sheet
from symbols import ren
import sheet_takt
BASE = board()                       # ohne Tausch
BP = sheet_takt.BP
COMM = {'74LS00', '74LS02', '74LS10', '74LS20', '74LS30', '74LS260', '74LS136', '74HCT32', '74LS08', '74LS32'}
def refresh():
    BP.clear(); BP.update({p['ref']: p for p in swaps.apply(BASE)})
def crossings(sh):
    H = [(min(a[0], b[0]), max(a[0], b[0]), a[1]) for a, b in sh.wires if a[1] == b[1] and a[0] != b[0]]
    V = [(min(a[1], b[1]), max(a[1], b[1]), a[0]) for a, b in sh.wires if a[0] == b[0] and a[1] != b[1]]
    n = 0
    for x0, x1, y in H:
        for y0, y1, x in V:
            if x0 < x < x1 and y0 < y < y1: n += 1
    return n
def evaluate(mod):
    try:
        refresh(); sh = mod.build()
    except AssertionError: return None
    except KeyError: return None
    if verify_sheet(sh, list(BP.values()), ren): return None
    return crossings(sh)
MODS = ['sheet_takt', 'sheet_ball', 'sheet_paddle', 'sheet_hit', 'sheet_score', 'sheet_digits', 'sheet_av', 'sheet_regs']
total0 = total1 = 0
for mn in MODS:
    mod = importlib.import_module(mn)
    refresh(); sh = mod.build()
    units = []
    for it in sh.inst:
        v = BP[it['ref']]['value']
        if v not in COMM: continue
        prims, pins = it['sym'].units[it['unit']]
        ins = [int(p.num) for p in pins if p.et == 'input']
        if len(ins) >= 2: units.append((it['ref'], ins))
    base = evaluate(mod); best = base; t0 = time.time()
    improved = True
    while improved:
        improved = False
        for ref, ins in units:
            for a, b in itertools.combinations(ins, 2):
                ka, kb = f'{ref}.{a}', f'{ref}.{b}'
                old = (swaps.SWAP.get(ka), swaps.SWAP.get(kb))
                ta, tb = swaps.SWAP.get(ka, a), swaps.SWAP.get(kb, b)
                swaps.SWAP[ka], swaps.SWAP[kb] = tb, ta
                c = evaluate(mod)
                if c is not None and c < best: best = c; improved = True
                else:
                    for k, o in ((ka, old[0]), (kb, old[1])):
                        if o is None: swaps.SWAP.pop(k, None)
                        else: swaps.SWAP[k] = o
    total0 += base; total1 += best
    print(f'{mn:14s} Kreuzungen {base:3d} -> {best:3d}  ({len(units)} Gatter, {time.time() - t0:.0f} s)', flush=True)
clean = {k: v for k, v in swaps.SWAP.items() if int(k.split('.')[1]) != v}
json.dump(clean, open(swaps.FN, 'w'), indent=1, sort_keys=True)
print('gesamt', total0, '->', total1, '| getauschte Pins:', len(clean))
