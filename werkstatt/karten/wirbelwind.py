"""Wirbelsturm: ein schwarzer Schlauch steht über dem Feld und reißt Goblins, Skelette, Balken und Erde in die Höhe."""
from karten import *
from figuren.teile_zauber2 import *


def achse(z):
    return np.array([.10 + .22 * np.sin(z * 1.15 + .4), 1.7 + .12 * np.cos(z), z])


def weite(z):
    return .20 + .085 * max(z, 0) ** 1.75


def faeden(n, dick, saat, aussen=1.):
    """Staubschlieren, die sich um den Schlauch winden."""
    rg = np.random.default_rng(saat)
    l = []
    for i in range(n):
        z0, hub, dreh = rg.uniform(-.05, 3.9), rg.uniform(.5, 1.5), rg.uniform(2., 4.2)
        t = np.linspace(0, 1, 30)
        w = rg.uniform(0, TAU) + t * dreh
        k = rg.uniform(.92, 1.12) * aussen
        P = np.array([achse(z) + (np.cos(a) * weite(z) * k, np.sin(a) * weite(z) * k, 0) for a, z in zip(w, z0 + t * hub)])
        d = dick * rg.uniform(.4, 1.5) * (.5 + .35 * z0)
        l.append(rohr(P, d * np.sin(np.pi * np.clip(t, .02, .98)) ** .8, 6, quer=.35, auf=(0, 0, 1)))
    return summe(l)


def treibgut():
    """Balken, Bretter und Schollen auf Kreisbahnen um den Schlauch."""
    rg = np.random.default_rng(12)
    holz_, erde_ = [], []
    for i in range(110):
        z = rg.uniform(.05, 4.2)
        w, r = rg.uniform(0, TAU), weite(z) * rg.uniform(1.0, 1.7) + .12
        o = achse(z) + (np.cos(w) * r, np.sin(w) * r, rg.normal() * .1)
        if i % 5 == 0:
            l = rg.uniform(.22, .65)
            n = kasten(l * .14, l * .05, l, .008)
        else:
            k = rg.uniform(.02, .08)
            n = stein((k, k * .8, k * .6), i, .5, 9)
        (erde_ if i % 5 else holz_).append(n.gedreht(norm(rg.normal(size=3)), rg.uniform(0, 360)).verschoben(*o))
    return [(summe(holz_), S.holz('#4a3626')), (summe(erde_), S.fels('#4c4436', '#1e1a14'))]


def szene():
    g, k = fig('wicht'), fig('kiesel')
    drall = (.2, 1.7, 2.2)
    schlauch = dunst([(*achse(z), weite(z) * 1.05) for z in np.linspace(.05, 4.7, 12)], '#6a6654', 10., 2.6, .34, .45, 5, streckung=(1., 1., .45), drall=drall)
    decke = dunst([(-1.5, 2.6, 4.7, .9), (-.5, 2.3, 4.6, .9), (.6, 2.2, 4.8, 1.0), (1.7, 2.6, 4.7, .9)], '#4a4a44', 5., .9, .6, .6, 8)
    fuss = dunst(saum(achse(0), .58, .40, 9, saat=6), '#93835e', 5., 1.8, .55, .6, 6)
    gruppe = [(g.fig, geschleudert(g, -70, 24, (150, 110), (80, 20)), (-.60, .35, 1.42), 70, 1.22),
              (k.fig, geschleudert(k, -140, -20, (120, 160), (40, 80)), (.80, .75, 2.15), -40, 1.12),
              (g.fig, geschleudert(g, 60, -20, (150, 150), (20, 60)), (-.62, 1.2, 2.95), 150, .95),
              (g.fig, geschleudert(g, -110, 30, (100, 160), (75, 30)), (.86, .75, .72), -20, 1.05)]
    return dict(gruppe=gruppe, stimmung='orkan', el=1, hoehe=4.15, mitte=2.08, fuell=1.5, dunst=.2, glanz=1.1, blass=1.05,
                extra=[himmel('orkan', (.5, .30), .6, 2), schlauch, decke, fuss, (faeden(46, .026, 3), schleier('#9a9070', .42)), (faeden(34, .05, 4, .95), schleier('#2c2a24', .6))] + treibgut())
