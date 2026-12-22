"""Eisenklamm: Bergwerksschlucht mit rostiger Erde. Loren auf Schienen, Schlackehalden, Stollen im geschichteten Fels, Glut der Schmelzöfen."""
from figuren.teile_arenen1 import *
from kit.bauwerk import bretter, mauer, stamm, steine

BELICHTUNG = 1.06


def klippe(): return schichtfels('#5b4538', '#1e1511', '#83695a', 1.0)
def grubenholz(): return S.holz('#5e4a38', '#231910', 1., 1, .5)
def alteisen(): return S.eisen('#5c4b42', '#2c211c', 1., .55, 1., .5)
def schlacke(): return S.fels('#57504b', '#26211e', 0., 1.6, .3)


def gleis(sc, bahn, spur=.52, saat=0, schwelle=.46):
    """Grubengleis entlang eines Linienzugs [(x, y), …]: halb versunkene Schwellen, zwei flache Schienen."""
    rg = np.random.default_rng(saat)
    P = kurve([(*p, 0) for p in bahn], 300)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    ort = lambda t: np.array([np.interp(t, s, P[:, i]) for i in range(3)])
    H, E = [], []
    for t in np.arange(.2, s[-1], schwelle):
        a, d = ort(t), ort(min(s[-1], t + .05)) - ort(max(0, t - .05))
        w = np.degrees(np.arctan2(d[1], d[0]))
        if rg.uniform() > .07:
            H.append(kasten(.17, spur * 1.75, .09, .015).gedreht('z', w + rg.normal() * 3).verschoben(*(a + (0, 0, .005))))
    n = max(6, int(s[-1] / .5))
    t = np.linspace(0, s[-1], n)
    mitte = np.array([ort(q) for q in t])
    lauf = norm(np.gradient(mitte, axis=0))
    quer = np.stack([-lauf[:, 1], lauf[:, 0], lauf[:, 0] * 0], 1)
    for g in (-1, 1):
        profil = np.array([(-.028, .04), (.028, .04), (.024, .10), (-.024, .10)])
        E.append(gitter(np.stack([mitte + quer * (g * spur / 2 + q) + [0, 0, h] for q, h in profil]), True, False, True))
    return [(summe(H), grubenholz()), (summe(E), alteisen())]


def lore(voll=True, saat=0):
    """Eisenbeschlagene Grubenlore, beladen mit Erz. Fahrtrichtung y."""
    k = np.array([(-.30, -.44, .24), (.30, -.44, .24), (.30, .44, .24), (-.30, .44, .24)])
    o = np.array([(-.44, -.60, .78), (.44, -.60, .78), (.44, .60, .78), (-.44, .60, .78)])
    kasten_ = Netz(np.vstack([k, o]), [(3, 2, 1, 0)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]).verdickt(.05)
    raeder = [zylinder((x, y, .15), (x + .06, y, .15), .15, None, 14) for x in (-.33, .27) for y in (-.28, .28)]
    baender = [balken(o[i], o[(i + 1) % 4], .06) for i in range(4)] + [balken((g * .30, y, .24), (g * .45, y * 1.3, .78), .05) for g in (-1, 1) for y in (-.3, .3)]
    T = [(kasten_, S.holz('#4f3b2b', '#1c130c', 1., 1, .4)), (summe(raeder + baender + [kasten(.5, .9, .08, .01, (0, 0, .21))]), alteisen())]
    if voll:
        T.append((steine((0, 0), .40, 26, (.08, .17), saat, .20).verschoben(0, 0, .60), S.fels('#6e4a38', '#2e1d15', 0., 2., .3)))
    return T


def bruecke(sc, X, saat):
    """Gleisbrücke: schwere Balken mit Eisenplatten, Schienen darüber, Ketten als Geländer."""
    rg = np.random.default_rng(saat)
    H = [kasten(2.1 * rg.uniform(.96, 1.04), .30, .16, .02).gedreht('z', rg.normal() * .8).verschoben(rg.normal() * .03, y, -.05 + rg.normal() * .008) for y in np.arange(-1.7, 1.75, .325)]
    H += [balken((x, -1.8, -.22), (x, 1.8, -.22), .20) for x in (-.85, 0, .85)]
    H += [balken((x, -.75, -.9), (x, .1, -.15), .14) for x in (-.9, .9)] + [balken((x, .75, -.9), (x, -.1, -.15), .14) for x in (-.9, .9)]
    H += [kasten(.20, .20, 1.0, .02).verschoben(g * 1.10, y, .20) for g in (-1, 1) for y in (-1.7, 0, 1.7)]
    E = [kasten(.34, 3.5, .03, .005, (g * .82, 0, .045)) for g in (-1, 1)]
    E += [kasten(.26, .26, .10, .02, (g * 1.10, y, .60)) for g in (-1, 1) for y in (-1.7, 0, 1.7)]
    E += [rohr([(g * 1.10, a, .55), (g * 1.10, a + .85, .30), (g * 1.10, a + 1.7, .55)], .022, 6, 10) for g in (-1, 1) for a in (-1.7, 0)]
    ding(sc, [(summe(H), S.holz('#54402f', '#1e150e', 1., 0, .5)), (summe(E), alteisen())], (X, 0, 0))


