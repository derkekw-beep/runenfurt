"""Goblins: vier hagere Plünderer schleichen aus dem Unterholz, der vorderste hat das Hackmesser schon erhoben."""
from karten import *
from figuren.teile_f import lege


def szene():
    e = fig('wicht')
    a = e.anims
    vorn = Haltung(a['walk'][1](.05)).rumpf(34, neig=6, dreh=-16).kopf(-30, neig=-10, dreh=14)
    lege(e.fig, vorn, 'R', (-.34, -.34, 1.02), (.45, .05, 1), pol=(1, .3, -.6))
    lauert = Haltung(a['idle'][1](.4)).rumpf(30, dreh=14).kopf(-24, dreh=-16)
    gruppe = [(e.fig, vorn, (.10, 0), -12), (e.fig, lauert, (-.78, .75), 16), (e.fig, a['walk'][1](.6), (.92, .85), -34), (e.fig, a['windup'][1](1), (.12, 1.75), -8)]
    return dict(gruppe=gruppe, stimmung='wald', el=4, hoehe=1.46, mitte=.78, fuell=1.6)
