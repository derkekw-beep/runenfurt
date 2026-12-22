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
- Farbe nur mit Bedeutung: Messing = handeln, Siegelrot = Feind und Gefahr, Violett = Runen, Moosgrün = Aufwertung, Blau = eigene Seite.
- Ein Ereignis aus der Sim (`g.events`) braucht Bild (`engine/registry.js`/`rezepte.js`), Klang (`main.js` `soundOf`) und, wenn es wichtig ist, ein Wort (`banner`).
- three.js: keine Lichter, keine Schattenkarten, kein Lambert – alles Licht steckt in den gerenderten Bildern.

## Bilder
Alles Sichtbare rechnet `werkstatt/`: `figuren/` (Einheiten, Gebäude), `karten/`, `arenen/`, `feldherren/`, Truhen, Effekte, Oberfläche. Kartenbilder, Porträts und Menügemälde laufen durch `kit/malerei.py` `stich` (kolorierter Holzschnitt), Spielfiguren bekommen dieselben Tuschelinien (`nachziehen`).
Blender als Python-Modul: `pip install bpy scipy pillow openexr`. Danach im Ordner `werkstatt/`:
- `python zeig.py <figur>` Vorschau · `python mach.py bild <figur>` · `python mach.py karte <karte>` · `python arena.py boden|bild <datei>`
- `python alles.py` rechnet nach, was fehlt oder älter ist als sein Quelltext
- `python texturen.py` holt die Bodentexturen (Poly Haven, CC0; nicht im Repo)

## Ausliefern
1. `python werkstatt/auslieferung.py neu` – erhöht die Version, schreibt die Dateilisten in `sw.js` und meldet fehlende Bilder. Ohne diesen Schritt bekommt die App auf dem Handy die Änderung nicht.
2. Prüfen (unten), dann nach `main`.

## Prüfen
- `node --check <datei>` für jede geänderte Datei
- `node werkstatt/pruefen/kampf.mjs 6` Computer gegen Computer · `node werkstatt/pruefen/feldzug.mjs 1-1,2-5 schwer`
- `NODE_PATH=$(npm root -g) node werkstatt/pruefen/bild.mjs ziel.png "__runenfurt.show('cards')"` Bildschirmfoto in Handygröße (Webserver auf 8123 nötig)
- Adresszusätze: `?auto=schwer` Computer spielt für mich, `speed=8`, `seed=5`, `safe=47,34` iPhone-Ränder; in der Konsole `__runenfurt`

## Stand und offene Punkte
STAND
