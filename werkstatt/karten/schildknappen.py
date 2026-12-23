"""Skelettwachen: drei Tote rücken Schild an Schild vor, der mittlere stößt zu."""
from karten import *


def szene():
    e = fig('schildknappe')
    ruhe = Haltung(e.anims['idle'][1](0))
    vorn = Haltung(ruhe).rumpf(14, neig=-4, dreh=-22).kopf(-14, neig=6, dreh=20).dreh('kiefer', 'x', 12)
    vorn.greif('R', (.34, .02, .34), (-.62, -1, -.08), pol=(1, .6, .1)).greif('L', (.52, -.44, -.40), (.10, 0, 1), pol=(1, .3, -.8))
    links = Haltung(ruhe).rumpf(16, dreh=-10).kopf(-14, dreh=14).greif('R', (.25, -.30, -.10), (-.05, -.55, .85)).greif('L', (.04, -.62, -.20), (0, 0, 1), pol=(1, .3, -.8))
    rechts = Haltung(ruhe).rumpf(10, dreh=-16).kopf(-8, dreh=8).greif('R', (.25, -.30, .05), (.05, -.22, 1)).greif('L', (.10, -.64, -.22), (0, 0, 1), pol=(1, .3, -.8)).dreh('kiefer', 'x', 14)
    return dict(gruppe=[(e.fig, vorn, (-.02, -.1), -14), (e.fig, links, (-.86, .95), -4), (e.fig, rechts, (.82, 1.10), -20)], stimmung='sturm', el=1, hoehe=1.72, mitte=1.00, fuell=2.1, belichtung=1.2, saat=1)
