"""KiCad 8 model paths + IC model on top of each socket."""
import re
fn = '/home/claude/ttl/kicad/project/tennis.kicad_pcb'
s = open(fn).read()
s = s.replace('${KISYS3DMOD}', '${KICAD8_3DMODEL_DIR}')
def add_ic(m):
    path = m.group(1); ic = path.replace('_Socket.wrl', '.wrl')
    return m.group(0) + f'\n    (model "{ic}"\n      (offset (xyz 0 0 3.2))\n      (scale (xyz 1 1 1))\n      (rotate (xyz 0 0 0))\n    )'
s, n = re.subn(r'\(model "([^"]*Package_DIP\.3dshapes/DIP-\d+_W[\d.]+mm_Socket\.wrl)"\n(?:      \([^\n]*\n){3}    \)', add_ic, s)
open(fn, 'w').write(s); print('IC-Modelle auf Fassungen:', n)
