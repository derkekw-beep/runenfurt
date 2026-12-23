"""Berserker: brüllt mitten im Sprung in die Reihen, ein Beil hoch, eines tief hinten, hinter ihm Glut und Rauch."""
from karten import *
from figuren.teile_i import mund_auf


def szene():
    e = fig('wueterich')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(20, dreh=-14, neig=4).kopf(-12, dreh=4, neig=-6)
    h.bein('L', vor=44, knie=52, seit=14, ein=-6).bein('R', vor=-26, knie=40, seit=16, ein=-24)
    h.greif('R', (.52, -.40, -.10), (-.16, -.12, .97), pol=(1, .3, -.2)).greif('L', (.26, -.52, -.52), (-.10, -.60, .72), pol=(1, .5, -.2))
    return dict(gruppe=[(e.fig, mund_auf(h, 24), (.16, 0), 14)], stimmung='glut', el=-2, hoehe=1.86, mitte=1.12, fuell=1.8, saat=3)
