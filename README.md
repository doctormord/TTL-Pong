# TTL-Pong – das AY-3-8500 „Tennis“ aus diskreter 74LS-Logik

Nachbau des Tennis-Spiels aus dem AY-3-8500 (Telespiel-Chip, späte 1970er) aus Standard-Logik:
42 ICs, davon 39 für das Spiel (überwiegend 74LS, zwei CD4026, zwei 74HCT4051, LM339, LM393) und 3 für die
Jumper-Effekte (74LS86, 74LS02, NE555). Kein Mikrocontroller, keine programmierbaren Bausteine. Ausgang ist ein normales FBAS-Videosignal (BNC) für einen Schwarzweiß-Monitor
oder Fernseher, dazu Ton (3,5 mm Klinke) und zwei Handregler an DIN-Buchsen.

![Wohnzimmer-Szene](docs/img/scene_room.jpg)

| | |
|---|---|
| ![Spiel mit Schachbrett-Effekt](docs/img/scene_play_effects.jpg) | ![Konsole aufgeklappt](docs/img/scene_console_open.jpg) |
| Spiel mit Schachbrett-Effekt (Jumper JP1/JP2) | Konsole aufgeklappt, bestückte Platine |

## Funktionen

- **Spiel:** zwei Schläger, Ball mit 2 oder 4 Abprallwinkeln, langsam/schnell, große/kleine
  Schläger, automatischer oder manueller Aufschlag, Anschnibbeln (Spin), Spielstand mit 7-Segment-Ziffern im Bild,
  Töne für Treffer, Wand und Punkt.
- **Aufschlag-Merker:** Ein kurzer Druck auf SERVE wird gespeichert; der Ball startet beim nächsten Durchgang durch die Mitte.
- **Video-Effekte per Jumper** (Blatt „Effects“):

  | Jumper | Effekt |
  |---|---|
  | JP1 / JP2 | Raster aus den Zeilen-/Spaltenzählern: Streifen, Balken oder Schachbrett (H3–H6, V2–V5) |
  | JP3 | Moiré mit NE555 (RV2, 34–145 kHz) oder Grau-Blitz bei jedem Treffer |
  | JP4 | Schlieren (RC an der Videosumme, leicht/stark) |
  | JP5 | Negativ (weißes Feld, schwarze Elemente) |
  | JP6 | Ton-Sync-Glitch: bei jedem Ton ziehen drei BAT85-Dioden den Sync mit herunter, das Bild springt/verzerrt im Takt der Töne |

- **Platine** 160 × 175 mm, 2 Lagen, alle ICs in Fassungen, liegende Widerstände, Keramik-Cs im 5-mm-Raster.
- **Gehäuse** zum Drucken im klobigen 70er-Look (Konsole + zwei Handregler), stützfrei druckbar.

## Bilder

| Schaltplan (Übersicht) | Effekt-Blatt |
|---|---|
| ![Schaltplan](docs/img/schematic_top.jpg) | ![Effekte](docs/img/schematic_effects.jpg) |

| Platine 3D | Platine im Gehäuse | Gehäuse |
|---|---|---|
| ![PCB 3D](docs/img/pcb_3d.jpg) | ![PCB im Gehäuse](docs/img/pcb_3d_in_case.jpg) | ![Gehäuse](docs/img/case_closed.jpg) |

![Lagen](docs/img/pcb_layers.jpg)

![Simulator](docs/img/simulator.jpg)

## Ordner

