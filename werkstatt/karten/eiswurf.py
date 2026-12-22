"""Frostkugel: ein Klumpen aus Gletschereis zerschellt mitten im Haufen, Eisnadeln schießen auf, bereifte Goblins fliegen davon."""
from karten import *
from figuren.teile_zauber2 import *

ORT = np.array([-.16, .60, .70])      # Mitte des Eisklumpens
BAHN = norm(np.array([-.75, .45, .85]))      # woher er kam


def klumpen(r):
    """Zusammengefrorenes Eis mit abgeplatzten Flächen; gegen die Flugrichtung stehen Zapfen ab."""
    rg = np.random.default_rng(6)
    n = [block(r, 4, 80, 34, (.74, .97), .05).verschoben(*ORT)]
    for i in range(16):
        d = norm(BAHN + rg.normal(size=3) * .42)
        n.append(richte(kristall(r * rg.uniform(.45, 1.15), r * rg.uniform(.07, .15), i), ORT + d * r * .75, norm(BAHN * 1.5 + d)))
    return summe(n)


def nadeln(r):
    """Büschel von Eisnadeln, die rund um den Einschlag aus dem Boden brechen, in Wurfrichtung die längsten."""
    rg = np.random.default_rng(3)
    l = []
    for i in range(15):
        w = i / 15 * TAU + rg.uniform(-.16, .16)
        aus = np.array([np.cos(w), np.sin(w), 0])
        lang = .55 + .5 * max(0, aus @ -BAHN) + (.25 if aus[1] > .3 else 0)
        for j in range(5):
            h = lang * rg.uniform(.35, 1.15) * (1 if j < 2 else .5)
            o = np.array([ORT[0], ORT[1], -.05]) + aus * r * rg.uniform(.8, 1.2) + (rg.normal() * .09, rg.normal() * .09, 0)
            l.append(richte(kristall(h, h * rg.uniform(.10, .17), i * 9 + j), o, norm(aus * rg.uniform(.45, 1.0) + (0, 0, 1) + rg.normal(size=3) * .16)))
    return summe(l)


def splitter():
    rg = np.random.default_rng(9)
    l = []
    for i in range(60):
        d = norm(rg.normal(size=3) - BAHN * .5 + (0, 0, .6))
        k = rg.uniform(.04, .19)
        l.append(richte(kristall(k, k * .2, i), ORT + d * rg.uniform(.75, 1.6), norm(d + rg.normal(size=3) * .4)))
    return summe(l)


def bereift(e):
    """Goblin, dem die Kälte die Farbe genommen hat."""
    for t in e.fig.teile:
        if t.stoff.name.startswith('haut'):
            t.stoff = S.haut('#8d9d92', '#75878a', '#36443e', .5, .5, falten=.6)
    return e


def szene():
    g, b = fig('wicht'), bereift(fig('wicht'))
    schnee = huegel(S.fels('#c2ced6', '#74879a', 0., 1.4, .1), 2, mulde=lambda x, y: -.10 * np.exp(-((x - ORT[0]) ** 2 + (y - ORT[1]) ** 2) / .5))
    eis_ = S.eis('#c4dce8', '#3f7090', .16)
    schweif = dunst(spur(ORT + BAHN * .5, ORT + BAHN * 3.4, .50, .70, 7, .10, 3), '#dfeaf2', 2.4, 1.9, .6, .7, 3)
    wolke = dunst(saum(ORT, 1.05, .34, 10, saat=4), '#e6eff5', 3.0, 2.4, .6, .6, 4)
    gruppe = [(b.fig, geschleudert(b, -62, -24, (150, 95), (75, 25), -26), (.70, -.25, .42), -40, .92),
              (g.fig, geschleudert(g, -110, 20, (150, 130), (60, 35), -10), (.62, 1.45, 1.75), -30, .92),
              (b.fig, geschleudert(b, -85, 30, (120, 160), (30, 85), -10), (-.95, 1.1, .55), 70, .85)]
    return gehoben(1.2, gruppe, [himmel('reif', (.35, .6)), schnee, (klumpen(.60), eis_), (nadeln(.62), eis_), (splitter(), eis_), schweif, wolke], 1.18, [((-.2, -.35, .9), '#a8dcff', 5, .3)],
                   stimmung='reif', el=5, hoehe=3.1, dunst=.25, blass=1.05)
