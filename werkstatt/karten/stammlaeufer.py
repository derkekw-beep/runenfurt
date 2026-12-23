"""Rammbock: die zwei Barbaren rennen auf den Betrachter zu, der eiserne Widderkopf füllt den Vordergrund."""
from karten import *


def szene():
    e = fig('stammlaeufer')
    return dict(gruppe=[(e.fig, e.anims['run'][1](.18), (.10, .95), -24)], stimmung='burg', el=9, hoehe=2.30, mitte=1.08, fuell=1.6, saat=9)