| Ordner | Inhalt |
|---|---|
| `hardware/kicad/` | KiCad-8-Projekt: hierarchischer Schaltplan (11 Blätter), Platine, Footprint-Bibliothek `Tennis.pretty`, Schaltplan als PDF, Stückliste, Netzliste, Lagenbilder |
| `hardware/case/` | Gehäuse als STL (Konsole, Bedienblende, Kappen, Handregler), `case.py` (manifold3d), Druck- und Montagehinweise in `LIESMICH.txt` |
| `sim/` | Netzliste als Python (`design_v19.py` aktuell, Stand Platine v22), Gatter-Simulator mit Laufzeiten (`tsim.py`, `tsim_core.c`), WebAssembly-Kern (`wasm_drv.c`, `build_wasm.py`) |
| `web/` | Simulator im Browser: `index.html` öffnen und spielen – jeder Takt wird aus der Netzliste berechnet |
| `scene/` | Interaktives 70er-Wohnzimmer (three.js): Fernseher mit laufendem Spiel, aufklappbare Konsole, Handregler, Effekt-Jumper |
| `viewer/` | 3D-Ansicht der Platine mit Gehäuse |
| `tools/schematic/` | Generator für den KiCad-Schaltplan (Blätter als Python), Prüfung Schaltplan ↔ Netzliste |
| `tools/pcb/` | Platzierung, eigener Grid-Router (PathFinder, `router2.c`), 45°-Fasen, KiCad-Export, 3D-Viewer-Generator |
| `docs/` | `HANDOVER.md` (aktueller Stand, Ablauf, bekannte Punkte), `HISTORY.md` (Verlauf), `BESTUECKUNG.md` (ICs und Ersatztypen), `CLAUDE.md` (Arbeitsregeln), Bilder |

## Benutzung

- **Simulator:** `web/index.html` im Browser öffnen. Links W/S oder ziehen, rechts ↑/↓ oder Computer.
- **Wohnzimmer:** `scene/tennis_scene.html` öffnen (lädt three.js von cdnjs/jsdelivr). Drehknöpfe der Handregler
  ziehen, Schalter und Taster an der Konsole antippen, Deckel antippen zum Aufklappen, unter „Effekte“ die Jumper setzen.
- **Platine:** `hardware/kicad/tennis.kicad_pro` mit KiCad 8 öffnen. Die Projektbibliothek `Tennis.pretty` ist über
  `fp-lib-table` eingebunden.

## Aufbauhinweise

- Monitor: FBAS 1 Vss an 75 Ω, 50 Hz / 312 Zeilen (nicht interlaced), Zeilenfrequenz 15,625 kHz aus 2-MHz-Quarzoszillator.
  Kein Abgleich nötig.
- Handregler (DIN 5-polig 180°): 1 = +5 V, 2/6 = GND, 3 = Poti-Schleifer (10k lin), 4 = Aufschlag-Taster gegen GND.
- Versorgung 5 V über Hohlbuchse (Mitte +) oder 3-polige Stiftleiste J6, typ. 0,5 A, max. 0,8 A.
- Gehäuse: Deckel kopfüber, Unterteil flach drucken; 4× M3-Einschmelzmutter + 4× M3×12, Gummifüße. Details in
  `hardware/case/LIESMICH.txt`.

## Stand

- Schaltung in der Gatter-Simulation mit Toleranz-Ecken (typ/max/zufällig) geprüft; Platine DRC-sauber nach den
  eigenen Prüfungen (Abstände ≥ 0,3 mm, Netze vollständig). **Noch nicht real aufgebaut.**
- v20: Platine 10 mm tiefer (160 × 175 mm), Ton-Sync-Glitch (D4–D6, JP6) bestückt, komplett neu geroutet
  (681 Vias, keine offenen Netze, keine Abstände unter 0,3 mm), Gehäuse auf 168 × 187 × 48 mm nachgezogen.
- v21: 74HCT4051 (U16, U17), 74HCT02 (U30), 74HCT107 (U11) und Pull-up R64 an PLAY für sichere CMOS-Pegel; neu geroutet (635 Vias).
  IC-Liste mit zulässigen Ersatztypen: `docs/BESTUECKUNG.md`.
- v22: ESD-Schutz der Handregler-Leitungen (R65, D7, D8, C57, C58), neu geroutet (730 Vias).

## Werkzeuge

Die Skripte unter `tools/` und `sim/` sind die Arbeitsskripte, mit denen Netzliste, Schaltplan, Platine, Gehäuse
und die Webseiten erzeugt wurden. Sie enthalten feste Pfade aus der Arbeitsumgebung und brauchen Python 3 mit
numpy, manifold3d, trimesh, cairo/cairocffi, KiCad-Footprintbibliotheken sowie clang (WebAssembly) und gcc.
