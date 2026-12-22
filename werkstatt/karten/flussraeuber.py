"""Barbaren: fünf Männer kommen aus dem Rauch, der vorderste hat das Schwert schon auf der Schulter."""
from karten import *
from figuren.raeuber import breitschwert
from figuren.teile_i import neu_gegriffen


def szene():
    e = fig('raeuber')
    a = e.anims
    neu_gegriffen(e.fig, 'R', breitschwert(), 1.30, 80)
    h = Haltung(a['idle'][1](.2)).rumpf(8, dreh=10).kopf(-6, dreh=-8, neig=4)
    h.bein('L', vor=22, knie=20, seit=12, ein=-8).bein('R', vor=-14, knie=14, seit=12, ein=-24)
    h.greif('R', (.16, -.42, -.30), (.02, .46, .88), pol=(1, .3, -.9)).arm('L', vor=16, seit=26, beuge=48, ein=24)
    zweiter = Haltung(a['walk'][1](.2)).kopf(-4, dreh=-10)
    dritter = Haltung(a['walk'][1](.7)).kopf(-6, dreh=16).greif('R', (.36, -.40, .30), (.45, -.10, .90), pol=(1, .3, -.4))
    return dict(gruppe=[(e.fig, h, (.12, 0), 14), (e.fig, zweiter, (-1.0, .95), 20), (e.fig, dritter, (1.18, 1.35), -14), (e.fig, a['idle'][1](.7), (-.62, 2.5), 8), (e.fig, a['walk'][1](.45), (.92, 2.9), -6)],
                stimmung='sturm', el=1, hoehe=2.10, mitte=1.15, fuell=1.3, saat=4)
