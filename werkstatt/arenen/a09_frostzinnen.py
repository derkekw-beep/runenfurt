"""Frostzinnen: verschneite Passfeste. Harsch und gefrorener Kies, Eis am Ufer, Zinnen unter Schnee, ein Lager, das im Stehen erfroren ist."""
from figuren.teile_arenen2 import *

BELICHTUNG = .95
STEIN = dict(farbe='#6f7680', dunkel='#363b43', skala=1.1, riss=.6)


def hoehe(X, Y):
    a = np.clip(draussen(X, Y) - .4, 0, 12)
    wehe = (rauh(X, Y, .28, 12) + 1) * .32 * np.clip(a, 0, 2)
    return rauh(X, Y, .6, 2) * .04 + (wehe + a ** 1.25 * .09) * glattstufe(1.2, 2.6, np.abs(Y)) + flussbett(X, Y, .6, 9)


def zonen(X, Y):
    rand = 1 - np.clip(draussen(X, Y) * .7, 0, 1)
    return np.stack([wege(X, Y, 1.25) * .93 * rand, ufer(X, Y, .45, 9), plaetze(X, Y)], -1)


def eisschollen(sc, saat=0):
    """Randeis: dünne Platten, die vom Ufer in den Fluss ragen, und treibende Schollen."""
    rg = np.random.default_rng(saat)
    T = []
    for s in (-1, 1):
        x = -14.5
        while x < 14.5:
            b = rg.uniform(.7, 1.9)
            w = np.sort(rg.uniform(0, TAU, 9))
            r = rg.uniform(.75, 1.1, 9)
            p = np.c_[np.cos(w) * r * b * .62, np.sin(w) * r * .50]
            T.append(umriss(p[::1], .06, .012).gedreht('x', 90).gedreht('z', rg.normal() * 9).verschoben(x + b / 2, s * rg.uniform(.80, .98), -.155 + rg.normal() * .012))
            x += b * .92
    for i in range(13):
        w = np.sort(rg.uniform(0, TAU, 8))
        g = rg.uniform(.16, .42)
        p = np.c_[np.cos(w) * g * rg.uniform(.8, 1.2, 8), np.sin(w) * g * .7 * rg.uniform(.8, 1.2, 8)]
        T.append(umriss(p, .05, .01).gedreht('x', 90).verschoben(rg.uniform(-13, 13), rg.uniform(-.32, .32), -.175))
    ding(sc, [(summe(T), S.eis('#93abba', '#48657a', .3))])


def balkenbruecke(sc, x, saat):
    """Schwere Balken quer, festgetretener Schnee dazwischen, Pfosten mit vereisten Tauen."""
    rg = np.random.default_rng(saat + 40)
    T, y = [], -1.66
    while y < 1.6:
        b = rg.uniform(.24, .34)
        T.append(kasten(2.2 * rg.uniform(.94, 1.08), b * .94, .16, .03).genarbt(.012, 3., int(y * 9 + 40)).gedreht('z', rg.normal() * 1.1).verschoben(rg.normal() * .05, y + b / 2, -.03 + rg.normal() * .012))
        y += b
    T += [stamm((q, -1.8, -.24), (q, 1.8, -.24), .15, 0, i) for i, q in enumerate((-.75, .75))]
    pfosten = [(s * 1.14, yy) for s in (-1, 1) for yy in (-1.62, 0, 1.62)]
    T += [stamm((*p, -.4), (p[0] * 1.02, p[1], .55), .09, .10, i) for i, p in enumerate(pfosten)]
    seile = [rohr([(s * 1.14, a, .42), (s * 1.16, (a + b) / 2, .22), (s * 1.14, b, .42)], .032, 7, 10) for s in (-1, 1) for a, b in ((-1.62, 0), (0, 1.62))]
    zapfen = [drehteil([(.001, -l), (.012, -l * .5), (.026, 0)], 6).verschoben(s * 1.15, yy, .24 + .22 * (abs(yy) % 1.62 - .81) ** 2) for s in (-1, 1) for yy in np.linspace(-1.4, 1.4, 11) for l in [rg.uniform(.08, .24)]]
    deck = summe(T)
    harsch = schneehaube(deck, .035, .6, saat)
    n = fraktal(harsch.v, 1.7, 4, saat)
    harsch = harsch.teil((n > -.02) | (np.abs(harsch.v[:, 0]) > .82))
    ding(sc, [(deck, S.holz('#4e4238', '#1d1712', 1., 0, .7)), (summe(seile), S.leder('#4a4038')), (harsch, schnee()), (summe(zapfen), S.eis())], (x, 0, 0))


