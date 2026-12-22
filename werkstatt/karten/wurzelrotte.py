"""Goblinrotte: Goblins mit Hackmessern und Speergoblins stürmen gemeinsam heran."""
from karten import *


def szene():
    w, d = fig('wicht'), fig('dornwerfer')
    wa, da = w.anims, d.anims
    vorn = Haltung(wa['walk'][1](.3)).greif('R', (.48, .05, .55), (.35, -.15, .95)).rumpf(30, dreh=-12).kopf(-30, dreh=12)
    gruppe = [(w.fig, vorn, (-.16, 0), -6), (d.fig, da['walk'][1](.6), (.60, .55), -30), (d.fig, da['idle'][1](.1), (-.74, 1.15), -14), (w.fig, wa['windup'][1](1), (.12, 1.50), -4), (d.fig, da['windup'][1](1), (1.30, 1.9), -24), (w.fig, wa['walk'][1](.7), (-1.45, 2.1), -4), (w.fig, wa['walk'][1](.1), (.66, 2.6), -20)]
    return dict(gruppe=gruppe, stimmung='nacht', el=9, hoehe=1.72, mitte=.88, fuell=1.4)
