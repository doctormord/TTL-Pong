"""TTL-Tennis Gehäuse: Unterteil, Deckel, Schieber-Verlängerungen, Tastenkappen (manifold3d -> STL).
Koordinaten: Platine x 0..160 (links->rechts), y 0..155 (hinten->vorne), z nach oben. Platinenoberseite z = 10."""
import json, math, numpy as np
from manifold3d import Manifold as M, CrossSection as CS, OpType as OP
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
import trimesh

W, D = 160.0, 175.0                          # v20: Platine 20 mm tiefer als v17 (Effekte + Ton-Glitch hinten)
DY = D - 155.0                               # Frontteile wandern mit der Vorderkante
WALL, FLOOR, ROOF = 3.0, 2.4, 3.0
GAP = 1.0                                   # Luft Platine-Wand
X0, X1 = -GAP - WALL, W + GAP + WALL         # außen
Y0, Y1 = -5.0 - WALL, D + 0.5 + WALL         # hinten 5 mm: BNC-Gehäuse/DC-Buchse ragen über die Kante, vorne 0,5 mm
ZSPLIT = 8.4                                 # Trennfuge Unterteil/Deckel = Platinenunterseite
PCB_TOP = 10.0
ZTOP = 44.0                                  # Deckel oben (ohne Rippen)
DECK = 22.0                                  # abgesenktes Bedienfeld vorne
DECK_X0, DECK_X1, DECK_Y = 32.5, 127.5, 125.0 + DY  # Bedienfeld zwischen den DIN-Wangen
HOLES = [(3.5, 3.5), (156.5, 3.5), (3.5, D - 3.5), (156.5, D - 3.5)]
CH = 4.5                                     # senkrechte Kantenfase

def box(x0, y0, z0, x1, y1, z1): return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def cyl(x, y, z0, z1, r, n=48): return M.cylinder(z1 - z0, r, r, n).translate([x, y, z0])
def chbox(x0, y0, z0, x1, y1, z1, c=CH, top=0.0):
    """Quader mit 45°-Fasen an den senkrechten Kanten, optional oben umlaufend gefast."""
    pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    body = CS([pts]).extrude(z1 - z0 - top).translate([0, 0, z0])
    if top <= 0: return body
    t = top; c2 = c - t * (2 - 2 ** 0.5)          # echte 45°-Versatzfläche auch an den Ecken
    pts2 = [(x0 + t + c2, y0 + t), (x1 - t - c2, y0 + t), (x1 - t, y0 + t + c2), (x1 - t, y1 - t - c2), (x1 - t - c2, y1 - t), (x0 + t + c2, y1 - t), (x0 + t, y1 - t - c2), (x0 + t, y0 + t + c2)]
    a = CS([pts]).extrude(0.01).translate([0, 0, z1 - t - 0.01]); b = CS([pts2]).extrude(0.01).translate([0, 0, z1 - 0.01])
    return body + M.batch_hull([a, b])
def text2d(s, size, weight='bold'):
    tp = TextPath((0, 0), s, size=size, prop=FontProperties(family='DejaVu Sans', weight=weight))
    polys = [p[:-1] for p in tp.to_polygons() if len(p) > 3]
    cs = CS.even_odd(polys) if callable(getattr(CS, 'even_odd', None)) else CS(polys)
    bx0, by0, bx1, by1 = cs.bounds()
    return cs.translate([-(bx0 + bx1) / 2, -(by0 + by1) / 2]), bx1 - bx0
def text_front(s, x, z, size, depth=0.7):
    """Text in die Vorderwand (Fläche y = Y1), lesbar von vorne."""
    cs, w = text2d(s, size)
    m = cs.extrude(depth + 0.2)                     # in z extrudiert
    m = m.rotate([90, 0, 0])                        # (u,v,d) -> (u, -d, v): Extrusion zeigt nach -y
    return m.translate([x, Y1 + 0.2, z])
def text_top(s, x, y, z, size, depth=0.8):
    # Modell-y zeigt nach vorne; Schriftoberkante zeigt nach hinten (-y)
    cs, w = text2d(s, size)
    return cs.scale([1, -1]).extrude(depth + 0.2).translate([x, y, z - depth])

