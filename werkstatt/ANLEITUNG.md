# Figuren-Werkstatt

Alle Figuren, Gebäude und Kartenbilder von Runenfurt entstehen hier: Python baut Netze (numpy), Blender (als Python-Modul `bpy`) rendert sie mit Cycles.
Grundkörper Mann, Frau, Skelett, Schädel: Blender Studio „Human Base Meshes“ (CC0), aufbereitet in `basis/`.

## Ziel und Ton
Ernste, dreckige dunkle Fantasy – Battle Brothers, alte Buchillustrationen, Historienmalerei. Ein Skelett ist ein echtes Skelett, ein Goblin ein echter Goblin, ein Ritter trägt echte Rüstung.
- **Nicht**: Comic, Knopfaugen, Bonbonfarben, Kulleraugen, runde Spielzeugformen, Neon, lachende Gesichter, polierte Plastikflächen.
- **Nicht**: Entwürfe bekannter Spiele nachbauen. Nur Archetypen aus Sage und Geschichte, eigene Ausgestaltung.
- Alle Menschen sind vollständig bekleidet oder gerüstet (Grundkörper sind nackt!): Frauen immer mit geschlossenem Oberteil und Hose/Rock, praktische Kleidung statt Reizwäsche. Krieger mit bloßem Oberkörper (Barbaren) nur Männer.
- Farbwelt: Eisen, Leder, Knochen, Erde, verwaschenes Tuch. **Teamfarbe** (`S.tuch(team='haupt')`, `S.teammetall()`) auf einer großen, von oben gut sichtbaren Fläche: Rock, Umhang, Schild, Schulter, Satteldecke, Banner. Etwa 15–30 % der Figur. Leuchtendes sparsam.
- **Umriss zuerst**: Im Spiel ist die Figur 70–200 Bildpunkte hoch und von schräg oben (38°) zu sehen. Man muss sie an Haltung, Waffe, Kopfbedeckung und Größe sofort von allen anderen unterscheiden. Waffen, Köpfe, Hände, Schilde 15–40 % größer als echt; Beine kürzer/dicker.

## So geht eine Figur
Datei `figuren/<id>.py` mit `bau() → Einheit`. Zuerst lesen: `kit/__init__.py`, `figuren/kiesel.py`, `wicht.py`, `eisenwaechter.py`, `wurzelmutter.py` (Menschenartige), `keiler.py` (eigenes Gerippe), `aussenturm.py` (Bauwerk). Dann die Teile des Baukastens, die du brauchst:
- `kit/figur.py` `Mensch(art, hoehe, masse, haut, formen, fein)` – art `'mann' | 'frau' | 'skelett'`; `teil`, `starr` (an einen Knochen), `rock`, `umhang`, `guertel`, `huelle` (Kleidung aus dem Körper), `mit_gewicht`; `Haltung()` mit `rumpf, kopf, arm, bein, faust, greif(q, ort, stiel)` (Hand wird per IK an einen Ort gesetzt, Maße in Armlängen im Brustrahmen: x links+, y vorn−, z hoch), `mitgreifen(q, d)` (zweite Hand am selben Stiel).
- `kit/gesicht.py` fertige Köpfe (`altegesicht, orkgesicht, goblingesicht, zwergengesicht, elfengesicht, hagergesicht`, `Gesicht()…`), `kit/ruestung.py` Waffen, Schilde, Helme, Haare, Kleidung, `kit/stoff.py` Werkstoffe, `kit/bewegung.py` Gangarten und Angriffe, `kit/wesen.py` Tiere, Drachen, Golems, Geister, Flügel, Reiter (`Verbund`, `Gemeinsam`, `zusammen`), `kit/netz.py` Netze, `kit/bauwerk.py` Gebäude.
- Rückgabe `Einheit(fig, groesse, anims, halt, schritt, karte, flug, ppu)`; `satz(...)` baut die üblichen Bewegungen. Pflicht: `idle, walk, windup, strike, die`; Anstürmer zusätzlich `run`. Bilder: idle 4, walk 8 (Schwärme 6), windup 4, strike 5–6, die 6. windup und strike laufen je 0,3 s: Ausholen muss am Ende voll gespannt sein, der Treffer liegt bei etwa 40 % von strike. `die` endet flach am Boden.
- `halt='windup'` für Schützen, die zwischen zwei Schüssen im Anschlag bleiben. `flug` = Flügelschläge je Sekunde (Flieger; klein 4, Drache 1.4, Schweber 1.5) statt `schritt`; Flieger sind um ihre Körpermitte auf Höhe 0…groesse gebaut – das Spiel hebt sie hoch und wirft den Schatten. `ppu=64`, ab groesse 3.2 `ppu=48`.
- Fehlt etwas im Baukasten, baue es in deiner Figurdatei. **Ändere den Baukasten (`kit/`) nicht** – andere arbeiten gleichzeitig damit. Echte Fehler darin meldest du in deiner Rückgabe. Teilen sich mehrere deiner Figuren etwas (Pferd, Drache), lege es in `figuren/teile_<gruppe>.py` und importiere es.
- Netze sparsam: eine Figur unter etwa 60 000 Punkten.