def stollen():
    """Verbautes Stollenmundloch, Schauseite −Y."""
    H = [stamm((g * .95, 0, -.2), (g * .80, 0, 1.75), .15, 0, 1) for g in (-1, 1)] + [stamm((-1.25, 0, 1.80), (1.25, 0, 1.86), .17, 0, 3)]
    H += [stamm((g * .95, .7, -.2), (g * .80, .7, 1.75), .14, 0, 4) for g in (-1, 1)] + [kasten(.24, .9, .08, .01, (x, .3, 2.0)) for x in np.linspace(-1, 1, 8)]
    return [(summe(H), grubenholz()), (kasten(1.7, .1, 1.8, 0, (0, .85, .8)), S.glatt('#060404', .95))]


def foerderturm(hoch=5.):
    """Fördergerüst mit Seilscheibe über dem Schacht."""
    H = [balken((x * 1.0, y * .9, 0), (x * .32, y * .30, hoch), .17) for x in (-1, 1) for y in (-1, 1)]
    H += [balken((2.9, y * .5, 0), (.25, y * .25, hoch * .95), .16) for y in (-1, 1)]
    for v0, v1 in ((.12, .42), (.42, .68), (.68, .90)):
        q = lambda x, y, v: (x * (1 - .68 * v), y * (.9 - .60 * v), hoch * v)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            H += [balken(q(*a, v0), q(*b, v1), .09), balken(q(*a, v1), q(*b, v1), .11)]
    H += [bretter(1.5, 1.4, hoch, .2, .07)]
    rad = [ring(.72, .05, 28, 6)] + [zylinder((0, 0, 0), (np.cos(a) * .7, np.sin(a) * .7, 0), .03, None, 5) for a in np.arange(6) * TAU / 6] + [zylinder((0, 0, -.2), (0, 0, .2), .08, None, 8)]
    E = [summe(rad).gedreht('x', 90).verschoben(0, 0, hoch + .55), zylinder((-.72, 0, hoch + .5), (-.72, 0, 0), .025, None, 5)]
    H += [balken((0, y, hoch), (0, y, hoch + .6), .12) for y in (-.25, .25)]
    return [(summe(H), grubenholz()), (summe(E), alteisen())]


def schmelzofen():
    """Gedrungener Schachtofen aus Bruchstein mit glühendem Mundloch, Schauseite −Y."""
    st = S.fels('#5e4a40', '#201612', 0., 1.3, .5)
    T = [rundmauer_(1.25, 2.9)]
    glut = [stein((.36, .18, .30), 3, .3, 14).verschoben(0, -1.16, .42), drehteil([(0, 2.72), (.62, 2.72), (.0, 2.95)], 16)]
    return [(summe(T), st), (drehteil([(.95, 0), (.75, 2.8)], 24), S.glatt('#0a0605', .95)), (summe(glut), S.glut('#f2440a', '#ff9a34', 2.6))]


def rundmauer_(r, h):
    from kit.bauwerk import rundmauer
    return summe([rundmauer(r, h, .28, .46, .34, 3, verj=.16, tuer=(270, .8, .75), rauh=.03), rundmauer(r + .12, .56, .28, .5, .3, 5, tuer=(270, .9, .75), rauh=.03)])


