"""Kanone: über das Bronzerohr hinweg sieht man den Kanonier, der die glimmende Lunte ans Zündloch senkt und sich das Ohr zuhält."""
from karten import *
from figuren.steinschleuder import *


def szene():
    fig, warten, zuenden, weg = kanonier()
    b = Buehne(dreh=-50, ort=(.62, .20, 0))
    h = misch(zuenden, weg, .35).kopf(2, dreh=8)
    extra = b.teile([(n.verschoben(0, 0, HOCH), s) for n, s in gestellt(kanone(), {'stoss': 0., 'ruck': 0.})] + [(rundbohlen(.80, HOCH, saat=2), S.holz('#4a3726', '#1a110a', achse=1, alt=.35)), (kugelhaufen(.080, 3, 1).verschoben(-.62, -.62, .03), S.schwarzstahl(rost=.6))])
    extra += versetzt(schanzkorb(saat=2), (-1.02, -.95, -.12), 20, 1.6) + versetzt(schanzkorb(saat=4), (-1.30, .55, -.05), 60, 1.6) + versetzt(schanzkorb(saat=5), (1.75, 1.9, 0), 10, 1.6) + wimpel((1.05, 2.1, 0), 3.0, 1.25, .85, 188, 2)
    funken = summe([stein((.009, .009, .015), i, 0, 6).verschoben(*p) for i, p in enumerate(np.random.default_rng(2).normal((.62, .55, 1.62), (.09, .09, .14), (14, 3)))])
    return dict(gruppe=[b.figur(fig, h, STAND + (0, 0, HOCH), BLICK)], stimmung='sturm', el=9, hoehe=2.65, mitte=1.06, extra=extra + [(funken, S.glut('#ff6a1c', '#ffd090', 7.))], fuell=1.5, saat=3)
