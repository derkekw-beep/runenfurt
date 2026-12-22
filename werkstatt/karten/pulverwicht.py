"""Sprenggoblin schleicht heran, die gezündete Bombe vor dem Bauch; die Lunte beleuchtet sein Gesicht, hinter ihm ragt das Pulverfass."""
from karten import *
from figuren.teile_f import flamme


def szene():
    e = fig('pulverwicht')
    h = Haltung(e.anims['idle'][1](0)).rumpf(26, dreh=-8).kopf(-24, dreh=10, neig=-8).dreh('kiefer', 'x', 14).bein('L', vor=48, knie=52, seit=16)
    drehung = -14
    e.fig.stell(h)
    lunte = next(T for T in e.fig.teile if T.name == 'wurffunke').netz.v.mean(0)
    funke = rot('z', drehung) @ e.fig.punkt('hand.R', lunte)
    truemmer = quaderschutt(1.0, 26, 3, .5).skaliert(.8).verschoben(-1.5, 2.2, 0) + quaderschutt(1.0, 26, 4, .6).skaliert(.8).verschoben(1.7, 2.0, 0)
    extra = [(truemmer, S.fels('#5a4e44', '#241c18')), (flamme(.75, 4).verschoben(*funke), S.glut('#f07818', '#ffd890', 9.))]
    return dict(gruppe=[(e.fig, h, (0, 0), drehung)], stimmung='glut', el=-1, hoehe=1.36, mitte=.92, extra=extra, fuell=1.2)
