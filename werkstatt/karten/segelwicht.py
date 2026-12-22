"""Goblin-Gleiter im Sturzflug über einer Ruine, den Speer zum Wurf erhoben."""
from karten import *


def szene():
    e = fig('segelwicht')
    gleiter, goblin = e.anims['windup'][1](.8).glied
    lage = Gemeinsam(Haltung(gleiter).dreh('huefte', 'x', 4).dreh('huefte', 'y', -16), Haltung(goblin).kopf(-50, dreh=26))
    # Leuchttafel vorn unten außerhalb des Bilds, damit der Goblin im Schatten der Schwingen Licht bekommt
    tafel = gitter(np.array([[(x, -2.4 + .5 * z, 2.9 + z) for z in (0., 1.2)] for x in (-2.6, -1.0)]))
    return dict(gruppe=[(e.fig, lage, (-.08, 0, 4.2), -26)], stimmung='sturm', el=-9, hoehe=2.35, mitte=5.0, extra=[(tafel, S.glut('#ffdcb0', '#ffdcb0', 16.))], saat=3)
