"""Alte Sternwarte: nächtliche Hochebene im Mondlicht. Geborstene Kuppel mit Ringkugel, Marmorplatten im dürren Gras, Säulenstümpfe, eingelegte Messingringe."""
from figuren.teile_arenen1 import *
from kit.bauwerk import quaderschutt, rundmauer

BELICHTUNG = 1.38


def stein_(): return marmor('#8d8c88', '#3c3c40', '#2f2d2c', .75)
def messing(): return S.eisen('#8a7040', '#332a1a', .9, .5, 1., .4)
def kupfer(): return S.eisen('#5f786f', '#2b3734', .55, .62, .6, .5)


def bruecke(sc, X, saat):
    """Marmorbrücke mit gedrehten Geländerdocken; Handlauf und Docken zur Hälfte abgebrochen."""
    rg = np.random.default_rng(saat)
    T = [kasten(2.3, .7, .9, .05, (0, e * 1.5, -.52)) for e in (-1, 1)] + [kasten(2.2, 3.5, .24, .04, (0, 0, -.22))]
    for i in range(5):
        for j in range(3):
            p = kasten(.70 * rg.uniform(.97, 1.), .70 * rg.uniform(.97, 1.), .13, .025)
            T.append(p.gedreht('z', rg.normal() * .9).gedreht('x', rg.normal() * 1.1).verschoben(-.71 + j * .71, -1.42 + i * .71, -.03 + rg.normal() * .012))
    docke = drehteil([(.075, 0), (.085, .05), (.045, .09), (.085, .22), (.075, .30), (.040, .42), (.065, .47), (.065, .50)], 14)
    for g in (-1, 1):
        bruch = rg.uniform(-.9, .9)
        for y in np.arange(-1.45, 1.5, .29):
            if abs(y - bruch) > .45:
                T.append(docke.verschoben(g * 1.10, y, .02))
        for a, b in ((-1.68, bruch - .5), (bruch + .5, 1.68)):
            if b - a > .3:
                T.append(kasten(.20, b - a, .12, .03, (g * 1.10, (a + b) / 2, .57)))
        T += [kasten(.32, .32, .82, .04, (g * 1.12, e * 1.80, .30)) for e in (-1, 1)] + [kugel(.15, 14, 10, (g * 1.12, e * 1.80, .84)) for e in (-1, 1) if rg.uniform() > .3]
    ding(sc, [(summe(T), stein_())], (X, 0, 0))


