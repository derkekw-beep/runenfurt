"""Ballista: der Blick geht den Bolzen entlang auf die Knechte, die sich in die Winde stemmen."""
from karten import *
from figuren.kurbelbogen import *


def szene():
    b = Buehne(dreh=-14, ort=(.10, .10, 0))
    L, R_ = kurbler(1), kurbler(-1)
    extra = b.teile(gestellt(balliste(()), {'zug': 1., 'kurbel': 60, 'bolzen': 1}) + bock() + [(rundbohlen(.86, .07, .19, .05, 4, (), 90), S.holz('#4a3726', '#1a110a', achse=0, alt=.35))])
    extra += wimpel((.40, 2.6, 0), 3.3, 1.25, .85, 172, 4) + [(n.gedreht('x', -24).gedreht('z', 28).verschoben(-.98, -.95, .42), s) for _, n, s in R.turmschild(.62, .98)]
    mann = [b.figur(f, Haltung(h(60)).kopf(-8, dreh=-g * 14), s, w) for g, (f, s, w, h) in ((1, L), (-1, R_))]
    return dict(gruppe=mann, stimmung='burg', el=21, hoehe=3.85, mitte=1.12, extra=extra, fuell=1.6, saat=8)
