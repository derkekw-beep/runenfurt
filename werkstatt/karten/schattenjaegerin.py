"""Schattenjägerin: im Ausfallschritt, Bogen quer unter dem Blick, der Umhang reißt im Sturm nach hinten."""
from karten import *
from figuren.teile_c import setze


def szene():
    e = fig('schattenjaegerin')
    f = e.fig.h / 1.8
    h = Haltung(e.anims['windup'][1](1)).kopf(-6, neig=-4, dreh=56)
    achse = (-.93, .0, .36)
    setze(e.fig, h, 'L', (.02 * f, -.84 * f, 1.18 * f), achse, (.8, .2, -.8))
    setze(e.fig, h, 'R', (-.14 * f, .02 * f, 1.26 * f), achse, (1, .4, .5))
    h.extra['wind'] = .45
    return dict(gruppe=[(e.fig, h, (-.12, 0), 30)], stimmung='sturm', el=-3, hoehe=1.70, mitte=1.12, fuell=1.8)
