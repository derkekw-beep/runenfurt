"""Graufurt: ausgebrannte Ruinenstadt an der Furt. Zerbrochene Steinbrücken, Straßenpflaster unter Asche, verkohlte Balken, bleiernes Licht."""
from figuren.teile_arenen1 import *
from kit.bauwerk import bretter, mauer, quaderschutt, steine

BELICHTUNG = 1.12


def stadtstein(): return S.fels('#807c75', '#37342f', .10, 1.2)
def kohle(): return S.holz('#2f2720', '#0e0b09', 1., 0, .18)


def bruecke(sc, X, saat):
    """Alte Bogenbrücke, an der Außenseite eingestürzt und mit Bohlen geflickt."""
    rg = np.random.default_rng(saat)
    seite = np.sign(X)
    loch = lambda x, y: x * seite > .18 + .25 * np.sin(y * 5 + saat) and abs(y - .1) < .82
    T = [kasten(2.3, .8, .9, .05, (0, e * 1.55, -.50)) for e in (-1, 1)] + [kasten(2.1, .42, .8, .06, (0, 0, -.62))]
    for i in range(9):
        for j in range(5):
            x, y = -.88 + j * .44 + rg.normal() * .02, -1.72 + i * .43
            if loch(x, y):
                continue
            platte = kasten(.44 * rg.uniform(.9, 1.), .42 * rg.uniform(.9, 1.), .30, .035)
            T.append(platte.gedreht('z', rg.normal() * 2.5).gedreht('x', rg.normal() * 2.).verschoben(x, y, -.13 + rg.normal() * .018))
    for g in (-1, 1):
        for i in range(9):
            y = -1.72 + i * .43
            if rg.uniform() < .22 or loch(g * .95, y):
                continue
            T.append(kasten(.24, .41, .34 * rg.uniform(.7, 1.15), .04).gedreht('z', rg.normal() * 4).verschoben(g * 1.10, y, .15))
        T += [kasten(.42, .42, h, .05, (g * 1.14, e * 1.98, h / 2 - .1)) for e, h in ((-1, .80), (1, .55))]
    T += [kasten(.38, .3, .24, .04).gedreht('z', 40 * k).gedreht('x', 25).verschoben(seite * (.9 + .25 * k), .5 * (k - 1), -.30) for k in range(3)]
    flicken = bretter(.78, 2.35, .05, .19, .06, saat).gedreht('z', 3 * seite).verschoben(seite * .62, .1, 0)
    ding(sc, [(summe(T), stadtstein()), (flicken, S.holz('#6b5a46', '#2a2018', 1., 1, .6))], (X, 0, 0))


def mauerecke(b, t, stoff):
    """Zwei Wände, die vom Haus übrig sind, und was von den anderen daneben liegt."""
    fenster = [(b * .5, .56, .8, 1.8)]
    return [(summe([ruinenwand((-b / 2, t / 2), (b / 2, t / 2), 2.7, 71, fenster, .7), ruinenwand((-b / 2, -t / 2), (-b / 2, t / 2), 2.5, 72, (), .9), quaderschutt(1.5, 34, 4, .32)]), stoff)]


def turmstumpf(r, h, stoff):
    from kit.bauwerk import rundmauer
    bruch = lambda a, z: z > h * (.55 + .40 * np.sin(np.radians(a * 1.5 + 20)) + .08 * np.sin(np.radians(a * 7)))
    return [(summe([rundmauer(r, h, .26, .5, .32, 5, verj=.03, fehlt=bruch), quaderschutt(r * 1.5, 26, 6, .3)]), stoff), (drehteil([(r * .7, 0), (r * .66, .8), (0, .8)], 24), S.fels('#2a2724', '#100e0d'))]


