"""Armbrustgarde: drei Söldnerinnen in Schussordnung; die Anführerin hebt eben die Armbrust, die anderen zielen schon."""
from karten import *


def szene():
    e = fig('bolzenschuetzin')
    a = e.anims
    h = Haltung(a['idle'][1](.2)).rumpf(4, dreh=4).kopf(-6, neig=4, dreh=-10)
    h.greif('R', (.02, -.42, -.52), (-.60, -.68, .34), pol=(1, .5, -.6)).mitgreifen('L', .40)
    return dict(gruppe=[(e.fig, h, (.0, 0), 8), (e.fig, a['windup'][1](1), (-.86, 1.05), 14), (e.fig, a['windup'][1](.8), (.92, 1.25), -8)],
                stimmung='sturm', el=-3, hoehe=1.95, mitte=1.12, fuell=1.8)
