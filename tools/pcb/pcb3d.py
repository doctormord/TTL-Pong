"""Build an interactive 3D view (three.js) of the populated board: textures from the routed copper,
procedural component models (sockets with ICs, resistors with colour bands, caps, connectors)."""
import sys, json, math, pickle, base64, io, re
sys.argv = [sys.argv[0], '1']
src = open('/home/claude/ttl/sim/pcb_place.py').read()
exec(src[:src.index('# ---------------- feste Teile')])
import cairocffi as cairo
from PIL import Image
from symbols import eng
D = pickle.load(open('/tmp/pcb_place.pkl', 'rb')); C = pickle.load(open('/tmp/pcb_check.pkl', 'rb'))
pos, HOLES, (BX0, BY0, BW, BH) = D['pos'], D['holes'], D['board']
S = 8.0
def tex(side):
    W, H = int(BW * S), int(BH * S)
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf)
    c.scale(S, S); c.translate(-BX0, -BY0)
    c.set_source_rgb(0.07, 0.30, 0.16); c.paint()                     # Lötstopplack
    lay = 'F.Cu' if side == 'top' else 'B.Cu'
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(0.12, 0.42, 0.22)                                 # Kupfer unter Lack
    for n, l, w, a, b in C['tracks']:
        if l == lay: c.set_line_width(w); c.move_to(*a); c.line_to(*b); c.stroke()
    # GND-Fläche angedeutet: nichts (ungefüllt)
    for n, (x, y) in C['vias']:
        c.set_source_rgb(0.12, 0.42, 0.22); c.arc(x, y, 0.55, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.05, 0.12, 0.07); c.arc(x, y, 0.25, 0, 2 * math.pi); c.fill()
    for ref, num, n, x, y, sx, sy, sh in C['pads']:
        c.set_source_rgb(0.80, 0.80, 0.76)
        if sh in ('rect', 'roundrect'): c.rectangle(x - sx / 2, y - sy / 2, sx, sy); c.fill()
        else:
            r = min(sx, sy) / 2; L = (max(sx, sy) - min(sx, sy)) / 2
            c.set_line_width(2 * r)
            if sx >= sy: c.move_to(x - L, y); c.line_to(x + L, y)
            else: c.move_to(x, y - L); c.line_to(x, y + L)
            c.stroke()
        c.set_source_rgb(0.12, 0.10, 0.08); c.arc(x, y, 0.42, 0, 2 * math.pi); c.fill()
    for hx, hy in HOLES:
        c.set_source_rgb(0.75, 0.75, 0.72); c.arc(hx, hy, 3.0, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.02, 0.02, 0.02); c.arc(hx, hy, 1.6, 0, 2 * math.pi); c.fill()
    if side == 'top':                                                  # Bestückungsdruck
        c.set_source_rgb(0.95, 0.95, 0.92); c.set_line_width(0.15)
        for p in parts:
            f = FPS[p['fp']]; x0, y0, a = pos[p['ref']]
            for g in f.graphicItems:
                if getattr(g, 'layer', '') != 'F.SilkS': continue
                t = type(g).__name__
                if t == 'FpLine':
                    p1 = rot(g.start.X, g.start.Y, a); p2 = rot(g.end.X, g.end.Y, a)
                    c.move_to(x0 + p1[0], y0 + p1[1]); c.line_to(x0 + p2[0], y0 + p2[1]); c.stroke()
                elif t == 'FpCircle':
                    cc = rot(g.center.X, g.center.Y, a); r = math.hypot(g.end.X - g.center.X, g.end.Y - g.center.Y)
                    c.arc(x0 + cc[0], y0 + cc[1], r, 0, 2 * math.pi); c.stroke()
                elif t == 'FpText' and g.type == 'reference':
                    tp = rot(g.position.X, g.position.Y, a)
                    c.save(); c.set_font_size(1.1); e = c.text_extents(p['ref'])
                    c.move_to(x0 + tp[0] - e[2] / 2, y0 + tp[1] + 0.4); c.show_text(p['ref']); c.restore()
        c.set_font_size(2.2); c.move_to(BX0 + 60, BY0 + BH - 1.5); c.show_text('TTL-Tennis v22  ·  2 Lagen  ·  160 x 175 mm')
    buf = io.BytesIO(); sf.write_to_png(buf)
    im = Image.open(io.BytesIO(buf.getvalue())).convert('RGB')
    if side == 'bottom': im = im.transpose(Image.FLIP_TOP_BOTTOM)      # BoxGeometry-Unterseite: v läuft gegenläufig zu z
    out = io.BytesIO(); im.save(out, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(out.getvalue()).decode()
comps = []
for p in parts:
    f = FPS[p['fp']]; x, y, a = pos[p['ref']]
    pads = [(str(pd.number), round(pd.position.X, 3), round(pd.position.Y, 3)) for pd in f.pads if pd.type != 'np_thru_hole']
    cb = crt_bbox(f)
    comps.append(dict(r=p['ref'], v=eng(p['value']), fp=p['fp'].split(':')[1], x=round(x - BX0 - BW / 2, 3), y=round(y - BY0 - BH / 2, 3),
                      a=a, p=pads, cb=[round(v, 2) for v in cb]))
data = dict(W=BW, H=BH, comps=comps, holes=[(round(hx - BX0 - BW / 2, 2), round(hy - BY0 - BH / 2, 2)) for hx, hy in HOLES])
html = open('/home/claude/ttl/sim/pcb3d_template.html').read()
import numpy as np
cm = np.load('/tmp/v15/case_meshes.npy', allow_pickle=True).item()
CASE = {}
for k, (v, f) in cm.items():
    t = np.stack([v[:, 0] - 80.0, v[:, 2] - 10.0, v[:, 1] - 77.5], 1).astype(np.float32)   # Gehäuse -> Viewer (x, z, y)
    CASE[k] = [base64.b64encode(t.tobytes()).decode(), base64.b64encode(f[:, ::-1].astype(np.uint32).copy().tobytes()).decode()]   # Spiegelung -> Umlaufsinn drehen
data['case'] = CASE
html = html.replace('__DATA__', json.dumps(data)).replace('__TOP__', tex('top')).replace('__BOT__', tex('bottom'))
open('/home/claude/ttl/kicad/tennis_3d.html', 'w').write(html)
print('ok', len(comps), 'Bauteile', len(html) // 1024, 'KB')