def bau(sc):
    licht(sc, '#ffdcb0', 4.9, ('#a2a0a0', '#4e3626', 1.1), winkel=3.5)
    halde = lambda X, Y: sum(h * np.clip(1 - np.hypot(X - a, (Y - b) * 1.1) / r, 0, 1) ** .9 for a, b, r, h in ((5.6, 21.4, 3.2, 1.9), (1.2, 23.2, 3., 1.6), (11.8, -9.4, 2.0, 1.1), (-3.4, -21.2, 3.2, 1.1), (-11.6, 6.4, 1.8, .8)))
    hoehe = lambda X, Y: rauh(X, Y, .45, 1) * (.03 + .12 * np.clip(draussen(X, Y), 0, 3)) + halde(X, Y) * (1 + .15 * rauh(X, Y, 1.5, 3)) + flussbett(X, Y)
    schutt_ = lambda X, Y: np.maximum(ufer(X, Y, .9), np.maximum(.9 * glattstufe(.02, .25, halde(X, Y)), .8 * glattstufe(.3, 1.8, draussen(X, Y)) * glattstufe(-.05, .25, rauh(X, Y, .4, 8))))
    zonen = lambda X, Y: np.stack([wege(X, Y, 1.25) * .95, schutt_(X, Y), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [
        lage('brown_mud_dry', 5., '#bb9480', .84, .46, .6),
        lage('rocky_trail', 4., '#a8a09a', .78, .25, .7),
        lage('gray_rocks', 3.2, '#8a7a70', .50, .30, 1.),
        lage('monastery_stone_floor', 3.8, '#c9b2a2', 1.15, .45, .8)])
    wasser(sc, '#26120a', '#7a4422')
    for i, x in enumerate((-5.5, 5.5)):
        bruecke(sc, x, i)
        ding(sc, gleis(sc, [(x, -7.7), (x, 0), (x, 7.7)], saat=i))
    # Fels an beiden Seiten, vom Fluss durchbrochen
    fels_ = klippe()
    for i, (bahn, h) in enumerate([
            ([(11.6, 25), (10.9, 14), (11.7, 9.5), (10.8, 5), (11.2, 2.8), (15.5, 1.9)], 3.4),
            ([(15.5, -1.9), (11.2, -2.7), (10.9, -7.4), (12.6, -10), (11.2, -14), (12.6, -25)], 2.6),
            ([(-15.5, 1.9), (-11.0, 2.8), (-10.9, 9), (-11.8, 13.5), (-11.0, 18), (-12., 25)], 1.9),
            ([(-12.5, -25), (-11.2, -15), (-11.8, -10), (-10.9, -5), (-11.1, -2.7), (-15.5, -1.9)], 1.8)]):
        ding(sc, [(felswand(bahn, h, i + 3), fels_)])
    # Grube und Hütte: Förderturm und Schmelzöfen oben, Stollen und Gleise am Rand
    ding(sc, foerderturm(4.6), (-5.4, 20.6, .0), 8)
    ding(sc, schmelzofen(), (-.8, 19.6, 0), 0, .9)
    ding(sc, stollen(), (-8.6, 23.2, .1), 0, 1.1)
    ding(sc, gleis(sc, [(-10.2, 17.6), (-3., 17.5), (4., 17.7), (10.4, 17.4)], saat=4))
    ding(sc, gleis(sc, [(-9.4, -17.6), (-2., -17.8), (6., -17.5), (10.8, -18.4)], saat=5))
    for i, (x, y, w) in enumerate([(-7.2, 17.55, 90), (2.4, 17.62, 91), (3.7, 17.68, 89), (6.6, -17.55, 92), (-6.2, -17.7, 88)]):
        ding(sc, lore(i != 2, i), (x, y, .05), w)
    # Feldrand: niedrige Stapel aus Grubenholz und Findlinge
    holz_ = S.holz('#5a4635', '#20160e', 1., 0, .5)
    for i, (p, q) in enumerate([((-9.4, 16.5), (9.4, 16.5)), ((-9.4, -16.5), (9.4, -16.5)), ((-9.5, 2.3), (-9.5, 16.3)), ((9.5, 2.3), (9.5, 16.3)), ((-9.5, -16.3), (-9.5, -2.3)), ((9.5, -16.3), (9.5, -2.3))]):
        rg = np.random.default_rng(i + 20)
        p, q = np.array(p), np.array(q)
        L, w = np.linalg.norm(q - p), np.degrees(np.arctan2(*(q - p)[::-1]))
        T, t = [], .2
        while t < L - 1.2:
            l = rg.uniform(1.2, 2.3)
            if rg.uniform() > .25:
                T += [stamm((t, .02, .10), (t + l, rg.normal() * .05, .11), .11, 0, int(rg.integers(99)))] + ([stamm((t + .1, 0, .30), (t + l * .9, .03, .31), .10, 0, 7)] if rg.uniform() > .5 else [])
            t += l + rg.uniform(.05, .3)
        ding(sc, [(summe(T).gedreht('z', w).verschoben(p[0], p[1], 0), holz_)])
    rand = lambda ab: (lambda X, Y: (draussen(X, Y) > ab) * (np.abs(Y) > 1.9))
    brocken = S.fels('#6f5040', '#2b1c15', 0., .9)
    streue(sc, felsen(5, brocken), orte(110, z, rand(.5), 4, .7), (.14, .55), 14)
    streue(sc, felsen(5, schlacke()), orte(260, z, lambda X, Y: halde(X, Y) > .1, 5, .3), (.07, .24), 20)
    streue(sc, felsen(5, brocken), orte(44, z, abseits(1.6, .3), 6, .5), (.12, .32), 12)
    streue(sc, kiesel(6, S.fels('#7d6355', '#3a2a21', 0., 2.)), orte(800, z, lambda X, Y: .14 * ruhig(X, Y) + .9 * ufer(X, Y, .6) + .4 * rand(.2)(X, Y), 7), (.03, .10), 20)
    streue(sc, gras(('#6a5a3a', '#9a8656'), hoch=.24, halme=16, weit=.13), orte(420, z, lambda X, Y: rand(.1)(X, Y) * .7 + .12 * ruhig(X, Y) * (rauh(X, Y, .5, 5) > .2), 8), (.6, 1.3))
    streue(sc, [[(summe([balken((0, 0, .08), (1.6, .1, .09), .15), balken((.1, .3, .08), (1.5, .35, .1), .14), balken((.0, .15, .22), (1.4, .2, .22), .13)]), holz_)]], orte(12, z, rand(.9), 9, 3.), (.8, 1.1), 3)


def buehne(sc):
    """Fürs Gemälde: hohe Wände, das Fördergerüst über dem Schacht, eine Bohlenbrücke quer über die Klamm und Ofenglut im Schatten."""
    licht_neu(sc, (7, 16, 17), '#ffd2a0', 6.0, ('#8d8c92', '#4a3224', .95), 2.5, ((-7, -10, 8), '#b7a79c', .9))
    fels_ = klippe()
    waende = [([(30, 74), (19, 56), (17.5, 42), (14.5, 31), (14.8, 22), (12.6, 15), (17., 9.)], 17.),
              ([(-20, 13), (-9.4, 17.4), (-6.4, 24), (-4.6, 33), (-3., 44), (-5., 60), (-12, 76)], 19.)]
    for i, (bahn, h) in enumerate(waende):
        ding(sc, [(felswand(bahn, h, i + 11, .36, 2.1, .30, 9.), fels_)])
    ding(sc, [(kasten(120, 80, .2), S.fels('#5a4032', '#2a1b14', 0., .3))], (0, 66, -.35))
    ding(sc, foerderturm(9.5), (6.6, 21.5, 0), -28, 1.25)
    # Bohlenbrücke hoch über der Klamm
    H = [balken((-16, 0, 0), (22, 0, .6), .42), balken((-16, 1.4, 0), (22, 1.4, .6), .42)] + [kasten(.42, 2., .12, .02, (x, .7, .32 + .016 * (x + 16))) for x in np.arange(-15, 21, .5)]
    H += [balken((x, y, 0), (x + g * 2.6, y, -4.2), .30) for x, g in ((-11.5, -1), (-11.5, 1), (9, -1), (9, 1)) for y in (0, 1.4)]
    H += [balken((x, 0, .3), (x, 0, 1.6), .14) for x in np.arange(-14, 20, 2.)] + [balken((-15, 0, 1.4), (21, 0, 2.), .10)]
    ding(sc, [(summe(H), grubenholz())], (4, 34, 9.6))
    ding(sc, schmelzofen(), (-6.6, 15.4, 0), 14, 1.25)
    lampe(sc, (-6.2, 13.0, .9), '#ff7a2a', 260, .3)
    ding(sc, lore(True, 5), (-3.6, -6.3, .05), 74, 1.1)
    ding(sc, [(felswand([(-9.8, -2.8), (-8.0, -4.4), (-7.8, -6.0), (-9.9, -9.)], 6.4, 21, .16, .5, .10, 2.), fels_)])


def staub(r, x, y):
    r = ohne_naht(r)
    r = rauchsaeule(r, x, y, (.085, .36), '#57483d', .30, .012, .13, .75, 3, '#d8581c')
    r = nebelband(r, x, y, .375, .035, '#c49a72', .55, 2)
    return kraeftiger(tonung(r, '#2a1a16', '#ecc496', .28), 1.12, 1.05)


GEMAELDE = dict(auge=(-7.2, -12.4, 2.9), blick=(.3, 12., -2.5), brenn=27, belichtung=1.05,
                himmel=('#4a4440', '#d9ae7c'), wolken=('#3b322d', '#e6c294', .50), berge=(('#8c6a52', .09),),
                dunst=('#b08a68', 12., 62., .88), sonne=(.66, .15, .12, '#ffdca0', 1.0), nachher=staub)
