"""Baut die interaktive 70er-Wohnzimmer-Szene: Fernseher mit laufendem TTL-Tennis (WASM-Netzlistensimulation),
aufklappbare Konsole mit bestückter Platine, zwei Handregler. Ausgabe: tennis_scene.html (eine Datei)."""
import sys, re, json, base64, math
import numpy as np
sys.path.insert(0, '/home/claude/ttl/sim')
import case
from case import M, OP

def enc(m, f):
    """manifold -> (pos, idx) base64 nach Abbildung f, Umlaufsinn gedreht (Abbildung ist eine Spiegelung)."""
    me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3].astype(np.float64); t = np.asarray(me.tri_verts).astype(np.uint32)
    p = np.stack(f(v), 1).astype(np.float32)
    return [base64.b64encode(p.tobytes()).decode(), base64.b64encode(t[:, ::-1].copy().tobytes()).decode()]

con = lambda v: (v[:, 0] - 80.0, v[:, 2] - 10.0, v[:, 1] - 77.5)          # Gehäuse -> Konsolen-Lokal (Platinenoberseite y=0)
loc = lambda v: (v[:, 0], v[:, 2] - 10.0, v[:, 1])                          # Kappen: lokale Form, Lage per JS
pad = lambda v: (v[:, 0] - case.PW / 2, v[:, 2], v[:, 1] - case.PD / 2)      # Handregler-Lokal
knob = lambda v: (v[:, 0], v[:, 2], v[:, 1])

print('Gehäuseteile …', flush=True)
MESH = {'deckel': enc(case.lid(), con), 'unterteil': enc(case.base(), con), 'blende': enc(case.deck_plate(), con),
        'schieber': enc(case.slider_cap(), loc), 'taste': enc(case.button_cap(), loc),
        'pschale': enc(case.paddle_shell(), pad), 'pboden': enc(case.paddle_plate(), pad), 'pknopf': enc(case.paddle_knob(), knob)}
GEO = dict(sliders=[[x - 80.0, y - 77.5] for x, y, _ in case.SLIDERS], buttons=[[x - 80.0, y - 77.5] for x, y, _ in case.BUTTONS],
           din=[[x - 80.0, case.DIN_Z - 10.0, case.Y1 - 77.5] for x, _ in case.DIN],
           pot=[case.P_POT[0] - case.PW / 2, case.PH, case.P_POT[1] - case.PD / 2], pd=case.PD, ph=case.PH)

print('Platine …', flush=True)
src = open('/home/claude/ttl/sim/pcb3d.py').read()
g = {}
exec(src[:src.index("html = open('/home/claude/ttl/sim/pcb3d_template.html')")], g)
g['S'] = 6.0
TOP = g['tex']('top')
DATA = dict(W=g['data']['W'], H=g['data']['H'], comps=g['data']['comps'], mesh=MESH, geo=GEO)

tpl = open('/home/claude/ttl/sim/pcb3d_template.html').read()
a = tpl.index('const M = c =>'); b = tpl.index('D.comps.forEach(c => parts.add(model(c)));')
chunk = tpl[a:b].replace('const parts = new THREE.Group(); scene.add(parts);', 'const parts = new THREE.Group();')
chunk = re.sub(r'color: (0x[0-9a-fA-F]{6}|c)\b', r'color: lin(\1)', chunk)
chunk = chunk.replace('t.anisotropy = 4; return t;', 't.anisotropy = 4; t.encoding = THREE.sRGBEncoding; return t;')

WASM = base64.b64encode(open('/home/claude/ttl/sim/build/tennis.wasm', 'rb').read()).decode()
html = open('/home/claude/ttl/scene/scene_template.html').read()
import os
if not os.environ.get('GLITCH'):   # Platine ohne Ton-Sync-Glitch (v19): Schalter ausblenden
    html = html.replace('<button id="fx-gl" aria-pressed="false">Ton → Sync-Glitch (JP6)</button>', '<button id="fx-gl" aria-pressed="false" hidden>Ton → Sync-Glitch (JP6)</button>')
html = html.replace('__DATA__', json.dumps(DATA, separators=(',', ':'))).replace('__TOP__', TOP).replace('__WASM__', WASM).replace('/*__MODEL__*/', chunk)
open('/home/claude/ttl/scene/tennis_scene.html', 'w').write(html)
print('ok', round(len(html) / 1024), 'KB')
