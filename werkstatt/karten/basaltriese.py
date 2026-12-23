"""Steingolem: hebt die Faust, im gespaltenen Leib glimmt der Kern."""
from karten import *


def szene():
    e = fig('basaltriese')
    h = (Haltung(e.anims['idle'][1](0))
         .dreh('brust', 'z', 12).dreh('brust', 'x', -8).dreh('kopf', 'x', 14).dreh('kopf', 'z', -10).dreh('oarm.L', 'x', -6).dreh('oarm.L', 'y', -6)
         .dreh('uarm.L', 'x', -34))
    h.dreh('oarm.R', 'y', 24).dreh('oarm.R', 'x', -14).dreh('uarm.R', 'x', -108).dreh('uarm.R', 'y', -10).dreh('oschenkel.R', 'x', -20).dreh('uschenkel.R', 'x', 24).dreh('fuss.R', 'x', -4)
    return dict(gruppe=[(e.fig, h, (0, 0), -20)], stimmung='glut', el=-7, hoehe=2.38, mitte=1.14, fuell=1.6, belichtung=1.3, team=(.30, .10, .06))
