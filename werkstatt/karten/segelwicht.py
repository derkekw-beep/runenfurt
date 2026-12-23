"""Goblin-Gleiter stößt aus dem Abendhimmel herab, den Speer zum Wurf erhoben."""
from karten import *
from figuren.teile_f import lege


def szene():
    e = fig('segelwicht')
    gleiter, goblin = e.anims['windup'][1](.8).glied
    werfer = Haltung(goblin).kopf(-62, dreh=6)
    lege(e.fig.g[1][0], werfer, 'L', (.20, -.66, .60), (-1, 0, 0), pol=(1, .6, -.4))   # Hand außen am Steuerholz, damit das Gesicht frei ist
    lage = Gemeinsam(Haltung(gleiter).dreh('huefte', 'x', 6).dreh('huefte', 'y', -14), werfer)
    # Leuchttafel vorn unten außerhalb des Bilds, damit der Goblin im Schatten der Schwingen Licht bekommt
    tafel = gitter(np.array([[(x, -2.3 + .3 * z, 9.0 + z) for z in (0., 1.0)] for x in (-1.6, .8)]))
    return dict(gruppe=[(e.fig, lage, (-.02, 0, 10.2), -20)], stimmung='sonne', el=-3, hoehe=1.5, mitte=10.95, extra=[(tafel, S.glut('#ffdcb0', '#ffdcb0', 50.))], saat=8)
