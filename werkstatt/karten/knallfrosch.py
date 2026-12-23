"""Raketengoblin kniet im Anschlag: das Rohr mit der geladenen Rakete zeigt fast auf den Betrachter, die Lunte sprüht schon."""
from karten import *


def szene():
    e = fig('knallfrosch')
    h = Haltung(e.anims['windup'][1](1)).kopf(4, neig=2, dreh=4)
    drehung = -26
    # Funken sprühen hinten aus dem Rohr und ziehen über die Schulter
    e.fig.stell(h)
    v = next(T for T in e.fig.teile if T.name == 'rohr').netz.v
    p = np.array([e.fig.punkt('brust', x) for x in v]) @ rot('z', drehung).T
    hinten = p[np.argmax(p[:, 1])]
    rg = np.random.default_rng(1)
    funken = summe([stein(rg.uniform(.005, .015), i, .3, 8).verschoben(*(hinten + (rg.normal() * .22 - .05, rg.uniform(-.1, .2), abs(rg.normal()) * .28))) for i in range(60)])
    return dict(gruppe=[(e.fig, h, (.12, 0), drehung)], stimmung='sturm', el=2, hoehe=1.30, mitte=.74, extra=[(funken, S.glut('#ff7a1a', '#ffd080', 8.))], fuell=1.5)