def langhaus(stoff):
    """Kirchenschiff ohne Dach: Seitenwände mit hohen Fenstern, Strebepfeiler, halbrunder Chor im Osten."""
    from kit.bauwerk import rundmauer
    fenster = [(m, .62, .8, 2.7) for m in (1., 2.5, 4., 5.5)]
    T = [ruinenwand((-3.4, y), (3.1, y), 3.2, s, fenster, z) for y, s, z in ((-1.7, 81, .75), (1.7, 82, .30))]
    T += [ruinenwand((-3.4, -1.7), (-3.4, 1.7), 3.8, 83, [(1.7, 1.0, 0., 2.0)], .35)]
    T += [rundmauer(1.75, 3., .26, .5, .3, 7, fehlt=lambda a, z: 90 < a < 270 or z > 2.6 - .9 * np.sin(np.radians(a)) or (abs(a % 60 - 30) < 9 and .8 < z < 2.3)).verschoben(3.1, 0, 0)]
    T += [kasten(.36, .55, h, .04, (x, g * 2.0, h / 2)) for g in (-1, 1) for x, h in ((-3.4, 2.8), (-1.7, 2.2), (-.1, 1.2), (1.4, 2.5), (3.0, 1.8))]
    T += [quaderschutt(1.3, 26, 8, .3).verschoben(x, 0, 0) for x in (-1.8, 1.2)] + [saeule(h, .2, i).verschoben(x, .8 * g, 0) for i, (x, g, h) in enumerate([(-2.2, 1, 1.4), (-.6, 1, 2.3), (1., 1, .9), (-.6, -1, .7), (1.2, -1, 1.2)])]
    return [(summe(T), stoff)]


