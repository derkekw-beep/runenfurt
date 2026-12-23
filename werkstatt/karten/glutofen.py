"""Ofengolem: das Rostgebiss aufgerissen, Glut im Schlund, Funken über dem Schornstein."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('glutofen')
    h = (Haltung(e.anims['idle'][1](0))
         .dreh('brust', 'x', -2).dreh('kiefer', 'x', -20).dreh('brust', 'z', 8).dreh('oarm.R', 'x', -66).dreh('oarm.R', 'y', 20)
         .dreh('uarm.R', 'x', -44).dreh('oarm.L', 'x', -6).dreh('oarm.L', 'y', -16).dreh('uarm.L', 'x', -26).dreh('oschenkel.R', 'x', -18)
         .dreh('uschenkel.R', 'x', 22))
    rg = np.random.default_rng(3)
    funken = summe(stein(rg.uniform(.006, .016), i, 0, 6).verschoben(.12 + rg.normal() * .22, .2 + rg.normal() * .2, 1.75 + rg.uniform(-.1, .55)) for i in range(34))
    return dict(gruppe=[(e.fig, h, (.07, 0), -22)], extra=[(funken, S.glut('#ff7a1c', '#ffe0a0', 9.))], stimmung='glut', el=-4, hoehe=2.10, mitte=.98, fuell=1.8, belichtung=1.25, team=(.26, .08, .06))
