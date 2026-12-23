"""Frostnacht: ein Ritter ist mitten im Hieb erfroren; aus dem Boden sind Eisspeere geschossen, hinter ihm steht das ganze Lager starr im Schnee."""
from karten import *
from figuren.teile_zauber1 import *
from figuren.teile_e import kristall, zapfen


def eisspeere(saat=3):
    """Eisspeere, die in Büscheln aus dem Boden geschossen sind: vorn niedrig, seitlich und hinten mannshoch, alle vom Ritter weg geneigt."""
    rg = np.random.default_rng(saat)
    N = []
    bueschel = ((-.78, -.18, 1.05, 20), (.80, .02, 1.35, 16), (-1.12, .50, 1.75, 14), (1.15, .75, 2.05, 12), (-.62, .95, 1.60, 9),
                (.45, 1.0, 1.9, 8), (-.35, -.62, .42, 34), (.45, -.68, .50, 36), (-1.35, -.75, .62, 26), (1.25, -.75, .80, 24), (.05, -.95, .26, 30))      # Ort, Länge, Neigung
    for i, (x, y, l, neig) in enumerate(bueschel):
        w = np.degrees(np.arctan2(y, x)) - 90
        for k in range(8):
            q = 1. if k == 0 else rg.uniform(.28, .72)
            n = kristall(l * q, (.045 + .070 * l) * (.55 + .45 * q), saat * 50 + i * 9 + k, .5)
            n = n.gedreht('x', -(neig if k == 0 else rg.uniform(4, 52))).gedreht('z', w + (0 if k == 0 else rg.uniform(-120, 120)))
            N.append(n.verschoben(x + rg.normal() * .07 * l, y + rg.normal() * .07 * l, -.10))
    return summe(N)


def szene():
    from figuren.teile_g import gletscher
    st = stimmung('frostnacht', '#0e1c2c', '#9fb9c8', '#8a9ca8', ('#dceafc', 3.4), ('#8fd0ff', 8.))
    e, s, k = fig('eisenwaechter'), fig('speerwache'), fig('kiesel')
    a = e.anims
    h = Haltung(a['windup'][1](1.)).rumpf(-6, dreh=-22).kopf(-8, dreh=22, neig=6).bein('L', vor=22, knie=20, seit=12).bein('R', vor=-16, knie=18, seit=10)
    h.greif('R', (.40, .02, .84), (.45, .10, 1), pol=(1, .3, .1)).greif('L', (.46, -.46, -.42), (0, 0, 1), pol=(1, .3, -.8))
    gruppe = [(e.fig, h, (.0, .0), -14), (s.fig, s.anims['walk'][1](.2), (1.22, 2.0), -34), (k.fig, k.anims['windup'][1](1.), (-1.20, 1.9), 22), (s.fig, s.anims['idle'][1](0), (-.30, 3.6), 10)]
    for f, menge in ((e.fig, .34), (s.fig, .60), (k.fig, .50)):
        bereift(f, menge)
    e.fig.stell(h)
    unten = [welt(gruppe[0], e.fig.punkt(q, e.fig.G[q][0] * (1 - t) + e.fig.G[q][1] * t)) - (0, .03, .06) for q in ('oarm.R', 'uarm.R', 'uarm.L') for t in (.2, .5, .8)]
    zapfen_ = zapfen(unten, .20, .024, 4)
    rg = np.random.default_rng(9)
    flocken = summe(stein(r, i, .2, 6).verschoben(*o)
                    for i, (r, o) in enumerate(zip(rg.uniform(.005, .016, 150), np.c_[rg.uniform(-1.6, 1.6, 150), rg.uniform(-1.8, 3.5, 150), rg.uniform(0, 3., 150)])))
    klumpen = summe(stein((r, r, r * .55), i, .3, 12).verschoben(np.cos(w) * q, np.sin(w) * q, .0)
                    for i, (r, w, q) in enumerate(zip(rg.uniform(.10, .30, 26), rg.uniform(0, TAU, 26), rg.uniform(.5, 2.4, 26))))
    q = Raum((-2.3, .5, -.1), (2.3, 4.2, 2.6), .06)
    n = q.verzerrt(q.rauschen(1., 4, 5, .55, (1.8, 1, .8)), .8, .15, 2)
    q.wolke(np.clip(glattstufe(1.6, .0, q.Z) * (.6 + .9 * n), 0, 1), rauchstoff('#cfe4f0', .8))
    licht((.3, 3.4, 1.4), 240, '#bfe4ff', .7)
    licht((-.7, -1.4, .3), 40, '#a8d8f4', .5)
    schnee = S.fels('#e2eaee', '#a9bcc8', 0., 1., 0.)
    extra = [(eisspeere(), gletscher('#9fd4e6', '#1c6488', .25, .0)), (zapfen_, gletscher('#c4e0ea', '#4a86a4', .1, 0.)), (flocken, S.glut('#d8e8f0', '#ffffff', 1.6)), (klumpen, schnee)]
    extra += [(n.verschoben(0, 0, .03), s_) for n, s_ in O.boden(None, 'frost')]
    extra += himmelswand('#081c32', '#37708e', '#9ccbdc', 8, schein=(.4, .6, 3.2)) + nebelbank(5., '#7fb0c8', .7, 1.9, 4)
    return dict(gruppe=gruppe, stimmung=st, el=2, hoehe=2.6, mitte=1.22, extra=extra, dunst=0, blass=1.05, fuell=.8)
