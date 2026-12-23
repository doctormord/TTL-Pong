"""Handgesetzte Schaltplanblätter: Symbole (KiCad-74xx-Stil, Gatter als Einheiten), Leitungen, Busse,
Labels. Ausgabe als PDF-Seite und als KiCad-8-Blatt aus derselben Geometrie."""
import math, uuid, re, collections

G = 2.54; S = 1.27
def U(): return str(uuid.uuid4())

# ======================= Symbole =======================
class Pin:
    def __init__(s, num, name, x, y, d, L=2.54, et='input', shape='line', hide_name=False):
        s.num, s.name, s.x, s.y, s.d, s.L, s.et, s.shape, s.hide_name = num, name, x, y, d, L, et, shape, hide_name
DV = {'L': (-1, 0), 'R': (1, 0), 'U': (0, -1), 'D': (0, 1)}

def ell(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / n for i in range(n + 1)]]

def in_ys(n):
    return {1: [0], 2: [-2.54, 2.54], 3: [-2.54, 0, 2.54], 4: [-5.08, -2.54, 2.54, 5.08], 5: [-5.08, -2.54, 0, 2.54, 5.08],
            8: [-10.16, -7.62, -5.08, -2.54, 2.54, 5.08, 7.62, 10.16]}[n]
def half_h(n): return {1: 3.81, 2: 3.81, 3: 3.81, 4: 6.35, 5: 6.35, 8: 11.43}[n]

def gate_unit(kind, pins_in, pin_out):
    """kind: AND/NAND/OR/NOR/XOR/XNOR/INV/SCHMITT; pins_in: [(num,name)], pin_out:(num,name). Liefert (prims, pins)."""
    n = len(pins_in); h = half_h(n); P = []
    ys = in_ys(n)
    inv = kind in ('NAND', 'NOR', 'INV', 'SCHMITT', 'XNOR')
    if kind in ('AND', 'NAND'):
        P.append(('poly', [(0, -h), (-3.81, -h), (-3.81, h), (0, h)] + ell(0, 0, 3.81, h, 90, -90)[::1], 1))
        tip = 3.81; back = lambda y: -3.81
    elif kind in ('OR', 'NOR', 'XOR', 'XNOR'):
        b = 1.27
        backc = [(-3.81 + b * (1 - (y / h) ** 2), y) for y in [h - 2 * h * i / 20 for i in range(21)]]
        front = bez((-3.81, -h), (0.6, -h), (3.81, 0)) + bez((3.81, 0), (0.6, h), (-3.81, h))[1:]
        P.append(('poly', front + backc[1:], 1))
        if kind in ('XOR', 'XNOR'):
            P.append(('line', [(-5.08 + b * (1 - (y / h) ** 2), y) for y in [h - 2 * h * i / 20 for i in range(21)]]))
            back = lambda y: -5.08 + b * (1 - (y / h) ** 2)
        else: back = lambda y: -3.81 + b * (1 - (y / h) ** 2)
        tip = 3.81
    elif kind in ('INV', 'SCHMITT'):
        P.append(('poly', [(-3.81, -3.81), (3.81, 0), (-3.81, 3.81), (-3.81, -3.81)], 1))
        if kind == 'SCHMITT':
            P.append(('line', [(-2.6, 0.7), (-1.3, 0.7), (-1.3, -0.7), (-0.4, -0.7)]))
            P.append(('line', [(-2.0, 0.7), (-1.1, 0.7)])); P.append(('line', [(-1.9, -0.7), (-0.4, -0.7)]))
            P.append(('line', [(-1.9, 0.7), (-1.9, -0.7)]))
        tip = 3.81; back = lambda y: -3.81
    pins = []
    for (num, name), y in zip(pins_in, ys):
        L = -back(y) - 0  # vom Anschluss -7.62 bis Körperkante
        pins.append(Pin(num, name, -7.62, y, 'L', 7.62 + back(y), 'input', hide_name=True))
    pins.append(Pin(pin_out[0], pin_out[1], 7.62, 0, 'R', 7.62 - tip, 'output', 'inverted' if inv else 'line', hide_name=True))
    return P, pins

