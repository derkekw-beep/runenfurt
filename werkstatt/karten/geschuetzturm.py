"""Kanonenturm: die Bronzekanone starrt über die Brüstung, der Geschützmeister senkt die Lunte."""
from karten import *
from figuren.geschuetzturm import H, heil
from figuren.teile_tuerme import Gruppe, fuer_karte


def szene():
    e = fig('geschuetzturm')
    o = e.oben
    h = Haltung(o.anims['windup'][1](1.).glied[1]).kopf(-6, dreh=-34, neig=-4)
    k = 1 / o.k
    turm = [t for i, t in enumerate(heil()) if i > 2]
    return dict(gruppe=[(o.fig, Gruppe({}, h), (.10, .05, (H + .10) * k), -24, 1.)], stimmung='glut', el=3, hoehe=3.15, mitte=(H + .10) * k + .66, fuell=1.8, glanz=1.1,
                extra=fuer_karte(turm, k, (0, 0, 0), 10))
