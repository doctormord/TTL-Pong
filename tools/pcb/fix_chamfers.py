"""Iterate: convert, check, shrink/remove chamfers that violate clearance."""
import subprocess, pickle, os, sys, math
W, H = sys.argv[1], sys.argv[2]
if os.path.exists('/tmp/route/chs.pkl'): os.remove('/tmp/route/chs.pkl')
chs = {}
for it in range(6):
    subprocess.run(['python3', 'pcb_grid2.py', '0', 'conv'], capture_output=True)
    r = subprocess.run(['python3', 'pcb_write2.py', W, H, '/tmp/route/grid2.ses', '/tmp/route/fc.kicad_pcb'], capture_output=True, text=True)
    C = pickle.load(open('/tmp/pcb_check.pkl', 'rb')); corn = pickle.load(open('/tmp/route/corn.pkl', 'rb'))
    v = C['viol']; print('Runde', it, 'Verletzungen', len(v), 'offen', len(C['open']), 'Fasen', len(corn))
    if not v: break
    hit = 0
    for d, *_, ga, gb in v:
        for g in (ga, gb):
            if len(g) != 2: continue
            mx, my = (g[0][0] + g[1][0]) / 2, (g[0][1] + g[1][1]) / 2
            for key, (cx, cy, ch) in corn.items():
                if abs(cx - mx) < 0.02 and abs(cy - my) < 0.02:
                    chs[key] = 0.3 if ch > 0.31 else 0.0; hit += 1
    if not hit: print('Verletzung nicht durch Fasen'); break
    pickle.dump(chs, open('/tmp/route/chs.pkl', 'wb'))
print('rechtwinklig gelassen:', sum(1 for x in chs.values() if x == 0), 'kleine Fase:', sum(1 for x in chs.values() if x == 0.3))
