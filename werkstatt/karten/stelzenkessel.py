"""Goblin-Kriegsmaschine stapft durch die Bresche, die Säge erhoben."""
from karten import *


def szene():
    e = fig('stelzenkessel')
    kessel, lenker = e.anims['walk'][1](.12).glied
    h = Haltung(kessel).dreh('sa1', 'x', -34).dreh('sa2', 'x', -20).dreh('sa1', 'z', -12).dreh('ga2', 'x', -16).dreh('za', 'z', 20).dreh('zb', 'z', -20)
    schutt = quaderschutt(1.2, 40, 3, .7).verschoben(-1.9, 2.2, 0) + quaderschutt(1.2, 40, 4, .8).verschoben(2.1, 2.4, 0) + quaderschutt(.6, 9, 6, .1).skaliert(.7).verschoben(.9, -.7, 0)
    return dict(gruppe=[(e.fig, Gemeinsam(h, Haltung(lenker).kopf(-4, dreh=14)), (.16, 0), -10)], stimmung='sturm', el=-3, hoehe=3.15, mitte=1.58, extra=[(schutt, S.fels('#6e675c', '#2e2a25'))], fuell=3.5)
