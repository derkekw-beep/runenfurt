"""Wurzelgriff: eine Hand aus uralten Wurzeln bricht aus dem Waldboden, schließt sich um einen Ritter und hebt ihn von den Füßen."""
from karten import *
from figuren.teile_zauber1 import *


def wurzel(punkte, r, saat=0, faeden=7, spitz=.93):
    """Knorrige Wurzel: verdrehter Strang mit Knoten, Rinnen und feinen Nebenwurzeln."""
    rg = np.random.default_rng(saat)
    n, m = 76, 14
    t = np.linspace(0, 1, n)
    P = kurve(punkte, n) + np.stack([np.interp(t, np.linspace(0, 1, 13), rg.normal(size=13)) for _ in range(3)], 1) * r * .28
    dick = r * (1 - spitz * t ** 1.3) * (1 + .12 * np.sin(t * 34 + saat) + .10 * np.sin(t * 13 + saat * 2))
    N = rohr(P, dick, m)
    mitte = np.vstack([np.repeat(P[None], m, 0).reshape(-1, 3), P[:1], P[-1:]])
    a = np.arange(m)[:, None] / m * TAU + t[None] * 9
    N.v = mitte + (N.v - mitte) * np.r_[(1 + .17 * np.sin(a * 4) + .10 * np.sin(a * 7 + 1)).ravel(), 1, 1][:, None]
    for _ in range(faeden):
        j = int(rg.uniform(8, 66))
        d, l = norm(rg.normal(size=3) + (0, 0, -.2)), r * rg.uniform(3., 6.5)
        N = N + rohr(kurve([P[j], P[j] + d * l * .4, P[j] + d * l * .75 - (0, 0, l * .15), P[j] + d * l + rg.normal(size=3) * l * .2 - (0, 0, l * .35)], 14), [dick[j] * .45, dick[j] * .25, .002], 6)
    return N


def windung(mitte, r0, r1, z0, z1, a0, umlauf, n=16):
    """Schraubenlinie um den Gepackten."""
    t = np.linspace(0, 1, n)
    a, r = np.radians(a0 + 360 * umlauf * t), r0 + (r1 - r0) * t ** .6
    return np.stack([mitte[0] + np.cos(a) * r, mitte[1] + np.sin(a) * r, z0 + (z1 - z0) * t], 1)


def wurzelhand(x, y):
    """Fünf Finger aus dem Boden, dazu Schlingen um Beine und Leib."""
    finger = [([(-.90, .15, -.3), (-1.12, .10, .6), (-1.02, .05, 1.40), (-.80, -.05, 1.95), (-.52, -.06, 2.12), (-.36, .10, 2.06), (-.42, .28, 1.98), (-.58, .24, 1.94)], .135),
              ([(.95, .30, -.3), (1.16, .25, .6), (1.02, .10, 1.25), (.62, -.20, 1.55), (.10, -.37, 1.52), (-.29, -.18, 1.40), (-.26, .18, 1.32), (.10, .26, 1.28)], .155),
              ([(-.35, .95, -.3), (-.60, 1.0, .9), (-.50, .75, 1.9), (-.10, .42, 2.34), (.28, .10, 2.16), (.36, -.22, 1.84), (.22, -.32, 1.62)], .125),
              ([(.70, -.75, -.3), (.92, -.72, .35), (.72, -.60, .95), (.25, -.46, 1.16), (-.20, -.36, 1.10), (-.36, .0, 1.02), (-.10, .28, .98)], .115),
              ([(-.75, -.72, -.3), (-.92, -.70, .20), (-.70, -.62, .62), (-.25, -.48, .72), (.20, -.42, .70), (.42, -.15, .72)], .105)]
    n = [wurzel(np.array(p) + (x, y, 0), r, i + 3, 8) for i, (p, r) in enumerate(finger)]
    n += [wurzel(windung((x, y), .58, .24, -.2, 1.0, a0, 1.6), .080, 20 + i, 5) for i, a0 in enumerate((20, 200))]
    return summe(n)


def szene():
    st = stimmung('wurzeln', '#1a2118', '#7d8058', '#2e2816', ('#ffe0ac', 5.2), ('#d6d79a', 8.))
    e = fig('eisenwaechter')
    ohne(e.fig, 'schild', 'rand', 'rippe', 'buckel')
    h = Haltung(e.anims['idle'][1](0)).rumpf(-16, dreh=12, neig=-6).kopf(-22, dreh=-14, neig=8)
    h.bein('L', vor=30, knie=52, seit=14, fuss=-30).bein('R', vor=-14, knie=44, seit=12, fuss=-40)
    h.greif('R', (.42, -.16, .84), (.42, .10, 1), pol=(1, .2, -.4)).greif('L', (-.10, -.42, .02), (.8, -.1, .5), pol=(1, .2, -.6)).faust('L', .8, .7)
    h.boden = False
    ritter = (e.fig, h, (.0, .0, .34), -8)

    licht((-1.3, -3.2, 2.6), 170, '#ffe6bc', nach=(0, 0, 1.6), breit=.5)
    rg = np.random.default_rng(5)
    schollen = summe(stein((k := rg.uniform(.05, .17), k * rg.uniform(.7, 1.2), k * .7), i, .5, 10).gedreht('x', rg.uniform(0, 90)).verschoben(np.cos(w) * q, np.sin(w) * q * .8, rg.uniform(0, .10))
                     for i, (w, q) in enumerate(zip(rg.uniform(0, TAU, 64), rg.uniform(.55, 1.45, 64))))
    flug = summe(stein(k, i, .5, 8).verschoben(*o)
                 for i, (k, o) in enumerate(zip(rg.uniform(.012, .045, 46), np.c_[rg.uniform(-1.3, 1.3, 46), rg.uniform(-.8, .8, 46), rg.uniform(.15, 1.5, 46)])))
    fern = summe(wurzel(np.array(p), r, 40 + i, 6) for i, (p, r) in enumerate((
        ([(-1.5, 2.2, -.3), (-1.9, 2.2, .8), (-1.5, 2.1, 1.7), (-.9, 2.0, 1.9), (-.7, 2., 1.5)], .13),
        ([(1.6, 2.6, -.3), (2.1, 2.6, 1.0), (1.7, 2.5, 2.2), (1.1, 2.4, 2.5)], .14))))
    rinde = S.fels('#6a5236', '#22170d', .55, 3.2, .35, '#5a6428')
    extra = [(wurzelhand(0, 0), rinde), (fern, rinde), (schollen + flug, S.fels('#4c3b26', '#1c140b', 0., 3., .2))]
    extra += himmelswand('#20281c', '#9c9c68', '#ecdfa0', 6, schein=(-.6, 2.4, 4.5)) + nebelbank(1.6, '#77784e', .35, 1.8, 3) + nebelbank(4.6, '#8a8a5a', .6, 3.2, 1) + nebelbank(8., '#94925e', .7, 5., 4)
    return dict(gruppe=[ritter], stimmung=st, el=1, hoehe=2.65, mitte=1.30, extra=extra, dunst=0, team=(.27, .085, .055), blass=.85, fuell=1.3)
