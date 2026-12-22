"""Feuerball: stürzt brennend herab, der Boden glüht schon; davor laufen Skelette um ihr Unleben."""
from karten import *
from figuren.teile_zauber1 import *


def feuerball(kopf=(.02, 1.7, 1.85), weg=(.66, .50, .78), r=.80):
    """Brennender Klumpen mit zerfetztem Schweif aus Flammen und Ruß; 'weg' zeigt dorthin, woher er kommt."""
    R_ = Raum((-1.4, .5, -.1), (3.0, 4.0, 4.7), .035)
    u = norm(np.asarray(weg, float))
    P = np.stack([R_.X - kopf[0], R_.Y - kopf[1], R_.Z - kopf[2]], -1)
    s = P @ u
    q = np.linalg.norm(P - s[..., None] * u, axis=-1)
    grob, fein = R_.rauschen(.75, 4, 3, .55), R_.rauschen(.45, 4, 9, .6, ballig=True)
    hinten = np.clip(s, 0, None)
    d = np.where(s < 0, np.sqrt(q * q + s * s), q) - r * (1 - .20 * hinten) - grob * (.07 + .16 * hinten) + (fein - .4) * (.20 + .12 * hinten)
    d = R_.verzerrt(d, .6, .10, 5)
    dichte = glattstufe(.04, -.12, d) * glattstufe(3.6, 1.6, s + grob * .5)
    kern = glattstufe(.05, -r * .75, d)
    hitze = np.clip(1.12 * kern * np.exp(-hinten * .34) + .22 * grob * kern - (fein - .4) * .55 + .12 * (s < 0) - .10 * hinten, 0, 1)
    return R_.wolke(dichte, rauchstoff('#1c1613', 10., FEUER, 9.), hitze * dichte)


def szene():
    st = stimmung('feuerball', '#120c0c', '#3a2018', '#2a1a12', ('#c8a898', 1.4), ('#ff7a30', 7.))
    k = fig('kiesel')
    a = k.anims
    lauf = lambda t, dreh: A.gehen(Haltung(a['idle'][1](0)), 50, 92, vorlage=22, dreh=12, seit=6, beuge=18)(t).kopf(-12, dreh=dreh)
    feuerball()
    licht((.1, 1.2, 1.6), 900, '#ff7a2a', .5)
    licht((.9, 2.4, 2.8), 500, '#ff6a1c', .5)
    gruppe = [(k.fig, lauf(.2, 30), (-.62, -.35), -14), (k.fig, lauf(.7, -40), (.62, .15), 24)]
    extra = himmelswand('#0c0a0c', '#4a2014', '#c8501c', 1, schein=(1., 3., 6.)) + nebelbank(6., '#6a2c14', .5, 3., 1)
    return dict(gruppe=gruppe, stimmung=st, el=4, hoehe=3.3, mitte=1.45, extra=extra, dunst=0, blass=.95, fuell=.5)
