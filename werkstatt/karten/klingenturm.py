"""Klingenturm: die Vermummte hebt eine Klinge zum Wurf; hinter ihr steht das Rad mit den acht Klingen wie ein schwarzer Schein."""
from karten import *
from figuren.klingenturm import H, heil, klingenrad
from figuren.teile_tuerme import fuer_karte, haltung_an


def szene():
    o = fig('klingenturm').oben
    k, f = 1 / o.k, o.fig.h / 1.8
    boden = (H + .07) * k
    h = Haltung(o.anims['windup'][1](1.)).rumpf(4, dreh=-22).kopf(4, dreh=18, neig=4)
    h.bein('L', vor=54, knie=66, seit=14).bein('R', vor=-10, knie=40, seit=16, ein=-24)
    haltung_an(o.fig, h, 'R', np.array((-.52, .04, 1.62)) * f, (-.20, .35, .90), (1, .5, -.4)).faust('R')
    haltung_an(o.fig, h, 'L', np.array((.14, -.44, 1.02)) * f, (.62, -.30, .60), (1, .3, -.7)).faust('L')
    h.extra.update(messerR=1, messerL=1)
    gross = 1.15                                         # das Rad ist im Bild etwas größer als am Turm und steht aufrecht
    rad = fuer_karte(klingenrad((0, 0, H + .92), kipp=0), k * gross, (0, .66 * k, (1 - gross) * H * k))
    return dict(gruppe=[(o.fig, h, (.0, -.22, boden), -10, 1.12)], stimmung='gruft', el=-2, hoehe=3.15, mitte=boden + .98, fuell=2.4, glanz=1., belichtung=1.15,
                extra=fuer_karte(heil(rad=False)[4:], k, (0, 0, 0), 4) + rad)
