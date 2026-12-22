"""Segensturm: die Ordensfrau legt über Kerzen hinweg an, über ihr hängt die große Glocke im Abendlicht."""
from karten import *
from figuren.segensturm import H, heil
from figuren.teile_tuerme import fuer_karte


def szene():
    o = fig('segensturm').oben
    k = 1 / o.k
    h = Haltung(o.anims['windup'][1](1.))
    return dict(gruppe=[(o.fig, h, (.02, -.42, (H + .05) * k), -26, 1.10)], stimmung='sonne', el=-2, hoehe=3.45, mitte=(H + .05) * k + 1.10, fuell=1.5, glanz=1.1,
                extra=fuer_karte(heil()[3:], k, (0, 0, 0), 6))
