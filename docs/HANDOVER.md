# Übergabe

Stand: 2026-12-20, Platine v20, Netzliste `design_v19.py`.

## Stand

| Teil | Stand | Prüfung |
|---|---|---|
| Netzliste | `sim/design_v19.py` (Spiel + Effekte + Ton-Sync-Glitch) | Gatter-Simulation, Timing-Ecken typ/max/12 zufällige; Effekt- und Ton-Tests |
| Schaltplan | `hardware/kicad/*.kicad_sch`, 11 Blätter, Rev v20, PDF | `verify_kicad_project.py`: 222 Netze, 0 Fehler |
| Platine | 160 × 175 mm, 2 Lagen, 190 Bauteile, 681 Vias | eigene Prüfung: keine offenen Netze, Abstände ≥ 0,3 mm, Rand/Löcher frei |
| Gehäuse | v7, Konsole 168 × 187 × 48 mm, Handregler | Kollision mit Bauteil-Boxen, Druck ohne Stützen |
| Simulator | `web/index.html` (WASM aus `design_v19`) | ~45 Halbbilder/s, Bildinhalt geprüft |
| Szene | `scene/tennis_scene.html` mit Effekt-HUD inkl. JP6 | Glitch an: 104 Sync-Sprünge / 510 Halbbilder, aus: 0 |

**Nicht real aufgebaut.** Keine Messungen an Hardware.

## Bekannte Punkte

- Luft über U4, C37, C46 zum Deckel nur 2 mm.
- Gehäuseprüfung meldet J4 (BNC) ∩ Deckel: Artefakt der Quader-Box gegen den runden Schlitz, Buchse passt.
- Pinbelegung 74LS260 und 74LS51 vor der Fertigung gegen Datenblatt prüfen (Hinweis im Schaltplan).
- Ton löst nur den Sync-Glitch aus; ein Grau-Blitz durch Töne ist nicht verdrahtet (Blitz nur über JP3 „Treffer“).
- Hebel der Schiebeschalter und Taster-Stößel: Maße aus Datenblättern, nicht gemessen (`hardware/case/LIESMICH.txt`).
- Aus dieser Arbeitsumgebung ist kein `git push` möglich (Proxy); Übergabe der Commits als `git bundle`,
  Push vom Mac.

## Ablauf zum Neuerzeugen

Arbeitsverzeichnis der Skripte: `/home/claude/ttl/sim` (feste Pfade, Zwischenstände in `/tmp`).
Für v20 immer `TONE_GLITCH=1` setzen, sonst fehlen D4–D6/JP6.

1. Netzliste/Simulation: `python3 build_wasm.py design_v19` → `build/tennis.wasm`.
2. Schaltplan: `python3 make_project.py` → KiCad-Blätter + PDF; `python3 verify_kicad_project.py`.
3. Platzierung (v20 auf Basis der v19-Matrix):
   `NEWYPFX=JP NEWYMAX=84 CHAN=5.08 PREV=/tmp/v15/x18s_4.pkl EXTRA=20.32 PSHIFT=10.16 PSPLIT=74 python3 pcb_place2.py 160 175 1 100000`
4. Routing: `VIAOPT=3 python3 pcb_grid2.py 4000` (Router VIA 28, STACK 2.0). Konvergenz hängt von Iterationszahl
   und Platzierung ab; mehrere Varianten parallel laufen lassen, nur „overused 0“ übernehmen.
5. Export: `python3 fix_chamfers.py 160 175`, `python3 pcb_write2.py 160 175 /tmp/route/grid2.ses`,
   `python3 fix_models.py`, `python3 set_rules.py`, `python3 pcb_render.py`.
6. Gehäuse: `python3 case.py` (D = 175), `python3 gen_boxes.py`, Kollisionsprüfung.
7. Ansichten: `python3 pcb3d.py`; `web/build_page.py`; `GLITCH=1 python3 ../scene/build_scene.py`.

Gesicherte Zwischenstände (nur in der Arbeitsumgebung): Platzierung `/tmp/v15/x20c_1.pkl`,
Routing `/tmp/route/paths20_final.txt`, `/tmp/v15/v20.ses`.

## Offene Ideen

- Platine fertigen lassen und aufbauen; Video am Fernauge FA 1002 testen.
- Skripte unter `tools/` von festen Pfaden befreien, damit sie direkt aus dem Repo laufen.
