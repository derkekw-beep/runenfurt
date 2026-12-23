"""Kartenbilder: je Karte eine Datei karten/<kartenid>.py mit szene() → dict(gruppe=[(fig, haltung, (x, y), drehung, maßstab)], stimmung=…, el=…, hoehe=…, mitte=…, extra=…) für ausgabe.karte."""
import importlib
from kit import *
from kit.bauwerk import *
from kit import ausgabe as O
def fig(n): return importlib.import_module('figuren.' + n).bau()
# Tuch und Wappenfarbe je Volk (im Spiel tragen alle die Farbe ihrer Seite, auf den Bildern ihre eigene). Eine Szene kann mit team=… abweichen.
VOLK = {
    (.12, .17, .26): 'eisenwaechter erzritter grenzwache wachkiste distelritter torknacker wachturm geschuetzturm splitterjaeger brockenwerfer jungfuerst',      # Königliche: Schieferblau
    (.17, .145, .11): 'kieseltrio kieselbande geroellfeld kieselhaufen schildknappen zuendler sprengkaefer fasstraeger wurzelkoenig nebelschleicher flugsamen nebelrochen rochenbrut laternenfisch kesselturm',   # Tote: Leichentuch
    (.24, .13, .07): 'wurzelwichte wichtwurf wurzelfluch maulwurfshuegel erdloch dornwerfer wurzelrotte blasrohrwicht knallfrosch pulverwicht segelwicht astriese stelzenkessel hornbulle keilerrotte',   # Goblins: Rost
    (.13, .17, .10): 'waldlaeufer sternschuetzin wanderbusch rankenreiterin schuetzenbund sichelwerfer',      # Wald: Flechtengrün
    (.24, .08, .06): 'flussraeuber raeuberlager hohlstamm sturmbrueder wueterich trommelschlaeger kriegstrommel klingentaenzerin hammerschmied stammlaeufer panzerbaer wolfszwinger',   # Nordleute: Ochsenblut
    (.17, .12, .22): 'wurzelmutter fluchweberin falterhueterin schattenjaegerin blitzfaenger trugbild widerhall sternenschlund kraftquell klingenturm',      # Hexen und Schatten: fahles Violett
    (.27, .25, .21): 'feldheilerin heilquell segensturm flussmoench weitschuetzin sternschlag',      # Orden: ungebleichtes Leinen
}
TUCH = {k: f for f, ids in VOLK.items() for k in ids.split()}
def mach(id, ziel, px=None, proben=48):
    d = importlib.import_module('karten.' + id).szene(); g = d.pop('gruppe')
    if id in TUCH: d.setdefault('team', tuple(1.3 * x for x in TUCH[id]))
    O.karte(id, g, ziel, px=px, proben=proben, **d)