# ---------------- Lage der Bedienelemente / Buchsen (aus dem Platinenlayout) ----------------
SLIDERS = [(37.56, 149.6 + DY, 'SPEED'), (48.99, 149.6 + DY, 'ANGLE'), (60.42, 149.6 + DY, 'AUTO'), (73.12, 149.6 + DY, 'SIZE')]
BUTTONS = [(86.0, 149.95 + DY, 'SERVE'), (99.0, 149.95 + DY, 'RESET')]
TRIM = (111.12, 150.25 + DY, 'SPIN')                # Rotor des 3386P sitzt 0,88 mm neben der Gehäusemitte
LED = (122.99, PCB_TOP + 3.0, 'POWER')
DIN = [(18.5, 'LEFT'), (141.5, 'RIGHT')]; DIN_Z = PCB_TOP + 9.5
REAR = [(15.88, 13.4, PCB_TOP + 7.3, 'VIDEO'), (32.9, 8.5, PCB_TOP + 3.0, 'AUDIO'), (51.05, 12.5, PCB_TOP + 6.5, '5V DC')]

def slot_open_bottom(x, w, zc, y0, y1):
    """Senkrechter Schlitz, unten offen (Deckel lässt sich über die Buchse stülpen), oben rund."""
    return box(x - w / 2, y0, ZSPLIT - 1, x + w / 2, y1, zc) + M.cylinder(y1 - y0, w / 2, w / 2, 48).rotate([-90, 0, 0]).translate([x, y0, zc])
def _xprism(prof, L):
    """2D-Profil (u=y, v=z) entlang +x extrudieren, x 0..L."""
    m = prof.extrude(L)                      # (u, v, w)
    return m.warp(lambda p: (p[2], p[0], p[1])) if False else M.batch_hull([]) if False else _remap(m, lambda p: (p[2], p[0], p[1]))
def _yprism(prof, L):
    """2D-Profil (u=x, v=z) entlang +y extrudieren, y 0..L."""
    return _remap(prof.extrude(L), lambda p: (p[0], p[2], p[1]))
def _remap(m, f):
    mesh = m.to_mesh(); v = np.asarray(mesh.vert_properties)[:, :3].copy(); t = np.asarray(mesh.tri_verts).copy()
    v2 = np.array([f(p) for p in v], dtype=np.float32)
    # Achstausch (u,v,w)->(w,u,v) ist eine gerade Permutation -> Umlaufsinn bleibt; (u,w,v) ist ungerade -> umdrehen
    a = np.array([f(np.array([1., 0, 0])), f(np.array([0, 1., 0])), f(np.array([0, 0, 1.]))])
    if np.linalg.det(a) < 0: t = t[:, ::-1].copy()
    import manifold3d
    return M(manifold3d.Mesh(vert_properties=v2, tri_verts=t.astype(np.uint32)))
def teardrop_y(x, z, r, y0, y1):
    """Runde Bohrung entlang y, Spitze nach -z (Deckel wird kopfüber gedruckt -> Spitze zeigt beim Druck nach oben)."""
    c = M.cylinder(y1 - y0, r, r, 64).rotate([-90, 0, 0])
    tip = M.cylinder(y1 - y0, 0.01, 0.01, 4).rotate([-90, 0, 0]).translate([0, 0, -r * 1.414])
    return (M.batch_hull([c, tip]) ^ box(-r - 1, -1, -r * 1.12, r + 1, y1 - y0 + 1, r + 1)).translate([x, y0, z])   # Spitze gekappt (kurze Brücke)

PLATE_T, GROOVE = 2.4, 2.0
def groove_solid(g, ztop):
    """Nut/Zunge für die Blende an 3 Seiten, Unterseite 45° (Deckel kopfüber stützfrei druckbar).
    g = Spiel (0 = Nut im Deckel, >0 = Zunge der Blende)."""
    zb, d = DECK - PLATE_T + g, GROOVE - g
    parts = []
    # links / rechts (laufen vorne raus -> Blende wird von vorne eingeschoben)
    for xe, sg in ((DECK_X0, -1), (DECK_X1, 1)):
        a = box(min(xe, xe - sg), DECK_Y - d, zb, max(xe, xe - sg), Y1 + 1, ztop)
        b = box(min(xe + sg * d, xe + sg * (d - 0.01)), DECK_Y - d, zb + d, max(xe + sg * d, xe + sg * (d - 0.01)), Y1 + 1, ztop)
        parts.append(M.batch_hull([a, b]))
    a = box(DECK_X0 - d, DECK_Y, zb, DECK_X1 + d, DECK_Y + 1, ztop)
    b = box(DECK_X0 - d, DECK_Y - d, zb + d, DECK_X1 + d, DECK_Y - d + 0.01, ztop)
    parts.append(M.batch_hull([a, b]))
    return M.batch_boolean(parts, OP.Add)
