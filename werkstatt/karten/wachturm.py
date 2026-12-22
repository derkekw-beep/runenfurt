"""Wachturm: der Bogenschütze lehnt sich über die Zinnen und zieht aus; unter ihm hängt das Banner am alten Mauerwerk."""
from karten import *
from figuren.aussenturm import schuetze, turm
from figuren.teile_c import bogen_an, bogenschuss
from figuren.teile_tuerme import fuer_karte


def szene():
    f, ruhe, _ = schuetze()
    f.teile = [t for t in f.teile if t.name not in ('bogen', 'griff', 'sehne')]          # hier mit gespannter Sehne und Pfeil
    bogen_an(f, 1.75, .18, .03, (.022, .009), holz=S.holz('#5a3a22'), pfeil=.86)
    stand = Haltung(ruhe).rumpf(10, dreh=-58).kopf(6, neig=4, dreh=54).bein('L', vor=22, seit=14, knie=20).bein('R', vor=-14, seit=12, knie=12)
    zug = bogenschuss(f, ruhe, stand, (.10, -.80, 1.36), (-.13, -.13, 1.55), (.16, -.12, 1))[0](1.)
    k, hoch = 1.62, 2.15
    pfeile = summe([R.pfeil(.80)[0][1].gedreht('x', w).verschoben(x, y, z) + R.pfeil(.80)[1][1].gedreht('x', w).verschoben(x, y, z) for x, y, z, w in ((-1.02, -1.86, 2.25, -118), (.86, -2.0, 1.75, -104))])
    return dict(gruppe=[(f, zug, (.04, -.62, hoch * k), -34, 1.12)], stimmung='sturm', el=-7, hoehe=4.5, mitte=3.45, fuell=1.6, glanz=1.1,
                extra=fuer_karte(turm('heil')[1:], k, (0, 0, 0), 14) + [(pfeile, S.holz('#8a7050'))])
