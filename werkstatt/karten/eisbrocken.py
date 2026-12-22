"""Eisgolem: stapft durch den Schneesturm, der Schädel des Ritters starrt aus dem Eis."""
from karten import *


def szene():
    e = fig('eisbrocken')
    h = (Haltung(e.anims['idle'][1](0))
         .dreh('brust', 'z', 16).dreh('kopf', 'z', -10).dreh('oarm.R', 'x', -42).dreh('oarm.R', 'y', 10).dreh('uarm.R', 'x', -38)
         .dreh('oarm.L', 'x', 10).dreh('oschenkel.R', 'x', -22).dreh('uschenkel.R', 'x', 26).dreh('fuss.R', 'x', -4).dreh('oschenkel.L', 'x', 16))
    return dict(gruppe=[(e.fig, h, (.03, 0), -16)], stimmung='frost', el=-3, hoehe=1.80, mitte=.96, fuell=1.0)