def aoi_unit(groups, pin_out):
    """74LS51-Einheit: zwei UND vor NOR. groups: [[(num,name)..],[..]]"""
    P, pins = [], []
    for gi, grp in enumerate(groups):
        cy = -5.08 if gi == 0 else 5.08
        n = len(grp); hh = 3.81
        P.append(('poly', [(-6.35, cy - hh), (-8.89, cy - hh), (-8.89, cy + hh), (-6.35, cy + hh)] + ell(-6.35, cy, 2.54, hh, 90, -90), 1))
        ys = [cy - 2.54, cy, cy + 2.54] if n == 3 else [cy - 2.54, cy + 2.54]
        for (num, name), y in zip(grp, ys): pins.append(Pin(num, name, -12.7, y, 'L', 3.81, 'input', hide_name=True))
        P.append(('line', [(-3.81, cy), (-1.27, cy), (-1.27, cy * 0.5), (0.3, cy * 0.5)]))
    h = 5.08; b = 1.27
    backc = [(-0.0 + b * (1 - (y / h) ** 2) - 1.27, y) for y in [h - 2 * h * i / 20 for i in range(21)]]
    front = bez((-1.27, -h), (3.0, -h), (6.35, 0)) + bez((6.35, 0), (3.0, h), (-1.27, h))[1:]
    P.append(('poly', front + backc[1:], 1))
    pins.append(Pin(pin_out[0], pin_out[1], 10.16, 0, 'R', 3.81, 'output', 'inverted', hide_name=True))
    return P, pins

def box_unit(left, right, top=(), bottom=(), w=12.7, ystart=None, title=None):
    """left/right: [(num,name,y,shape,etype)] ; Kasten um die Pins"""
    ys = [q[2] for q in list(left) + list(right)]
    y0 = min(ys) - 2.54 if ystart is None else ystart; y1 = max(ys) + 2.54
    for q in top: y0 = min(y0, q[2])
    P = [('rect', -w / 2, y0, w / 2, y1, 1)]
    pins = []
    for num, name, y, shape, et in left: pins.append(Pin(num, name, -w / 2 - 2.54, y, 'L', 2.54, et, shape))
    for num, name, y, shape, et in right: pins.append(Pin(num, name, w / 2 + 2.54, y, 'R', 2.54, et, shape))
    for num, name, x, shape, et in top: pins.append(Pin(num, name, x, y0 - 2.54, 'U', 2.54, et, shape))
    for num, name, x, shape, et in bottom: pins.append(Pin(num, name, x, y1 + 2.54, 'D', 2.54, et, shape))
    return P, pins

class Sym:
    """Bibliothekssymbol mit Einheiten. units: {letter: (prims, pins)}; pwr: (prims,pins) Versorgungseinheit"""
    def __init__(s, name, units, refp='U', pin_names=True, pin_numbers=True):
        s.name, s.units, s.refp, s.pin_names, s.pin_numbers = name, units, refp, pin_names, pin_numbers

def pwr_unit(vcc, gnd):
    P = [('rect', -2.54, -5.08, 2.54, 5.08, 1)]
    pins = [Pin(vcc, 'VCC', 0, -7.62, 'U', 2.54, 'power_in'), Pin(gnd, 'GND', 0, 7.62, 'D', 2.54, 'power_in')]
    return P, pins

