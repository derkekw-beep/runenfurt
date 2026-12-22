"""Moosgrund: dunkles Waldtal, moosige Grenzsteine, alte Fichten und Eichen, Trampelpfade, modriger Fluss."""
from kit import *
from kit.arena import *
from kit.bauwerk import mauer, summe, quaderschutt
def bau(sc):
    licht(sc, '#ffe2b8', 5.6, ('#93a5ac', '#3c3a2c', 1.15))
    hoehe = lambda X, Y: rauh(X, Y, .45, 1) * (.05 + .10 * np.clip(draussen(X, Y), 0, 3)) + np.clip(draussen(X, Y) - 1, 0, 9) ** 1.3 * .10 + flussbett(X, Y)
    zonen = lambda X, Y: np.stack([wege(X, Y) * .92, ufer(X, Y, 1.0), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [lage('forrest_ground_01', 5., '#b0b090', .70, .70), lage('brown_mud_dry', 4., '#bdb6a4', .66, .42), lage('forest_ground_04', 3.5, '#a09888', .55, .6, rauheit=.6), lage('mossy_cobblestone', 2.6, '#b0aea0', .62, .55)])
    wasser(sc, '#0e1716', '#2f3a2c'); [holzbruecke(sc, x, i) for i, x in enumerate((-5.5, 5.5))]
    frei = lambda X, Y: (1 - wege(X, Y, 1.6)) * (1 - plaetze(X, Y, 2.0, 2.8)) * (np.abs(Y) > 1.25)
    streue(sc, gras(hoch=.13, halme=20, weit=.20), orte(2600, z, lambda X, Y: frei(X, Y) * innen(X, Y, .1) * (rauh(X, Y, .5, 5) > -.05)), (.7, 1.3))
    streue(sc, gras(('#465022', '#7a7a40'), hoch=.30, halme=30, weit=.24), orte(5200, z, lambda X, Y: (draussen(X, Y) > .25) * (np.abs(Y) > 1.3) * .9), (.8, 1.6))
    streue(sc, gras(('#4a5426', '#8a8a4a'), hoch=.55, halme=26, weit=.14), orte(420, z, lambda X, Y: (np.abs(np.abs(Y) - 1.35) < .22) * (np.abs(np.abs(X) - 5.5) > 1.5)), (.7, 1.3))
    streue(sc, tanne(), orte(46, z, lambda X, Y: draussen(X, Y) > np.where(Y < -16, 4.5, 1.7), 1, 1.25), (.8, 1.35)); streue(sc, laubbaum(3), orte(26, z, lambda X, Y: draussen(X, Y) > np.where(Y < -16, 5.5, 2.2), 2, 1.9), (.8, 1.2)); streue(sc, busch(), orte(130, z, lambda X, Y: (draussen(X, Y) > .8) * (np.abs(Y) > 1.8), 3, .6), (.6, 1.4))
    streue(sc, felsen(), orte(60, z, lambda X, Y: draussen(X, Y) > .5, 4, .9), (.18, .65), 14); streue(sc, kiesel(), orte(900, z, lambda X, Y: .25 * frei(X, Y) + .9 * ufer(X, Y, .5)), (.03, .09), 20); streue(sc, felsen(), orte(34, z, lambda X, Y: (np.abs(np.abs(Y) - 1.1) < .25) * (np.abs(np.abs(X) - 5.5) > 1.5), 6, .5), (.14, .34), 12)
    # niedrige, überwachsene Feldmauer
    st = S.fels('#76726a', '#33302a', .55, 1.4); L = lambda s: (lambda t, q: rauh(np.array([t * 9.]), np.array([s * 3.]), 1., s)[0] > .28 - q * .5)
    for i, (p, q) in enumerate([((-9.45, 16.4), (9.45, 16.4)), ((-9.45, -16.4), (9.45, -16.4)), ((-9.45, 1.9), (-9.45, 16.4)), ((9.45, 1.9), (9.45, 16.4)), ((-9.45, -16.4), (-9.45, -1.9)), ((9.45, -16.4), (9.45, -1.9))]): ding(sc, [(mauer(p, q, .44, .15, .34, .26, i, fehlt=L(i)), st)])
    # Grenzsteine am Fluss
    for x, y, d in ((-9.4, 1.5, 4), (9.4, 1.5, -6), (-9.4, -1.6, -5), (9.4, -1.6, 7)): ding(sc, [(stein((.34, .22, 1.05), int(abs(x * 3 + d)), .4, 20).verschoben(0, 0, .55), st)], (x, y, 0), d * 6)
from figuren.teile_arenen1 import morgendunst
GEMAELDE = dict(auge=(7.5, -11.9, 3.0), blick=(-.6, 12., -2.6), brenn=28, belichtung=1.25,
                himmel=('#4d5e6a', '#efc983'), wolken=('#4f5152', '#f4d59a', .60), berge=(('#b89f70', .10), ('#97875c', .055)),
                dunst=('#d2b179', 9., 38., .88), sonne=(.40, .235, .060, '#ffe2a0', 1.5), nachher=morgendunst)
