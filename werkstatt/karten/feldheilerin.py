"""Kriegspriesterin: hebt das Rauchfass über das Schlachtfeld, der Streitkolben ruht auf der Schulter."""
from karten import *


def rauch(ort, saat=0):
    """Weihrauch: drei dünne, sich drehende Schwaden."""
    x, y, z = ort
    alle = []
    for i, (dreh, weit) in enumerate(((0., .10), (2.1, .16), (4.0, .22))):
        t = np.linspace(0, 1, 40)
        P = np.stack([x + weit * t * np.sin(t * 7 + dreh) + .10 * t * (i - 1), y + weit * t * np.cos(t * 6 + dreh),
                      z + t * (.80 + .18 * i)], 1)
        alle.append(rohr(P, [.005, .014, .024, .018, .003], 9, None, 1.6))
    return [(summe(alle), S.geist('#b8ab94', .16, .10))]


def szene():
    e = fig('feldheilerin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(2, dreh=-8).kopf(4, dreh=10)
    h.greif('R', (.22, -.40, -.30), (.42, .30, .86), pol=(1, .4, -.6)).greif('L', (.34, -.72, .22), (-.3, -.3, .9), pol=(1, .2, -.8))
    return dict(gruppe=[(e.fig, h, (-.06, 0), 12)], stimmung='sonne', el=0, hoehe=1.50, mitte=1.20, extra=rauch((.40, -.30, .92)),
                fuell=1.2)