# ======================= Blatt =======================
class Sheet:
    def __init__(s, title, size=(420.0, 297.0), page='A3', number=1, total=1):
        s.title, s.width, s.height, s.page, s.number, s.total = title, size[0], size[1], page, number, total
        s.inst = []          # (sym, ref, unit, x, y, value, fp, fields)
        s.wires, s.buses, s.entries, s.labels, s.glabels, s.powers, s.ncs, s.texts = [], [], [], [], [], [], [], []
        s.pinpos = {}
        s.subsheets, s.arrows = [], []
    def place(s, sym, ref, unit, x, y, value, fp='', mirror=False, show_val=True, refpos=None, valpos=None):
        prims, pins = sym.units[unit]
        s.inst.append(dict(sym=sym, ref=ref, unit=unit, x=x, y=y, value=value, fp=fp, show_val=show_val, refpos=refpos, valpos=valpos))
        for p in pins: s.pinpos[(ref, unit, str(p.num))] = (x + p.x, y + p.y, p.d)
        for p in pins: s.pinpos.setdefault((ref, p.name), (x + p.x, y + p.y, p.d))
        return s
    def P(s, ref, unit, num):
        import swaps
        x, y, d = s.pinpos[(ref, unit, str(swaps.pin(ref, int(num)) if str(num).isdigit() else num))]; return (x, y)
    def W(s, *pts):
        pts = [tuple(round(c, 3) for c in p) for p in pts]
        q = [pts[0]]
        for b in pts[1:]:                     # schräge Stücke (nach Pin-Tausch) als L-Knick führen
            a = q[-1]
            if a[0] != b[0] and a[1] != b[1]:
                def clash(p1, p2):
                    for u, w in s.wires:
                        if p1[1] == p2[1] == u[1] == w[1] and min(p1[0], p2[0]) < max(u[0], w[0]) and min(u[0], w[0]) < max(p1[0], p2[0]): return True
                        if p1[0] == p2[0] == u[0] == w[0] and min(p1[1], p2[1]) < max(u[1], w[1]) and min(u[1], w[1]) < max(p1[1], p2[1]): return True
                    return False
                c1, c2 = (b[0], a[1]), (a[0], b[1])
                q.append(c2 if (clash(a, c1) or clash(c1, b)) and not (clash(a, c2) or clash(c2, b)) else c1)
            q.append(b)
        for a, b in zip(q, q[1:]):
            if a != b: s.wires.append((a, b))
    def B(s, *pts):
        pts = [tuple(round(c, 3) for c in p) for p in pts]
        for a, b in zip(pts, pts[1:]): s.buses.append((a, b))
    def entry(s, x, y, dx, dy):       # Wire-Ende (x,y) -> Bus bei (x+dx, y+dy)
        s.entries.append((x, y, dx, dy))
    def label(s, name, x, y, side='R'):    # lokales Label über einer Leitung
        s.labels.append((name, x, y, side))
    def glabel(s, name, x, y, d='R', shape='passive'):
        s.glabels.append((name, x, y, d, shape))
    def power(s, net, x, y, d):
        s.powers.append((net, x, y, d))
    def nc(s, x, y): s.ncs.append((x, y))
    def gin(s, pt, name, L=5.08, shape='input'):
        """Eingang von einem anderen Blatt: Leitung vom Pin nach außen, globales Label am Ende."""
        x, y = pt; d = s.pinpos_dir(pt)
        if d in ('L', 'R'):
            e = (x - L, y) if d == 'L' else (x + L, y); s.W(pt, e); s.glabel(name, e[0], e[1], d, shape)
        else:
            raise ValueError('gin vertikal')
    def gout(s, pt, name, L=5.08): s.gin(pt, name, L, 'output')
    def pinpos_dir(s, pt):
        for k, v in s.pinpos.items():
            if len(k) == 3 and abs(v[0] - pt[0]) < 1e-6 and abs(v[1] - pt[1]) < 1e-6: return v[2]
        raise KeyError(pt)
    def text(s, t, x, y, size=1.5, bold=False, color='note'): s.texts.append((t, x, y, size, bold, color))
    # Verbindungspunkte automatisch
    def junctions(s, segs, extra_pts=()):
        cnt = collections.Counter()
        for a, b in segs: cnt[a] += 1; cnt[b] += 1
        for p in extra_pts: cnt[p] += 1
        J = set(p for p, c in cnt.items() if c >= 3)
        pts = set(cnt)
        for a, b in segs:
            for p in pts:
                if p in (a, b): continue
                if (a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1])) or (a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0])):
                    J.add(p)
        return J
    def all_junctions(s):
        pinpts = [tuple(round(c, 3) for c in v[:2]) for k, v in s.pinpos.items() if len(k) == 3]
        # ein Pin mit zwei Leitungen bekommt auch einen Punkt
        J = s.junctions(s.wires, [p for p in pinpts])
        return J

