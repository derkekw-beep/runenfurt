"""Katapult: der Schlägel hat den Bolzen getroffen, der Wurfarm kracht ans Joch, der Fels ist unterwegs."""
from karten import *
from figuren.fernschleuder import *


def szene():
    fig, warten, aus, schlag = mann()
    b = Buehne(dreh=42, ort=(.35, .75, 0))
    k = gestellt(katapult(), {'phi': 80, 'last': 0, 'spann': 0})
    flug = brocken(3, .27).verschoben(1.02, -.35, 3.18)
    rg = np.random.default_rng(4)
    splitter = summe([stein(rg.uniform(.012, .045), i, .5, 8).verschoben(*rg.normal((.72, .1, 2.86), (.20, .2, .20))) for i in range(18)])
    extra = b.teile([(n.verschoben(0, 0, .08), s) for n, s in k] + stellung('heil')) + [(flug + splitter, S.fels('#7d776d', '#3a372f', .15, 2.2))]
    h = Haltung(schlag).kopf(-34, dreh=-10)
    return dict(gruppe=[b.figur(fig, h, (-.96, .12, .08), 26)], stimmung='sonne', el=3, hoehe=3.60, mitte=1.72, extra=extra, fuell=2.0, saat=5)
