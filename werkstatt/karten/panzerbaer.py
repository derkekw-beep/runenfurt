"""Minotaurus: brüllt zwischen den Pfeilern seines Labyrinths, die Axt in beiden Händen."""
from karten import *
from figuren.teile_b import schwung, zehenstand


def pfeiler():
    N = Netz(np.zeros((0, 3)), [])
    for x, y, h in ((-1.45, 1.7, 9), (1.75, 2.0, 9), (-2.4, 4.2, 9), (2.7, 4.6, 7)):
        for i in range(h):
            N = N + kasten(.62, .62, .44, .04).genarbt(.012, 5, i).gedreht('z', 3 * (i % 3) - 3).verschoben(x, y, .22 + .445 * i)
    return [(N, S.fels('#5a5048', '#241f1b', .0))]


def szene():
    e = fig('panzerbaer')
    h = Haltung(e.anims['idle'][1](0))
    h.rumpf(6, dreh=20).kopf(0, dreh=-26).setz('kiefer').dreh('kiefer', 'x', 26)
    h.greif('R', (.34, -.46, -.56), (.16, -.12, 1), pol=(1, .5, -.5)).arm('L', vor=44, seit=26, ein=0, beuge=80).faust('L', 1.1, 1.3)
    schwung(h, 'kL', (.25, -.10, -1))
    schwung(h, 'kR', (-.10, .05, -1))
    return dict(gruppe=[(e.fig, h, (.30, 0), -10)], stimmung='glut', el=-5, hoehe=2.62, mitte=1.36, extra=pfeiler(), fuell=1.4)
