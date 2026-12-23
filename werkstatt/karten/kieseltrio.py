"""Skelette: drei Tote schleichen aus dem Unterholz, der vorderste greift nach dem Betrachter."""
from karten import *
from figuren.teile_d import finger_richten


def szene():
    e = fig('kiesel')
    finger_richten(e.fig)
    a, ruhe = e.anims, e.anims['idle'][1](0)
    vorn = Haltung(ruhe).rumpf(30, neig=-5, dreh=26).kopf(-28, neig=9, dreh=-20).dreh('kiefer', 'x', 16)
    vorn.greif('R', (.30, -.56, -.30), (.42, -.42, .80), pol=(1, .5, -.4)).arm('L', vor=58, seit=20, beuge=44, hand=(-42, 0, 0)).faust('L', .30, .15)
    vorn.bein('L', vor=36, knie=34, seit=6).bein('R', vor=-20, knie=22, seit=8)
    links = Haltung(a['walk'][1](.62)).kopf(-6, dreh=16).dreh('kiefer', 'x', 10)
    rechts = Haltung(a['windup'][1](1.)).kopf(-6, dreh=-6).dreh('kiefer', 'x', 12)
    return dict(gruppe=[(e.fig, vorn, (.06, -.1), -10), (e.fig, links, (-.80, 1.75), 0), (e.fig, rechts, (.74, 1.25), -34)], stimmung='wald', el=1, hoehe=1.66, mitte=.90, fuell=1.9, belichtung=1.2, saat=3)