WALL_BOT = 18.2                                   # Unterkante Wangen/Stufenwand (über den Bauteilen)
def lid():
    outer = chbox(X0, Y0, ZSPLIT, X1, Y1, ZTOP, top=3.0)
    shell = outer - chbox(X0 + WALL, Y0 + WALL, ZSPLIT - 1, X1 - WALL, Y1 - WALL, ZTOP - ROOF, c=1.2)
    shell = shell - box(DECK_X0, DECK_Y, ZSPLIT - 1, DECK_X1, Y1 + 5, ZTOP + 10)          # Öffnung für die Bedienblende
    walls = (box(DECK_X0 - WALL, DECK_Y - WALL, WALL_BOT, DECK_X0, Y1, ZTOP) + box(DECK_X1, DECK_Y - WALL, WALL_BOT, DECK_X1 + WALL, Y1, ZTOP)
             + box(DECK_X0 - WALL, DECK_Y - WALL, WALL_BOT, DECK_X1 + WALL, DECK_Y, ZTOP))
    shell = shell + (walls ^ outer)
    # 45°-Fase an der Stufenkante und den Wangen-Innenkanten
    for a, b in (((DECK_X0, DECK_Y), (DECK_X1, DECK_Y)),):
        pass
    fz = 3.0
    shell = shell - M.batch_hull([box(DECK_X0, DECK_Y - 0.01, ZTOP + 1, DECK_X1, DECK_Y, ZTOP + 1.01), box(DECK_X0, DECK_Y - fz - 1, ZTOP + 0.99, DECK_X1, DECK_Y, ZTOP + 1),
                                  box(DECK_X0, DECK_Y - 0.01, ZTOP - fz, DECK_X1, DECK_Y, ZTOP - fz + 0.01)])
    for xe, sg in ((DECK_X0, -1), (DECK_X1, 1)):
        xa = xe + sg * (fz + 1)
        shell = shell - M.batch_hull([box(min(xe, xa), DECK_Y - fz - 1, ZTOP + 0.99, max(xe, xa), Y1 + 1, ZTOP + 1),
                                      box(xe - 0.005, DECK_Y - fz - 1, ZTOP - fz, xe + 0.005, Y1 + 1, ZTOP - fz + 0.01)])
    # Nut für die Blende (3 Seiten), vorne offen -> Blende wird von vorne eingeschoben
    shell = shell - groove_solid(0.0, DECK)
    # Dach: ein paar Zierstreifen als V-Rillen (45°-Flanken -> kopfüber ohne Brücke). Keine Lüftung nötig (~3-4 W, ca. +8 K geschlossen).
    zs = [M.batch_hull([box(14.0, y, ZTOP + 0.5, W - 14.0, y + 4.0, ZTOP + 1), box(14.0, y + 1.99, ZTOP - 1.5, W - 14.0, y + 2.01, ZTOP)])
          for y in np.arange(18.0, 84.0 + DY, 9.0)]
    shell = shell - M.batch_boolean(zs, OP.Add)
    # Schraubtürme auf die Platinenlöcher, M3-Einschmelzmutter von unten
    for hx, hy in HOLES:
        wx = X0 + 1 if hx < W / 2 else X1 - 1; wy = Y0 + 1 if hy < D / 2 else Y1 - 1
        tw = cyl(hx, hy, PCB_TOP + 0.1, ZTOP - 0.5, 3.8) + box(min(hx, wx), hy - 1.6, PCB_TOP + 0.1, max(hx, wx), hy + 1.6, ZTOP - 0.5) \
             + box(hx - 1.6, min(hy, wy), PCB_TOP + 0.1, hx + 1.6, max(hy, wy), ZTOP - 0.5)          # Stege zur Außenwand: Turm voll angebunden
        shell = shell + (tw ^ outer) - cyl(hx, hy, PCB_TOP, PCB_TOP + 6.0, 2.0)
    # Vorderwand: DIN (Tropfenform), LED liegt in der Blende
    for x, _ in DIN: shell = shell - teardrop_y(x, DIN_Z, 8.5, Y1 - WALL - 1, Y1 + 1)
    for x, w, zc, _ in REAR: shell = shell - slot_open_bottom(x, w, zc, Y0 - 1, Y0 + WALL + 2)
    labs = [text_front(s, x, 34.0, 3.4) for x, s in DIN]
    labs.append(text_top('TTL  TENNIS', W / 2, 104.0 + DY, ZTOP, 10.0))
    labs.append(text_top('VIDEO GAME  ·  74LS', W / 2, 114.0 + DY, ZTOP, 3.6))
    for x, w, zc, s in REAR:
        cs, _ = text2d(s, 2.6)
        labs.append(cs.extrude(0.9).rotate([90, 0, 0]).rotate([0, 0, 180]).translate([x, Y0 - 0.2, zc + w / 2 + 2.2]))
    return shell - M.batch_boolean(labs, OP.Add)

