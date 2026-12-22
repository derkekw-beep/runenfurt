"""Schlund: die Erde öffnet ein steinernes Maul, tief unten brennt fremdes Sternenlicht; ein Söldner krallt sich an den Rand, Skelette stürzen."""
from karten import *
from figuren.teile_zauber2 import *

MITTE = np.array([.0, .55])
WEIT = 1.12


def maul(x, y):
    w = np.arctan2(y - MITTE[1], x - MITTE[0])
    r = np.hypot(x - MITTE[0], (y - MITTE[1]) * 1.0)
    ab = r - WEIT * (1 + .07 * np.sin(w * 5 + 1) + .05 * np.sin(w * 11))
    return ab, np.clip(1. - ab / 1.5, .05, 1)


def zaehne():
    """Zwei Reihen Felszähne, die sich über den Abgrund neigen."""
    rg = np.random.default_rng(5)
    l = []
    for reihe, (n, r, z, h, d) in enumerate(((15, 1.12, -.05, .50, .17), (13, .98, -.62, .50, .16), (11, .86, -1.2, .45, .15))):
        for i in range(n):
            w = (i + .5 * reihe + rg.uniform(-.25, .25)) / n * TAU
            aus = np.array([np.cos(w), np.sin(w), 0])
            hinten = glattstufe(-.7, .8, np.sin(w))
            k = h * rg.uniform(.7, 1.35) * (1 if reihe else .45 + 1.25 * hinten)
            d = d if reihe else .11 + .11 * hinten
            s = rohr([(0, 0, -.25), (0, 0, 0), (.0, .10 * k, k * .55), (.0, .34 * k, k)], [d * 1.1, d, d * .62, .012], 9, 12, quer=1.25).genarbt(.035, 5., i)
            o = np.array([*MITTE, z]) + aus * r * WEIT
            # nach oben innen gebogen: +y des Zahns zeigt zur Mitte
            innen = -aus
            hoch = norm(np.array([0, 0, 1.]) + aus * (.15 - .5 * reihe))
            Y = norm(innen - hoch * (innen @ hoch))
            l.append(s.matrix(np.stack([np.cross(Y, hoch), Y, hoch], 1), o))
    return summe(l)


def sterne():
    """Glimmende Splitter, die in der Tiefe kreisen und nach oben steigen."""
    rg = np.random.default_rng(8)
    l = []
    for i in range(130):
        z = -3.2 * rg.uniform(0, 1) ** .8 + .5
        w, r = rg.uniform(0, TAU), .75 * rg.uniform(.05, 1) ** .6
        k = rg.uniform(.006, .022) * (1.6 if z < -1.5 else 1.)
        l.append(stein(k, i, .3, 7).verschoben(MITTE[0] + np.cos(w) * r, MITTE[1] + np.sin(w) * r, z))
    return summe(l)


def szene():
    r, k = fig('speerwache'), fig('kiesel')
    feld = schollenfeld(maul, (-4., -2.4), (4., 6.5), .045, .5, 6, tief=4.)
    grund = S.fels('#3e3a48', '#16141e', 0., 1.4, .8)
    strudel = dunst([(*(MITTE + np.array([np.cos(w), np.sin(w)]) * .42), -2.2, .55) for w in np.linspace(0, TAU, 7)[:-1]], '#6a5ab8', 3., 1.6, .5, .8, 3, glut=1.1, glutfarbe='#7a78f0')
    hauch = dunst([(*MITTE, z, .34 + .12 * z) for z in np.linspace(-1., 1.6, 6)], '#8a84c8', 1.1, 1.8, .7, .9, 7, glut=.35, glutfarbe='#8a90ff', streckung=(1., 1., .4), drall=(*MITTE, 1.4))
    boden_ = drehteil([(0, -3.35), (1.3, -3.3)], 24, deckel=False).verschoben(*MITTE, 0)
    brocken = flugsteine((*MITTE, .4), 46, 1.5, (.03, .12), 7, (0, 0, .7), .5)
    leere_haende(r.fig)
    haengt = Haltung(r.anims['idle'][1](0)).rumpf(26, dreh=8).kopf(-40, dreh=-6, neig=8).frei('L').frei('R')
    haengt.arm('L', vor=118, seit=26, beuge=20, hand=(30, 0, 0)).arm('R', vor=96, seit=20, beuge=52, hand=(20, 0, 0)).faust('L', .35, .2).faust('R', .45, .2)
    haengt.bein('L', vor=30, knie=50, seit=10).bein('R', vor=-6, knie=30, seit=10)
    haengt.boden = False
    gruppe = [(r.fig, haengt, (.20, -.18, -1.20), 6, 1.0),
              (k.fig, geschleudert(k, -115, 20, (160, 130), (70, 30)), (-.48, .85, -.10), 30, .95),
              (k.fig, geschleudert(k, -30, -20, (150, 165), (40, 70)), (.55, 1.35, .75), -20, .9)]
    return gehoben(4., gruppe, [himmel('schlund', (.5, .9), .4, 6), (feld, grund), (zaehne(), S.fels('#5a5664', '#1c1a26', 0., 1.6)), (sterne(), S.glut('#b8c0ff', '#ffffff', 9.)), (boden_, S.glut('#4038a8', '#8a90ff', 1.6)), strudel, hauch, (brocken, grund)],
                   .28, [((*MITTE, -1.5), '#7a78ff', 150, .5), ((*MITTE, .2), '#9a98ff', 30, .4)], stimmung='schlund', el=35, hoehe=3.0, dunst=.3, fuell=.6, glanz=1.2)
