"""Nordkrieger: zwei Hünen unter Wolfsschädeln im Schneetreiben, die Äxte schlagbereit."""
from karten import *
from figuren.sturmbruder import breitaxt
from figuren.teile_i import neu_gegriffen


def szene():
    e = fig('sturmbruder')
    a = e.anims
    neu_gegriffen(e.fig, 'R', breitaxt(), 1.12, -90)
    h = Haltung(a['idle'][1](.2)).rumpf(10, dreh=12).kopf(-12, dreh=-66, neig=3)
    h.bein('L', vor=22, knie=22, seit=13, ein=-8).bein('R', vor=-14, knie=16, seit=13, ein=-24)
    h.greif('R', (.26, -.40, -.74), (.30, -.14, .94), pol=(1, .4, -.6)).mitgreifen('L', -.44, (1, .3, -.7))
    hinten = Haltung(a['windup'][1](1.)).kopf(0, dreh=30)
    return dict(gruppe=[(e.fig, h, (.16, 0), 20), (e.fig, hinten, (-.92, 1.6), 6)], stimmung='frost', el=-1, hoehe=2.20, mitte=1.30, belichtung=.98, fuell=1.7, saat=2)
