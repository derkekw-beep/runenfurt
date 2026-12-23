"""Moorschleim: bäumt sich im Sumpf auf, das Gerippe streckt die Hand aus; daneben kriechen die kleineren heran."""
from karten import *


def szene():
    e, m, k = fig('kraftkloss'), fig('kraftkloss_mittel'), fig('kraftkloss_k')
    h = Haltung(e.anims['idle'][1](0)).dreh('oarm.L', 'x', -30).dreh('uarm.L', 'x', -20)
    h.extra.update(hoch=1.08, vor=.12)
    return dict(gruppe=[(e.fig, h, (.05, 0), -12), (m.fig, m.anims['walk'][1](.2), (.98, 1.7), -30, .95), (k.fig, k.anims['walk'][1](.45), (-.50, -.72), -4, .60)], stimmung='gift', el=2, hoehe=1.92, mitte=.80, fuell=1.7, belichtung=1.35, team=(.24, .08, .06))