## Kartenbild
Datei `karten/<kartenid>.py` mit `szene() → dict(...)` (Beispiele: `karten/wurzelmutter.py`, `wurzelwichte.py`, `eisenwaechter.py`, `kieselbande.py`; Angaben siehe `ausgabe.karte`). Das Bild wird 420×546 gerendert und dann in einen kolorierten Holzschnitt verwandelt (Tuschelinien, Schraffur, gedämpfte Lasuren: `kit/malerei.py stich`). Klare Umrisse, deutliches Licht von einer Seite und große ruhige Flächen tragen dabei am besten.
- Die Figur ist der Held des Bildes: nah dran (Hüfte aufwärts bis Ganzfigur, je nachdem, was sie ausmacht), leicht von unten oder auf Augenhöhe, Gesicht/Kopf im oberen Drittel gut beleuchtet und frei, Waffe ganz oder fast ganz im Bild. Unten rechts und oben links liegen später Kosten und Stufe: dort nichts Wichtiges.
- Eigene Haltung fürs Bild (`Haltung(...)`), die etwas erzählt – nicht einfach die Ruhehaltung. Bei Trupps: Hauptfigur vorn, die anderen dahinter gestaffelt.
- Stimmung wechseln (`gruft wald burg glut frost gift nacht sturm sonne`), passende Kulissen über `extra`.

## Ansehen und prüfen (Pflicht)
`./zeig.sh figur <id>` → `$AUS/<id>.png`: oben vier Haltungen groß, unten 8 Richtungen in Spielgröße mit Feldlinien. `./zeig.sh karte <kartenid>` → `$AUS/k_<id>.webp`. Aufruf mit Bash-`timeout` 600000 (es gibt eine Warteschlange, höchstens zwei laufen gleichzeitig). Mehrere Namen in einem Aufruf sind besser als viele Aufrufe. `POSEN=die:1,walk:.6,idle:0,strike:.2` zeigt andere Haltungen, `WINKEL=60` andere Blickwinkel, `PX=300` geht schneller.
Bild mit dem Read-Werkzeug ansehen und streng urteilen:
1. Erkennt man die Figur in der unteren Reihe sofort? Unterscheidet sie sich von den anderen?
2. Steht sie auf dem Boden, greifen die Hände die Waffe, durchdringt nichts sichtbar (Kleidung/Körper/Waffe), ist nichts nackt oder löchrig?
3. Zeigen windup und strike einen klaren, wuchtigen Angriff in Blickrichtung (−Y)? Sieht der Gang glaubhaft aus? Liegt sie bei `die:1`?
4. Wirkt es ernst, schwer, benutzt – oder noch wie Spielzeug? Dann Haltung, Maße, Werkstoff, Schmutz nachbessern.
Zwei bis vier Runden je Figur sind normal. Erst fertig, wenn du es in ein Spiel setzen würdest, das Geld kostet.
