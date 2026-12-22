"""Kanonenriese: das Rohr spricht – Mündungsfeuer, Rückstoß, Pulverrauch."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('brockenwerfer')
    h = e.anims['strike'][1](.12)
    rauch = summe(kugel((r, r, r * .85), 20, 14, p).genarbt(r * .30, 2.2 / r, i) for i, (p, r) in enumerate((((-1.0, -.62, 1.80), .20), ((-1.28, -.40, 1.95), .24), ((-.90, -.30, 2.12), .22), ((.62, .75, 1.75), .20), ((.80, .95, 1.98), .26))))
    return dict(gruppe=[(e.fig, h, (.18, 0), -34)], extra=[(rauch, S.geist('#8a7d70', .35, .35))], stimmung='burg', el=-4, hoehe=2.02, mitte=1.32, fuell=1.6, belichtung=1.2)
