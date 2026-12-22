"""Runenriesin: Meißel in beiden Händen, über der Schulter der leuchtende Runenstein."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('runenhuene')
    f = e.fig
    h = Haltung(e.anims['idle'][1](0)).rumpf(-4, dreh=20).kopf(12, dreh=-16).bein('L', vor=12, knie=8, seit=7).bein('R', vor=-10, knie=8, seit=8)
    f.stell(h)
    fass_an(f, h, 'R', (-.30, -.46, 1.02), (-.42, -.04, .9), pol=(1, .3, -.5)).mitgreifen('L', .36, pol=(1, .2, -.6))
    stein_ = block(.62, .36, 1.7, 77, .06, .16, 12).gedreht('z', -20).gedreht('y', 6).verschoben(1.05, 1.25, .75)
    runen = summe(rune(i + 1, .13, .16, .05).gedreht('z', -20).gedreht('y', 6).verschoben(.99 - .02 * i, 1.05, 1.25 - .36 * i) for i in range(3))
    return dict(gruppe=[(f, h, (-.05, 0), 30)], extra=[(stein_, S.fels('#5e5b58', '#2b2927', .3)), (runen, S.glut('#6a5ca8', '#a99fd0', 1.2, 4.))], stimmung='nacht', el=0, hoehe=1.72, mitte=1.26, fuell=1.1, belichtung=1.5, team=(.17, .12, .22))