def zelt(saat=0, b=1.5, l=2.2, h=1.5, eingefallen=0.):
    """Vereistes Lagerzelt, Schneelast auf dem Tuch."""
    u, v = np.linspace(-1, 1, 22), np.linspace(-.5, .5, 16)
    P = np.array([[(s * b * .5 * (1 + .06 * np.sin(t * 9)), t * l, max(0., h * (1 - abs(s) ** (1.15 + eingefallen)) * (1 - eingefallen * .5 * math.exp(-((t - .1) * 5) ** 2)) - .10 * np.sin(np.pi * abs(s)) * (.6 + .4 * np.sin(t * 11 + saat)))) for t in v] for s in u])
    tuch = gitter(P).verdickt(.02)
    return mit_schnee([(tuch, S.tuch('#6a675f', '#35322d')), (summe([stamm((0, t * l * 1.02, -.1), (0, t * l * 1.02, h * 1.16), .04, .05) for t in (-.5, .5)]), S.holz('#3e342a'))], .07, .42)


def erfrorener(saat=0):
    """Ein Wächter, im Stehen erfroren: Helm, Mantel, Speer, alles unter Reif und Schnee."""
    h = [Haltung().rumpf(14, dreh=-6).kopf(18, neig=8).bein('L', vor=8, knie=10, seit=6).bein('R', vor=-6, knie=12, seit=7).greif('R', (.16, -.52, -.05), (0, .06, 1)).arm('L', vor=30, seit=8, ein=50, beuge=100),
         Haltung().rumpf(22, neig=8).kopf(24, dreh=18).bein('L', vor=14, knie=22, seit=6).bein('R', vor=-2, knie=16, seit=6).greif('R', (.05, -.55, .0), (.1, .14, 1)).arm('L', vor=38, seit=6, ein=40, beuge=88),
         Haltung().rumpf(8).kopf(26, neig=-10).bein('L', vor=4, knie=6, seit=5).bein('R', vor=2, knie=8, seit=5).greif('R', (.22, -.48, -.1), (0, .0, 1)).arm('L', vor=26, seit=10, ein=46, beuge=96)][saat % 3]
    fig = Mensch('mann', hoehe=1.85, haut=S.haut('#8296a4', '#6a7c8a', '#3c4a56'), fein=0, masse={'kopf': 1.15, 'hand': 1.25})
    hemd(fig, S.tuch('#5b6168', '#30353b'), .02, 1.6, .45, .02)
    hose(fig, S.tuch('#4b4a48', '#26262a'), .014, 1.9)
    stiefel(fig, S.leder('#3a322c'), .55)
    fig.teil('rock', fig.rock(.62, .30, weite=.06, falten=8, ab=.035, nu=48, nv=14), S.tuch('#565d66', '#2c3138'))
    fig.teil('umhang', fig.umhang(.84, .10, .38, .5, .08, 6), S.tuch('#4d525c', '#262a31'))
    helm(fig, ['kessel', 'nasal', 'kessel'][saat % 3], S.eisen('#8f9aa4', rost=.5), None, 1.14)
    gib(fig, 'R', R.speer(2.2, .26, 1.15, eis=S.eisen('#8f9aa4', rost=.6)), 1.)
    return mit_schnee(erstarrt(fig, h.faust('R')), .022, .62)


