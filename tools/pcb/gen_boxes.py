"""Bauteil-Boxen (Courtyard + Höhe) für die Gehäuseprüfung aus der aktuellen Platzierung."""
import sys, json, pickle
sys.argv = [sys.argv[0], '1']
src = open('/home/claude/ttl/sim/pcb_place.py').read()
exec(src[:src.index('# ---------------- feste Teile')])
D = pickle.load(open('/tmp/pcb_place.pkl', 'rb')); BX0, BY0, BW, BH = D['board']
HT = {'DIP-': 7.2, 'Oscillator_DIP': 7.2, 'BarrelJack': 11.0, 'CP_Radial_D8': 12.0, 'CP_Radial_D5': 11.5, 'C_Disc': 6.6, 'DIN_CUI': 18.0,
      'R_Axial': 3.2, 'C_Rect': 6.7, 'D_DO-35': 2.2, 'Potentiometer_Bourns': 5.6, 'Potentiometer_Piher': 4.5, 'TO-92': 7.7, 'BNC': 14.5,
      'Jack_3.5': 5.5, 'SW_Slide': 5.6, 'SW_PUSH': 5.2, 'JST_XH': 7.0, 'LED_D5': 5.6, 'PinHeader': 9.0}
out = []
for p in parts:
    x, y, a = D['pos'][p['ref']]; b = rbbox(p['fp'], a); n = p['fp'].split(':')[1]
    h = next(v for k, v in HT.items() if n.startswith(k))
    out.append(dict(r=p['ref'], x0=x + b[0] - BX0, y0=y + b[1] - BY0, x1=x + b[2] - BX0, y1=y + b[3] - BY0, h=h))
json.dump(out, open('/tmp/v15/comp_boxes.json', 'w')); print(len(out), 'Boxen')
