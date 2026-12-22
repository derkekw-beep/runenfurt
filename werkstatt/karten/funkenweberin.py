"""Feuermagier: hält dem Betrachter das Feuer entgegen, hinter ihm brennt es."""
from karten import *
from figuren.teile_e import feuerstelle


def szene():
    e = fig('funkenweberin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(4, dreh=22).kopf(-8, dreh=-34, neig=4)
    h.greif('R', (.52, -.52, -.22), (.95, -.15, .20), pol=(.6, .6, -1)).greif('L', (.10, -.62, -.42), (.9, -.2, .3), pol=(.7, .5, -1)).faust('R', .22, .1).faust('L', .30, .2)
    h.extra.update(ball=.62, feuer=.8)
    return dict(gruppe=[(e.fig, h, (.02, 0), 14), (feuerstelle(9, 1.5, .22, .45, 2), Haltung(), (-1.35, 2.4), 0), (feuerstelle(8, 1.2, .20, .40, 5), Haltung(), (1.55, 3.0), 0)],
                stimmung='glut', el=-3, hoehe=1.52, mitte=1.36, fuell=1.25)
