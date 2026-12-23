"""Eberreiter: bricht durch das Tor, der Hammer ist schon wieder oben."""
from karten import *


def tor():
    """Torbogen mit geborstenen Flügeln, Bohlen fliegen und liegen herum."""
    stein_, hz, ei = S.fels('#6e6a62', '#2e2b26', .2), S.holz('#5e452e', '#24170d'), S.eisen(rost=1.)
    rg = np.random.default_rng(3)
    N, B, E = Netz(np.zeros((0, 3)), []), Netz(np.zeros((0, 3)), []), Netz(np.zeros((0, 3)), [])
    for g in (1, -1):
        for i in range(9):
            for j in range(2):
                N = N + kasten(.62, .55, .34, .035).genarbt(.012, 6, i + j).verschoben(g * (1.62 + .60 * j + .12 * (i % 2)), 1.75 + rg.normal() * .02, .17 + .345 * i)
    for i in range(11):
        a = np.radians(8 + 164 * i / 10)
        N = N + kasten(.50, .58, .46, .035).gedreht('y', 90 - np.degrees(a)).verschoben(1.50 * np.cos(a), 1.75, 3.05 + 1.0 * np.sin(a))
    for i in range(7):   # Reste der Flügel an den Angeln
        g = 1 if i % 2 else -1
        x, h = g * (1.24 - .12 * (i // 2)), 2.6 - .5 * (i // 2) - rg.uniform(0, .5)
        B = B + kasten(.17, .08, h, .012).genarbt(.006, 12, i).gedreht('y', rg.uniform(-3, 3)).verschoben(x, 1.62, h / 2)
    for i, (x, y, z, l) in enumerate(((-.95, .9, 2.05, .8), (.95, 1.0, 2.35, .7), (-.55, 1.3, 2.75, .55), (1.15, .5, 1.35, .6), (-1.2, .3, 1.15, .5), (.4, 1.3, 2.95, .45))):
        d = kasten(.14, .06, l, .010).genarbt(.007, 12, i).gedreht('y', rg.uniform(0, 180)).gedreht('x', rg.uniform(0, 180)).verschoben(x, y, z)
        B = B + d
    for i in range(9):
        a = rg.uniform(0, 360)
        B = B + kasten(.15, .055, rg.uniform(.5, 1.1), .010).genarbt(.006, 12, i + 20).gedreht('x', 88).gedreht('z', a).verschoben(rg.uniform(-1.4, 1.4), rg.uniform(-.9, .9), .06 + .03 * (i % 3))
    for g in (1, -1):
        E = E + kasten(.55, .03, .08, .006).verschoben(g * 1.10, 1.56, .75) + kasten(.40, .03, .08, .006).verschoben(g * 1.16, 1.56, 1.65)
    return [(N, stein_), (B, hz), (E, ei)]


def szene():
    e = fig('torknacker')
    ork = e.anims['strike'][1](.12).glied[1]
    lauf = e.anims['walk'][1](.62).glied[0]
    lauf.dreh('hals', 'x', -18).dreh('kopf', 'x', -8).dreh('kiefer', 'x', 16)
    ork.rumpf(-4, dreh=-20).kopf(0, dreh=18).greif('R', (.22, -.42, .30), (.42, .10, .88), pol=(1, .4, -.1)).mitgreifen('L', -.30)
    held = e.anims['idle'][1](0)
    held.glied = [lauf, ork]
    return dict(gruppe=[(e.fig, held, (.22, 0), -26)], stimmung='burg', el=1, hoehe=2.72, mitte=1.42, extra=tor(), fuell=1.6)
