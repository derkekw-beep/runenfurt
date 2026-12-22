"""Flammenturm: der Drachenschädel reißt das Maul auf und speit, was unter ihm glüht."""
from karten import *
from figuren.sonnenspiegel import *


def szene():
    k = drachenmaul()
    b = Buehne(1.5, -38, (.16, .25, 0))
    sitz = TURM + .16
    rg = np.random.default_rng(2)
    funken = summe([stein(rg.uniform(.007, .018), i, 0, 6).verschoben(*rg.normal((-.1, -.3, 1.5 * sitz + .9), (.62, .5, .55))) for i in range(60)])
    return dict(gruppe=[b.figur(k, {'maul': 36., 'feuer': 1.15, 'phase': .15}, (0, 0, sitz), 0, 1.)], stimmung='nacht', el=-4, hoehe=3.1, mitte=1.5 * sitz + .50, extra=b.teile(turm('heil')) + [lampe((1.9, -2.8, 2.6), (0, 0, 3.2), 1.4, 6.), lampe((-1.9, -2.8, 4.4), (0, 0, 3.2), .9, 4., '#ffe2c0')] + [(funken, S.glut('#ff6a1c', '#ffd090', 8.))], fuell=1.1, saat=6)