def kuppel(r=2.7, wand=1.6, offen=(200, 345), saat=0, saeulen=14):
    """Rundbau mit geborstener Kupferkuppel. offen: Winkelbereich (Grad), in dem die Kuppel eingestürzt ist. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    imloch = lambda w: (w - offen[0]) % 360 < (offen[1] - offen[0]) % 360
    M = [rundmauer(r, wand, .26, .55, .30, saat, tuer=(262, .9, 1.25)), drehteil([(r + .75, -.3), (r + .75, .12), (r + .45, .12), (r + .45, .24), (r - .1, .24)], 48, deckel=False),
         drehteil([(r - .2, wand), (r + .16, wand), (r + .22, wand + .12), (r - .05, wand + .16)], 48, deckel=False)]
    for i in range(saeulen):
        w = i / saeulen * 360
        M.append(saeule(wand + .02, .15, i, False).verschoben(r + .30, 0, .1).gedreht('z', w))
    K, L = [], []
    n, m = 30, 9
    for i in range(n):
        for j in range(m):
            w, h = (i + .5) / n * 360, (j + .5) / m
            if imloch(w) and h > .12 + .5 * rg.uniform() * (min((w - offen[0]) % 360, (offen[1] - w) % 360) < 25) or rg.uniform() < .05:
                continue
            a = np.radians(np.linspace(i / n * 360 + .5, (i + 1) / n * 360 - .5, 3))
            e = np.linspace(j / m, (j + .97) / m, 3) * np.pi / 2
            R = r * (1 + rg.normal() * .006)
            p = np.array([[(np.cos(x) * np.cos(y) * R, np.sin(x) * np.cos(y) * R, wand + .14 + np.sin(y) * R) for y in e] for x in a])
            K.append(gitter(p).verdickt(.05))
    for i in range(10):
        w = i * 36 + 6
        bis = 82 if not imloch(w) else rg.uniform(28, 60)
        L.append(rohr([(np.cos(np.radians(w)) * np.cos(np.radians(q)) * r * .985, np.sin(np.radians(w)) * np.cos(np.radians(q)) * r * .985, wand + .14 + np.sin(np.radians(q)) * r * .985) for q in np.linspace(0, bis, 12)], .055 * r / 2.7, 6))
    return [(summe(M), stein_()), (summe(K), kupfer()), (summe(L), messing()), (drehteil([(r * .95, .25), (0, .25)], 40), S.fels('#5a5a5c', '#28282c', .1, 1.4))]


def ringkugel(r=1.2, saat=0):
    """Armillarsphäre: ineinander gekippte Messingringe um eine dunkle Kugel, auf gedrehtem Fuß."""
    T = [ring(r, .050 * r, 60, 6, 1.6).gedreht('x', 90), ring(r * .97, .045 * r, 60, 6, 2.2).gedreht('x', 24).gedreht('y', 12), ring(r * .86, .035 * r, 50, 6).gedreht('x', 66).gedreht('z', 40),
         ring(r * .74, .035 * r, 50, 6).gedreht('y', 72).gedreht('z', 15), ring(r * .93, .030 * r, 60, 6).gedreht('x', -40).gedreht('z', 70)]
    T += [zylinder((-.75 * r, 0, -.98 * r), (.75 * r, 0, .98 * r), .022 * r, None, 6), kugel(.17 * r, 18, 12)]
    fuss = drehteil([(.55 * r, -1.95 * r), (.50 * r, -1.80 * r), (.16 * r, -1.70 * r), (.10 * r, -1.35 * r), (.16 * r, -1.20 * r), (.07 * r, -1.02 * r)], 24)
    return summe(T + [fuss]).verschoben(0, 0, 1.95 * r)


def sternrohr(lang=3.4, r=.26):
    """Großes Messingrohr auf einer Gabel, schräg in den Himmel gerichtet (nach +Y)."""
    rohr_ = drehteil([(r * .55, -lang * .42), (r * .62, -lang * .40), (r * .62, -lang * .12), (r * .85, -lang * .10), (r * .85, lang * .30), (r * 1.08, lang * .32), (r * 1.08, lang * .55), (r * 1.2, lang * .56), (r * 1.2, lang * .6)], 28)
    baender = [ring(r * .9, .035, 28, 6).verschoben(0, 0, z) for z in (-lang * .06, lang * .1, lang * .27)]
    gabel = [balken((g * r * 1.35, 0, 0), (g * r * 1.35, 0, 1.5), .13) for g in (-1, 1)] + [balken((-r * 1.35, 0, .1), (r * 1.35, 0, .1), .16), kasten(1.1, 1.1, .3, .04, (0, 0, 0))]
    return summe([summe([rohr_] + baender).gedreht('x', -48).verschoben(0, 0, 1.5)] + gabel)


def einlagen():
    """Messingringe und Strahlen, bündig in die Turmplätze eingelassen."""
    T = []
    for x, y, r in [(a, b, 1.45) for a in (-5.5, 5.5) for b in (-9.5, 9.5)] + [(0, -13, 2.1), (0, 13, 2.1)]:
        T += [drehteil([(q - .03, .0), (q + .03, .045)], 72, deckel=False).verschoben(x, y, 0) for q in (r, r * .62)]
        for i in range(16):
            a, l = i / 16 * TAU, (.98 if i % 4 == 0 else .82 if i % 2 == 0 else .72)
            T.append(balken((x + np.cos(a) * r * .64, y + np.sin(a) * r * .64, .022), (x + np.cos(a) * r * l, y + np.sin(a) * r * l, .022), .040))
    return summe(T)


def bau(sc):
    licht(sc, '#ccd8f4', 4.4, ('#607098', '#282b38', 1.2), winkel=1.6, gegen=('#8a9ac2', .7))
    hoehe = lambda X, Y: rauh(X, Y, .45, 1) * (.03 + .10 * np.clip(draussen(X, Y), 0, 3)) + flussbett(X, Y)
    terrasse = lambda X, Y: glattstufe(-.05, .2, rauh(X, Y, .35, 8)) * glattstufe(.3, 1., draussen(X, Y))
    zonen = lambda X, Y: np.stack([np.maximum(wege(X, Y, 1.3), .85 * terrasse(X, Y)) * glattstufe(-.42, -.15, rauh(X, Y, .5, 12)), ufer(X, Y, .8), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [
        lage('withered_grass', 5., '#9ba0a2', .62, .34, .8),
        lage('stone_pathway', 4.2, '#c8cad0', .98, .16, .7, rauheit=.92),
        lage('rock_ground_02', 4., '#98a0ae', .85, .20, 1.),
        lage('monastery_stone_floor', 3.6, '#cdd0d8', 1.5, .14, .5, rauheit=.85)])
    wasser(sc, '#080b12', '#1d2431', welle=.7)
    for i, x in enumerate((-5.5, 5.5)):
        bruecke(sc, x, i + 3)
    ding(sc, [(einlagen(), messing())])
    st = stein_()
    # Sternwarte oben, Ringkugel und Sternrohr davor, zerbrochene Säulengänge an den Seiten
    ding(sc, kuppel(2.6, 1.5, (205, 340), 3), (.4, 20.6, 0), 0)
    ding(sc, [(ringkugel(1.0), messing())], (.4, 20.4, .25), 20)
    ding(sc, [(ringkugel(.62), messing())], (-6.6, 18.7, 0), -30)
    ding(sc, [(sternrohr(2.6, .20), messing())], (6.7, 18.6, .1), 24)
    ganz, stumpf = form(saeule(2.5, .24, 1, False), st), [form(saeule(h, .24, i + 2), st) for i, h in enumerate((.9, 1.6, 2.2, 1.2))]
    rg = np.random.default_rng(3)
    reihe = [(g * 10.6, y) for g in (-1, 1) for y in np.r_[np.arange(-22.6, -2., 1.95), np.arange(2.6, 23., 1.95)]] + [(x, 18.0) for x in (-9., -4.2, 4.6, 9.1)] + [(x, -18.4) for x in np.arange(-8.4, 9, 2.1)]
    for x, y in reihe:
        q = rg.uniform()
        if q > .30:
            zeige(sc, ganz if q > .80 else stumpf[int(rg.integers(4))], (x, y, 0), rg.uniform(0, 360), 1., (rg.normal() * 1.5, rg.normal() * 1.5))
    trommel = form(saeule(1.1, .24, 9).verschoben(0, 0, -.4).gedreht('x', 90).verschoben(0, 0, .22), st)
    for p in orte(26, z, lambda X, Y: (draussen(X, Y) > .8) * (draussen(X, Y) < 4) * (np.abs(Y) > 2.2) * (np.hypot(X - .4, Y - 20.6) > 4), 5, 1.6):
        zeige(sc, trommel, p, rg.uniform(0, 360), rg.uniform(.7, 1.1), (rg.normal() * 4, 0))
    # Feldrand: flache Stufe aus Marmorblöcken, vielfach ausgebrochen
    bloecke = [form(kasten(l, .40, .20, .05).genarbt(.030, 3., i), st) for i, l in enumerate((.62, 1.2, .40))]
    rahmen = [(x, g * 16.5, 0) for g in (-1, 1) for x in np.arange(-9., 9.4, 1.16)] + [(g * 9.5, s * y, 90) for g in (-1, 1) for s in (-1, 1) for y in np.arange(2.5, 16.2, 1.16)]
    for x, y, d in rahmen:
        if rg.uniform() > .32:
            zeige(sc, bloecke[int(rg.integers(3))], (x + rg.normal() * .10, y + rg.normal() * .07, rg.uniform(-.04, .06)), d + rg.normal() * 9, 1., (rg.normal() * 5, rg.normal() * 5))
    rand = lambda ab: (lambda X, Y: (draussen(X, Y) > ab) * (np.abs(Y) > 1.9) * (np.hypot(X - .4, Y - 20.6) > 3.4))
    streue(sc, [[(quaderschutt(.6, 9, i, .14, (.44, .30, .24)), st)] for i in range(4)], orte(40, z, rand(.5), 1, 1.4), (.5, 1.), 5)
    streue(sc, gras(('#525a5a', '#9aa294'), hoch=.32, halme=22, weit=.18), orte(2600, z, lambda X, Y: rand(.1)(X, Y) * .75, 5), (.6, 1.5))
    streue(sc, gras(('#565e5c', '#8f978c'), hoch=.13, halme=18, weit=.20), orte(1300, z, lambda X, Y: ruhig(X, Y) * innen(X, Y, .1) * (rauh(X, Y, .5, 5) > .05), 6), (.7, 1.3))
    streue(sc, gras(('#4a5252', '#8d9588'), hoch=.52, halme=24, weit=.12), orte(320, z, abseits(1.7, .22), 7), (.6, 1.2))
    streue(sc, busch(('#3c4644', '#6b766e', '#1a2022'), .40), orte(60, z, rand(.9), 8, .9), (.5, 1.1))
    streue(sc, felsen(5, S.fels('#75777c', '#33353b', .15, .9)), orte(60, z, rand(.6), 9, .9), (.12, .42), 14)
    streue(sc, kiesel(6, S.fels('#83868c', '#3d4048', 0., 2.)), orte(420, z, lambda X, Y: .08 * ruhig(X, Y) + .9 * ufer(X, Y, .5), 11), (.03, .08), 20)


def sterne(n=900, saat=2, weit=340.):
    """Sterne als winzige Kugeln weit hinter allem: so verdecken Bauten sie richtig."""
    rg = np.random.default_rng(saat)
    w, h = np.radians(rg.uniform(20, 160, n)), np.radians(rg.uniform(3, 46, n))
    k = [kugel(q, 6, 4, (weit * np.cos(a) * np.cos(b), weit * np.sin(a) * np.cos(b), weit * np.sin(b))) for a, b, q in zip(w, h, .26 + .75 * rg.uniform(0, 1, n) ** 5)]
    return summe(k)


def buehne(sc):
    """Fürs Gemälde: die geborstene Kuppel mit der großen Ringkugel vor dem Mond, Säulen vorn und am Ufer."""
    licht_neu(sc, (9, 26, 17), '#c6d6fa', 4.6, ('#5c71a4', '#1b2032', .95), 1.5, ((-9, -10, 8), '#8296c6', 1.0))
    st = stein_()
    ding(sc, kuppel(7.4, 5.2, (150, 330), 5, 20), (11.8, 28.5, -.2), 0)
    ding(sc, [(ringkugel(4.6), messing())], (11.0, 27.5, 2.6), 24)
    ding(sc, [(sternrohr(9., .72), messing())], (17.2, 24.4, 3.4), -30)
    for i, (x, y, h, b) in enumerate([(-2.70, -5.9, 7.6, False), (-7.0, 15.4, 6.4, False), (-6.6, 20.4, 6.4, False), (-6.2, 25.4, 4.6, True), (-3.4, 29., 6., False), (.6, 26.6, 5.2, True), (9.4, 13.4, 3.2, True), (11.8, 16.4, 5.4, False)]):
        ding(sc, [(saeule(h, .52, i, b), st)], (x, y, -.1), i * 31)
    ding(sc, [(kasten(9.2, 1.3, .55, .08), st), (kasten(9.6, 1.6, .22, .05), st)], (-6.8, 17.9, 6.75), 94)
    ding(sc, [(saeule(3.6, .5, 11).verschoben(0, 0, -.5).gedreht('x', 90).verschoben(0, 0, .5), st)], (-3.0, -6.7, 0), 68, .72)
    ding(sc, [(kasten(170, 60, .2), S.fels('#3e4348', '#1c1f24', .1, .25))], (0, 55, -.35))
    hell = S.glatt('#ffffff', 1.)
    ding(sc, [(sterne(), hell)], (-7.4, -11.8, 3.))


def nachthimmel(r, x, y):
    r = ohne_naht(r)
    r = mondscheibe(r, x, y, (.735, .165), .060)
    r = nebelband(r, x, y, .385, .026, '#6d80ab', .50, 2)
    return kraeftiger(tonung(r, '#0e1424', '#cddcfa', .28), 1.25, 1.05)


GEMAELDE = dict(auge=(-7.4, -11.8, 3.0), blick=(.6, 12., -2.5), brenn=28, belichtung=1.45,
                himmel=('#0f1730', '#4a5f92'), wolken=('#121a30', '#7d92c4', .40), berge=(('#2c3a5e', .06), ('#1f2a47', .035)),
                dunst=('#55699c', 12., 70., .85), sonne=(.735, .165, .064, '#dfe8ff', 3.3), nachher=nachthimmel)
