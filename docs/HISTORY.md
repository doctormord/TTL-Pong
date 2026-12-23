# Verlauf

Nur anhängen: neue Einträge unten ergänzen, bestehende nicht ändern.

## Ende November 2026 – Ausgangslage

- Monitor Grundig Fernauge FA 1002 (ohne Kamera), Telespiel TEC FS 204 mit AY-3-8500.
- HF-Modulator ausgebaut, Video vor dem Modulator abgegriffen; Bild läuft am Fernauge durch (Sync).
- Ziel festgelegt: das Tennis-Spiel des AY-3-8500 diskret aus 74LS nachbauen, vorher simulieren,
  Schaltplan als KiCad-Projekt und PDF.
- Vorgaben: keine Diodenmatrix (~120 Dioden), kein EPROM; Stil wie Atari Pong (Referenz: „Lawn Tennis“);
  weiße Balken oben und unten wie beim AY-3-8500.

## 2026-12-12 – Netzliste v1–v13

- v1: erster Entwurf aus 74LS, 2× CD4026, 556 und Dioden; Gatter-Simulator (`lib.py`, `tsim.py`) mit GIF-Ausgabe.
- v6: ohne Diodenlogik; Balken aus einem Signal, Ball als NAND8 an den Zählern.
- v7: H7 des Zeilenzählers als V0; Spielstand über 2× CD4026 und 74HC4067.
- v8: Ball senkrecht als Vorladezähler (2× 74LS161), Bild und Ton über Widerstände gemischt.
- v9: Balken an den Feldrändern.
- v11: Anschnibbeln (LM339, Schlägerbewegung macht den Ball steil).
- v12: Treffer und Aus erst nach eingeschwungenem Ripple-Zähler.
- v13: Ziffern über Segmentfenster (2× 74HC4051), Treffer taktsynchron.
- Erster Schaltplan als PDF (A3/A2), KiCad-Projekt v13.

## 2026-12-13/14 – Schaltplan und erste Platine

- Schaltplan neu aufgebaut: hierarchisch, ein Blatt pro Funktionsblock, englische Beschriftung, A3.
- Platine: zwei Lagen, DIP, ICs in Fassungen in Reihen, je IC ein 100n daneben, liegende Widerstände 10,16 mm,
  Keramik-Cs im 5-mm-Raster; großzügige Fertigungsregeln (Via 0,5 mm Bohrung, 0,3 mm Abstand, Bahnen zwischen IC-Pins).
- Freerouting (2.1) scheiterte an Netznamen und Optimierung; eigener Grid-Router (`router2.c`, PathFinder) mit
  45°-Fasen, Via-Optimierung und Reparaturläufen. Layout v15: IC-Matrix mit +5V/GND-Schienen je Reihe.
- Handregler über DIN-5 (SDS-50J) direkt auf der Platine, 5-mm-LED als Betriebsanzeige.

## 2026-12-15 – v14–v16, Gehäuse

- v14: Register (74LS174) an der steigenden OSC-Flanke für Treffer-, Wand- und Aus-Signale; Strobes in der OSC-Low-Hälfte.
- v16: 2× 74LS138 statt 74LS154. Timing-Ecken (typ/max/zufällig) ohne Abweichung.
- Via-Anzahl durch Router-Nachoptimierung von 535 auf 492 gesenkt.
- Gehäuse v1–v4: druckbar, klobiger 70er-Stil, Deckel kopfüber ohne Stützen; seitliche Lüftung untersucht und
  verworfen (kein Kamineffekt, ~3 W) – nur noch Zierrillen auf dem Dach. Handregler-Gehäuse dazu.

## 2026-12-16 – v17–v19, Wohnzimmer-Szene

- v17: Aufschlag-Merker (U3A, getaktet von PLr) – ein kurzer Druck auf SERVE reicht.
- Gehäuse v5/v6, Schraubkanäle und Freiräume geprüft.
- Wohnzimmer-Szene (three.js): Fernseher mit laufendem Spiel aus der WASM-Simulation, aufklappbare Konsole,
  Handregler, Bloom, Strahlstrombegrenzung, Sync-Modell des Monitors.
- v18: Video-Effekte per Jumper (JP1–JP5: Raster/Schachbrett, Moiré mit NE555, Treffer-Blitz, Schlieren, Negativ);
  Platine auf 160 × 165 mm (hinterer Streifen für die Effekte).
- v19-Platine geliefert (660 Vias). Ton-Sync-Glitch (D4–D6, JP6) in der Netzliste `design_v19.py` vorbereitet,
  auf 165 mm nicht routbar.

## 2026-12-20 – Repository, v20

- Repo `doctormord/TTL-Pong` angelegt, Commit v19 mit README und Bildern.
- v20: Platine 160 × 175 mm, D4–D6 an den Tonausgängen, JP6 hinten; komplett neu geroutet
  (681 Vias, keine offenen Netze, keine Abstände unter 0,3 mm). Gehäuse 168 × 187 × 48 mm.
  Simulator, Szene und 3D-Ansicht auf v20.
- Beschriftungen in Schaltplan, Simulator, Szene, 3D-Ansicht und README überarbeitet (sachlich, Zahlen korrigiert:
  42 ICs, 42× 100n, DIN-5 statt 3-polig, JP5 für Negativ).
- `docs/HANDOVER.md`, `docs/HISTORY.md`, `docs/CLAUDE.md` angelegt.

## 2026-12-23 – v21

- CMOS-Eingänge an LS-Ausgängen ohne garantierten High-Pegel gefunden; behoben mit 74HCT4051 (U16, U17), 74HCT02 (U30)
  und Pull-up R64 (4k7) an PLAY. Platine neu geroutet (191 Bauteile, 635 Vias), Umriss und Gehäuse unverändert.
- Ersatz von LS durch HCT simuliert: 74LS393 und NANDs müssen LS bleiben (Zeilenzähler-Reset). `docs/BESTUECKUNG.md` angelegt.
- U11 ebenfalls auf HCT (74HCT107): CLK der CD4026 hatte keinen Pull-up, und die Schwellen fürs Anschnibbeln waren mit
  LS-Pegeln unsymmetrisch (+0,1 V / −0,7 V statt ±0,5 V bei Mittelstellung RV1). Nur Stückliste, Layout unverändert.
- Verriegelungstest: alle Speicherzustände zufällig gesetzt, je 40 Läufe beim Einschalten und im Spiel. Nach RESET läuft das
  Spiel immer; ohne RESET bleibt nur das reguläre Spielende (15 Punkte) stehen.
- v22: ESD-Schutz für die Kabel der Handregler. Taster: R65 (1k) in Reihe vor U11, D7/D8 (BAT85) nach +5 V und GND.
  Potis: C57/C58 (1µ Folie) nach GND. Platine neu geroutet (196 Bauteile, 730 Vias), Umriss und Gehäuse unverändert.
