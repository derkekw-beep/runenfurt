"""Stachelriese: kommt durch die Gruft auf den Betrachter zu, die dornige Schulter voran."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('dornenkoloss')
    f = e.fig
    h = Haltung(e.anims['idle'][1](0)).rumpf(18, dreh=-24).kopf(-6, dreh=20).bein('L', vor=34, knie=34, seit=13).bein('R', vor=-16, knie=24, seit=14)
    f.stell(h)
    fass_an(f, h, 'L', (.34, -.62, 1.02), (-.9, -.2, .4), pol=(1, .1, -.1))
    fass_an(f, h, 'R', (-.72, -.02, .80), (.3, -.9, .2), pol=(1, .6, .1))
    return dict(gruppe=[(f, h, (.0, 0), -8)], stimmung='gruft', el=-5, hoehe=2.0, mitte=1.16, fuell=2.6, belichtung=1.75, glanz=2.2, dunst=1.5, team=(.30, .09, .06))
