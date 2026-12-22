"""Minotaurus: brüllt zwischen den Pfeilern seines Labyrinths, die Kette am Handgelenk ist gesprengt."""
from karten import *
from figuren.teile_b import schwung


def pfeiler():
    N = Netz(np.zeros((0, 3)), [])
    for x, y, h in ((-1.45, 1.7, 9), (1.75, 2.0, 9), (-2.4, 4.2, 9), (2.7, 4.6, 7)):
        for i in range(h):
            N = N + kasten(.62, .62, .44, .04).genarbt(.012, 5, i).gedreht('z', 3 * (i % 3) - 3).verschoben(x, y, .22 + .445 * i)
    return [(N, S.fels('#5a5048', '#241f1b', .0))]


def szene():
    e = fig('panzerbaer')
    h = Haltung(e.anims['idle'][1](0))
    h.rumpf(6, dreh=20).kopf(-14, dreh=-2).setz('kiefer').dreh('kiefer', 'x', 36)
    h.greif('R', (.30, -.52, -.46), (.16, -.02, 1), pol=(1, .5, -.6)).arm('L', vor=44, seit=26, ein=0, beuge=80).faust('L', 1.1, 1.3)
    schwung(h, 'kL', (.25, -.10, -1))
    schwung(h, 'kR', (-.10, .05, -1))
    return dict(gruppe=[(e.fig, h, (.32, 0), -34)], stimmung='glut', el=-5, hoehe=2.40, mitte=1.42, extra=pfeiler(), fuell=1.4)
