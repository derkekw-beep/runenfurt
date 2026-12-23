# Runenfurt

Echtzeit-Kartenkampf gegen den Computer, für das iPhone gebaut (Startbildschirm-App, Hochformat, läuft ohne Netz). Zwei Heere, ein Fluss, zwei Brücken; Karten kosten Kraft, wer mehr Türme bricht, gewinnt. Online über GitHub Pages aus `main` – **was auf `main` landet, ist sofort live**.

## Richtung
- Ernste, dreckige dunkle Fantasy (Battle Brothers, alte Buchillustration). Skelette sind Skelette, Goblins sind Goblins. Kein Comic, keine Bonbonfarben, kein Spielzeug.
- Einzelspieler, Tiefe vor Umfang. Entscheidungen mit Folgen statt größerer Zahlen.
- Nur eigene oder freie Dinge (CC0, SIL OFL). Keine Entwürfe, Namen oder Bilder anderer Spiele.
- Nichts Unfertiges ohne deutliche Markierung. Spielstände (`localStorage`, `runenfurt-v1`) dürfen nie verloren gehen: Kennungen von Karten, Einheiten und Arenen (`eisenwaechter`, `wicht` …) bleiben, auch wenn der sichtbare Name ein anderer ist.
- Sprache in Spiel, Code und Kommentaren: Deutsch, knapp, ernst. Keine Ausrufezeichenflut, keine Gedankenstrich-Ketten.

## Aufbau
Reines JavaScript ohne Baustufe; `index.html` lädt `main.js` als Modul. three.js liegt in `vendor/`.

| Bereich | Dateien |
|---|---|
| Regeln (ohne Bildschirm, deterministisch, 30 Schritte je Sekunde) | `sim.js`, `cards.js` (Karten und Einheiten), `helden.js`, `evo.js` (Runenformen), `taktik.js` (Waffen/Rüstung, Dienstgrade, Furtsteine, Feldherren) |
| Computergegner | `ai.js` (Entscheidungen), `denken.js` (spielt Züge in einer Kopie voraus) |
| Feldzug | `feldzug.js` (Kapitel, Einsätze, Anführer), `feldzug-ui.js` |
| Belagerung („Überleben“, zwölf Nächte) | `ueberleben.js` (Lauf, Lager, Beute), `ueberleben-nacht.js` (Wellen, Verbände, Belagerer), `ueberleben-kraefte.js` (Kartenkräfte, Relikte, Bauten), `ueberleben-ui.js` |
| Weitere Modi | `modi.js`, `modi-ui.js` |
| Fortschritt, Belohnungen, Spielstand | `progress.js`, Decks: `metadecks.js`, `deckwuerfel.js` |
| Oberfläche | `main.js`, `index.html`, `einweisung.js` (Hilfe), `arenabild.js` (Hintergrund im Lager), `vorschau.js` + `vorschau-szene.js` (bewegte Kartenvorschau), Texte: `lore.js` |
| Stil | `stil/*.css` – `grund.css` zuerst (Farben, Schrift, Knöpfe), dann je Bereich eine Datei; `zeichen.css` und `ui/stil/` sind erzeugt |
| Schlachtfeld zeichnen | `engine/zeichner.js` setzt zusammen: `look.js` (Kamera, Boden, Wetter, Nachbearbeitung), `sprites.js` (Figuren), `bauten.js`, `fx.js` + `registry.js` + `rezepte.js` (Effekte), `geschosse.js`, `steine.js`, `anzeige.js`; Stimmung je Arena: `arenen.js` |
| Klang | `audio.js` + `ton/` (Aufnahmen, CC0), `musik.js` (Musik und Wind, erzeugt) |
| Ohne Netz | `sw.js`, `offline.js`, `boot.js` |
| Bilder herstellen | `werkstatt/` (Python + Blender als Modul), siehe `werkstatt/ANLEITUNG.md` |

Feste Maße: Feld 18 × 32, Fluss y 15–17, Brücken x 3,5 und 14,5, eigene Seite unten.

## Regeln beim Arbeiten
- **Regeln bleiben rein:** `sim.js`, `taktik.js`, `feldzug.js`, `ueberleben*.js` (ohne `-ui`) kennen weder Bildschirm noch Uhr noch `Math.random`. Veränderliches gehört in `g`, damit `denken.js` es mitkopiert; Regie-Objekte (`g.regie`) laufen in der Kopie nicht mit.
- Farbe nur mit Bedeutung: Bernstein = Währung (intern `gems`), Messing = handeln, Siegelrot = Feind und Gefahr, Violett = Runen, Moosgrün = Aufwertung, Blau = eigene Seite.
- Ein Ereignis aus der Sim (`g.events`) braucht Bild (`engine/registry.js`/`rezepte.js`), Klang (`main.js` `soundOf`) und, wenn es wichtig ist, ein Wort (`banner`).
- three.js: keine Lichter, keine Schattenkarten, kein Lambert – alles Licht steckt in den gerenderten Bildern.

