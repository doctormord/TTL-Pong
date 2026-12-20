# Simulation

- `design_v19.py` – aktuelle Netzliste (Spiel + Effekte + vorbereiteter Ton-Sync-Glitch), `design_v18.py` – Stand der
  Platine v19 (Effekte ohne Glitch), ältere Stände `design_v13…v17.py`.
- `lib.py` – Bauteilmodelle (74LS, CD4026, 74HC4051, …) und Codegenerator für den Gatter-Simulator.
- `tsim.py` + `tsim_core.c` – ereignisgesteuerte Simulation mit Laufzeiten (typ/max/zufällige Ecken), Glitch- und
  Setup-Prüfung. `corners.sh <design>` lässt alle Ecken für 300 Bilder laufen.
- `wasm_drv.c` + `build_wasm.py` – WebAssembly-Kern für `web/` und `scene/`
  (`python3 build_wasm.py design_v18` → `build/tennis.wasm`).
- `board.py`, `assign.py` – Zuordnung der Gatter zu ICs und Netzliste der Platine.

Die Skripte erwarten ihre Nachbardateien im selben Ordner und schreiben teils nach `/tmp`.