def deck_plate():
    """Bedienblende: Deckplatte + Frontschürze, kopfüber (Sichtseite aufs Bett) gedruckt."""
    g = 0.25
    top = (box(DECK_X0 + g, DECK_Y + g, DECK - PLATE_T + 0.1, DECK_X1 - g, Y1, DECK - 0.05)
           + (groove_solid(g, DECK - 0.05) ^ box(-10, -10, 0, W + 10, Y1, DECK)))
    apron = box(DECK_X0 + g, Y1 - WALL, ZSPLIT + 0.1, DECK_X1 - g, Y1, DECK - 0.05)
    p = top + apron
    # Wangen-Nut reicht vorne bis zur Front: dort nur innerhalb der Öffnung Schürze, außerhalb Plattenzunge
    p = p - box(DECK_X0 - GROOVE - 1, Y1 - WALL, ZSPLIT, DECK_X0 + g, Y1 + 1, DECK - PLATE_T + 0.1) - box(DECK_X1 - g, Y1 - WALL, ZSPLIT, DECK_X1 + GROOVE + 1, Y1 + 1, DECK - PLATE_T + 0.1)
    # Versteifungsrippen unter der Platte (zwischen den Bauteilen, max. 1,6 mm hoch)
    for x, y, _ in SLIDERS: p = p - box(x - 3.3, y - 1.9, 0, x + 3.3, y + 1.9, DECK + 1)
    for x, y, _ in BUTTONS: p = p - cyl(x, y, 0, DECK + 1, 4.6)
    p = p - cyl(TRIM[0], TRIM[1], 0, DECK + 1, 2.3) - M.cylinder(1.6, 2.3, 3.9, 48).translate([TRIM[0], TRIM[1], DECK - 1.6 + 0.001])
    p = p - slot_open_bottom(LED[0], 5.4, LED[1], Y1 - WALL - 1, Y1 + 1)
    labs = []
    for x, y, s in SLIDERS + BUTTONS + [TRIM]: labs.append(text_top(s, x, y - 6.0, DECK, 2.5, 0.6))
    labs.append(text_top('POWER', LED[0], 143.6 + DY, DECK, 2.5, 0.6))
    # Schiebeschalter-Stellungsmarken
    for x, y, _ in SLIDERS:
        labs += [box(x - 4.6, y - 0.4, DECK - 0.6, x - 4.1, y + 0.4, DECK + 1), cyl(x + 4.35, y, DECK - 0.6, DECK + 1, 0.45, 16)]
    return p - M.batch_boolean(labs, OP.Add)

def base():
    b = chbox(X0, Y0, 0.0, X1, Y1, ZSPLIT)
    b = b - chbox(X0 + WALL, Y0 + WALL, FLOOR, X1 - WALL, Y1 - WALL, ZSPLIT + 1, c=1.2)
    for hx, hy in HOLES:   # Abstandsbolzen, M3-Senkung von unten
        wx = X0 + 1 if hx < W / 2 else X1 - 1; wy = Y0 + 1 if hy < D / 2 else Y1 - 1
        b = b + ((cyl(hx, hy, FLOOR - 0.1, ZSPLIT, 3.8) + box(min(hx, wx), hy - 1.6, FLOOR - 0.1, max(hx, wx), hy + 1.6, ZSPLIT)
                  + box(hx - 1.6, min(hy, wy), FLOOR - 0.1, hx + 1.6, max(hy, wy), ZSPLIT)) ^ chbox(X0, Y0, 0.0, X1, Y1, ZSPLIT))
        b = b - cyl(hx, hy, -1, ZSPLIT + 1, 1.7) - cyl(hx, hy, -1, 3.0, 3.1)
    sl = []   # Boden geschlossen (Teppich/Staub) - Zuluft kommt über die Seitenlamellen
    # Mulden für Gummifüße (z. B. 3M Bumpon SJ5076, Ø12,7 x 5,8 mm)
    for fx, fy in ((X0 + 16, Y0 + 16), (X1 - 16, Y0 + 16), (X0 + 16, Y1 - 16), (X1 - 16, Y1 - 16)):
        sl.append(cyl(fx, fy, -1, 0.6, 6.8))
    return b - M.batch_boolean(sl, OP.Add)

