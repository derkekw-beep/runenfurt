"""Stachelwalze: ein eisenbeschlagener Baumstamm voller Dornen rollt über das Feld, die Männer davor laufen um ihr Leben."""
from karten import *
from figuren.teile_g import *


def walze(r=.92, b=2.7):
    """Walze um die x-Achse, Mitte im Ursprung: [(Netz, Stoff)]"""
    quer = lambda n: n.gedreht('y', 90)
    rg = np.random.default_rng(4)
    stamm_ = drehteil([(0, -b / 2), (r * .97, -b / 2), (r, -b / 2 + .04), (r, b / 2 - .04), (r * .97, b / 2), (0, b / 2)], 64, deckel=False)
    bohlen = summe(kasten(.215, .10, b * rg.uniform(.97, 1.0), .018).verschoben(0, -r * .97, rg.normal() * .02).gedreht('z', i * 360 / 26 + rg.normal() * .8) for i in range(26))
    reifen = summe(ring(r + .045, .032, 60, 7, 2.6).verschoben(0, 0, z) for z in (-1.24, -.42, .42, 1.24))
    a = np.radians
    dornen = summe(richte(dorn(.34, .052, i * 9 + j), (np.cos(a(w)) * (r + .05), np.sin(a(w)) * (r + .05), z), (np.cos(a(w)), np.sin(a(w)), 0)) for i, z in enumerate((-1.04, -.62, -.2, .2, .62, 1.04)) for j, w in enumerate(np.arange(0, 360, 36) + 18 * (i % 2)))
    achse = zylinder((0, 0, -b / 2 - .35), (0, 0, b / 2 + .35), .075, .075, 12, .01)
    return [(quer(bohlen), S.holz('#5b4029', '#22150c', 1., 0)), (quer(stamm_), S.holz('#2c1d12', '#120a06')), (quer(reifen), S.eisen(rost=1., dunkel='#3a3633')), (quer(dornen), S.eisen('#8f9296', '#4a4b4e', rost=.6)), (quer(achse), S.schwarzstahl(rost=.6))]


def szene():
    r, g = fig('eisenwaechter'), fig('speerwache')
    lauf = lambda e, t: A.gehen(Haltung(e.anims['idle'][1](0)), 52, 96, vorlage=26, dreh=12, seit=6, beuge=18, rahmen=.25)(t)
    a = lauf(r, .20).kopf(-14, dreh=-46)
    b = lauf(g, .72).kopf(-10, dreh=44)
    M = rot('z', -9) @ rot('x', 12)
    teile = [(n.matrix(M, (.10, 2.05, 1.08)), st) for n, st in walze(1.03, 2.9)]
    staub = summe(kugel((k * 1.3, k, k * .7), 18, 12, (x, y, .10)).genarbt(k * .3, 5, i) for i, (x, y, k) in enumerate(((-1.25, 1.15, .24), (-.6, 1.05, .18), (.4, 1.0, .20), (1.2, 1.1, .26), (1.7, 1.3, .2))))
    erde = summe(stein(k, i, .6, 10).verschoben(x, y, z) for i, (x, y, z, k) in enumerate(((-.9, 1.0, .32, .06), (-.35, .9, .22, .045), (.2, .92, .36, .055), (.75, .9, .26, .05), (1.1, 1.0, .46, .06), (-1.3, 1.0, .5, .05))))
    return dict(gruppe=[(r.fig, a, (-.50, -.25), -16, .80), (g.fig, b, (.60, .15), 20, .76)], extra=teile + [(erde, S.fels('#4a3d2e', '#1e1710')), (staub, S.geist('#8a7a62', .25, .25))], stimmung='sturm', el=3, hoehe=2.55, mitte=1.12, fuell=1.2)
