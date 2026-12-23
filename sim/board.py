"""Vollständige Bauteilliste (ICs aus assign.py + Analogteil, Bedienung, Stromversorgung) mit Netzen je Pin."""
from assign import assign, GATEPKG, MSIPIN

REN = {'VCC': '+5V', 'XQS': 'XQ', 'BTN_RESET': 'RST'}
FP = {14: 'Package_DIP:DIP-14_W7.62mm_Socket', 16: 'Package_DIP:DIP-16_W7.62mm_Socket', 24: 'Package_DIP:DIP-24_W15.24mm_Socket'}

def pinnames(part, n):
    names = {}
    for k, (pp, units) in GATEPKG.items():
        if pp == part:
            for u, (ins, out) in enumerate(units, 1):
                flat = [x for g in ins for x in (g if isinstance(g, tuple) else (g,))]
                for i, x in enumerate(flat): names[x] = f'{u}{chr(65 + i)}'
                names[out] = f'{u}Y'
    for typ, (pp, np, umap) in MSIPIN.items():
        if pp == part:
            for u, m in umap.items():
                for k, x in m.items():
                    for i, y in enumerate(x if isinstance(x, tuple) else (x,)):
                        names[y] = (u or '') + k + (str(i + 1) if isinstance(x, tuple) else '')
    if part == 'LM339':
        names.update({1: 'OUT2', 2: 'OUT1', 4: 'IN1-', 5: 'IN1+', 6: 'IN2-', 7: 'IN2+', 8: 'IN3-', 9: 'IN3+',
                      10: 'IN4-', 11: 'IN4+', 13: 'OUT4', 14: 'OUT3'})
    vcc, gnd = {14: (14, 7), 16: (16, 8), 24: (24, 12)}[n]
    if part == 'LM339': vcc, gnd = 3, 12
    names[vcc] = 'VCC'; names[gnd] = 'GND'
    return names

