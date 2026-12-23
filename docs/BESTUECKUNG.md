# IC-Bestückung (Platine v22)

42 ICs, sortiert nach Beschaffbarkeit (schwer zuerst). Stand der Beschaffung: 2026-12-23.

| Typ | Refs | Stück | HCT statt LS | Grund |
|---|---|---|---|---|
| 74LS260 | U19–U22 | 4 | nein, auch kein 74S260 | Video-Widerstände; S-Eingänge überlasten den Treiber von H2 |
| 74LS136 | U32 | 1 | nein, kein 74LS86 | Open Collector (SYNC_n, XQ, XV, XB) |
| 74LS51 | U23, U24 | 2 | nein | HCT kaum erhältlich, nicht geprüft |
| 74HCT107 | U11 | 1 | nur HCT, kein HC oder LS | treibt CLK der CD4026 und die Schwellen fürs Anschnibbeln |
| 74LS279 | U12 | 1 | nein | HCT kaum erhältlich; PLAY mit Pull-up R64 |
| 74LS42 | U4 | 1 | nein | entlädt die Rampen-Cs der Schläger über D1/D2, HCT-Strom geringer |
| CD4026 | U13, U14 | 2 | – | – |
| 74HCT4051 | U16, U17 | 2 | nur HCT, kein HC | Wählereingänge an LS-Ausgängen |
| 74LS393 | U1, U2, U5 | 3 | **nein** | Laufzeit: Zeilenzähler-Reset versagt in der Simulation |
| 74LS00 | U28, U29 | 2 | **nein** | Laufzeit; U29 zusätzlich Tonpegel |
| 74LS10 | U27 | 1 | **nein** | Laufzeit |
| 74LS20 | U25, U26 | 2 | **nein** | Laufzeit |
| 74LS30 | U18 | 1 | **nein** | Laufzeit |
| 74LS174 | U38 | 1 | nein | Schläger direkt auf Video-Widerständen |
| 74LS04 | U34 | 1 | nein | Ball und Balken auf Video-Widerständen |
| 74LS02 | U41 | 1 | nein | Effektmuster auf Video-Widerstand |
| 74HCT02 | U30 | 1 | nur HCT, kein HC | Eingänge an LS, Ausgang an CD4026 |
| 74HCT32 | U31 | 1 | nur HCT, kein HC | – |
| 74HCT14 | U33 | 1 | nur HCT, kein HC | – |
| 74LS161 | U6–U9 | 4 | ja | – |
| 74LS138 | U3, U39 | 2 | ja | – |
| 74LS74 | U10, U15 | 2 | ja | – |
| 74LS157 | U36 | 1 | ja | – |
| 74LS86 | U40 | 1 | ja | – |
| LM339 | U35 | 1 | – | – |
| LM393 | U37 | 1 | – | – |
| NE555 | U42 | 1 | – | – |

Prüfung: Gatter-Simulation über je 26 Ecken (typ, max, 24 zufällige) zu 300 Bildern, für die Bestückung nach
Stückliste und für beliebige Mischungen der mit „ja“ markierten Typen. HCT-Laufzeiten als angenäherte Maximalwerte
für 4,5 V / 85 °C (`sim/tsim.py`, Variable `HCT`), nicht gemessen. Die NAND-Typen wurden gemeinsam geprüft.
