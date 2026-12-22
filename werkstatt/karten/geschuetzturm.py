"""Kanonenturm: die Bronzekanone starrt über die Brüstung, der Geschützmeister hebt die glimmende Lunte."""
from karten import *
from figuren.geschuetzturm import H, heil
from figuren.teile_tuerme import Gruppe, fuer_karte, haltung_an


def szene():
    o = fig('geschuetzturm').oben
    meister = o.fig.g[1][0]
    h = Haltung().rumpf(8, dreh=-10).kopf(-20, dreh=-14, neig=4).dreh('huefte', 'z', 22).bein('L', vor=16, knie=18, seit=10).bein('R', vor=-12, knie=12, seit=10)
    haltung_an(meister, h, 'R', (-.46, -.30, 1.66), (-.22, -.30, 1), (1, .3, -.4)).arm('L', vor=62, seit=24, beuge=24).faust('R').faust('L', .3, .3)
    k = 1 / o.k
    boden_ab = heil()[3:]                                # ohne Erdfleck und Gras: der Turm ragt aus dem Bild heraus
    return dict(gruppe=[(o.fig, Gruppe({}, h), (.16, .05, (H + .10) * k), -24, 1.)], stimmung='glut', el=3, hoehe=2.85, mitte=(H + .10) * k + .74, fuell=3.4, glanz=1.1, belichtung=1.2,
                extra=fuer_karte(boden_ab, k, (0, 0, 0), 10))
