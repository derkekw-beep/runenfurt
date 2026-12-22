"""Goblinfass: ein geworfenes Fass zerplatzt am Boden, Goblins springen dem Betrachter entgegen."""
from karten import *


def daube(l=.95, b=.17):
    """Eine gewölbte Fassdaube, unten abgesplittert."""
    x, z = np.linspace(-1, 1, 5), np.linspace(-.5, .5, 9)
    g = np.array([[(u * b / 2 * (1 - .5 * t * t), .22 * t * t + .05 * u * u, t * l + (.05 * np.sin(u * 7) if t < -.45 else 0)) for t in z] for u in x])
    return gitter(g).verdickt(.028)


def zerplatztes_fass(mitte):
    """Dauben fliegen im Kreis auseinander, Reifen reißen, Splitter und Staub."""
    rg = np.random.default_rng(4)
    holz_, eisen_, splitter = [], [], []
    for i in range(17):
        w = i / 17 * 360 + rg.uniform(-9, 9)
        if 150 < w < 205:
            continue
        r = rg.uniform(.52, .92)
        holz_.append(daube(rg.uniform(.75, 1.), .18).gedreht('x', rg.uniform(28, 74)).gedreht('y', rg.uniform(-24, 24)).verschoben(0, -r, .30 + rg.uniform(0, .55)).gedreht('z', w))
    for r, kipp, z in ((.42, 24, .30), (.46, -32, .92)):
        a = np.linspace(.3, TAU - .5, 40)
        eisen_.append(rohr(np.stack([np.cos(a) * r * (1 + .10 * a / TAU), np.sin(a) * r, .06 * np.sin(a * 2)], 1), .022, 6, quer=.45).gedreht('x', kipp).gedreht('y', 12).verschoben(.05, .15, z))
    for i in range(70):
        d = norm(rg.normal(size=3) + (0, -.3, .5))
        p = d * rg.uniform(.5, 1.35)
        l = rg.uniform(.04, .16)
        splitter.append(rohr([p - d * l, p + d * l * .2, p + d * l], [.002, rg.uniform(.006, .016), .001], 4).verschoben(0, 0, .45))
    schieb = lambda l: summe(l).verschoben(*mitte)
    return [(schieb(holz_), S.holz('#6a4a2c')), (schieb(eisen_), S.eisen(rost=.9)), (schieb(splitter), S.holz('#8a6a44'))]


def sprung(e, dreh, arm, knie=(70, 40), kopf=-20):
    """Haltung im Sprung: Waffe hoch, freie Klaue nach vorn."""
    h = Haltung(e.anims['windup'][1](1)).rumpf(16, dreh=dreh).kopf(kopf, dreh=-dreh * .6)
    h.greif('R', arm, (.25, .25, .95)).arm('L', vor=100, seit=34, beuge=34, hand=(-30, 0, 0)).faust('L', .25, .2)
    h.bein('L', vor=74, knie=knie[0], seit=18, fuss=-20).bein('R', vor=-18, knie=knie[1], seit=16, fuss=-30)
    h.boden = False
    return h


def szene():
    e, d = fig('wicht'), fig('dornwerfer')
    gruppe = [(e.fig, sprung(e, -18, (.42, -.05, .85)), (-.04, -.25, .42), -10), (e.fig, sprung(e, 14, (.55, .0, .6), (96, 70)), (-.86, .55, .52), 22), (e.fig, sprung(e, -10, (.30, .10, .9), (60, 90), -12), (.84, .62, .62), -44)]
    extra = zerplatztes_fass((0, .55, .15)) + [(steine((0, .3), 1.0, 30, (.03, .10), 5, .06), S.fels('#6e695f', '#2e2b26'))]
    return dict(gruppe=gruppe, stimmung='burg', el=2, hoehe=1.95, mitte=1.02, extra=extra, fuell=1.7)
