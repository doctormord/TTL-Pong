"""Logically equivalent gate inputs that are swapped to untangle the schematic (and later the PCB).
SWAP maps 'REF.pin' -> pin where the net that the sheet code wires to 'pin' actually lands."""
import json, os
FN = os.path.join(os.path.dirname(__file__), 'swaps.json')
SWAP = json.load(open(FN)) if os.path.exists(FN) else {}
def pin(ref, num):
    return SWAP.get(f'{ref}.{num}', num)
def apply(parts):
    out = []
    for p in parts:
        q = dict(p); pins = dict(p['pins'])
        for k, v in p['pins'].items():
            t = SWAP.get(f"{p['ref']}.{k}")
            if t is not None: pins[int(t)] = v
        q['pins'] = pins; out.append(q)
    return out
