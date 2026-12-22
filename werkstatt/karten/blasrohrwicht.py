"""Blasrohrgoblin kauert im Dickicht und zielt."""
from karten import *
from figuren.teile_f import blaetter, zweig, laub


def farn(ort, k, saat):
    """Struppiger Busch am Bildrand."""
    rg = np.random.default_rng(saat)
    holz_, blatt = Netz(np.zeros((0, 3)), []), Netz(np.zeros((0, 3)), [])
    for i in range(5):
        h, orte, ri = zweig(np.array(ort) + rg.normal(size=3) * (.08, .08, 0), (rg.normal() * .5, rg.normal() * .4, 1), k * rg.uniform(.7, 1.1), .012, 1, saat + i)
        w = np.repeat(np.arange(len(orte)), 7)
        holz_, blatt = holz_ + h, blatt + blaetter(orte[w], ri[w] + rg.normal(size=(len(w), 3)) * .7, .15, saat + i)
    return [(holz_, S.holz('#4a3826', '#1c130b')), (blatt, laub('#3f5020', '#6e5a2a'))]


def szene():
    e = fig('blasrohrwicht')
    h = Haltung(e.anims['windup'][1](1))
    extra = farn((-.75, -.55, -.05), .55, 1) + farn((.78, -.35, -.05), .75, 2) + farn((.85, .9, 0), 1.2, 3) + farn((-1.0, 1.1, 0), 1.1, 4)
    return dict(gruppe=[(e.fig, h, (.22, 0), -26)], stimmung='gift', el=1, hoehe=1.42, mitte=.84, extra=extra, fuell=1.3)
