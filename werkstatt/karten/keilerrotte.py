"""Wildschweine: die Rotte bricht in vollem Lauf durch einen Bohlenzaun."""
from karten import *


def zaun():
    """Umgeknickte Pfähle zu beiden Seiten, Splitter in der Luft, Erdbrocken unter den Läufen."""
    rg = np.random.default_rng(4)
    pfaehle = [stamm((x, y, -.1), (x + kippt, y - .2, h), .045, .16, i) for i, (x, y, h, kippt) in enumerate(((-.46, -.05, .62, -.20), (-.64, .10, 1.02, -.14), (.56, .32, .78, .20), (.72, .42, 1.14, .10)))]
    splitter = [stamm(m - d, m + d, .022, .12, 20 + i) for i, (m, d) in enumerate(((v3(-.42, .0, 1.14), v3(.15, .05, .07)), (v3(.50, .10, 1.22), v3(-.08, .10, .12)), (v3(-.10, .30, 1.30), v3(.05, .08, .08)), (v3(.34, -.45, .20), v3(.13, -.05, .05))))]
    erde = [stein([rg.uniform(.010, .028) * a for a in (1.3, .9, .7)], i, .7, 7).verschoben(*rg.uniform((-.6, -.8, .02), (.7, .1, .34))) for i in range(34)]
    return [(summe(pfaehle + splitter), S.holz('#5a4530', '#21160d')), (summe(erde), S.fels('#3c352a', '#17130d'))]


def szene():
    e = fig('keiler')
    lauf = lambda t, dreh=0: Haltung(e.anims['walk'][1](t)).dreh('kopf', 'z', dreh)
    held = lauf(.9).dreh('huefte', 'x', -13).dreh('hals', 'x', 15).dreh('kopf', 'y', -7)
    held.dreh('vl1.L', 'x', -40).dreh('vl2.L', 'x', 64).dreh('vl1.R', 'x', -62).dreh('vl2.R', 'x', 34)
    rotte = [((-.80, 1.15), -12, .15, .96), ((.92, 1.25), -32, .85, .98), ((.10, 2.3), -20, .40, .95), ((-1.35, 2.7), -16, .65, .95), ((1.55, 2.9), -30, .05, .95)]
    m = .80     # Maßstab: die Szene ist für einen Keiler von knapp einem Meter gebaut
    gruppe = [(e.fig, held, (.16, .1), -26, m)] + [(e.fig, lauf(t, 6 * (i % 2)), ort, d, k * m) for i, (ort, d, t, k) in enumerate(rotte)]
    return dict(gruppe=gruppe, stimmung='sturm', el=1, hoehe=1.60, mitte=.66, extra=zaun(), fuell=1.5)