## Bilder
Alles Sichtbare rechnet `werkstatt/`: `figuren/` (Einheiten, Gebäude), `karten/`, `arenen/`, `feldherren/`, Truhen, Effekte, Oberfläche. Kartenbilder, Porträts und Menügemälde laufen durch `kit/malerei.py` `stich` (kolorierter Holzschnitt), Spielfiguren bekommen dieselben Tuschelinien (`nachziehen`).
Blender als Python-Modul: `pip install bpy scipy pillow openexr`. Danach im Ordner `werkstatt/`:
- `python zeig.py <figur>` Vorschau · `python mach.py bild <figur>` · `python mach.py karte <karte>` · `python arena.py boden|bild <datei>`
- `python alles.py` rechnet nach, was fehlt oder älter ist als sein Quelltext
- `python texturen.py` holt die Bodentexturen (Poly Haven, CC0; nicht im Repo)

## Ausliefern
1. `python werkstatt/auslieferung.py neu` – erhöht die Version, schreibt die Dateilisten in `sw.js` und meldet fehlende Bilder. Ohne diesen Schritt bekommt die App auf dem Handy die Änderung nicht. Immer als Allerletztes: `sw.js` prüft jede Datei gegen ihr Kürzel, eine spätere Änderung lässt das Update auf dem Handy scheitern.
2. Prüfen (unten), dann nach `main`.

## Prüfen
- `node --input-type=module --check < datei.js` für jede geänderte Datei (`node --check` übersieht doppelte Namen in Modulen)
- `node werkstatt/pruefen/kampf.mjs 6` Computer gegen Computer · `node werkstatt/pruefen/feldzug.mjs 1-1,2-5 schwer`
- `NODE_PATH=$(npm root -g) node werkstatt/pruefen/bild.mjs ziel.png "__runenfurt.show('cards')"` Bildschirmfoto in Handygröße (Webserver auf 8123 nötig)
- Adresszusätze: `?auto=schwer` Computer spielt für mich, `speed=8`, `seed=5`, `safe=47,34` iPhone-Ränder; in der Konsole `__runenfurt`

## Stand und offene Punkte
Stand v23 (23.12.2026): komplette Überarbeitung. Alle Figuren, Gebäude, 123 Karten, 14 Schauplätze und Feldherren neu gerechnet; Waffe gegen Rüstung, Dienstgrade, Furtsteine, Feldherren mit Befehl; Belagerung mit zwölf Nächten; Feldzug neu abgestimmt; Oberfläche neu.

Gemessen (Computer als Spieler): Belagerung Grad 0 rund 50 % mit klugem und 3 % mit zufälligem Lager, Grad 5 12 %, Grad 10 0 %. Feldzug mit „mittel“: Kapitel I 90, II 71, III 58, IV rund 50, Finale rund 48 %.

Als Nächstes, sobald der Auftraggeber das Spiel angespielt hat:
- **Eigenes Aussehen für Runenformen und Heldenformen** (im Gespräch: Evolutionen und Heros). Regeln sind fertig, gezeigt wird noch die Grundfigur mit violettem bzw. goldenem Schimmer. Gedacht als `werkstatt/figuren/<einheit>_r.py` / `_h.py` (58 Figuren) und `werkstatt/karten/<karte>_r.py` / `_h.py` (61 Karten); danach `model` in `cards.js`, Heldenform in `engine/`, Bildwahl in `main.js`.

Offen:
- Nichts davon lief bisher auf einem echten iPhone: Bildrate, Grafikspeicher (Stufe „Hoch“ in späten Belagerungsnächten; Stellschraube `FIGUREN_MB` in `engine/zeichner.js`), Klang und Musik nur gemessen, nicht gehört.
- Steine-Einsätze (1-2, 2-4, 4-3) lassen sich gewinnen, indem man stur Truppen neben beide Steine stellt.
- Belagerung Grad 5: Nacht 8 bleibt etwas härter als Nacht 9. Stellschrauben: `heer()` und `bossHeer` in `ueberleben.js`.
- Gold ist in den ersten zwei Wochen selten knapp.
- Entscheidung des Auftraggebers: Schatzkammer mit gespielten Europreisen behalten? Sie verschenkt unbegrenzt Währung.
