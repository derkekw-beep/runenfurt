"""Riesenskelett: ragt über die Ruine, die Faust zum Schlag erhoben, die Bombe in der anderen Hand."""
from karten import *
from figuren.teile_d import fest


def szene():
    e = fig('fasstraeger')
    h = Haltung(e.anims['idle'][1](0)).rumpf(14, neig=6, dreh=-14).kopf(-6, neig=-4, dreh=18).dreh('kiefer', 'x', 16)
    h.greif('R', (.44, -.20, .58), (.2, .1, 1), pol=(1, .2, -.2)).greif('L', (.30, -.46, -.62), (.1, -.35, 1), rahmen='welt', pol=(1, .5, -.2))
    fest(h, 'R')
    return dict(gruppe=[(e.fig, h, (.02, 0), -10)], stimmung='sturm', el=-6, hoehe=2.85, mitte=1.60, fuell=2.2, belichtung=1.2, saat=2)