# ======================= PDF =======================
def render_pdf(sheets, fn, project='TTL Tennis (discrete AY-3-8500) v21'):
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf'))
    pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'))
    c = canvas.Canvas(fn); c.setTitle(project)
    RED = (0.52, 0, 0); GRN = (0, 0.52, 0); FIL = (1, 1, 0.76); BLU = (0, 0, 0.52); CYN = (0, 0.4, 0.4); BLK = (0.1, 0.1, 0.1)
    for sh in sheets:
        W, H = sh.width, sh.height
        c.setPageSize((W * mm, H * mm))
        Y = lambda y: (H - y) * mm
        def col(rgb): c.setStrokeColorRGB(*rgb); c.setFillColorRGB(*rgb)
        def pl(pts, w=0.15, closed=False, fill=None):
            c.setLineWidth(w * mm); pth = c.beginPath(); pth.moveTo(pts[0][0] * mm, Y(pts[0][1]))
            for x, y in pts[1:]: pth.lineTo(x * mm, Y(y))
            if closed: pth.close()
            if fill:
                c.setFillColorRGB(*fill); c.drawPath(pth, stroke=1, fill=1)
            else: c.drawPath(pth, stroke=1, fill=0)
        def tx(x, y, t, size=1.27, al='l', bold=False, rot=0):
            c.setFont('DVB' if bold else 'DV', size * 2.83)
            if rot:
                c.saveState(); c.translate(x * mm, Y(y)); c.rotate(rot)
                {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[al](0, 0, t); c.restoreState()
            else: {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[al](x * mm, Y(y), t)
        def tw(t, size): return pdfmetrics.stringWidth(t, 'DV', size * 2.83) / mm
        # Rahmen
        col(RED); c.setLineWidth(0.3 * mm); c.rect(8 * mm, 8 * mm, (W - 16) * mm, (H - 16) * mm)
        c.setLineWidth(0.15 * mm); c.rect(11 * mm, 11 * mm, (W - 22) * mm, (H - 22) * mm)
        nx = round((W - 16) / 50); ny = round((H - 16) / 50)
        for i in range(nx):
            x = 8 + (W - 16) * (i + 0.5) / nx; tx(x, 10.3, str(i + 1), 1.3, 'c'); tx(x, H - 9.0, str(i + 1), 1.3, 'c')
            if i: xx = 8 + (W - 16) * i / nx; pl([(xx, 8), (xx, 11)]); pl([(xx, H - 11), (xx, H - 8)])
        for j in range(ny):
            y = 8 + (H - 16) * (j + 0.5) / ny; ch = 'ABCDEFGH'[j]; tx(9.5, y + 0.5, ch, 1.3, 'c'); tx(W - 9.5, y + 0.5, ch, 1.3, 'c')
        # Schriftfeld
        bx, by = W - 11 - 110, H - 11 - 28
        col(RED); c.setLineWidth(0.25 * mm); c.rect(bx * mm, Y(H - 11), 110 * mm, 28 * mm)
        pl([(bx, by + 9), (bx + 110, by + 9)]); pl([(bx, by + 19), (bx + 110, by + 19)])
        col(BLK); tx(bx + 2, by + 6.5, sh.title, 2.6, 'l', True)
        tx(bx + 2, by + 15, project, 1.8, 'l', True)
        tx(bx + 2, by + 25.5, f'Sheet {sh.number}/{sh.total} · {sh.page} · Rev v21 · 2026-12-23', 1.3)
        # Symbole
        for it in sh.inst:
            prims, pins = it['sym'].units[it['unit']]; X0, Y0 = it['x'], it['y']
            for q in prims:
                if q[0] == 'rect':
                    col(RED); c.setLineWidth(0.25 * mm); c.setFillColorRGB(*FIL)
                    c.rect((X0 + q[1]) * mm, Y(Y0 + q[4]), (q[3] - q[1]) * mm, (q[4] - q[2]) * mm, fill=1, stroke=1)
                elif q[0] == 'poly': col(RED); pl([(X0 + a, Y0 + b) for a, b in q[1]], 0.25, True, FIL); col(RED); pl([(X0 + a, Y0 + b) for a, b in q[1]], 0.25, True)
                elif q[0] == 'line': col(RED); pl([(X0 + a, Y0 + b) for a, b in q[1]], 0.25)
                elif q[0] == 'circ': col(RED); c.setLineWidth(0.25 * mm); c.circle((X0 + q[1]) * mm, Y(Y0 + q[2]), q[3] * mm, fill=1 if q[4] == 2 else 0)
                elif q[0] == 'text': col(RED); tx(X0 + q[1], Y0 + q[2], q[3], q[4], q[5])
            for p in pins:
                dx, dy = DV[p.d]; x, y = X0 + p.x, Y0 + p.y
                bx_, by_ = x - dx * p.L, y - dy * p.L          # Körperende
                col(RED)
                if p.shape in ('inverted', 'inverted_clock'):
                    r = 0.635; pl([(x, y), (bx_ + dx * 2 * r, by_ + dy * 2 * r)], 0.2)
                    c.setLineWidth(0.2 * mm); c.setFillColorRGB(1, 1, 1); c.circle((bx_ + dx * r) * mm, Y(by_ + dy * r), r * mm, fill=1, stroke=1)
                else: pl([(x, y), (bx_, by_)], 0.2)
                if p.shape in ('clock', 'inverted_clock'):
                    ex, ey = -dx, -dy; px_, py_ = -dy, dx
                    pl([(bx_ + px_ * 0.8, by_ + py_ * 0.8), (bx_ + ex * 1.2, by_ + ey * 1.2), (bx_ - px_ * 0.8, by_ - py_ * 0.8)], 0.2)
                if it['sym'].pin_numbers:
                    col(RED)
                    if dy == 0: tx(x - dx * (p.L / 2 + (0.6 if p.shape.startswith('inverted') else 0)), y - 0.4, str(p.num), 1.0, 'c')
                    else: tx(x + 0.5, y - dy * p.L / 2 + 0.3, str(p.num), 1.0, 'l')
                if it['sym'].pin_names and not p.hide_name:
                    col(CYN); nm = p.name; ov = nm.startswith('~')
                    nm = nm.strip('~{}')
                    off = 1.7 if p.shape in ('clock', 'inverted_clock') else 0.6
                    if dy == 0:
                        xx = bx_ - dx * off; al = 'l' if dx < 0 else 'r'
                        tx(xx, y + 0.45, nm, 1.2, al)
                        if ov:
                            w_ = tw(nm, 1.2); pl([(xx, y - 0.85), (xx + w_, y - 0.85)] if dx < 0 else [(xx - w_, y - 0.85), (xx, y - 0.85)], 0.12)
                    else:
                        tx(x, by_ - dy * 1.0 + (0.9 if dy < 0 else 0), nm, 1.2, 'c')
            # Referenz / Wert
            sym = it['sym']; ref = it['ref'] + (it['unit'] if len([k for k in sym.units if k != 'P']) > 1 or it['unit'] == 'P' else '')
            xs = [p.x for p in pins]; ys = [p.y for p in pins]
            for q in prims:
                if q[0] == 'rect': ys += [q[2], q[4]]
                if q[0] in ('poly', 'line'): ys += [b for a, b in q[1]]
            top, bot = min(ys), max(ys)
            rp = it['refpos'] or (0, top - 1.2); vp = it['valpos'] or (0, bot + 2.4)
            col(RED); tx(X0 + rp[0], Y0 + rp[1], ref, 1.4, 'c', True)
            if it['show_val']: col(CYN); tx(X0 + vp[0], Y0 + vp[1], it['value'], 1.25, 'c')
        # Leitungen, Busse
        col(GRN)
        for a, b in sh.wires: pl([a, b], 0.2)
        for p in sh.all_junctions(): c.circle(p[0] * mm, Y(p[1]), 0.5 * mm, fill=1)
        col(BLU)
        for a, b in sh.buses: pl([a, b], 0.5)
        for p in sh.junctions(sh.buses): c.circle(p[0] * mm, Y(p[1]), 0.75 * mm, fill=1)
        for x, y, dx, dy in sh.entries: pl([(x, y), (x + dx, y + dy)], 0.25)
        col(BLK)
        for name, x, y, side in sh.labels:
            tx(x + (0.4 if side == 'R' else -0.4), y - 0.45, name, 1.25, 'l' if side == 'R' else 'r')
        for name, x, y, d, shape in sh.glabels:
            w = tw(name, 1.25) + 2.2; s_ = 1 if d == 'R' else -1
            col(BLK)
            if shape == 'output':
                pts = [(x, y - 0.95), (x + s_ * (w - 0.9), y - 0.95), (x + s_ * w, y), (x + s_ * (w - 0.9), y + 0.95), (x, y + 0.95)]
            elif shape == 'input':
                pts = [(x, y), (x + s_ * 0.9, y - 0.95), (x + s_ * w, y - 0.95), (x + s_ * w, y + 0.95), (x + s_ * 0.9, y + 0.95)]
            else:
                pts = [(x, y - 0.95), (x + s_ * w, y - 0.95), (x + s_ * w, y + 0.95), (x, y + 0.95)]
            pl(pts, 0.15, True)
            tx(x + s_ * 1.2, y + 0.45, name, 1.25, 'l' if s_ > 0 else 'r')
        for net, x, y, d in sh.powers:
            col(RED); dx, dy = DV[d]; ex, ey = x + dx * 1.27, y + dy * 1.27
            pl([(x, y), (ex, ey)], 0.2); px_, py_ = -dy, dx
            if net == '+5V':
                pl([(ex + px_ * 1.0, ey + py_ * 1.0), (ex - px_ * 1.0, ey - py_ * 1.0)], 0.25)
                if dy: tx(ex, ey + dy * 1.0 + (0.9 if dy > 0 else 0), '+5V', 1.1, 'c')
                else: tx(ex + dx * 0.6, ey + 0.4, '+5V', 1.1, 'l' if dx > 0 else 'r')
            else:
                pts = [(ex + px_ * 1.2, ey + py_ * 1.2), (ex + dx * 1.3, ey + dy * 1.3), (ex - px_ * 1.2, ey - py_ * 1.2), (ex + px_ * 1.2, ey + py_ * 1.2)]
                pl(pts, 0.2, True)
        col(BLU)
        for x, y in sh.ncs: pl([(x - 0.7, y - 0.7), (x + 0.7, y + 0.7)], 0.2); pl([(x - 0.7, y + 0.7), (x + 0.7, y - 0.7)], 0.2)
        for name, fn, x, y, w, h, desc, page in sh.subsheets:
            col((0.52, 0, 0.52)); c.setLineWidth(0.3 * mm); c.setFillColorRGB(1, 1, 0.9)
            c.rect(x * mm, Y(y + h), w * mm, h * mm, fill=1, stroke=1)
            col((0.52, 0, 0.52)); tx(x, y - 1.0, name, 1.8, 'l', True); tx(x, y + h + 2.6, f'File: {fn}  ·  page {page}', 1.2)
            col(BLK)
            for i, line in enumerate(desc.split('\n')): tx(x + 2.0, y + 6.0 + i * 2.9, line, 1.7)
        for pts, label, lx, ly in sh.arrows:
            col(GRN); pl(pts, 0.35)
            (ax, ay), (bx2, by2) = pts[-2], pts[-1]
            import math as _m
            ang = _m.atan2(by2 - ay, bx2 - ax)
            hd = [(bx2 - 2.2 * _m.cos(ang - 0.4), by2 - 2.2 * _m.sin(ang - 0.4)), (bx2, by2), (bx2 - 2.2 * _m.cos(ang + 0.4), by2 - 2.2 * _m.sin(ang + 0.4))]
            pl(hd, 0.35, True, GRN)
            col(BLK)
            for i, line in enumerate(label.split('\n')): tx(lx, ly + i * 2.0, line, 1.25)
        for t, x, y, size, bold, colr in sh.texts:
            col(BLU if colr == 'title' else BLK)
            for i, line in enumerate(t.split('\n')): tx(x, y + i * size * 1.5, line, size, 'l', bold)
        c.showPage()
    c.save()

# ======================= KiCad =======================
def f(x): return f'{round(x, 4):.4f}'.rstrip('0').rstrip('.')
def eff(sz=1.27, just='', hide=False):
    return f'(effects (font (size {sz} {sz})){f" (justify {just})" if just else ""}{" hide" if hide else ""})'
ST = '(stroke (width 0.254) (type default))'
ANG = {'L': 0, 'R': 180, 'U': 270, 'D': 90}
def lib_symbol(sym, libname='Tennis'):
    us = [k for k in sym.units]
    out = [f'(symbol "{libname}:{sym.name}" (pin_names (offset 0.508){"" if sym.pin_names else " hide"}) {"" if sym.pin_numbers else "(pin_numbers hide) "}'
           f'(exclude_from_sim no) (in_bom yes) (on_board yes) '
           f'(property "Reference" "{sym.refp}" (at 0 0 0) {eff()}) (property "Value" "{sym.name}" (at 0 0 0) {eff()}) '
           f'(property "Footprint" "" (at 0 0 0) {eff(hide=True)}) (property "Datasheet" "" (at 0 0 0) {eff(hide=True)})']
    for i, k in enumerate(us, 1):
        prims, pins = sym.units[k]; g = []
        for q in prims:
            if q[0] == 'rect': g.append(f'(rectangle (start {f(q[1])} {f(-q[2])}) (end {f(q[3])} {f(-q[4])}) {ST} (fill (type background)))')
            elif q[0] in ('poly', 'line'):
                pts = q[1] + ([q[1][0]] if q[0] == 'poly' else [])
                g.append('(polyline (pts ' + ' '.join(f'(xy {f(a)} {f(-b)})' for a, b in pts) + f') {ST} (fill (type {"background" if q[0] == "poly" else "none"})))')
            elif q[0] == 'circ': g.append(f'(circle (center {f(q[1])} {f(-q[2])}) (radius {f(q[3])}) {ST} (fill (type none)))')
            elif q[0] == 'text': g.append(f'(text "{q[3]}" (at {f(q[1])} {f(-q[2] + 0.4)} 0) {eff(q[4])})')
        ps = []
        for p in pins:
            ps.append(f'(pin {p.et} {p.shape} (at {f(p.x)} {f(-p.y)} {ANG[p.d]}) (length {f(p.L)}) '
                      f'(name "{p.name}" {eff(1.2, hide=p.hide_name)}) (number "{p.num}" {eff(1.0)}))')
        out.append(f'(symbol "{sym.name}_{i}_1" ' + ' '.join(g + ps) + ')')
    return ' '.join(out) + ')'

POWER_LIB = [
 '(symbol "Tennis:+5V" (power) (pin_names (offset 0) hide) (pin_numbers hide) (exclude_from_sim no) (in_bom no) (on_board yes) '
 '(property "Reference" "#PWR" (at 0 -3.81 0) ' + eff(hide=True) + ') (property "Value" "+5V" (at 0 3.556 0) ' + eff(1.1) + ') '
 '(property "Footprint" "" (at 0 0 0) ' + eff(hide=True) + ') (property "Datasheet" "" (at 0 0 0) ' + eff(hide=True) + ') '
 '(symbol "+5V_0_1" (polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27)) ' + ST + ' (fill (type none))) '
 '(polyline (pts (xy 0 0) (xy 0 2.54)) ' + ST + ' (fill (type none)))) '
 '(symbol "+5V_1_1" (pin power_in line (at 0 0 90) (length 0) hide (name "+5V" ' + eff() + ') (number "1" ' + eff() + '))))',
 '(symbol "Tennis:GND" (power) (pin_names (offset 0) hide) (pin_numbers hide) (exclude_from_sim no) (in_bom no) (on_board yes) '
 '(property "Reference" "#PWR" (at 0 -6.35 0) ' + eff(hide=True) + ') (property "Value" "GND" (at 0 -3.81 0) ' + eff(hide=True) + ') '
 '(property "Footprint" "" (at 0 0 0) ' + eff(hide=True) + ') (property "Datasheet" "" (at 0 0 0) ' + eff(hide=True) + ') '
 '(symbol "GND_0_1" (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) ' + ST + ' (fill (type none)))) '
 '(symbol "GND_1_1" (pin power_in line (at 0 0 270) (length 0) hide (name "GND" ' + eff() + ') (number "1" ' + eff() + '))))']
PROT = {'+5V': {'U': 0, 'L': 90, 'D': 180, 'R': 270}, 'GND': {'D': 0, 'R': 90, 'U': 180, 'L': 270}}

def kicad_sheet(sh, root_uuid, sheet_uuid, path, pwr_counter, project='tennis'):
    syms = {}
    for it in sh.inst: syms[it['sym'].name] = it['sym']
    body = []
    def inst(libid, x, y, ang, ref, val, unit, pinnums, rp, vp, hide_ref=False, hide_val=False, fp='', inbom=True):
        pinu = ' '.join(f'(pin "{pn}" (uuid "{U()}"))' for pn in pinnums)
        body.append(f'(symbol (lib_id "Tennis:{libid}") (at {f(x)} {f(y)} {ang}) (unit {unit}) (exclude_from_sim no) (in_bom {"yes" if inbom else "no"}) '
                    f'(on_board yes) (dnp no) (uuid "{U()}") '
                    f'(property "Reference" "{ref}" (at {f(rp[0])} {f(rp[1])} 0) {eff(1.4, hide=hide_ref)}) '
                    f'(property "Value" "{val}" (at {f(vp[0])} {f(vp[1])} 0) {eff(1.25, hide=hide_val)}) '
                    f'(property "Footprint" "{fp}" (at {f(x)} {f(y)} 0) {eff(hide=True)}) (property "Datasheet" "" (at {f(x)} {f(y)} 0) {eff(hide=True)}) '
                    f'{pinu} (instances (project "{project}" (path "{path}" (reference "{ref}") (unit {unit})))))')
    for it in sh.inst:
        sym = it['sym']; keys = list(sym.units); ui = keys.index(it['unit']) + 1
        prims, pins = sym.units[it['unit']]
        ys = [p.y for p in pins]
        for q in prims:
            if q[0] == 'rect': ys += [q[2], q[4]]
            if q[0] in ('poly', 'line'): ys += [b for a, b in q[1]]
        rp = it['refpos'] or (0, min(ys) - 1.2); vp = it['valpos'] or (0, max(ys) + 2.4)
        inst(sym.name, it['x'], it['y'], 0, it['ref'], it['value'], ui, [str(p.num) for p in pins],
             (it['x'] + rp[0], it['y'] + rp[1]), (it['x'] + vp[0], it['y'] + vp[1]), hide_val=not it['show_val'], fp=it['fp'])
    for net, x, y, d in sh.powers:
        pwr_counter[0] += 1
        inst(net, x, y, PROT[net][d], f'#PWR{pwr_counter[0]:03d}', net, 1, ['1'], (x, y), (x, y), True, net == 'GND', inbom=False)
    for a, b in sh.wires: body.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid "{U()}"))')
    for a, b in sh.buses: body.append(f'(bus (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid "{U()}"))')
    for p in sh.all_junctions() | sh.junctions(sh.buses):
        body.append(f'(junction (at {f(p[0])} {f(p[1])}) (diameter 0) (color 0 0 0 0) (uuid "{U()}"))')
    for x, y, dx, dy in sh.entries:
        body.append(f'(bus_entry (at {f(x)} {f(y)}) (size {f(dx)} {f(dy)}) (stroke (width 0) (type default)) (uuid "{U()}"))')
    for name, x, y, side in sh.labels:
        body.append(f'(label "{name}" (at {f(x)} {f(y)} {0 if side == "R" else 180}) (fields_autoplaced yes) {eff(1.25, "left bottom" if side == "R" else "right bottom")} (uuid "{U()}"))')
    for name, x, y, d, shape in sh.glabels:
        body.append(f'(global_label "{name}" (shape {shape}) (at {f(x)} {f(y)} {0 if d == "R" else 180}) (fields_autoplaced yes) '
                    f'{eff(1.25, "left" if d == "R" else "right")} (uuid "{U()}") '
                    f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(x)} {f(y)} 0) {eff(1.0, hide=True)}))')
    for x, y in sh.ncs: body.append(f'(no_connect (at {f(x)} {f(y)}) (uuid "{U()}"))')
    for t, x, y, size, bold, colr in sh.texts:
        t2 = t.replace('"', "'").replace('\n', '\\n')
        body.append(f'(text "{t2}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left bottom)) (uuid "{U()}"))')
    libs = [lib_symbol(s) for s in syms.values()] + POWER_LIB
    return ('(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0") (uuid "' + sheet_uuid + f'") (paper "{sh.page}")\n'
            f'(title_block (title "{sh.title}") (date "2026-12-23") (rev "v21") (company "TTL-Tennis (AY-3-8500-Nachbau)"))\n'
            '(lib_symbols\n' + '\n'.join(libs) + '\n)\n' + '\n'.join(body) + '\n)\n')

