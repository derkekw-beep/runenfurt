"""Nebelhain: abgestorbener Hain über einem alten Totenacker. Schiefe Grabmale, rostige Gitter, Schwarzwasser und fahles Licht, das keinen Schatten wirft."""
from figuren.teile_arenen1 import *

BELICHTUNG = 1.1
RINDE = ('#8d8778', '#37322b')


def grabstein_(): return S.fels('#93968d', '#62665d', .08, 1.1, .6, '#5d6549')
def rost(): return S.eisen('#5a4d44', '#2a2320', 1., .6, 1., .3)


def bruecke(sc, X, saat):
    """Steg aus alten Grabplatten auf Findlingen, an den Ecken schiefe Pfosten mit Kette."""
    rg = np.random.default_rng(saat)
    T = [stein((1.15, .34, .34), saat + i, .5, 20).verschoben(rg.normal() * .05, y, -.33) for i, y in enumerate((-1.62, -.55, .55, 1.62))]
    for i in range(3):
        for j in range(2):
            platte = kasten(.98 * rg.uniform(.94, 1.02), 1.13, .20, .04)
            platte.v += rg.normal(size=platte.v.shape) * .018
            T.append(platte.gedreht('z', rg.normal() * 2.2).gedreht('y', rg.normal() * 1.5).verschoben(-.51 + j * 1.02, -1.14 + i * 1.14, -.02 + rg.normal() * .02))
    # abgetretene Kreuze auf zwei Platten
    kreuz = [kasten(.09, .62, .03, .01), kasten(.36, .09, .03, .01, (0, .10, 0))]
    T += [summe(kreuz).gedreht('z', 180 * k + rg.normal() * 3).verschoben(-.51 + 1.02 * k, (k * 2 - 1) * 1.14, .095) for k in (0, 1)]
    P = [(g * 1.13, y, h) for g in (-1, 1) for y, h in ((-1.7, .78), (1.7, .66))]
    T += [kasten(.22, .22, h + .3, .03).gedreht('y', rg.normal() * 6).gedreht('x', rg.normal() * 6).verschoben(x, y, h / 2 - .1) for x, y, h in P]
    ketten = [rohr([(g * 1.13, -1.7, .62), (g * 1.12, 0, .22), (g * 1.13, 1.7, .52)], .022, 6, 16) for g in (-1, 1)]
    ding(sc, [(summe(T), grabstein_()), (summe(ketten), rost())], (X, 0, 0))


def gitterzaun(lang=2.4, hoch=.72, saat=0):
    """Ein Feld eines rostigen Friedhofsgitters, einige Stäbe fehlen oder sind verbogen."""
    rg = np.random.default_rng(saat)
    T = [kasten(lang, .035, .035, .005, (0, 0, z)) for z in (.12, hoch * .8)]
    for x in np.arange(-lang / 2 + .1, lang / 2, .17):
        if rg.uniform() > .12:
            T.append(zylinder((x, 0, 0), (x + rg.normal() * .015, rg.normal() * .03, hoch * rg.uniform(.93, 1.05)), .016, .008, 5))
    T += [kasten(.10, .10, hoch * 1.2, .02, (-lang / 2, 0, hoch * .55))]
    return summe(T)


def gruft():
    """Kleine Gruftkapelle mit Giebel und vergittertem Tor, Schauseite −Y."""
    from kit.bauwerk import mauer
    T = [kasten(3.4, 3.0, .3, .06, (0, 0, .1)), kasten(2.6, 2.3, 1.9, .05, (0, .1, 1.1))]
    T += [mauer((-1.35, -1.2), (1.35, -1.2), 2.0, .25, .5, .24, 2, .2, tor=(.5, .9, 1.35))]
    T += [kasten(.34, .34, 2.1, .04, (x, -1.3, 1.2)) for x in (-1.3, 1.3)]
    dach = gitter(np.array([[(x, y, 2.2 + 1.0 * (1 - abs(x) / 1.7)) for y in (-1.6, 1.5)] for x in np.linspace(-1.75, 1.75, 9)])).verdickt(.16)
    return summe(T + [dach, summe([kasten(.14, .14, .8, .02, (0, -1.5, 3.6)), kasten(.46, .13, .13, .02, (0, -1.5, 3.7))])])


