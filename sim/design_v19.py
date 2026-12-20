"""v19: + Sync-Glitch durch die Töne (D4-D6 an SYNC_n, JP6); Blitz über JP3 "Treffer".
v18: + Effektteil (Schachbrett/Moiré/Ton-Flackern/Negativ, per Jumper).
Netzliste v13: Ziffern mit Segmentfenstern (2x 74HC4051), Treffer taktsynchron\nv12: Treffer/Aus nur bei eingeschwungenem Ripple-Zähler\nv11: + Anschnibbeln (LM339, Schlägerbewegung macht den Ball steil)\nv9 (Balken an den Feldrändern)\nv8 (Pong-Tricks): Ball vertikal als Vorlade-Zähler 2x74LS161, Bild/Ton per Widerstandsmischung.
Basis v7: diodenfrei, Gehäuse-optimiert.
- H7 des H-Zählers ist V0 (kein extra Flipflop für V8)
- Punkte: 2x CD4026 (Zähler+Decoder) -> 74HC4067 (16:1-Matrixschalter) als Seiten- und Pixelwahl
- Balkenabprall: Koinzidenz Ball x Balken, oben/unten über Blocksignal des 74LS42"""
from lib import Netlist

def design():
    n = Netlist()
    n.external('OSC', 'SW_FAST', 'SW_4ANG', 'SW_AUTO', 'SW_BIG', 'MOV_L', 'MOV_R', 'BTN_SERVE', 'BTN_RESET',
               'JHA', 'JHB', 'JHOFF', 'JVA', 'JVB', 'JVOFF', 'MSA', 'MSB', 'T555', 'JFL', 'JGL')
    A = n.add
    # ---------------- Zeitbasis: 2x 74LS393 = 16 Bit, H0..H6 + V0..V8 ----------------
    A('C393', 'U1', 'A', CLK='OSC', CLR='GND', Q0='H0', Q1='H1', Q2='H2', Q3='H3')
    A('C393', 'U1', 'B', CLK='H3', CLR='VRST', Q0='H4', Q1='H5', Q2='H6', Q3='V0')
    A('C393', 'U2', 'A', CLK='V0', CLR='VRST', Q0='V1', Q1='V2', Q2='V3', Q3='V4')
    A('C393', 'U2', 'B', CLK='V4', CLR='VRST', Q0='V5', Q1='V6', Q2='V7', Q3='V8')
    A('NAND4', 'G', I=['V8', 'V5', 'V4', 'V3'], Y='VRST_n')            # Zeile 312
    A('INV', 'G', I=['VRST_n'], Y='VRST_d')
    # v16: 2x 74LS138 statt 74LS154 (H6 wählt über die Freigaben)
    A('DEC138', 'U4', A='H3', B='H4', C='H5', G1='VCC', G2An='H6', G2Bn='GND', **{f'Y{i}n': f'YH{i}_n' for i in range(8)})
    A('DEC138B', 'U4B', A='H3', B='H4', C='H5', G1='H6', G2An='GND', G2Bn='GND', **{f'Y{i}n': f'YH{i + 8}_n' for i in range(8)})
    A('DEC42', 'U6', A='V5', B='V6', C='V7', D='V8', **{f'Y{i}n': f'YV{i}_n' for i in range(10)})
    A('NAND3', 'G', I=['YH0_n', 'YH14_n', 'YH15_n'], Y='HB')
    A('INV', 'G', I=['HB'], Y='HB_n')
    A('NAND3', 'G', I=['YV0_n', 'YV1_n', 'YV9_n'], Y='VB')
    A('INV', 'G', I=['VB'], Y='VB_n')
    A('SWMUX', 'SW1', S='SW_FAST', A='GND', B='V1', Y='XM')
    A('NOR5', 'G', I=['YV0_n', 'V4', 'V3', 'V2', 'XM'], Y='M')
    A('XOR', 'G', I=['YH15_n', 'M'], Y='SYNC_n')
    # ---------------- Schläger ----------------
    A('SWMUX', 'SW8', S='SW_BIG', A='V0', B='V1', Y='PCLK')   # Schlägergröße: Takt alle 2 bzw. 4 Zeilen
    for s, cell, half, k in (('L', 2, 'A', 0), ('R', 12, 'B', 1)):
        A('MONO556', 'RC', s, params={'k': k}, TRIG='YV9_n', OUT=f'OUT_{s}')
        A('SCHMITT', 'G', I=[f'OUT_{s}'], Y=f'OUTX_{s}')
        A('OR2', 'G', I=['PCLK', f'P{s}3'], Y=f'PCK_{s}')
        A('C393', 'UP', half, CLK=f'PCK_{s}', CLR=f'OUT_{s}', Q0=f'P{s}0', Q1=f'P{s}1', Q2=f'P{s}2', Q3=f'P{s}3')
        A('NOR5', 'G', I=[f'YH{cell}_n', 'H2', f'P{s}3', f'OUT_{s}', 'VB'], Y=f'P{s}')
    # ---------------- Ball horizontal ----------------
    pre = ['M'] + ['PD61'] * 6 + ['PD7']
    A('C161', 'UBH1', CLK='OSC', CLRn='VCC', LOADn='BLOAD_n', ENP='VCC', ENT='VCC',
      **{f'D{i}': pre[i] for i in range(4)}, Q0='BX0', Q1='BX1', Q2='BX2', Q3='BX3', RCO='RCO1')
    A('C161', 'UBH2', CLK='OSC', CLRn='VCC', LOADn='BLOAD_n', ENP='RCO1', ENT='VCC',
      **{f'D{i}': pre[4 + i] for i in range(4)}, Q0='BX4', Q1='BX5', Q2='BX6', Q3='BX7', RCO='RCO2')
    A('NAND2', 'G', I=['RCO1', 'RCO2'], Y='BLOAD_n')
    A('NAND2', 'G', I=['M', 'RIGHT'], Y='PD7')
    A('INV', 'G', I=['PD7'], Y='PD61')
    A('NAND4', 'G', I=['RCO2', 'BX3', 'BX2', 'BX1'], Y='BH_n')
    A('INV', 'G', I=['BH_n'], Y='BH')
    # ---------------- Ball vertikal ----------------
    # Pong-Schlupfzähler: zählt nur sichtbare Zeilen (Blöcke 2..8 = 224), lädt bei 255 den Wert N.
    # Periode 256-N: N=32 steht, N=32+d steigt, N=32-d fällt. Takt H6 steigend (Zeilenmitte).
    A('C161', 'UBV1', CLK='H6', CLRn='VCC', LOADn='BVLOAD_n', ENP='VCC', ENT='VB_n',
      D0='GND', D1='VB1', D2='VB2', D3='VB3', Q0='BY0', Q1='BY1', Q2='BY2', Q3='BY3', RCO='VRC1')
    A('C161', 'UBV2', CLK='H6', CLRn='VCC', LOADn='BVLOAD_n', ENP='VRC1', ENT='VB_n',
      D0='DOWN', D1='DOWN_n', D2='GND', D3='GND', Q0='BY4', Q1='BY5', Q2='BY6', Q3='BY7', RCO='VRC2')
    A('NAND2', 'G', I=['VRC1', 'VRC2'], Y='BVLOAD_n')
    # Betrag d: langsam 2/4, schnell 4/8 Zeilen je Bild. Ein ODER, Rest per Umschalter (3-polig)
    A('OR2', 'G', I=['STEEP', 'DOWN'], Y='SD')
    A('SWMUX', 'SW5', S='SW_FAST', A='GND', B='STEEP_n', Y='VB1')
    A('SWMUX', 'SW6', S='SW_FAST', A='STEEP_n', B='SD', Y='VB2')
    A('SWMUX', 'SW7', S='SW_FAST', A='SD', B='DOWN', Y='VB3')
    A('NAND8', 'G', I=['RCO2', 'BX3', 'BX2', 'BX1', 'VRC2', 'BY3', 'BY2', 'PLAY'], Y='BALL_n')
    A('INV', 'G', I=['BALL_n'], Y='BALL')
    # ---------------- Balken / Mittellinie ----------------
    # Balken genau an den Spielfeldrändern: oben Z.64..71 (Block 2, V4=V3=0), unten Z.280..287 (V8,V4,V3;
    # in Block 9 ist V4·V3 nie 1, Reset bei 312). Damit endet das Feld am unteren Balken.
    A('NOR5', 'G', I=['YV2_n', 'V4', 'V3', 'HB', 'GND'], Y='BART')
    A('NAND4', 'G', I=['V8', 'V4', 'V3', 'HB_n'], Y='BARB_n')
    A('INV', 'G', I=['BARB_n'], Y='BARB')
    A('NOR5', 'G', I=['YH7_n', 'H2', 'H1', 'V3', 'VB'], Y='NET')
    # ---------------- Treffer / Richtung ----------------
    A('OR2', 'G', I=['PLr', 'PRr'], Y='PANY')
    A('NAND3', 'G', I=['BALL', 'PANY', 'OSC_n'], Y='HIT_n')        # nur in der OSC-High-Hälfte: H-Zähler ist dann eingeschwungen
    A('INV', 'G', I=['HIT_n'], Y='HIT')
    A('NAND2', 'G', I=['BALL', 'BART'], Y='WTd_n')     # BAR und nicht Block 8 = oberer Balken
    A('NAND2', 'G', I=['BALL', 'BARB'], Y='WBd_n')
    A('AOI', 'G', G=[['PL2', 'PLr'], ['PR2', 'PRr']], Y='Q3M_n')
    A('AOI', 'G', G=[['PL1', 'PLr'], ['PR1', 'PRr']], Y='Q2M_n')
    A('XOR', 'G', I=['Q3M_n', 'Q2M_n'], Y='XQ')               # 74LS136: offener Kollektor
    # Anschnibbeln: bewegt sich der treffende Schläger, ziehen die LM339-Ausgänge den XQ-Knoten auf 0 = steil
    A('SPIN', 'U17', XQ='XQ', RIGHT='RIGHT', ML='MOV_L', MR='MOV_R', Y='XQS')
    A('D74', 'U8', 'A', D='Q3M_n', CLK='HIT', PREn='WB_n', CLRn='WT_n', Q='DOWN_n', Qn='DOWN')
    A('SWMUX', 'SW2', S='SW_4ANG', A='VCC', B='GND', Y='ANG4')
    A('D74', 'U8', 'B', D='XQS', CLK='HIT', PREn='ANG4', CLRn='VCC', Q='STEEP_n', Qn='STEEP')
    A('JK107', 'U3', 'B', J='PLr', K='PRr', CLK='HIT_n', CLRn='VCC', Q='RIGHT', Qn='RIGHT_n')
    # ---------------- Aufschlag / Spielende ----------------
    A('NAND3', 'G', I=['BH', 'HBr', 'OSC_n'], Y='MISSR_n')
    A('SWMUX', 'SW3', S='SW_AUTO', A='GND', B='SREQ_n', Y='NOTREADY')
    # Aufschlag-Merker: Tastendruck (NBTN low) löscht U3A asynchron = Anforderung; mit PLAY setzt ihn die nächste fallende PLr-Flanke (linker Schläger, jedes Bild) zurück.
    # So reicht ein kurzer Tipper – der Aufschlag kommt, sobald der verdeckte Ball die Mitte (YH7) passiert.
    A('JK107', 'U3', 'A', J='PLAY', K='GND', CLK='PLr', CLRn='NBTN', Q='SREQ_n')
    A('INV', 'X', I=['BTN_SERVE'], Y='NBTN')
    A('NOR2', 'G', I=['TL_n', 'COL'], Y='GOL')                 # 15 = Zehner und Einer>=5
    A('NOR2', 'G', I=['TR_n', 'COR'], Y='GOR')
    A('NOR5', 'G', I=['BH_n', 'YH7_n', 'NOTREADY', 'GOL', 'GOR'], Y='REL')
    A('INV', 'G', I=['REL'], Y='REL_n')
    A('SR279', 'U13', 'D', S=['REL_n'], Rn='MISSR_n', Q='PLAY')
    A('INV', 'X', I=['PLAY'], Y='SERVE')
    # ---------------- Punkte: 4026 zählt und decodiert, 4067 wählt Seite+Segment ----------------
    A('C4026', 'U9', CLK='RIGHT', CI='PLAY', RST='BTN_RESET', DEI='DEIL',
      a='La', b='Lb', c='Lc', d='Ld', e='Le', f='Lf', g='Lg', CO='COL')
    A('C4026', 'U10', CLK='RIGHT_n', CI='PLAY', RST='BTN_RESET', DEI='DEIR',
      a='Ra', b='Rb', c='Rc', d='Rd', e='Re', f='Rf', g='Rg', CO='COR')
    A('INV', 'X', I=['BTN_RESET'], Y='RST_n')
    A('D74', 'U11', 'A', D='VCC', CLK='COL', PREn='VCC', CLRn='RST_n', Q='TL', Qn='TL_n')
    A('D74', 'U11', 'B', D='VCC', CLK='COR', PREn='VCC', CLRn='RST_n', Q='TR', Qn='TR_n')
    A('NOR2', 'G', I=['YH5_n', 'YV3_n'], Y='DEIL')
    A('NOR2', 'G', I=['YH9_n', 'YV3_n'], Y='DEIR')
    A('INV', 'G', I=['H1'], Y='H1_n')
    A('NOR5', 'G', I=['TL_n', 'YH4_n', 'YV3_n', 'H2', 'H1_n'], Y='TENVL')   # rechte Spalte der Zehnerzelle
    A('NOR5', 'G', I=['TR_n', 'YH8_n', 'YV3_n', 'H2', 'H1_n'], Y='TENVR')
    # Ziffern wie mit Segmentfenstern: Balken (a,g,d) und Senkrechte (f,e,b,c) getrennt gewählt und
    # im Video addiert -> Ecken gefüllt, "1" durchgehend. Balkenzeilen: V3 xnor V2 (Zeilen 0-3, 12-19, 28-31)
    A('XOR', 'G', I=['V3', 'V2'], Y='XV')
    A('XOR', 'G', I=['XV', 'VCC'], Y='XB')
    A('AOI', 'G', G=[['XB', 'H1'], ['XB', 'H2']], Y='DGB_n')                 # Balken in x=2..7
    A('MUX4051', 'U12', A='V3', B='V4', C='H6', En='DGB_n', Y='DIGB',
      D0='La', D1='Lg', D2='Lg', D3='Ld', D4='Ra', D5='Rg', D6='Rg', D7='Rd')
    A('MUX4051', 'U18', A='V4', B='H2', C='H6', En='H1_n', Y='DIGV',
      D0='Lf', D1='Le', D2='Lb', D3='Lc', D4='Rf', D5='Re', D6='Rb', D7='Rc')
    # ---------------- Video: Widerstandsmischung wie bei Pong ----------------
    A('RMIX', 'R', I=['PLr', 'PRr', 'NET', 'BALL', 'BART', 'BARB', 'DIGB', 'DIGV', 'TENVL', 'TENVR'], Y='VIDEO')
    # ---------------- Ton ----------------
    A('SR279', 'U13', 'B', S=['HIT_n'], Rn='YV9_n', Q='FHIT')
    A('SR279', 'U13', 'A', S=['WT_n', 'WB_n'], Rn='YV9_n', Q='FWALL')
    A('SR279', 'U13', 'C', S=['MISSR_n'], Rn='YV9_n', Q='FSCORE')
    A('NAND2', 'G', I=['V3', 'FHIT'], Y='T1_n')
    A('NAND2', 'G', I=['V4', 'FWALL'], Y='T2_n')
    A('NAND2', 'G', I=['V2', 'FSCORE'], Y='T3_n')
    A('RMIXN', 'R', I=['T1_n', 'T2_n', 'T3_n'], Y='SOUND')
    for k, (d, q) in enumerate([('PL', 'PLr'), ('PR', 'PRr'), ('HB', 'HBr'), ('VRST_d', 'VRST'), ('WTd_n', 'WT_n'), ('WBd_n', 'WB_n')]):
        A('D174', 'REG1', str(k + 1), D=d, CLK='OSC', CLRn='VCC', Q=q)
    A('INV', 'G', I=['OSC'], Y='OSC_n')
    # ---------------- v18 Effekte (Platine: U40 74LS86, U41 74LS02, U42 NE555, Q2 + Jumper) ----------------
    # Jumper JP1/JP2 wählen ein Zählerbit; ohne Jumper zieht ein 10k den Eingang hoch (Sim: Mux, Eingang D4..7 = 1)
    A('MUX4051', 'X', A='JHA', B='JHB', C='JHOFF', En='GND', Y='GXA', D0='H3', D1='H4', D2='H5', D3='H6', D4='VCC', D5='VCC', D6='VCC', D7='VCC')
    A('MUX4051', 'X', A='JVA', B='JVB', C='JVOFF', En='GND', Y='GXB', D0='V2', D1='V3', D2='V4', D3='V5', D4='VCC', D5='VCC', D6='VCC', D7='VCC')
    A('XOR', 'X', I=['GXA', 'GXB'], Y='PAT1')                       # U40A Schachbrett / Streifen
    # JP3: Moiré-Quelle aus (GND) / NE555 / Treffer-Flag
    A('MUX4051', 'X', A='MSA', B='MSB', C='GND', En='GND', Y='MS', D0='GND', D1='T555', D2='FHIT', D3='GND', D4='GND', D5='GND', D6='GND', D7='GND')
    A('XOR', 'X', I=['PAT1', 'MS'], Y='PAT2')                     # U40B
    # v19: Dioden-UND der Tongatter (D4-D6, BAT85); nur wirksam mit JP6 an SYNC_n (dessen Pull-up R20)
    A('AND', 'X', I=['T1_n', 'T2_n', 'T3_n'], Y='TONE_n')
    A('XOR', 'X', I=['PAT2', 'VCC'], Y='PAT2_n')                   # U40C
    A('MUX4051', 'X', A='JGL', B='GND', C='GND', En='GND', Y='GLX', D0='VCC', D1='TONE_n', D2='GND', D3='GND', D4='GND', D5='GND', D6='GND', D7='GND')   # JP6
    A('AND', 'X', I=['SYNC_n', 'GLX'], Y='SYNCV_n')                 # JP7 gesteckt: Tongatter ziehen SYNC_n über die Dioden mit herunter
    A('NOR2', 'X', I=['HB', 'VB'], Y='ACT')                       # U41A sichtbarer Bereich
    A('NOR2', 'X', I=['ACT', 'ACT'], Y='ACT_n')                   # U41B
    A('NOR2', 'X', I=['PAT2_n', 'ACT_n'], Y='PATG')               # U41C Muster nur im Bild
    # Negativ: Q2 erkennt "irgendein Bildelement" an der Widerstandssumme VPIC (Sim: VIDEO), U40D invertiert
    A('INV', 'X', I=['VIDEO'], Y='PICn')                          # Q2 Kollektor
    A('XOR', 'X', I=['PICn', 'VCC'], Y='PIC')                     # U40D
    A('NOR2', 'X', I=['PIC', 'ACT_n'], Y='NEG')                   # U41D weiß, wo kein Element ist
    return n
