"""Wachkiste: die Kiste ist aufgeschlagen und geborsten, die Grenzwache steigt heraus."""
from karten import *


def kiste():
    """Eisenbeschlagene Kiste mit herausgebrochener Vorderwand; Bretter und Splitter ringsum."""
    rg = np.random.default_rng(4)
    bretter_, eisen_ = [], []
    b, t, hoch = .92, .70, 1.16
    for x in np.linspace(-b + .11, b - .11, 9):                      # Rückwand
        k = hoch * (1 - .30 * rg.uniform() * (rg.uniform() < .5))
        bretter_.append(kasten(.195, .045, k, .008).gedreht('y', rg.normal() * 1.2).verschoben(x, t, k / 2))
    for g in (1, -1):                                                # Seitenwände, nach vorn abgesplittert
        for i, y in enumerate(np.linspace(-t + .10, t - .10, 7)):
            k = hoch * (.38 + .62 * min(1, (i + .6 + rg.uniform(0, .8)) / 4.2))
            bretter_.append(kasten(.045, .190, k, .008).gedreht('x', rg.normal() * 2).verschoben(g * b, y, k / 2))
        eisen_ += [kasten(.055, t * 1.7, .06, .006).verschoben(g * (b + .012), .08, z) for z in (.16, .62)]
        eisen_.append(kasten(.10, .10, hoch * 1.02, .010).verschoben(g * b, t, hoch / 2))
    for i in range(11):                                              # weggesprengte Bretter
        k, w = rg.uniform(.35, .95), rg.uniform(-70, 70)
        ort = (rg.uniform(-1.1, 1.1), rg.uniform(-1.05, -.45), .05 + .05 * rg.uniform())
        bretter_.append(kasten(.17, .035, k, .008).gedreht('x', 84 + rg.normal() * 9).gedreht('z', w).verschoben(*ort))
    return [(summe(bretter_), S.holz('#6d5034', '#2a1a0e')), (summe(eisen_), S.eisen(rost=.8))]


def szene():
    e = fig('speerwache')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(12, dreh=-4).kopf(0, dreh=6)
    h.bein('L', vor=46, knie=52, seit=8).bein('R', vor=-16, knie=14, seit=9, ein=-18)
    h.greif('R', (.40, -.36, -.10), (-.10, -.22, 1), pol=(1, .4, -.4)).greif('L', (.18, -.58, -.34), (.10, 0, 1), pol=(1, .3, -.8))
    rg = np.random.default_rng(9)
    splitter = []
    for i in range(16):                                              # Splitter, die noch durch die Luft fliegen
        g = 1 if i % 2 else -1
        s = kasten(.05 + .05 * rg.uniform(), .018, .16 + .26 * rg.uniform(), .004)
        s = s.gedreht('x', rg.uniform(0, 180)).gedreht('y', rg.uniform(0, 180)).gedreht('z', rg.uniform(0, 180))
        splitter.append(s.verschoben(g * rg.uniform(.45, 1.0), rg.uniform(-.1, .6), rg.uniform(.35, 1.75)))
    return dict(gruppe=[(e.fig, h, (-.10, .05, .10), 14)], stimmung='sturm', el=4, hoehe=2.15, mitte=1.10,
                extra=kiste() + [(summe(splitter), S.holz('#6d5034', '#2a1a0e'))])