def bau(sc):
    licht(sc, '#efe4d2', 4.3, ('#a3a8aa', '#4a443c', 1.25), winkel=7.)
    hoehe = lambda X, Y: rauh(X, Y, .45, 1) * (.03 + .10 * np.clip(draussen(X, Y), 0, 3)) + flussbett(X, Y)
    # Straßen: Pflaster, an vielen Stellen von Asche zugedeckt
    decke = lambda X, Y: glattstufe(-.52, -.30, rauh(X, Y, .42, 12))
    strasse = lambda X, Y: np.maximum(wege(X, Y, 1.35), .8 * glattstufe(1.2, 2.2, draussen(X, Y)) * glattstufe(.02, .2, rauh(X, Y, .3, 21))) * decke(X, Y)
    geroell = lambda X, Y: np.maximum(ufer(X, Y, .8), .85 * glattstufe(.3, 1.6, draussen(X, Y)) * glattstufe(-.1, .25, rauh(X, Y, .4, 8)))
    zonen = lambda X, Y: np.stack([strasse(X, Y), geroell(X, Y), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [
        lage('coast_sand_01', 6., '#b3aca2', .78, .30, .4),
        lage('cobblestone_floor_08', 3.4, '#a7a7a6', .56, .35, .9, rauheit=.8),
        lage('rock_ground_02', 4.5, '#9a958c', .85, .30, 1.),
        lage('monastery_stone_floor', 3.6, '#c9c4bc', 1.25, .22, .7)])
    wasser(sc, '#0f1514', '#353b37')
    for i, x in enumerate((-5.5, 5.5)):
        bruecke(sc, x, i + 2)
    stein_, holz_ = stadtstein(), kohle()
    # Häuser am Rand, oben das Langhaus einer Kirche, dazwischen Mauerecken und Turmstümpfe
    formen = [hausruine(b, t, h, i, stein_, holz_) for i, (b, t, h) in enumerate([(5.4, 3.8, 2.7), (3.6, 3.0, 2.2), (6.2, 3.4, 2.4)])] + [mauerecke(3.2, 2.6, stein_), turmstumpf(1.25, 3.0, stein_)]
    reihen = [[(-12.9, 13.2, 86), (12.9, 5.6, 94), (6.0, -22.2, 4)],
              [(-12.0, -5.2, 97), (12.2, 14.4, 84), (-9.4, -20.6, -7), (12.3, -20.8, 12)],
              [(-7.0, 21.6, 5), (13.0, -13.4, 91), (-2.0, -22.8, -3)],
              [(-12.4, 5.2, 80), (11.9, 9.8, 15), (12.0, -5.8, -76), (-12.2, -11.2, 8), (7.6, 18.6, 188), (2.2, -19.0, 12), (-12.3, 20.2, 200)],
              [(-12.0, -16.2, 0), (11.4, 20.2, 70), (-11.6, 8.8, 130)]]
    for form_, orte_ in zip(formen, reihen):
        aufstellen(sc, form_, [(x, y, 0, w, 1.) for x, y, w in orte_])
    ding(sc, langhaus(stein_), (2.0, 20.8, 0), -4)
    # Reste der Stadtmauer als Feldrand
    for i, (p, q) in enumerate([((-9.5, 16.5), (9.5, 16.5)), ((-9.5, -16.5), (9.5, -16.5)), ((-9.5, 2.2), (-9.5, 16.5)), ((9.5, 2.2), (9.5, 16.5)), ((-9.5, -16.5), (-9.5, -2.2)), ((9.5, -16.5), (9.5, -2.2))]):
        ding(sc, [(ruinenwand(p, q, .62, i + 60, (), 1.25, .20, .46, .36), stein_)])
    rand = lambda ab, bis=99: (lambda X, Y: (draussen(X, Y) > ab) * (draussen(X, Y) < bis) * (np.abs(Y) > 1.9))
    streue(sc, [[(quaderschutt(.8, 14, i, .22), stein_)] for i in range(4)], orte(46, z, rand(.7), 1, 1.4), (.6, 1.1), 4)
    streue(sc, [[(quaderschutt(.25, 1, i, .0, (.46, .28, .24)), stein_)] for i in range(5)], orte(90, z, lambda X, Y: rand(.15)(X, Y) + .05 * (np.abs(np.abs(X) - 8.7) < .3), 2, .5), (.6, 1.1), 10)
    streue(sc, [[(summe([balken((0, 0, .06), (1.7, .2, .10), .13), balken((.3, -.3, .08), (.9, .9, .22), .10)]), holz_)] for i in range(2)], orte(34, z, rand(.5), 5, 1.2), (.7, 1.2), 4)
    streue(sc, toter_baum(3, ('#322a24', '#110d0b'), hoch=3.0, dick=.15, tiefe=4), orte(15, z, rand(1.5), 7, 3.), (.7, 1.))
    streue(sc, gras(('#5f5b48', '#928a70'), hoch=.24, halme=20, weit=.16), orte(1500, z, lambda X, Y: (draussen(X, Y) > .1) * .6 + .22 * ruhig(X, Y) * (rauh(X, Y, .5, 5) > .22), 9), (.6, 1.3))
    streue(sc, gras(('#55513e', '#8a8262'), hoch=.42, halme=22, weit=.12), orte(170, z, abseits(1.6, .2), 10), (.6, 1.2))
    streue(sc, kiesel(6, S.fels('#8a867e', '#46423b', 0., 2.)), orte(700, z, lambda X, Y: .10 * ruhig(X, Y) + .9 * ufer(X, Y, .6) + .4 * (draussen(X, Y) > .3), 11), (.03, .10), 20)
    streue(sc, [[(quaderschutt(.05, 1, i, .0, (.5, .34, .3)), stein_)] for i in range(4)], orte(36, z, abseits(1.7, .3), 12, .5), (.5, 1.), 14)


def kathedrale():
    """Ausgebrannte Kathedrale: ein Turm steht noch, der andere ist gefallen; im Giebel die leere Fensterrose. Schauseite −Y, 11 breit, 17 hoch."""
    turm = [((-1.7, -1.7), (1.7, -1.7)), ((1.7, -1.7), (1.7, 1.7)), ((1.7, 1.7), (-1.7, 1.7)), ((-1.7, 1.7), (-1.7, -1.7))]
    schlitze = [(1.7, .8, 5.5, 8.2), (1.05, .62, 10.4, 13.4), (2.35, .62, 10.4, 13.4)]
    T = [ruinenwand(p, q, 16.5, i, schlitze, .16, .42, .85, .45).verschoben(-3.9, 0, 0) for i, (p, q) in enumerate(turm)]
    T += [ruinenwand(p, q, 9.8, i + 7, schlitze[:1], .75, .42, .85, .45).verschoben(3.9, 0, 0) for i, (p, q) in enumerate(turm)]
    T += [kasten(.5, .5, h, .06, (x, y, h / 2)) for x, h in ((-5.7, 13.5), (-2.1, 15.), (2.1, 8.4), (5.7, 6.2)) for y in (-1.8,)]

    def offen(u, z):   # Giebelfeld mit Portal und Rose
        x = (u - .5) * 4.4
        rose = np.hypot(x, z - 7.3) < 1.45
        portal = abs(x) < 1.0 * np.sqrt(max(0., 1 - max(0., (z - 2.6) / 1.5) ** 2)) and z < 4.1
        giebel = z > 11.4 - abs(x) * 1.1 - .5 * np.sin(x * 4)
        return rose or portal or giebel
    T.append(mauer((-2.2, -1.2), (2.2, -1.2), 11.4, .42, .8, .5, 3, fehlt=offen))
    rose = [ring(1.42, .13, 36, 8), ring(.45, .08, 20, 6)] + [zylinder((np.cos(a) * .45, np.sin(a) * .45, 0), (np.cos(a) * 1.4, np.sin(a) * 1.4, 0), .06, None, 6) for a in np.arange(8) * TAU / 8 if a not in (TAU / 8 * 3,)]
    T.append(summe(rose).gedreht('x', 90).verschoben(0, -1.25, 7.3))
    hohe = [(m, 1.15, 1.6, 6.6) for m in (1.6, 4.1, 6.6, 9.1)]
    T += [ruinenwand((x, 1.6), (x, 12.5), 8.6, i + 20, hohe, .55, .42, .85, .45) for i, x in enumerate((-2.4, 2.4))]
    return summe(T)


def buehne(sc):
    """Fürs Gemälde: Gegenlicht durch Rauch, die Kathedrale über der Furt, die Stadt verliert sich im Dunst."""
    licht_neu(sc, (4, 30, 11), '#ffdca4', 4.6, ('#8d979d', '#4d463c', 1.15), 4., ((-8, -10, 8), '#a9b4bb', 1.1))
    st = S.fels('#77736c', '#2f2c28', .06, .6)
    ding(sc, [(kathedrale(), st)], (12.6, 30., -.2), -20, 1.)
    rg = np.random.default_rng(5)
    haeuser = [hausruine(4.5, 4., h, i + 30, st, kohle()) for i, h in enumerate((5.5, 7.5, 4.5))]
    for i, form in enumerate(haeuser):
        aufstellen(sc, form, [(rg.uniform(-14, 34), y, -.3, rg.uniform(-25, 25), rg.uniform(.9, 1.4)) for y in rg.uniform(27, 62, 9)])
    ding(sc, [(kasten(150, 110, .2), S.fels('#5a564e', '#2c2925', 0., .3))], (10, 81, -.35))
    # nah am Betrachter: Mauerrest mit Fensterbogen, verkohlte Balken
    ding(sc, [(ruinenwand((-8.6, -4.6), (-7.22, -5.2), 5.6, 91, [(.6, .5, 1.6, 3.2)], .35), stadtstein())])
    ding(sc, [(summe([balken((0, 0, .1), (2.6, .9, .35), .2), balken((.4, 1.1, .1), (2.2, -.2, .75), .17)]), kohle()), (quaderschutt(1., 22, 4, .4), stadtstein())], (-3.6, -5.4, 0), 20)


def rauch(r, x, y):
    r = ohne_naht(r)
    r = rauchsaeule(r, x, y, (.36, .335), '#3b3b3b', .33, .012, .20, .8, 3, '#d8581c')
    r = rauchsaeule(r, x, y, (.93, .345), '#4a4a48', .28, .010, .16, .6, 8, '#b04818')
    r = nebelband(r, x, y, .385, .030, '#b3aea0', .55, 2)
    r = lichtbahnen(r, x, y, (.665, .225), '#f4ead0', .22, 6, 2.6)
    return kraeftiger(tonung(r, '#1c242b', '#e2dac8', .45), 1.15, 1.22)


GEMAELDE = dict(auge=(-7.5, -11.5, 2.9), blick=(.6, 12., -2.6), brenn=28, belichtung=1.55,
                himmel=('#343d44', '#c9c2b0'), wolken=('#23292e', '#d9d2bf', .62), berge=(('#8b8980', .04),),
                dunst=('#a19d92', 10., 42., .90), sonne=(.665, .225, .085, '#fff0cc', 1.1), nachher=rauch)