def grabfeld(sc, reihen, saat=0, k=1.):
    """Grabmale in lockeren Reihen; reihen [(x0, x1, y)]."""
    rg = np.random.default_rng(saat)
    st = grabstein_()
    arten = ['platte', 'spitz', 'kreuz', 'platte', 'pfeiler', 'ringkreuz', 'spitz', 'kreuz']
    netze = [form(grabmal(a, i), st) for i, a in enumerate(arten)]
    huegel = [form(kugel((.30, .52, .10), 26, 14).genarbt(.07, 3.2, i), S.fels('#514838', '#26201a', .0, 2.6, .2)) for i in range(3)]      # eingesunkene Erde
    for x0, x1, y in reihen:
        x = x0
        while x < x1:
            if rg.uniform() > .16:
                me = netze[int(rg.integers(len(netze)))]
                zeige(sc, me, (x, y + rg.normal() * .12, -.05), rg.normal() * 9, k * rg.uniform(.85, 1.15), (rg.normal() * 6, rg.normal() * 7))
                zeige(sc, huegel[int(rg.integers(3))], (x, y - .72 * k, -.01), rg.normal() * 6, k * rg.uniform(.8, 1.05))
            x += rg.uniform(1.15, 1.7)


def bau(sc):
    licht(sc, '#e6ece2', 3.0, ('#b4c0bd', '#474d46', 1.45), winkel=14.)
    hoehe = lambda X, Y: rauh(X, Y, .45, 1) * (.04 + .12 * np.clip(draussen(X, Y), 0, 3)) + np.clip(draussen(X, Y) - 1, 0, 9) ** 1.2 * .06 + flussbett(X, Y)
    sumpf = lambda X, Y: np.maximum(ufer(X, Y, 1.1), .9 * glattstufe(.2, 1.4, draussen(X, Y)) * glattstufe(-.25, .1, rauh(X, Y, .35, 8)))
    zonen = lambda X, Y: np.stack([wege(X, Y, 1.35) * .95, sumpf(X, Y), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [
        lage('withered_grass', 4.5, '#a7b39c', .72, .30, .8),
        lage('brown_mud_03', 4., '#b9ac90', .74, .35, .7, rauheit=.78),
        lage('forest_leaves_02', 4., '#98a08c', .42, .30, .8, rauheit=.7),
        lage('stone_pathway', 4., '#b2b8ae', .84, .18, .8)])
    wasser(sc, '#0b1210', '#2a342e', art='sumpf')
    for i, x in enumerate((-5.5, 5.5)):
        bruecke(sc, x, i + 4)
    # Totenacker: Gräberreihen oben, unten und an den Seiten, dazwischen eine Gruft
    grabfeld(sc, [(-8.6, 8.8, 18.3), (-9.4, -2.6, 20.2), (3.4, 9.6, 20.2), (-9., -2.4, 22.), (3., 9., 22.2), (-8.6, 8.8, -18.2), (-9., 9., -20.4)], 3, 1.3)
    grabfeld(sc, [(g * 11.5 - .9, g * 11.5 + 1.1, y) for g in (-1, 1) for y in (15., 12.6, 8.4, 5.6, -5., -8.2, -12.4, -15.2)], 4, 1.3)
    ding(sc, [(gruft(), grabstein_())], (.2, 21., 0), 3)
    ding(sc, [(gruft(), grabstein_())], (-12.6, 3.5, 0), 80, .8)
    # rostiges Gitter als Feldrand
    felder = [form(gitterzaun(2.4, .72, i), rost()) for i in range(4)]
    rg = np.random.default_rng(8)
    stellen = [(x, g * 16.5, 0) for g in (-1, 1) for x in np.arange(-8.3, 9, 2.4)] + [(g * 9.5, s * y, 90) for g in (-1, 1) for s in (-1, 1) for y in np.arange(3.4, 16.5, 2.4)]
    for x, y, d in stellen:
        if rg.uniform() > .14:
            zeige(sc, felder[int(rg.integers(4))], (x, y, 0), d + rg.normal() * 1.5, 1., (rg.normal() * 5, 0))
    rand = lambda ab: (lambda X, Y: (draussen(X, Y) > ab) * (np.abs(Y) > 1.9))
    streue(sc, toter_baum(5, RINDE, hoch=5.0, dick=.21, tiefe=5, weit=.60), orte(34, z, lambda X, Y: draussen(X, Y) > np.where(Y < -16, 4.6, np.where(np.abs(X) > 9, 2.0, 2.4)), 1, 2.6), (.7, 1.1), 5)
    streue(sc, busch(('#3d443a', '#6a715c', '#1a1e18'), .42), orte(70, z, rand(1.), 3, .8), (.5, 1.2))
    streue(sc, gras(('#5a604c', '#969a80'), hoch=.30, halme=24, weit=.20), orte(3400, z, lambda X, Y: rand(.15)(X, Y) * .9, 5), (.6, 1.5))
    streue(sc, gras(('#5d644e', '#8f957a'), hoch=.13, halme=18, weit=.20), orte(1500, z, lambda X, Y: ruhig(X, Y) * innen(X, Y, .1) * (rauh(X, Y, .5, 5) > .05), 6), (.7, 1.3))
    streue(sc, gras(('#4e5540', '#8c8f70'), hoch=.62, halme=26, weit=.13), orte(420, z, abseits(1.5, .25), 7), (.6, 1.3))
    streue(sc, felsen(5, S.fels('#6b6f68', '#30332f', .55, .8, .6, '#4c5638')), orte(40, z, rand(.6), 9, 1.), (.15, .5), 14)
    streue(sc, knochenreste(), orte(26, z, rand(.3), 10, 1.), (.7, 1.), 20)
    streue(sc, kiesel(6, S.fels('#74786f', '#393d38', .2, 2.)), orte(420, z, lambda X, Y: .08 * ruhig(X, Y) + .9 * ufer(X, Y, .6), 11), (.03, .09), 20)
    nebel(sc, (.35, 1.3), farbe='#a6b2ab', dicht=.30, skala=.17, saum=(1.2, 4.5))


def kaefig():
    """Eiserner Hängekäfig, leer bis auf ein paar Knochen."""
    a = np.linspace(0, TAU, 9)[:-1]
    T = [rohr([(np.cos(q) * .10, np.sin(q) * .10, 1.55), (np.cos(q) * .42, np.sin(q) * .42, 1.2), (np.cos(q) * .44, np.sin(q) * .44, .2), (np.cos(q) * .30, np.sin(q) * .30, 0)], .026, 5, 14) for q in a]
    return summe(T + [ring(.44, .03, 20, 6).verschoben(0, 0, z) for z in (.25, .75, 1.2)] + [drehteil([(.0, -.02), (.32, -.02), (.32, .03), (0, .03)], 16), zylinder((0, 0, 1.5), (0, 0, 5.), .022, None, 5)])


def buehne(sc):
    """Fürs Gemälde: der Galgenbaum über dem Totenacker, dahinter Schemen toter Bäume im Nebel."""
    licht_neu(sc, (-7, 26, 15), '#e8efe0', 3.2, ('#a9b7b6', '#3e443f', 1.25), 12.)
    rinde = S.holz('#4a443b', '#171411', 1., 2, .3)
    baum = ast_baum(23, hoch=15., dick=.95, tiefe=6, schief=.10, weit=.60)[0]
    ding(sc, [(baum, rinde)], (-7.8, 15.5, -.3), 40)
    ding(sc, [(kaefig(), rost())], (-5.0, 15.0, 3.6), 10, 1.15)
    ding(sc, [(kaefig(), rost())], (-10.6, 14.4, 2.8), 40, 1.05)
    schemen = [form(ast_baum(i * 3 + 2, hoch=9., dick=.36, tiefe=5, weit=.6)[0], rinde) for i in range(4)]
    rg = np.random.default_rng(3)
    for y in np.linspace(24, 66, 34):
        zeige(sc, schemen[int(rg.integers(4))], (rg.uniform(-46, 12), y, -.3), rg.uniform(0, 360), rg.uniform(.8, 1.5))
    ding(sc, [(kasten(150, 110, .2), S.fels('#4c5046', '#24271f', .4, .3))], (-10, 80, -.35))
    # nah am Betrachter
    ding(sc, [(grabmal('ringkreuz', 2), grabstein_())], (7.38, -5.9, -.1), 14, 1.7)
    ding(sc, [(grabmal('platte', 5), grabstein_())], (3.6, -5.2, -.05), -12, 1.25)
    ding(sc, [(grabmal('spitz', 7), grabstein_())], (2.1, -3.6, -.05), 9, 1.15)


def nebelwetter(r, x, y):
    r = ohne_naht(r)
    r = nebelband(r, x, y, .345, .030, '#a9b9ac', .70, 1)
    r = nebelband(r, x, y, .425, .020, '#a5b5a8', .75, 4)
    r = nebelband(r, x, y, .575, .030, '#87978c', .60, 7)
    return kraeftiger(tonung(r, '#16231f', '#d2dcc2', .42), 1.22, 1.08)


GEMAELDE = dict(auge=(7.5, -11.5, 2.8), blick=(-.6, 12., -2.7), brenn=28, belichtung=1.05,
                himmel=('#4a5a56', '#b4c2ac'), wolken=('#3d4a46', '#c1ceb6', .55), berge=(('#8c9c90', .05),),
                dunst=('#9baa9e', 7., 34., .95), sonne=(.40, .20, .060, '#eaf0d2', 1.4), nachher=nebelwetter)
