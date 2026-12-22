"""Segensturm: die Ordensfrau steht mit gesenkter Armbrust hinter den Kerzen der Brüstung, neben ihr hängt die große Glocke im Abendlicht."""
from karten import *
from figuren.segensturm import H, heil
from figuren.teile_c import setze
from figuren.teile_tuerme import fuer_karte


def szene():
    o = fig('segensturm').oben
    k, f = 1 / o.k, o.fig.h / 1.8
    boden = (H + .05) * k
    h = Haltung(o.anims['windup'][1](1.)).kopf(4, dreh=-26, neig=-4)
    h = setze(o.fig, h, 'R', np.array((-.12, -.34, 1.20)) * f, (.06, -1, .10), (1, .4, -.35)).mitgreifen('L', .36, (.5, .2, -1))
    return dict(gruppe=[(o.fig, h, (-.42, -.42, boden), 44, 1.10)], stimmung='sonne', el=-2, hoehe=3.10, mitte=boden + 1.10, fuell=2., glanz=1.1, blass=.85,
                extra=fuer_karte(heil()[3:], k, (.34, 0, 0), 0))
