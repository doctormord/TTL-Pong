"""Freerouting-Nachoptimierung: fertiges Routing (grid2.ses) als DSN-Wiring übergeben, Versorgung/Takt fixiert,
Freerouting optimiert (Vias, Längen), Ergebnis als SES zurück.  Aufruf: python3 fr_opt.py W H [passes]"""
import subprocess, re, sys, os, collections
W, H = sys.argv[1], sys.argv[2]
PASSES = sys.argv[3] if len(sys.argv) > 3 else '100'
SES_IN = '/tmp/route/grid2.ses'
FIXED = {'+5V', 'GND', 'OSC', 'OSC_X'}
# DSN mit Bauteilen/Netzen erzeugen (pcb_route.py), dann Regeln anpassen und Wiring einsetzen
subprocess.run(['python3', '/home/claude/ttl/sim/pcb_route.py', W, H], check=True, cwd='/home/claude/ttl/sim')
dsn = open('/tmp/route/tennis.dsn').read()
dsn = dsn.replace('(padstack "Via[0-1]_800:400_um" (shape (circle F.Cu 800)) (shape (circle B.Cu 800)) (attach off))',
                  '(padstack "Via[0-1]_1100:500_um" (shape (circle F.Cu 1100)) (shape (circle B.Cu 1100)) (attach off))')
dsn = dsn.replace('Via[0-1]_800:400_um', 'Via[0-1]_1100:500_um')
dsn = dsn.replace('(rule (width 250) (clearance 200) (clearance 200 (type default_smd)) (clearance 50 (type smd_smd)))',
                  '(rule (width 300) (clearance 300) (clearance 300 (type default_smd)) (clearance 300 (type smd_smd)))')
dsn = dsn.replace('(rule (width 250) (clearance 200))', '(rule (width 300) (clearance 300))').replace('(rule (width 600) (clearance 200))', '(rule (width 600) (clearance 300))')
wires = []
for L in open(SES_IN):
    m = re.match(r'\(net "([^"]+)" \(wire \(path (\S+) (\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+)\)\)\)', L)
    if m:
        n, lay, w, *c = m.groups(); c = [int(v) / 10 for v in c]
        if c[0] == c[2] and c[1] == c[3]: continue
        t = 'protect' if n in FIXED else 'route'
        wires.append(f'(wire (path {lay} {int(w) / 10:g} {c[0]:g} {c[1]:g} {c[2]:g} {c[3]:g}) (net "{n}") (type {t}))'); continue
    m = re.match(r'\(net "([^"]+)" \(via "V" (-?\d+) (-?\d+)\)\)', L)
    if m:
        n, x, y = m.groups(); t = 'protect' if n in FIXED else 'route'
        wires.append(f'(via "Via[0-1]_1100:500_um" {int(x) / 10:g} {int(y) / 10:g} (net "{n}") (type {t}))')
dsn = dsn.replace(' (wiring))', ' (wiring ' + '\n '.join(wires) + '))')
# Freerouting vergleicht Netznamen ohne Groß/Klein: 'Rd' (Segment) kollidiert mit 'RD' -> umbenennen, im SES zurück
REN = {'Rd': 'Rd__seg'}
for a, b in REN.items(): dsn = dsn.replace(f'"{a}"', f'"{b}"')
open('/tmp/route/opt.dsn', 'w').write(dsn)
print('DSN mit', len(wires), 'Wiring-Elementen', flush=True)
if PASSES == '0': sys.exit()
cmd = ['java', '-jar', '/home/claude/tools/freerouting-2.1.0.jar', '--gui.enabled=false', '-de', '/tmp/route/opt.dsn', '-do', '/tmp/route/opt.ses',
       '-mp', PASSES, '-mt', '1', '--router.optimizer.enabled=true', '--api_server.enabled=false', '--feature_flags.analytics=false']
with open('/tmp/route/opt.log', 'w') as lg:
    subprocess.run(cmd, stdout=lg, stderr=subprocess.STDOUT, cwd='/tmp/route')
print(open('/tmp/route/opt.log').read()[-1500:])
if os.path.exists('/tmp/route/opt.ses'):
    t = open('/tmp/route/opt.ses').read()
    for a, b in REN.items(): t = t.replace(f'"{b}"', f'"{a}"').replace(f' {b} ', f' {a} ').replace(f'(net {b} ', f'(net {a} ')
    open('/tmp/route/opt_fix.ses', 'w').write(t)