def verify_sheet(sh, board_parts, ren=lambda n: n):
    """Prüft die Geometrie eines Blatts gegen die Bauteil-Netzliste. Liefert Fehlerliste."""
    R = lambda p: (round(p[0] * 100), round(p[1] * 100))
    par = {}
    def find(a):
        while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
        return a
    def uni(a, b): par[find(a)] = find(b)
    pts = []
    for it in sh.inst:
        prims, pins = it['sym'].units[it['unit']]
        for p in pins: pts.append((R((it['x'] + p.x, it['y'] + p.y)), ('pin', it['ref'], p.num)))
    for name, x, y, side in sh.labels: pts.append((R((x, y)), 'N:' + name))
    for name, x, y, d, shape in sh.glabels:
        if not name.startswith('{'): pts.append((R((x, y)), 'N:' + name))
    for net, x, y, d in sh.powers: pts.append((R((x, y)), 'N:' + net))
    allp = {p for p, _ in pts} | {R(q) for w in sh.wires for q in w}
    for p, t in pts: uni(p, t)
    for a, b in sh.wires:
        a, b = R(a), R(b); uni(a, b)
        for q in allp:
            if (a[0] == b[0] == q[0] and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])) or (a[1] == b[1] == q[1] and min(a[0], b[0]) <= q[0] <= max(a[0], b[0])):
                uni(q, a)
    nc = {R(p) for p in sh.ncs}
    bp = {p['ref']: p for p in board_parts}
    errs = []; groups = {}
    for p, t in pts:
        if t[0] != 'pin' if isinstance(t, tuple) else True: continue
    for k in list(par):
        if isinstance(k, str) and k.startswith('N:'): groups.setdefault(find(k), set()).add(k[2:])
    pinsby = {}
    for p, t in pts:
        if isinstance(t, tuple):
            ref, num = t[1], t[2]
            net = ren(bp[ref]['pins'].get(num, ''))
            g = find(t); names = groups.get(g, set())
            if len(names) > 1: errs.append(('mehrere Namen', ref, num, names))
            if p in nc:
                if net and sum(1 for q in board_parts for n in q['pins'].values() if ren(n) == net) > 1: errs.append(('NC aber benutzt', ref, num, net))
                continue
            if names and net not in names: errs.append(('falsches Netz', ref, num, net, names))
            pinsby.setdefault(g, []).append((ref, num, net))
    bynet = {}
    for g, lst in pinsby.items():
        for _, _, n in lst: bynet.setdefault(n, set()).add(g)
    for n, gs in bynet.items():
        if len(gs) > 1 and any(not groups.get(g) for g in gs) and n not in ('+5V', 'GND'):
            errs.append(('getrennt', n, [sorted(set((r, k) for r, k, _ in pinsby[g])) for g in gs]))
    for g, lst in pinsby.items():
        nets = {n for _, _, n in lst}
        if len(nets) > 1: errs.append(('Kurzschluss', lst))
        if len(lst) == 1 and not groups.get(g):
            ref, num, net = lst[0]
            errs.append(('offen', ref, num, net))
    return errs