def bau(sc):
    tageslicht(sc, '#e6ebf2', 3.9, (-10, -7, 12), 5., ('#8ea2ba', '#4a525c', 1.0), ('#9ab4dc', .7))
    z = gelaende(sc, hoehe, zonen, [
        lage('snow_field_aerial', 9., '#a9b1b8', .80, .30, .7, .7, .8),
        lage('rock_ground_02', 4.2, '#a9a6a6', .74, .35, .9),
        lage('gray_rocks', 3.4, '#8c98a4', .62, .4, 1.),
        lage('cobblestone_floor_08', 3.0, '#a8adb4', .56, .35, .9)], bruch=.8, bruchskala=1.6)
    wasser(sc, '#0b141b', '#1c2d38')
    eisschollen(sc, 9)
    for i, x in enumerate((-5.5, 5.5)):
        balkenbruecke(sc, x, i)
    st = S.fels(**STEIN)
    # Zinnenmauer um das Feld, unter Schnee, mit Breschen
    for i, (p, q) in enumerate([((-9.9, 17.), (-3.2, 17.)), ((3.2, 17.), (9.9, 17.)), ((-9.9, -17.2), (9.9, -17.2)), ((-9.9, 1.9), (-9.9, 17.)), ((9.9, 1.9), (9.9, 17.)), ((-9.9, -17.2), (-9.9, -1.9)), ((9.9, -17.2), (9.9, -1.9))]):
        L = math.dist(p, q)
        n = max(1, int(round(L / .93)))
        weg = {k for k in range(n) if rauh(np.array([k * .4]), np.array([i * 5.]), .9, 3)[0] > .22}
        luecke = lambda t, h, i=i, L=L: rauh(np.array([t * L * .4]), np.array([i * 5.]), .9, 3)[0] > .34 - h * .15
        ding(sc, mit_schnee([(mauer(p, q, .62, .21, .42, .46, i, fehlt=luecke), st), (zinnen(p, q, .60, .50, .46, .42, i, weg), st)], .08, .5))
    # Torhaus im Norden, die Fallgitter festgefroren
    tor = feste([('eck', -2.7, 18.6, 2.2, 2.4, 4.4, 0), ('eck', 2.7, 18.6, 2.2, 2.4, 4.4, 0), ('tor', 0, 18.2, 3.4, 3.4)], st, S.fels('#4a5058'), 3, lage=.30)
    ding(sc, mit_schnee(tor, .09, .5))
    # Das Lager
    for x, y, d, s, e in ((-11.9, 9.6, 30, 1, 0.), (-12.2, 5.2, -12, 2, .8), (12., 11.6, 14, 3, 0.), (12.4, -6.6, -24, 4, .5), (-12.3, -9.6, 8, 5, .0)):
        ding(sc, zelt(s, eingefallen=e), auf(z, x, y, -.05), d)
    for i, (x, y, d) in enumerate(((-11., 7.3, 60), (-10.9, 11.9, 110), (11.0, 9.3, -70), (11.2, -4.6, -120), (-11.1, -7.0, 40), (11.3, 13.6, -30))):
        ding(sc, erfrorener(i), auf(z, x, y, -.06), d)
    # Bewuchs
    streue(sc, tanne(4, 3.8, 1.0, ('#26302a', '#4a5648', '#0e1411'), schnee=True), orte(40, z, lambda X, Y: (draussen(X, Y) > np.where(Y < -16, 5.2, 2.6)) * (np.abs(X) > 5), 1, 1.5), (.8, 1.35))
    streue(sc, toter_baum(3, ('#4a4642', '#1f1d1b'), hoch=2.6, dick=.12), orte(9, z, lambda X, Y: draussen(X, Y) > np.where(Y < -16, 4., 1.8), 5, 3.), (.7, 1.1))
    fels_ = [mit_schnee(v, .10, .55) for v in felsen(5, S.fels('#5f666f', '#2c3138', 0., .9), .7, .8)]
    streue(sc, fels_, orte(70, z, lambda X, Y: draussen(X, Y) > 1.2, 4, 1.), (.25, .9), 8)
    streue(sc, felsen(4, S.fels('#5f666f', '#2c3138', 0., .9)), orte(30, z, lambda X, Y: (np.abs(np.abs(Y) - 1.15) < .2) * (np.abs(np.abs(X) - 5.5) > 1.7), 6, .6), (.12, .28), 12)
    streue(sc, gras(('#6e6a58', '#a09a82'), hoch=.20, halme=16, weit=.12), orte(500, z, lambda X, Y: .8 * (draussen(X, Y) > .5) + .08 * innen(X, Y, .1) * (1 - wege(X, Y)) * (1 - plaetze(X, Y)) * (np.abs(Y) > 1.5)), (.6, 1.2))
    streue(sc, kiesel(6, S.fels('#5f666f', '#2c3138', 0., 2.)), orte(420, z, lambda X, Y: .3 * wege(X, Y) * innen(X, Y)), (.03, .08), 20)


