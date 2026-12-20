# Hinweise für Claude

## Projekt

Diskreter Nachbau des AY-3-8500-Tennis aus 74LS-Logik für einen Grundig Fernauge FA 1002.
Aktueller Stand und Ablauf: `docs/HANDOVER.md`. Verlauf: `docs/HISTORY.md`.

## Sprache und Ton

- README, Doku, Oberflächen (Simulator, Szene, 3D-Ansicht): Deutsch. Schaltplan: Englisch.
- Sachlich formulieren. Keine Überschriften wie „Das Konzept“, „Warum 39 ICs“, „Wie das Signal zu … wird“,
  keine Werbe- oder Erklärbär-Formulierungen, keine Du-Ansprache in Beschriftungen.
- Zahlen in allen Texten konsistent halten (IC-Anzahl, Platinen- und Gehäusemaße, Versionsnummer).

## Arbeitsweise

- Vor dem Abliefern funktional prüfen: Simulation, Routing-Prüfung, Gehäusekollision, Szene/Seite mit echten
  Eingaben testen – Screenshots allein reichen nicht.
- Mechanik: einfache, robuste Lösungen mit Normteilen; Druckteile ohne Stützen druckbar (Deckel kopfüber).
- Platinenregeln: 2 Lagen, DIP in Fassungen, Abstand ≥ 0,3 mm, Via 0,5 mm Bohrung, Bahnen zwischen IC-Pins erlaubt,
  45°-Ecken.
- Bei Änderungen der Netzliste: Timing-Ecken laufen lassen (`sim/corners.sh`).

## Repo

- Commits als `doctormord <19574122+doctormord@users.noreply.github.com>`.
- Keine Attributionszeilen (kein „Co-Authored-By“, kein „Generated with …“, keine Sitzungslinks).
- `docs/HISTORY.md` nur ergänzen, nie umschreiben. `docs/HANDOVER.md` am Ende jeder Sitzung aktualisieren.