def slider_cap():
    """Aufsteckkappe für den Hebel des CK OS102011 (Hebel ca. 2,0 x 1,0 mm, Oberkante ~PCB+5,6) - von oben durch den Schlitz aufstecken."""
    lever_top = PCB_TOP + 5.6
    stem = box(-1.6, -1.25, lever_top - 1.8, 1.6, 1.25, DECK + 0.8)
    sock = box(-1.1, -0.6, lever_top - 1.9, 1.1, 0.6, lever_top + 0.05)
    knob = chbox(-3.6, -2.4, DECK + 0.8, 3.6, 2.4, DECK + 5.0, c=0.8, top=0.8)
    grip = M.batch_boolean([box(-2.9 + i * 1.4, -2.5, DECK + 4.3, -2.4 + i * 1.4, 2.5, DECK + 5.1) for i in range(5)], OP.Add)
    return stem - sock + knob - grip
def button_cap():
    """Kappe für 6x6-Taster (Stößel Ø3,5, Oberkante ~PCB+5,2) - von oben durch die Bohrung aufstecken."""
    top = PCB_TOP + 5.2
    body = cyl(0, 0, top - 1.4, DECK + 3.0, 4.0, 64) - cyl(0, 0, top - 1.5, top, 1.85, 32)
    body = body - (cyl(0, 0, DECK + 2.4, DECK + 3.1, 5, 64) - cyl(0, 0, DECK + 2.0, DECK + 3.1, 3.4, 64))   # Fase/Kragen oben
    return body

# ---------------- Handregler (Paddle) ----------------
PW, PD, PH = 62.0, 92.0, 36.0          # Breite x, Tiefe y (vorne = +y), Höhe z
PWALL, PPLATE = 2.8, 3.0
P_POT = (PW / 2, 40.0)                 # Poti-Achse (Alpha 16 mm, Gewinde M7, Achse 6 mm D)
P_BOSS = [(8.0, 8.0), (PW - 8.0, 8.0), (8.0, PD - 8.0), (PW - 8.0, PD - 8.0)]
def paddle_shell():
    """Oberschale, kopfüber gedruckt (Deckfläche aufs Bett)."""
    o = chbox(0, 0, 0, PW, PD, PH, c=6.0, top=4.0)
    sh = o - chbox(PWALL, PWALL, -1, PW - PWALL, PD - PWALL, PH - PWALL, c=6.0 - PWALL * 0.6)
    for bx, by in P_BOSS:      # Schraubdome, an die Wand angebunden, Einschmelzmutter M3 von unten
        wx = 0 if bx < PW / 2 else PW; wy = 0 if by < PD / 2 else PD
        d = cyl(bx, by, PPLATE, PH - 1, 4.0) + box(min(bx, wx), by - 1.5, PPLATE, max(bx, wx), by + 1.5, PH - 1) + box(bx - 1.5, min(by, wy), PPLATE, bx + 1.5, max(by, wy), PH - 1)
        sh = sh + (d ^ o) - cyl(bx, by, PPLATE - 1, PPLATE + 6, 2.0)
    sh = sh - cyl(P_POT[0], P_POT[1], PH - PWALL - 1, PH + 1, 3.7)                    # Poti M7
    sh = sh - box(P_POT[0] + 7.8 - 1.1, P_POT[1] - 1.6, PH - PWALL - 1, P_POT[0] + 7.8 + 1.1, P_POT[1] + 1.6, PH - 1.2)   # Verdrehsicherung (Sackloch)
    sh = sh - teardrop_y(PW / 2, 18.0, 6.1, PD - PWALL - 1, PD + 1)                    # Taster Ø12
    sh = sh - teardrop_y(PW / 2, 11.0, 3.25, -1, PWALL + 1)                             # Kabel Ø6,5
    grooves = []                                                                        # Griffrillen seitlich (V, 45°)
    for z in (9.0, 14.0, 19.0, 24.0):
        for x0_, sg in ((0.0, 1), (PW, -1)):
            grooves.append(M.batch_hull([box(min(x0_ - sg, x0_), 14.0, z - 1.5, max(x0_ - sg, x0_), PD - 14.0, z + 1.5),
                                         box(min(x0_ + sg * 1.2, x0_ + sg * 1.21), 14.0, z - 0.01, max(x0_ + sg * 1.2, x0_ + sg * 1.21), PD - 14.0, z + 0.01)]))
    sh = sh - M.batch_boolean(grooves, OP.Add)
    sh = sh - text_top('TTL', PW / 2, 76.0, PH, 7.0, 0.7)
    return sh
