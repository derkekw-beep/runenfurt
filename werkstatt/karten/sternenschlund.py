"""Schlund: die Erde öffnet ein steinernes Maul, tief unten brennt fremdes Licht; ein Söldner krallt sich an den Rand, Skelette stürzen."""
from karten import *
from figuren.teile_zauber2 import *

MITTE = np.array([.0, .75])
WEIT = 1.24


def maul(x, y):
    w = np.arctan2(y - MITTE[1], x - MITTE[0])
    r = np.hypot(x - MITTE[0], y - MITTE[1])
    ab = r - WEIT * (1 + .07 * np.sin(w * 5 + 1) + .05 * np.sin(w * 11))
    return ab, np.clip(1. - ab / 1.5, .05, 1)


def zaehne():
    """Zwei Reihen Felszähne, die sich über den Abgrund neigen."""
    rg = np.random.default_rng(5)
    l = []
    for reihe, (n, r, z, h, d) in enumerate(((14, 1.13, -.05, .50, .17), (9, .98, -.95, .50, .17))):
        for i in range(n):
            w = (i + .5 * reihe + rg.uniform(-.25, .25)) / n * TAU
            if not reihe and np.sin(w) < -.80:      # vorn bleibt der Rand frei für den Söldner
                continue
            aus = np.array([np.cos(w), np.sin(w), 0])
            hinten = glattstufe(-.7, .8, np.sin(w))
            k = h * rg.uniform(.7, 1.35) * (1 if reihe else .70 + .50 * hinten)
            d = d if reihe else .11 + .11 * hinten
            s = rohr([(0, -.12, -1.1), (0, 0, 0), (.0, .10 * k, k * .55), (.0, .34 * k, k)], [d * 1.5, d * 1.1, d * .62, .012], 9, 18, quer=1.25).genarbt(.035, 5., i)
            o = np.array([*MITTE, z]) + aus * r * WEIT
            # nach oben innen gebogen: +y des Zahns zeigt zur Mitte
            innen = -aus
            hoch = norm(np.array([0, 0, 1.]) + aus * (.15 - .5 * reihe))
            Y = norm(innen - hoch * (innen @ hoch))
            l.append(s.matrix(np.stack([np.cross(Y, hoch), Y, hoch], 1), o))
    return summe(l)


def szene():
    r, k = fig('speerwache'), fig('kiesel')
    feld = schollenfeld(maul, (-4., -2.4), (4., 6.5), .045, .8, 6, spalt=.03, tief=4., fuge=.2, kippen=.08)
    grund, zahn = abgrundfels(oben=3.95, unten=3.35), abgrundfels('#c2b6a4', '#7c6f68', oben=4.05, unten=3.35, skala=1.6)
    strudel = dunst([(*(MITTE + np.array([np.cos(w), np.sin(w)]) * .42), -2.2, .55) for w in np.linspace(0, TAU, 7)[:-1]], '#6a5ab8', 3., 1.6, .5, .8, 3, glut=3., glutfarbe='#8a80ff')
    boden_ = drehteil([(0, -3.35), (1.3, -3.3)], 24, deckel=False).verschoben(*MITTE, 0)
    brocken = flugsteine((*MITTE, .4), 15, 1.5, (.05, .12), 7, (0, 0, .7), .9)
    leere_haende(r.fig)
    haengt = Haltung(r.anims['idle'][1](0)).rumpf(12, dreh=8).kopf(-46, dreh=-6, neig=8).frei('L').frei('R')
    haengt.arm('L', vor=118, seit=26, beuge=20, hand=(24, 85, 0)).arm('R', vor=100, seit=20, beuge=46, hand=(24, 85, 0)).faust('L', .35, .2).faust('R', .45, .2)
    haengt.bein('L', vor=30, knie=50, seit=10).bein('R', vor=-6, knie=30, seit=10)
    haengt.boden = False
    gruppe = [(r.fig, haengt, (-.36, -.08, -1.20), 12, 1.0),
              (k.fig, geschleudert(k, -115, 20, (160, 130), (70, 30)), (.44, .72, -.92), -14, 1.05),
              (k.fig, geschleudert(k, -150, -20, (150, 165), (40, 70)), (-.30, 1.25, -1.75), 40, .9)]
    return gehoben(4., gruppe, [himmel('schlund', (.5, .9), .4, 6), (feld, grund), (zaehne(), zahn), (boden_, S.glut('#4a40c0', '#a8a4ff', 1.6)), strudel, (brocken, grund)],
                   .66, [((*MITTE, -2.1), '#8a80ff', 900, .4)], stimmung='schlund', el=44, hoehe=3.2, dunst=.3, fuell=1.1, glanz=1.2, blass=1.)
