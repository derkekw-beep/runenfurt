"""Pechturm: oben auf dem Gerüst reißt der tote Pechknecht die brennende Kelle aus dem Kessel."""
from karten import *
from figuren.kesselturm import *


def szene():
    fig, warten, schoepfen, hoch, wurf = pechknecht()
    b = Buehne(1 / KNOCHENMANN, -20, (.02, .25, 0))
    boden_ = BRETT / KNOCHENMANN
    h = Haltung(hoch).rumpf(4, dreh=-20).kopf(12, dreh=26, neig=6)
    r = norm(v3(.16, -.12, 1.))
    setze(fig, h, 'R', (-.34, -.34, 1.36), r, pol=(1, .4, -.4))
    fest(h.mitgreifen('L', -.36), 'L', 'R')
    fig.stell(h)
    extra = b.teile([(n.verschoben(0, 0, BRETT), s) for n, s in kessel()] + geruest('heil'))
    rg = np.random.default_rng(5)
    funken = summe([stein(rg.uniform(.006, .015), i, 0, 6).verschoben(*rg.normal((0, 0, boden_ + 1.25), (.42, .30, .42))) for i in range(46)])
    tropfen = summe([stein((.016, .016, .034), i, 0, 8).verschoben(-.26 + .01 * i, -.05 + .02 * i, boden_ + 1.95 - .13 * i) for i in range(5)])
    glut_ = drehteil([(.26, .19), (.12, .205), (0, .21)], 26, deckel=False).skaliert(1.12).verschoben(*(KESSEL + (0, 0, BRETT + .006)))
    extra += b.teile([(glut_, S.lava('#120c08', '#ff5a10', 7., 14., .16))])
    extra += [lampe((1.5, -2.6, boden_ + .7), (0, 0, boden_ + 1.1), 1.3, 7.), lampe((-1.6, -2.2, boden_ + 2.6), (0, 0, boden_ + 1.2), .8, 5., '#ffe2c0')]
    return dict(gruppe=[b.figur(fig, h, STAND + (0, 0, BRETT), 0, KNOCHENMANN)], stimmung='nacht', el=-2, hoehe=2.35, mitte=boden_ + 1.02, extra=extra + [(funken + tropfen, S.glut('#ff6a1c', '#ffd090', 8.))], glanz=1.1, saat=4)
