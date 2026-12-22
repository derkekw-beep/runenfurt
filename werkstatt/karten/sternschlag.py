"""Feuerball: stürzt brennend herab, der Boden glüht schon; davor laufen Skelette um ihr Unleben."""
from karten import *
from figuren.teile_zauber1 import *


def feuerball(kopf=(-.02, 1.7, 1.72), weg=(.62, .45, .80), r=.86):
    """Brennender Klumpen mit langem, zerfetztem Schweif aus Flammen und Ruß; 'weg' zeigt dorthin, woher er kommt."""
    q = Raum((-1.5, .3, -.1), (3.1, 4.2, 4.9), .036)
    u = norm(np.asarray(weg, float))
    P = np.stack([q.X - kopf[0], q.Y - kopf[1], q.Z - kopf[2]], -1)
    s = P @ u
    quer = np.linalg.norm(P - s[..., None] * u, axis=-1)
    zungen, fein = q.rauschen(.48, 4, 3, .58, (1, 1, 3.2), achse=u), q.rauschen(.42, 4, 9, .6, ballig=True)
    hinten = np.clip(s, 0, None)
    d = np.where(s < 0, np.sqrt(quer * quer + s * s), quer) - r * np.exp(-hinten * .30) - zungen * (.05 + .20 * np.minimum(hinten, 1.6)) + (fein - .4) * .24
    d = q.verzerrt(d, .55, .08, 5)
    dichte = glattstufe(.05, -.14, d) * glattstufe(3.7, 1.7, s + zungen * .6)
    kern = glattstufe(.06, -r * .62, d)
    hitze = np.clip(1.25 * kern * np.exp(-hinten * .24) + .30 * zungen * kern - (fein - .35) * .42 + .10 * (s < 0) - .06 * hinten, 0, 1)
    return q.wolke(dichte, rauchstoff('#4a3a30', 9., FEUER), hitze)


def szene():
    st = stimmung('feuerball', '#120c0c', '#3a2018', '#2a1a12', ('#c8a898', .8), ('#ff7a30', 8.))
    k = fig('kiesel')
    a = k.anims
    lauf = lambda t, dreh: A.gehen(Haltung(a['idle'][1](0)), 50, 92, vorlage=22, dreh=12, seit=6, beuge=18)(t).kopf(-12, dreh=dreh)
    feuerball()
    licht((.0, .75, 1.5), 260, '#ff7a2a', .4)
    licht((-.3, 1.1, .5), 120, '#ff6a1c', .3)
    licht((1.3, 2.2, 3.6), 300, '#ff6a1c', .5)
    gruppe = [(k.fig, lauf(.2, 30), (-.62, -.35), -14), (k.fig, lauf(.7, -40), (.62, .15), 24)]
    extra = himmelswand('#0c0a0c', '#4a2014', '#c8501c', 1, schein=(1., 3., 6.)) + nebelbank(6., '#6a2c14', .5, 3., 1)
    return dict(gruppe=gruppe, stimmung=st, el=4, hoehe=3.3, mitte=1.45, extra=extra, dunst=0, blass=.95, fuell=.35)
