"""Bestückung: ordnet jede Funktion der Netzliste einem echten Gehäuse und Pin zu (DIP-Pinbelegungen).
Liefert Liste von Bauteilen: dict(ref, part, pins={pin: net}, group, value, fp)."""
import importlib, collections

Q4 = [((1, 2), 3), ((4, 5), 6), ((9, 10), 8), ((12, 13), 11)]          # 00/32/86/136
GATEPKG = {
    'NAND2': ('74LS00', Q4), 'OR2': ('74HCT32', Q4), 'XOR': ('74LS136', Q4),
    'NOR2': ('74LS02', [((2, 3), 1), ((5, 6), 4), ((8, 9), 10), ((11, 12), 13)]),
    'NAND3': ('74LS10', [((1, 2, 13), 12), ((3, 4, 5), 6), ((9, 10, 11), 8)]),
    'NAND4': ('74LS20', [((1, 2, 4, 5), 6), ((9, 10, 12, 13), 8)]),
    'NAND8': ('74LS30', [((1, 2, 3, 4, 5, 6, 11, 12), 8)]),
    'NOR5': ('74LS260', [((1, 2, 3, 12, 13), 5), ((4, 8, 9, 10, 11), 6)]),
    'AOI': ('74LS51', [(((1, 13, 12), (9, 10, 11)), 8), (((2, 3), (4, 5)), 6)]),
    'INV': ('74LS04', [((1,), 2), ((3,), 4), ((5,), 6), ((9,), 8), ((11,), 10), ((13,), 12)]),
    'SCHMITT': ('74HCT14', [((1,), 2), ((3,), 4), ((5,), 6), ((9,), 8), ((11,), 10), ((13,), 12)]),
}
PWR14 = {14: '+5V', 7: 'GND'}
# Wohin darf eine Funktion ausweichen (breiteres Gatter gleicher Art), unbenutzte Eingänge: NAND->+5V, NOR->GND
HOST = {'NAND2': ['NAND2', 'NAND3', 'NAND4'], 'NAND3': ['NAND3', 'NAND4'], 'NAND4': ['NAND4'], 'NAND8': ['NAND8'],
        'NOR2': ['NOR2', 'NOR5'], 'NOR3': ['NOR5'], 'NOR5': ['NOR5'], 'OR2': ['OR2'], 'XOR': ['XOR'], 'AOI': ['AOI'],
        'SCHMITT': ['SCHMITT']}
FILL = {'NAND': '+5V', 'NOR': 'GND', 'AOI': '+5V'}

MSIPIN = {
 'C393': ('74LS393', 14, {'A': {'CLK': 1, 'CLR': 2, 'Q0': 3, 'Q1': 4, 'Q2': 5, 'Q3': 6},
                          'B': {'CLK': 13, 'CLR': 12, 'Q0': 11, 'Q1': 10, 'Q2': 9, 'Q3': 8}}),
 'C161': ('74LS161', 16, {None: {'CLRn': 1, 'CLK': 2, 'D0': 3, 'D1': 4, 'D2': 5, 'D3': 6, 'ENP': 7, 'LOADn': 9,
                                 'ENT': 10, 'Q3': 11, 'Q2': 12, 'Q1': 13, 'Q0': 14, 'RCO': 15}}),
 'D74': ('74LS74', 14, {'A': {'CLRn': 1, 'D': 2, 'CLK': 3, 'PREn': 4, 'Q': 5, 'Qn': 6},
                        'B': {'Qn': 8, 'Q': 9, 'PREn': 10, 'CLK': 11, 'D': 12, 'CLRn': 13}}),
 'JK107': ('74LS107', 14, {'A': {'J': 1, 'Qn': 2, 'Q': 3, 'K': 4, 'CLK': 12, 'CLRn': 13},
                           'B': {'Q': 5, 'Qn': 6, 'J': 8, 'CLK': 9, 'CLRn': 10, 'K': 11}}),
 'SR279': ('74LS279', 16, {'A': {'Rn': 1, 'S': (2, 3), 'Q': 4}, 'B': {'Rn': 5, 'S': (6,), 'Q': 7},
                           'C': {'Q': 9, 'S': (10, 11), 'Rn': 12}, 'D': {'Q': 13, 'S': (14,), 'Rn': 15}}),
 'DEC154': ('74LS154', 24, {None: dict({f'Y{i}n': (i + 1 if i < 11 else i + 2) for i in range(16)},
                                      G1n=18, G2n=19, D=20, C=21, B=22, A=23)}),
 'DEC138': ('74LS138', 16, {None: dict({f'Y{i}n': (15 - i if i < 7 else 7) for i in range(8)}, A=1, B=2, C=3, G2An=4, G2Bn=5, G1=6)}),
 'DEC42': ('74LS42', 16, {None: dict({f'Y{i}n': (i + 1 if i < 7 else i + 2) for i in range(10)}, D=12, C=13, B=14, A=15)}),
 'C4026': ('CD4026', 16, {None: {'CLK': 1, 'CI': 2, 'DEI': 3, 'CO': 5, 'f': 6, 'g': 7, 'd': 9, 'a': 10, 'e': 11,
                                 'b': 12, 'c': 13, 'RST': 15}}),
 'MUX4051': ('74HC4051', 16, {None: {'D4': 1, 'D6': 2, 'Y': 3, 'D7': 4, 'D5': 5, 'En': 6, 'C': 9, 'B': 10, 'A': 11,
                                    'D3': 12, 'D0': 13, 'D1': 14, 'D2': 15}}),
 'MUX4067': ('74HC4067', 24, {None: dict({f'D{i}': (9 - i if i < 8 else 31 - i) for i in range(16)},
                                       Y=1, A=10, B=11, C=14, D=13, En=15)}),
}
PWR = {14: {14: '+5V', 7: 'GND'}, 16: {16: '+5V', 8: 'GND'}, 24: {24: '+5V', 12: 'GND'}}
NC = {'74LS20': [3, 11], 'CD4026': [4, 14], '74LS154': [], '74LS42': []}

