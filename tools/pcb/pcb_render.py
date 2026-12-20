"""Render routed PCB (top/bottom/combined) as PNG for review."""
import pickle, math, sys
import cairocffi as cairo
D = pickle.load(open('/tmp/pcb_place.pkl', 'rb')); C = pickle.load(open('/tmp/pcb_check.pkl', 'rb'))
BX0, BY0, BW, BH = D['board']
S = 8.0  # px/mm
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ttl/kicad/'
def draw(which, fn):
    W, H = int((BW + 10) * S), int((BH + 10) * S)
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf)
    c.set_source_rgb(0.08, 0.1, 0.12); c.paint()
    c.translate(5 * S - BX0 * S, 5 * S - BY0 * S); c.scale(S, S)
    if which == 'bottom':  # Ansicht von unten: gespiegelt
        c.translate(2 * BX0 + BW, 0); c.scale(-1, 1)
    c.set_source_rgb(0.12, 0.25, 0.15); c.rectangle(BX0, BY0, BW, BH); c.fill()
    cols = {'F.Cu': (0.85, 0.3, 0.25), 'B.Cu': (0.3, 0.5, 0.95)}
    order = {'top': ['B.Cu', 'F.Cu'], 'bottom': ['F.Cu', 'B.Cu'], 'both': ['B.Cu', 'F.Cu']}[which]
    alpha = {'top': {'B.Cu': 0.25, 'F.Cu': 1}, 'bottom': {'F.Cu': 0.25, 'B.Cu': 1}, 'both': {'B.Cu': 0.85, 'F.Cu': 0.85}}[which]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lay in order:
        r, g, b = cols[lay]; c.set_source_rgba(r, g, b, alpha[lay])
        for net, l, wd, a, bb in C['tracks']:
            if l != lay: continue
            c.set_line_width(wd); c.move_to(*a); c.line_to(*bb); c.stroke()
    for ref, num, n, x, y, sx, sy, sh in C['pads']:
        c.set_source_rgb(0.85, 0.75, 0.35)
        if sh == 'rect': c.rectangle(x - sx / 2, y - sy / 2, sx, sy)
        else:
            rr = min(sx, sy) / 2; L = (max(sx, sy) - min(sx, sy)) / 2
            if sx >= sy: c.move_to(x - L, y); c.line_to(x + L, y)
            else: c.move_to(x, y - L); c.line_to(x, y + L)
            c.set_line_width(2 * rr); c.stroke(); continue
        c.fill()
    for n, (x, y) in C['vias']:
        c.set_source_rgb(0.8, 0.8, 0.8); c.arc(x, y, 0.55, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.1, 0.1, 0.1); c.arc(x, y, 0.25, 0, 2 * math.pi); c.fill()
    for hx, hy in D['holes']:
        c.set_source_rgb(0.05, 0.05, 0.05); c.arc(hx, hy, 1.6, 0, 2 * math.pi); c.fill()
    if which != 'bottom':
        c.set_source_rgb(1, 1, 1); c.set_font_size(1.4)
        cen = {}
        for ref, num, n, x, y, *_ in C['pads']: cen.setdefault(ref, []).append((x, y))
        for ref, pts in cen.items():
            x = sum(p[0] for p in pts) / len(pts); y = sum(p[1] for p in pts) / len(pts)
            e = c.text_extents(ref); c.move_to(x - e[2] / 2, y + 0.5); c.show_text(ref)
    sf.write_to_png(OUT + fn)
for w in ('both', 'top', 'bottom'): draw(w, f'tennis_pcb_{w}.png')
print('ok')