def paddle_plate():
    g = 0.25
    p = chbox(PWALL + g, PWALL + g, 0, PW - PWALL - g, PD - PWALL - g, PPLATE, c=6.0 - PWALL * 0.6)
    for bx, by in P_BOSS: p = p - cyl(bx, by, -1, PPLATE + 1, 1.7) - cyl(bx, by, -1, 1.6, 3.1)
    for dx in (-7.0, 7.0): p = p - box(PW / 2 + dx - 2.4, 9.0, -1, PW / 2 + dx + 2.4, 11.0, PPLATE + 1)   # Kabelbinder-Zugentlastung
    return p
def paddle_knob():
    """Drehknopf Ø40, Riffel, Zeigerkerbe; Oberseite aufs Bett. Bohrung für 6-mm-D-Achse."""
    H = 18.0
    k = M.batch_hull([cyl(0, 0, 0, 0.01, 21.0, 96), cyl(0, 0, 3.0, H - 2.0, 20.0, 96), cyl(0, 0, H - 0.01, H, 18.0, 96)])
    k = k - M.batch_boolean([cyl(20.6 * math.cos(a), 20.6 * math.sin(a), -1, H + 1, 1.3, 16) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)], OP.Add)
    k = k - box(-0.8, 6.0, H - 0.8, 0.8, 17.0, H + 1)                                   # Zeiger
    shaft = cyl(0, 0, -1, 13.0, 3.1, 32) ^ box(-4, -4, -1, 4, 1.6, 13.0)                # D-Achse: Fläche bei 1,5 mm (4,5 mm Maß)
    k = k - shaft - cyl(0, 0, -1, 2.0, 7.0, 48)                                          # Platz für Mutter/Gewinde
    return k

def save(m, fn):
    m = m.mirror([0, 1, 0])          # Platinenkoordinaten (y nach vorne) -> reale, rechtshändige Geometrie
    me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; f = np.asarray(me.tri_verts)
    trimesh.Trimesh(v, f, process=False).export(fn); return m

def to_print(m, flip):
    if flip: m = m.rotate([180, 0, 0])
    x0, y0, z0, x1, y1, z1 = m.bounding_box()
    return m.translate([-(x0 + x1) / 2, -(y0 + y1) / 2, -z0])

if __name__ == '__main__':
    import os
    out = '/home/claude/ttl/case/'; os.makedirs(out, exist_ok=True)
    L, B, P, SC, BC = lid(), base(), deck_plate(), slider_cap(), button_cap()
    asm = {'deckel': L, 'unterteil': B, 'blende': P,
           'schieber': M.batch_boolean([SC.translate([x, y, 0]) for x, y, _ in SLIDERS], OP.Add),
           'tasten': M.batch_boolean([BC.translate([x, y, 0]) for x, y, _ in BUTTONS], OP.Add)}
    PS, PP, PK = paddle_shell(), paddle_plate(), paddle_knob()
    prints = {'deckel': (L, True), 'unterteil': (B, False), 'bedienblende': (P, True),
              'schieberkappe_4x': (SC, True), 'tastenkappe_2x': (BC, True),
              'paddle_schale_2x': (PS, True), 'paddle_boden_2x': (PP, False), 'paddle_knopf_2x': (PK, True)}
    for k, (m, fl) in prints.items():
        mm = save(to_print(m, fl), out + f'tennis_{k}.stl')
        x0, y0, z0, x1, y1, z1 = mm.bounding_box()
        print(f'{k:18s} {x1 - x0:6.1f} x {y1 - y0:6.1f} x {z1 - z0:5.1f} mm  {m.volume() / 1000:6.1f} cm³  Genus {m.genus()}')
    meshes = {}
    for k, m in asm.items():
        me = m.to_mesh(); meshes[k] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.int32))
    np.save('/tmp/v15/case_meshes.npy', meshes, allow_pickle=True)
    pm = {}
    for k, m in (('schale', PS), ('boden', PP), ('knopf', PK)):
        me = m.to_mesh(); pm[k] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.int32))
    np.save('/tmp/v15/paddle_meshes.npy', pm, allow_pickle=True)