def assign(modname='design_v13'):
    nl = importlib.import_module(modname).design()
    parts, funcs = [], collections.defaultdict(list)
    msi = collections.OrderedDict()
    for typ, ref, unit, pins, par in nl.insts:
        if ref == 'X': continue                      # nur Simulation (Jumper als Mux, ideale Quellen)
        if typ in MSIPIN: msi.setdefault((typ, ref), []).append((unit, pins))
        elif ref == 'G': funcs[typ].append(pins)
    n = [0]
    def newref(): n[0] += 1; return f'U{n[0]}'
    groups = {'C393': 'Zeitbasis/Schläger', 'DEC154': 'Zeitbasis', 'DEC138': 'Zeitbasis', 'DEC42': 'Zeitbasis', 'C161': 'Ball',
              'D74': 'Richtung/Punkte', 'JK107': 'Richtung', 'SR279': 'Aufschlag/Ton', 'C4026': 'Punkte', 'MUX4067': 'Punkte', 'MUX4051': 'Punkte'}
    for (typ, oref), units in msi.items():
        part, np, umap = MSIPIN[typ]
        p = dict(PWR[np]); used = set(p)
        for unit, pins in units:
            m = umap.get(unit if unit in umap else None)
            for k, net in pins.items():
                if k not in m: continue
                pn = m[k]
                if isinstance(pn, tuple):
                    for a, b in zip(pn, net): p[a] = b
                    if len(net) < len(pn): p[pn[1]] = '+5V'
                else: p[pn] = net
        if typ == 'JK107' and len(units) == 1:                       # freie Hälfte: Eingänge fest
            for k, pn in umap['A' if units[0][0] == 'B' else 'B'].items():
                p[pn] = {'J': 'GND', 'K': 'GND', 'CLK': 'GND', 'CLRn': 'GND'}.get(k, '')
        if typ == 'C4026': p[2] = p.get(2, 'GND')
        if typ == 'MUX4051': p[7] = 'GND'
        parts.append(dict(ref=newref(), part=part, pins=p, group=groups.get(typ, ''), orig=oref))
    # Gatter packen
    slots = []          # (part, ref, unitindex, kind)
    pk = {}
    def take(kind):
        for s in slots:
            if s['free'] and s['kind'] in HOST[kind]:
                s['free'] = False; return s
        part, units = GATEPKG[kind if kind != 'NOR3' else 'NOR5']
        r = newref(); pk[r] = dict(ref=r, part=part, pins=dict(PWR14), group='Gatter')
        for i, u in enumerate(units):
            slots.append(dict(ref=r, u=u, kind=kind if kind != 'NOR3' else 'NOR5', free=True))
        return take(kind)
    order = ['NAND8', 'NOR5', 'NOR3', 'AOI', 'NAND4', 'NAND3', 'NAND2', 'NOR2', 'OR2', 'XOR', 'SCHMITT']
    for kind in order:
        for pins in funcs.get(kind, []):
            s = take(kind); ins, out = s['u']; P = pk[s['ref']]['pins']
            if kind == 'AOI':
                fill = '+5V'
                for grp, pn in zip(pins['G'], ins):
                    for i, x in enumerate(pn): P[x] = grp[i] if i < len(grp) else fill
            else:
                fill = 'GND' if s['kind'].startswith('NOR') else '+5V'
                for i, x in enumerate(ins): P[x] = pins['I'][i] if i < len(pins['I']) else fill
                if kind == 'SCHMITT': P[ins[0]] = 'RC_' + pins['I'][0][-1]; P[out] = pins['I'][0]; continue
            P[out] = pins['Y']
    for pins in funcs.get('INV', []):                                  # Inverter in Restplätze
        s = next((s for s in slots if s['free']), None)
        if s is None:
            take('SCHMITT' if False else 'NAND2') if False else None
            part, units = GATEPKG['INV']; r = newref(); pk[r] = dict(ref=r, part=part, pins=dict(PWR14), group='Gatter')
            for u in units: slots.append(dict(ref=r, u=u, kind='INV', free=True))
            s = next(s for s in slots if s['free'])
        s['free'] = False; ins, out = s['u']; P = pk[s['ref']]['pins']
        if s['kind'] == 'XOR': P[ins[0]] = pins['I'][0]; P[ins[1]] = '+5V'
        elif s['kind'] == 'AOI':
            for pn in ins:
                for i, x in enumerate(pn): P[x] = pins['I'][0] if i == 0 else '+5V'
            for pn in ins[1:]: P[pn[0]] = 'GND'
        else:
            for x in ins: P[x] = pins['I'][0]
        P[out] = pins['Y']
    for s in slots:                                                    # unbenutzte Gatter: Eingänge fest
        if s['free']:
            ins, out = s['u']; P = pk[s['ref']]['pins']
            flat = [x for g in ins for x in (g if isinstance(g, tuple) else (g,))]
            for x in flat: P[x] = 'GND'
    parts += list(pk.values())
    return parts, nl

if __name__ == '__main__':
    parts, nl = assign()
    c = collections.Counter(p['part'] for p in parts)
    print(len(parts), dict(c))
    # Kontrolle: jede Netzlisten-Verbindung kommt vor
    nets = collections.Counter(n for p in parts for n in p['pins'].values())
    print('Netze', len(nets))