def frostluft(r, x, y):
    return tonung(himmelskante(r), '#0b1c3a', '#c4daf2', .52)


GEMAELDE = dict(
    auge=(1.8, -15., 7.6), blick=(-.3, 6., .4), brenn=21,
    himmel=('#2c4260', '#9fb6cc'), wolken=('#2f4058', '#c2d2e2', .74),
    berge=(('#6f88a4', .12),), dunst=('#8ea6c0', 18., 70., .80),
    sonne=(.30, .20, .12, '#e8e2cf', .5), belichtung=1.0, nachher=frostluft)


def buehne(sc):
    fernland(sc, hoehe, zonen, [lage('snow_field_aerial', 16., '#a9b1b8', .8, .3)] * 4)
    berg = bergstoff('#525c6a', '#222932', '#b9cadc', '#7390b2', .40, -9.)
    ding(sc, [(bergmassiv(44, 26, 27, 3), berg)], (-26, 46, -2), 24)
    ding(sc, [(bergmassiv(46, 28, 30, 5), berg)], (27, 48, -2), -22)
    ding(sc, [(bergmassiv(80, 26, 40, 8), berg)], (4, 96, -4), 4)
    # Die Feste sperrt den Sattel: Felssockel, Sperrmauer, dahinter die Hauptburg
    ding(sc, [(klippe(34, 9.5, 6, .9, 2.2, 190, 70, .22, .12, .3), berg)], (0, 34, -1.))
    plan = [('mauer', -21, 38, 21, 38, 9.5), ('rund', -9.6, 37.6, 2.7, 13.5, 0), ('rund', 11.4, 37.4, 3.2, 14.5, 0), ('eck', -3.1, 37, 2.8, 2.8, 12.5, 0), ('eck', 3.1, 37, 2.8, 2.8, 12.5, 0), ('tor', 0, 36.2, 4, 9.5),
            ('eck', -6.4, 46, 9, 7, 14.5, 4.5), ('eck', 4.4, 47, 8.5, 8, 20.5, 0), ('eck', 6.4, 47.6, 3.4, 3.4, 23.5, 3.5), ('rund', 11.4, 46, 2.1, 16.5, 5), ('rund', -13.4, 46, 2.4, 15, 0)]
    ding(sc, gestellt(mit_schnee(feste(plan, S.fels('#59636f', '#3c4550', 0., .14, .1), S.fels('#39424d', '#1e242c', 0., .3), 9, fensterlicht('#ffc27a', 2.2), .5), .20, .5), (0, 9.5, 5.6), .80))
    # Eis hängt in Vorhängen von der Mauerkrone
    rg = np.random.default_rng(21)
    T = []
    for x in np.r_[rg.uniform(-15, -9.4, 34), rg.uniform(-6.2, -3.4, 16), rg.uniform(3.4, 7.2, 22), rg.uniform(11, 15, 24)]:
        l, r = rg.uniform(1.2, 5.6), rg.uniform(.10, .26)
        T.append(drehteil([(.01, -l), (r * .35, -l * .6), (r * .8, -l * .2), (r, 0)], 8).genarbt(.05, 1.4, int(l * 90)).verschoben(x, 39.45 + rg.normal() * .06, 13.2 + rg.normal() * .15))
    ding(sc, [(summe(T), S.eis('#a9c8dc', '#4c7896', .25))])
    # Erfrorene Wachen an der Furt
    for i, (x, y, d) in enumerate(((-3.0, -2.7, 20), (-1.5, -2.2, -10), (2.6, 2.5, 200), (3.5, 3.0, 160))):
        ding(sc, erfrorener(i), (x, y, 0), d + 180, 1.15)
