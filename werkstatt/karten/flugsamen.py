"""Fliegender Sarg: Geisterfledermäuse stürzen mit ihm herab, der Deckel klafft, der Tote greift schon heraus."""
from karten import *


def szene():
    e = fig('flugsamen')
    h = Haltung(e.anims['idle'][1](.12)).dreh('sarg', 'x', 46).dreh('sarg', 'y', 6).dreh('deckel', 'y', -24)
    h.dreh('arm', 'y', 40).dreh('arm', 'x', 22).dreh('arm2', 'y', 58).dreh('arm2', 'x', -6).dreh('schaedel', 'x', -34).dreh('schaedel', 'z', 16)
    h.extra['auf'] = .30
    for i, a in ((1, 14), (2, -10), (3, 8), (4, -6)):
        h.dreh(f'f{i}', 'x', -40).dreh(f'f{i}', 'z', a)
    return dict(gruppe=[(e.fig, h, (.04, .0, 1.42), -26)], stimmung='nacht', el=-3, hoehe=2.6, mitte=2.12, fuell=2.2, belichtung=1.3, saat=11)
