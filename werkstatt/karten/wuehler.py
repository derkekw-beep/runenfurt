"""Grubenzwerg: im Stollen, die Lampe am Helm, die Hacke in beiden Fäusten; hinter ihm das Grubenholz."""
from karten import *


def stollen():
    """Türstock aus rohen Stämmen, Firstbretter, Fels ringsum."""
    holz = [stamm((g * 1.05, y, -.2), (g * .92, y, 2.35), .13, 0, i + g) for i, y in enumerate((.9, 2.6, 4.4)) for g in (1, -1)]
    holz += [stamm((-1.25, y, 2.42), (1.25, y, 2.46), .14, 0, 8 + i) for i, y in enumerate((.9, 2.6, 4.4))]
    holz += [kasten(.30, 5.2, .05, .01).verschoben(-1.0 + .33 * i, 2.6, 2.62) for i in range(7)]
    rg = np.random.default_rng(3)
    fels = [stein((.75, .95, .85), 20 + i, .5, 16).verschoben(g * (1.75 + rg.uniform(-.1, .15)), .3 + 1.15 * j, .25 + 1.05 * k) for i, (g, j, k) in enumerate((g, j, k) for g in (1, -1) for j in range(5) for k in range(3))]
    wand = kasten(6, .4, 6, .02).verschoben(0, 6.6, 1.5)
    decke = kasten(6, 7, .4, .02).verschoben(0, 3.0, 3.0)
    return [(summe(holz), S.holz('#4e3a28', '#1a100a')), (summe(fels), S.fels('#57514a', '#24211e', .2)), (wand + decke, S.fels('#2a2724', '#100e0d'))]


def szene():
    e = fig('wuehler')
    a = e.anims
    h = Haltung(a['idle'][1](.2)).rumpf(8, dreh=-8).kopf(-10, dreh=6, neig=-3)
    h.greif('R', (.18, -.52, -.16), (.34, .42, .84), pol=(1, .2, -.7)).arm('L', vor=20, seit=26, beuge=70, ein=30).faust('L', .9, .7)
    lampe = v3(.42, -.62, 1.28)
    licht = kugel((.10, .10, .10), 12, 8, lampe + (.35, -.55, .5))
    fern = kugel((.09, .09, .09), 10, 8, (.14, 2.3, .70))                      # steht verdeckt hinter ihm und zeigt das Grubenholz
    return dict(gruppe=[(e.fig, h, (.10, 0), 12)], stimmung='gruft', el=3, hoehe=1.70, mitte=.92, extra=stollen() + [(licht, S.glut('#ffb060', '#ffd8a0', 30.)), (fern, S.glut('#ff9a40', '#ffd8a0', 60.))], fuell=1.1, glanz=.7, belichtung=1.3, saat=17)
