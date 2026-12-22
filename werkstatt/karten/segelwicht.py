"""Goblin-Gleiter im Sturzflug über einer Ruine, den Speer zum Wurf erhoben."""
from karten import *
from figuren.teile_f import lege


def szene():
    e = fig('segelwicht')
    gleiter, goblin = e.anims['windup'][1](.8).glied
    lage = Gemeinsam(Haltung(gleiter).dreh('huefte', 'x', 4).dreh('huefte', 'y', -16), Haltung(goblin).kopf(-50, dreh=26))
    return dict(gruppe=[(e.fig, lage, (-.08, 0, 4.2), -26)], stimmung='sturm', el=-9, hoehe=2.35, mitte=5.0, fuell=1.6, saat=3)
