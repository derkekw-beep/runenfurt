"""Klingenturm: die Vermummte kauert über dem Abgrund, eine Klinge zum Wurf erhoben; hinter ihr steht das Klingenrad wie ein schwarzer Schein."""
from karten import *
from figuren.klingenturm import H, heil
from figuren.teile_tuerme import fuer_karte


def szene():
    o = fig('klingenturm').oben
    k = 1 / o.k
    h = Haltung(o.anims['windup'][1](1.)).rumpf(4, dreh=-40).kopf(2, dreh=36, neig=4)
    h.bein('L', vor=54, knie=66, seit=14).bein('R', vor=-10, knie=40, seit=16, ein=-24)
    h.greif('R', (.62, .10, .66), (.28, .45, .85), pol=(1, .3, .1)).greif('L', (.12, -.80, -.12), (-.55, -.55, .60), pol=(1, .3, -.7)).faust('R').faust('L')
    h.extra.update(messerR=1, messerL=1)
    return dict(gruppe=[(o.fig, h, (.0, -.22, (H + .07) * k), -14, 1.12)], stimmung='nacht', el=-3, hoehe=3.0, mitte=(H + .07) * k + .82, fuell=2.2, glanz=1.1,
                extra=fuer_karte(heil()[4:], k, (0, 0, 0), 4))
