"""Lauernder Busch: zwischen echten Büschen glimmen Augen, im Hintergrund zieht ein ahnungsloser Wächter vorbei."""
from karten import *
from karten.blasrohrwicht import farn


def szene():
    e, w = fig('wanderbusch'), fig('eisenwaechter')
    h = Haltung(e.anims['idle'][1](.1))
    wache = Haltung(w.anims['walk'][1](.3))
    extra = farn((-1.0, .7, -.05), .9, 11) + farn((1.05, .75, -.05), 1.0, 12) + farn((-.62, -.75, -.1), .42, 13)
    return dict(gruppe=[(e.fig, h, (.0, 0), -8), (w.fig, wache, (.95, 4.4), 118)], stimmung='nacht', el=4, hoehe=1.62, mitte=.74, extra=extra, fuell=1.2, glanz=.9)
