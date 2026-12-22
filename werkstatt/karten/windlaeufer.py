"""Schwertmeister: abgewandte Schulter, die Klinge neben der Wange auf den Gegner gerichtet, der Umhang steht im Wind."""
from karten import *


def szene():
    e = fig('windlaeufer')
    h = Haltung(e.anims['idle'][1](.2)).dreh('huefte', 'z', -14).rumpf(4, dreh=-24).kopf(2, dreh=30, neig=-3)
    h.bein('L', vor=28, knie=32, seit=10, ein=4).bein('R', vor=-16, knie=34, seit=13, ein=-28)
    h.greif('R', (.20, -.40, -.02), (-.74, -.40, .52), pol=(1, .5, .2)).mitgreifen('L', -.20, (1, -.1, -.6)).faust('R').faust('L')
    h.extra['wind'] = .42
    return dict(gruppe=[(e.fig, h, (.12, 0), 14)], stimmung='sonne', el=0, hoehe=1.90, mitte=1.20, fuell=1.6, saat=5)
