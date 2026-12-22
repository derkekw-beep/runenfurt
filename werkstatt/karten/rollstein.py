"""Stachelwalze: ein eisenbeschlagener Baumstamm voller Dornen rollt über das Feld, die Männer davor laufen um ihr Leben."""
from karten import *
from figuren.teile_g import *


def walze(r, b):
    """Walze um die x-Achse, Mitte im Ursprung: [(Netz, Stoff)]"""
    quer = lambda n: n.gedreht('y', 90)
    rg = np.random.default_rng(4)
    um = lambda w: np.array([np.cos(np.radians(w)), np.sin(np.radians(w)), 0])
    kern = drehteil([(0, -b / 2), (r * .97, -b / 2), (r, -b / 2 + .04), (r, b / 2 - .04), (r * .97, b / 2), (0, b / 2)], 64, deckel=False)
    bohlen = summe(kasten(.215 * r, .10, b * rg.uniform(.97, 1.), .018).verschoben(0, -r * .97, rg.normal() * .02).gedreht('z', i * 360 / 26 + rg.normal() * .8) for i in range(26))
    reifen = summe(ring(r + .045, .032, 60, 7, 2.6).verschoben(0, 0, z * b) for z in (-.46, -.155, .155, .46))
    dornen = summe(richte(dorn(.36, .060, i * 9 + j), um(w) * (r + .05) + v3(0, 0, z * b), um(w)) for i, z in enumerate((-.385, -.23, -.075, .075, .23, .385)) for j, w in enumerate(np.arange(0, 360, 36) + 18 * (i % 2)))
    stirn = summe(kasten(2 * r, .16, .05, .012).gedreht('z', w).verschoben(0, 0, s * (b / 2 + .01)) for w in (0, 60, 120) for s in (-1, 1))
    nabe = summe(zylinder((0, 0, s * b / 2), (0, 0, s * (b / 2 + .14)), .20, .17, 18, .02) for s in (-1, 1))
    achse = zylinder((0, 0, -b / 2 - .42), (0, 0, b / 2 + .42), .075, .075, 12, .01)
    holz, eisen_ = S.holz('#6b4c30', '#2a1a0f', 1., 0), S.eisen(rost=.9, dunkel='#3a3633')
    return [(quer(n), st) for n, st in ((bohlen, holz), (kern, S.holz('#3a2718', '#150d07')), (reifen + stirn + nabe, eisen_), (dornen, S.eisen('#a4a7aa', '#54565a', rost=.5)), (achse, S.schwarzstahl(rost=.6)))]


def szene():
    r, g = fig('eisenwaechter'), fig('speerwache')
    lauf = lambda e, t: A.gehen(Haltung(e.anims['idle'][1](0)), 58, 104, vorlage=34, dreh=14, seit=8, beuge=24, rahmen=.3)(t)
    links = lauf(r, .20).kopf(-26, dreh=-58)
    rechts = lauf(g, .70).kopf(-24, dreh=54)
    lage = rot('z', 24) @ rot('x', 12)
    teile = [(n.matrix(lage, (.30, 1.75, 1.02)), st) for n, st in walze(1.0, 2.2)]
    rg = np.random.default_rng(8)
    erde = summe(stein(rg.uniform(.03, .075), i, .6, 10).verschoben(rg.uniform(-1.1, 1.3), rg.uniform(.35, .8), rg.uniform(.02, .55)) for i in range(16))
    return dict(gruppe=[(r.fig, links, (-.50, -.45), -14, .74), (g.fig, rechts, (.52, -.20), 16, .72)], extra=teile + [(erde, S.fels('#4a3d2e', '#1e1710'))], stimmung='sturm', el=-1, hoehe=2.45, mitte=1.10, fuell=1.5, belichtung=1.3)