def board(mod='design_v19'):
    parts, nl = assign(mod)
    out = []
    for p in parts:
        n = max(p['pins']) if max(p['pins']) > 16 else (16 if max(p['pins']) > 14 else 14)
        if p['part'] in ('74LS154', '74HC4067'): n = 24
        pins = {k: REN.get(v, v) for k, v in p['pins'].items()}
        out.append(dict(ref=p['ref'], value=p['part'], fp=FP[n], npins=n, pins=pins,
                        names=pinnames(p['part'], n), kind='ic', group=p['group']))
    nr = len(out)
    out.append(dict(ref=f'U{nr + 1}', value='LM339', fp=FP[14], npins=14, kind='ic', group='Anschnibbeln',
                    names=pinnames('LM339', 14),
                    pins={3: '+5V', 12: 'GND', 5: 'TH_LU', 4: 'HP_L', 2: 'XQ', 7: 'HP_L', 6: 'TH_LD', 1: 'XQ',
                          9: 'TH_RU', 8: 'HP_R', 14: 'XQ', 11: 'HP_R', 10: 'TH_RD', 13: 'XQ'}))
    cnt = {'R': 0, 'C': 0, 'D': 0, 'RV': 0, 'SW': 0, 'J': 0, 'Q': 0, 'X': 0, 'S': 0, 'JP': 0}
    def P(pre, value, nets, fp, grp, names=None):
        cnt[pre] += 1
        out.append(dict(ref=f'{pre}{cnt[pre]}', value=value, fp=fp, npins=len(nets), kind='p', group=grp,
                        pins={i + 1: n for i, n in enumerate(nets)}, names=names or {}))
    R = lambda v, a, b, g: P('R', v, [a, b], 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal', g)
    Cc = lambda v, a, b, g: P('C', v, [a, b], {'100n MKT 5%': 'Capacitor_THT:C_Rect_L7.2mm_W2.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2', '1µ': 'Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2'}.get(v, 'Capacitor_THT:C_Disc_D4.3mm_W1.9mm_P5.00mm'), g)
    P('X', 'Quarzoszillator 2,000 MHz', ['', 'GND', 'OSC', '+5V'], 'Oscillator:Oscillator_DIP-14', 'Takt',
      {1: 'NC', 2: 'GND', 3: 'OUT', 4: 'VCC'})
    out[-1]['pins'] = {1: '', 7: 'GND', 8: 'OSC_X', 14: '+5V'}; out[-1]['names'] = {1: 'NC', 7: 'GND', 8: 'OUT', 14: 'VCC'}
    P('J', 'DC-Buchse 5,5/2,1 mm (5521), 5 V', ['+5V', 'GND', 'GND'], 'Connector_BarrelJack:BarrelJack_Horizontal', 'Versorgung')
    P('C', '470µ/10V', ['+5V', 'GND'], 'Capacitor_THT:CP_Radial_D8.0mm_P3.50mm', 'Versorgung')
    for i in range(nr + 1): Cc('100n', '+5V', 'GND', 'Abblock')
    for s in 'LR':                                   # Schläger: externes 10k-Poti an 3-pol. Buchse, Rampe + Komparator
        P('J', f'Paddle {s} DIN-5 (SDS-50J)', ['+5V', 'GND', f'PAD_{s}', 'NBTN', '', 'GND'], 'Tennis:DIN_CUI_SDS-50J', 'Schläger',
          {1: '+5V', 2: 'GND', 3: 'W', 4: 'BTN', 5: 'NC', 6: 'SH'})
        R('330k', '+5V', f'RC_{s}', 'Schläger'); Cc('100n MKT 5%', f'RC_{s}', 'GND', 'Schläger')
        P('D', 'BAT85', ['YV9_n', f'RC_{s}'], 'Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal', 'Schläger', {1: 'K', 2: 'A'})
        Cc('1µ', f'PAD_{s}', f'HP_{s}', 'Anschnibbeln')
        R('100k', f'HP_{s}', '+5V', 'Anschnibbeln'); R('100k', f'HP_{s}', 'GND', 'Anschnibbeln')
    R('22k', '+5V', 'VHI', 'Anschnibbeln')
    P('RV', 'Empfindlichkeit 10k lin', ['VHI', 'VLO', 'VLO'], 'Potentiometer_THT:Potentiometer_Bourns_3386P_Vertical',
      'Anschnibbeln', {1: '1', 2: 'S', 3: '3'})
    R('22k', 'VLO', 'GND', 'Anschnibbeln')
    R('10k', 'RIGHT', 'RD', 'Anschnibbeln'); Cc('100n', 'RD', 'GND', 'Anschnibbeln')
    R('10k', 'RIGHT_n', 'RDN', 'Anschnibbeln'); Cc('100n', 'RDN', 'GND', 'Anschnibbeln')
    for th, base, mod_ in (('TH_LU', 'VHI', 'RD'), ('TH_LD', 'VLO', 'RDN'), ('TH_RU', 'VHI', 'RDN'), ('TH_RD', 'VLO', 'RD')):
        R('10k', base, th, 'Anschnibbeln'); R('47k', mod_, th, 'Anschnibbeln')
    for n in ('XQ', 'SYNC_n', 'XV', 'XB'): R('2k2', n, '+5V', 'Pull-up OC')
    R('10k', 'DIGB', 'GND', 'Punkte'); R('10k', 'DIGV', 'GND', 'Punkte')
    for n in ('PLr', 'PRr', 'NET', 'BALL', 'BART', 'BARB', 'DIGB', 'DIGV', 'TENVL', 'TENVR'): R('1k2', n, 'VPIC', 'Video')   # v18: Summe VPIC, JP6 verbindet mit VMIX
    R('1k', 'SYNC_n', 'VMIX', 'Video'); R('470', 'VMIX', 'GND', 'Video')
    P('Q', 'BC547', ['+5V', 'VMIX', 'VEM'], 'Package_TO_SOT_THT:TO-92_Inline', 'Video', {1: 'C', 2: 'B', 3: 'E'})
    R('150', 'VEM', 'GND', 'Video'); R('75', 'VEM', 'VIDOUT', 'Video')
    P('J', 'BNC video', ['VIDOUT', 'GND'], 'Connector_Coaxial:BNC_Amphenol_B6252HB-NPP3G-50_Horizontal', 'Video')
    for n in ('T1_n', 'T2_n', 'T3_n'): R('10k', n, 'SMIX', 'Ton')
    P('C', '10µ', ['SMIX', 'AUDIO'], 'Capacitor_THT:CP_Radial_D5.0mm_P2.50mm', 'Ton')
    R('10k', 'AUDIO', 'GND', 'Ton')
    P('J', 'Audio 3.5 mm', ['GND', 'AUDIO', 'AUDIO'], 'Tennis:Jack_3.5mm_CUI_SJ1-3533NG_Horizontal', 'Ton', {1: 'S', 2: 'T', 3: 'R'})
    sp = 'Button_Switch_THT:SW_Slide_1P2T_CK_OS102011MS2Q'
    P('SW', 'fast/slow', ['GND', 'SWF', '+5V'], sp, 'Bedienung', {1: 'A', 2: 'C', 3: 'B'})
    P('SW', 'UM 2/4 Winkel', ['+5V', 'ANG4', 'GND'], sp, 'Bedienung', {1: 'A', 2: 'C', 3: 'B'})
    P('SW', 'UM Auto/Hand', ['GND', 'NOTREADY', 'SREQ_n'], sp, 'Bedienung', {1: 'A', 2: 'C', 3: 'B'})
    P('SW', 'UM Schlägergröße', ['V0', 'PCLK', 'V1'], sp, 'Bedienung', {1: 'A', 2: 'C', 3: 'B'})
    P('S', 'Taster Aufschlag', ['NBTN', 'GND'], 'Button_Switch_THT:SW_PUSH_6mm', 'Bedienung')
    R('4k7', 'NBTN', '+5V', 'Bedienung')
    P('S', 'Taster Reset', ['+5V', 'RST'], 'Button_Switch_THT:SW_PUSH_6mm', 'Bedienung')
    R('10k', 'RST', 'GND', 'Bedienung'); P('C', '10µ', ['+5V', 'RST'], 'Capacitor_THT:CP_Radial_D5.0mm_P2.50mm', 'Bedienung')
    # --- v14: neue Teile am Ende (Nummern der alten Teile bleiben) ---
    out.append(dict(ref='U36', value='74LS157', fp=FP[16], npins=16, kind='ic', group='Bedienung', names={},
                    pins={1: 'SWF', 2: 'GND', 3: 'V1', 4: 'XM', 5: 'GND', 6: 'STEEP_n', 7: 'VB1', 8: 'GND', 9: 'VB2',
                          10: 'SD', 11: 'STEEP_n', 12: 'VB3', 13: 'DOWN', 14: 'SD', 15: 'GND', 16: '+5V'}))
    out.append(dict(ref='U37', value='LM393', fp='Package_DIP:DIP-8_W7.62mm_Socket', npins=8, kind='ic', group='Schläger', names={},
                    pins={8: '+5V', 4: 'GND', 3: 'PV_L', 2: 'RC_L', 1: 'OUT_L', 5: 'PV_R', 6: 'RC_R', 7: 'OUT_R'}))
    Cc('100n', '+5V', 'GND', 'Abblock'); Cc('100n', '+5V', 'GND', 'Abblock')      # C45 (U36), C46 (U37)
    for s in 'LR':
        R('150k', f'PAD_{s}', f'PV_{s}', 'Schläger'); R('180k', '+5V', f'PV_{s}', 'Schläger'); R('68k', f'PV_{s}', 'GND', 'Schläger')
        R('4k7', f'OUT_{s}', '+5V', 'Schläger')
    P('J', 'Power 3-pin', ['GND', '+5V', 'GND'], 'Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical', 'Versorgung')
    # U33A ist jetzt der Reset-Inverter, U33B unbenutzt
    u33 = next(p for p in out if p['ref'] == 'U33')
    u33['pins'].update({1: 'RST', 2: 'RST_n', 3: 'GND', 4: ''})
    # --- v16: ein Register gegen Glitches, Video-Glättung, Serienwiderstand am Oszillator ---
    out.append(dict(ref='U38', value='74LS174', fp=FP[16], npins=16, kind='ic', group='Register', names={},
                    pins={1: '+5V', 9: 'OSC', 8: 'GND', 16: '+5V', 3: 'PL', 2: 'PLr', 4: 'PR', 5: 'PRr', 6: 'HB', 7: 'HBr',
                          11: 'VRST_d', 10: 'VRST', 13: 'WTd_n', 12: 'WT_n', 14: 'WBd_n', 15: 'WB_n'}))
    Cc('100n', '+5V', 'GND', 'Abblock')                      # C47 (U38)
    R('33', 'OSC_X', 'OSC', 'Takt')                          # R53
    Cc('470p', 'VMIX', 'GND', 'Video')                       # C48: glättet Decoder-Spitzen im Videosignal
    out.append(dict(ref='U39', value='74LS138', fp=FP[16], npins=16, kind='ic', group='Zeitbasis', names={},
                    pins={16: '+5V', 8: 'GND', 1: 'H3', 2: 'H4', 3: 'H5', 6: 'H6', 4: 'GND', 5: 'GND',
                          **{(15 - i if i < 7 else 7): f'YH{i + 8}_n' for i in range(8)}}))
    Cc('100n', '+5V', 'GND', 'Abblock')                      # C49 (U39)
    R('1k', '+5V', 'LED_A', 'Versorgung')                    # R54: Betriebsanzeige ca. 3 mA
    P('D', 'LED 5 mm rot', ['GND', 'LED_A'], 'LED_THT:LED_D5.0mm_Horizontal_O1.27mm_Z3.0mm', 'Versorgung', {1: 'K', 2: 'A'})   # D3
    # --- v18: Effekte per Jumper ---
    R = lambda v, a, b, g: P('R', v, [a, b], 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal' if g == 'Effekte' else 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal', g)
    out.append(dict(ref='U40', value='74LS86', fp=FP[14], npins=14, kind='ic', group='Effekte', names={},
                    pins={14: '+5V', 7: 'GND', 1: 'GXA', 2: 'GXB', 3: 'PAT1', 4: 'PAT1', 5: 'MS', 6: 'PAT2',
                          9: 'PAT2', 10: '+5V', 8: 'PAT2_n', 12: 'PICn', 13: '+5V', 11: 'PIC'}))
    Cc('100n', '+5V', 'GND', 'Abblock')                      # U40
    out.append(dict(ref='U41', value='74LS02', fp=FP[14], npins=14, kind='ic', group='Effekte', names={},
                    pins={14: '+5V', 7: 'GND', 2: 'HB', 3: 'VB', 1: 'ACT', 5: 'ACT', 6: 'ACT', 4: 'ACT_n',
                          8: 'PAT2_n', 9: 'ACT_n', 10: 'PATG', 11: 'PIC', 12: 'ACT_n', 13: 'NEG'}))
    Cc('100n', '+5V', 'GND', 'Abblock')                      # U41
    out.append(dict(ref='U42', value='NE555', fp='Package_DIP:DIP-8_W7.62mm_Socket', npins=8, kind='ic', group='Effekte',
                    names={1: 'GND', 2: 'TR', 3: 'Q', 4: 'R', 5: 'CV', 6: 'THR', 7: 'DIS', 8: 'VCC'},
                    pins={1: 'GND', 2: 'T5C', 3: 'T555', 4: '+5V', 5: 'T5CV', 6: 'T5C', 7: 'T5D', 8: '+5V'}))
    Cc('100n', '+5V', 'GND', 'Abblock')                      # U42
    R('1k', '+5V', 'T5RA', 'Effekte'); R('1k', 'T5D', 'T5C', 'Effekte')
    P('RV', '10k Moiré-Frequenz', ['T5RA', 'T5D', ''], 'Potentiometer_THT:Potentiometer_Piher_PT-6-V_Vertical', 'Effekte')
    Cc('3n3', 'T5C', 'GND', 'Effekte'); Cc('10n', 'T5CV', 'GND', 'Effekte')
    R('10k', 'GXA', '+5V', 'Effekte'); R('10k', 'GXB', '+5V', 'Effekte')
    hdr = 'Connector_PinHeader_2.54mm:PinHeader_'
    P('JP', 'Raster H', ['H3', 'GXA', 'H4', 'GXA', 'H5', 'GXA', 'H6', 'GXA'], hdr + '2x04_P2.54mm_Vertical', 'Effekte')
    P('JP', 'Raster V', ['V2', 'GXB', 'V3', 'GXB', 'V4', 'GXB', 'V5', 'GXB'], hdr + '2x04_P2.54mm_Vertical', 'Effekte')
    P('JP', 'Moiré aus/555/Treffer', ['GND', 'MS', 'T555', 'MS', 'FHIT', 'MS'], hdr + '2x03_P2.54mm_Vertical', 'Effekte')
    R('3k3', 'PATG', 'VMIX', 'Effekte')                      # Muster ca. 35 % von Weiß (aus = JP1/JP2/JP3 auf aus)
    P('JP', 'Schlieren leicht/stark', ['SM1', 'VMIX', 'SM2'], hdr + '1x03_P2.54mm_Vertical', 'Effekte')
    Cc('4n7', 'SM1', 'GND', 'Effekte'); Cc('15n', 'SM2', 'GND', 'Effekte')
    P('JP', 'Normal/Negativ', ['VMIX', '', 'VPIC', 'NEGR', 'NEGB', 'NEG'], hdr + '2x03_P2.54mm_Vertical', 'Effekte')
    R('4k7', 'NEGB', 'QB', 'Effekte'); R('10k', 'QB', 'GND', 'Effekte'); R('2k2', 'PICn', '+5V', 'Effekte'); R('1k2', 'NEGR', 'VMIX', 'Effekte')
    P('Q', 'BC547', ['PICn', 'QB', 'GND'], 'Package_TO_SOT_THT:TO-92_Inline', 'Effekte', {1: 'C', 2: 'B', 3: 'E'})
    # v19: Ton als Auslöser (Sync-Glitch) - noch nicht auf der Platine: passt ohne Neu-Layout nicht mehr hinein
    if __import__('os').environ.get('TONE_GLITCH', '1') != '0':   # ab v20 bestückt
     for t in ('T1_n', 'T2_n', 'T3_n'):
        P('D', 'BAT85', [t, 'TONE_n'], 'Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal', 'Effekte', {1: 'K', 2: 'A'})
     P('JP', 'Sync-Glitch', ['SYNC_n', 'TONE_n'], hdr + '1x02_P2.54mm_Vertical', 'Effekte')   # JP6
    # v21: CMOS-Eingänge an LS-Ausgängen sauber auf High-Pegel bringen
    R('4k7', '+5V', 'PLAY', 'Punkte')                        # Pull-up PLAY (74LS279 -> CI der CD4026)
    # v22: ESD-Schutz der Handregler-Leitungen
    R('1k', 'NBTN', 'NBTN_P', 'Aufschlag/Ton')               # R65: Serienwiderstand vor U11
    P('D', 'BAT85', ['+5V', 'NBTN_P'], 'Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal', 'Aufschlag/Ton', {1: 'K', 2: 'A'})   # D7
    P('D', 'BAT85', ['NBTN_P', 'GND'], 'Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal', 'Aufschlag/Ton', {1: 'K', 2: 'A'})   # D8
    Cc('1µ', 'PAD_L', 'GND', 'Schläger'); Cc('1µ', 'PAD_R', 'GND', 'Schläger')
    next(p for p in out if p['ref'] == 'U11')['pins'][13] = 'NBTN_P'
    for p in out:
        if p['ref'] in ('U16', 'U17'): p['value'] = '74HCT4051'   # TTL-Eingänge für A/B/C/En
        if p['ref'] == 'U11': p['value'] = '74HCT107'             # treibt CLK der CD4026 und die Spin-Schwellen (R9/R10: 0/5 V)
        if p['ref'] == 'U30': p['value'] = '74HCT02'              # treibt DEI der CD4026
    import swaps
    return swaps.apply(out)

if __name__ == '__main__':
    import collections
    b = board(); print(len(b), 'Bauteile;', sum(1 for x in b if x['kind'] == 'ic'), 'ICs')
    use = collections.Counter(n for x in b for n in x['pins'].values() if n)
    single = [n for n, c in use.items() if c == 1]
    print('Netze mit nur einem Anschluss:', single)
