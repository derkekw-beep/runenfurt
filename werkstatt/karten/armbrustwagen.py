"""Ballistenwagen: schräg von vorn oben, der schwere Bolzen liegt gespannt über den Schilden, dahinter der Schütze am Abzug."""
from karten import *


def szene():
    e = fig('armbrustwagen')
    wagen, balliste, (h, M, ort) = e.anims['windup'][1](1.)
    schuetze = (Haltung(h).kopf(-34, dreh=-6), M, ort)
    return dict(gruppe=[(e.fig, [wagen, balliste, schuetze], (.17, .70), -24)], stimmung='burg', el=19, hoehe=2.50, mitte=.96, fuell=1.6, saat=13)
