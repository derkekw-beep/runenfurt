"""Ballista: Das gespannte Geschütz zielt schräg am Betrachter vorbei, beide Wurfarme quer im Bild, dahinter kurbeln die Knechte an der Winde."""
from karten import *
from figuren.kurbelbogen import *


def szene():
    b = Buehne(dreh=-24, ort=(.02, .9, 0))
    extra = b.teile(gestellt(balliste(()), {'zug': .5, 'kurbel': 60, 'bolzen': 1}) + bock() + [(rundbohlen(.86, .07, .19, .05, 4, (), 90), S.holz('#5a4530', '#20140c', achse=0, alt=.45))])
    mann = [b.figur(f, w(60), s, d) for f, s, d, w in (kurbler(1), kurbler(-1))]
    return dict(gruppe=mann, stimmung='sturm', el=21, hoehe=3.85, mitte=1.42, belichtung=1.3, extra=extra + [lampe((-1.8, -2.4, 2.6), (0, 0, .9), .8, 7.)], saat=8)
