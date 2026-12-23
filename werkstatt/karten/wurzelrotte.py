"""Goblinrotte: Goblins mit Hackmessern und Speergoblins stürmen gemeinsam heran."""
from karten import *
from figuren.teile_f import lege


def szene():
    w, d = fig('wicht'), fig('dornwerfer')
    wa, da = w.anims, d.anims
    vorn = Haltung(wa['walk'][1](.3)).rumpf(24, dreh=-12).kopf(-26, dreh=12)
    lege(w.fig, vorn, 'R', (-.40, -.20, 1.12), (-.30, .10, 1), pol=(1, .3, -.6))
    gruppe = [(w.fig, vorn, (.06, 0), -4), (d.fig, da['walk'][1](.6), (.74, .60), -30), (d.fig, da['idle'][1](.1), (-.98, 1.25), -14), (w.fig, wa['windup'][1](1), (.20, 1.60), -4), (d.fig, da['windup'][1](1), (1.30, 1.9), -24), (w.fig, wa['walk'][1](.7), (-1.45, 2.1), -4), (w.fig, wa['walk'][1](.1), (.66, 2.6), -20)]
    return dict(gruppe=gruppe, stimmung='nacht', el=9, hoehe=1.78, mitte=.92, fuell=1.4)
