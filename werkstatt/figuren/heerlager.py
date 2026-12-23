"""Belagerungslager des Feindes: Rundzelt des Heerführers mit dunklem Spitzdach, davor eine Palisade mit Tor aus Spießen, Feldzeichen, Rammbock, Sturmleitern und Wachfeuer."""
from figuren.teile_lager import *
ZELT, R0, W0, D0 = (.22, .34, 0), .76, .72, 1.02     # Ort, Radius, Wandhöhe, Dachhöhe darüber
FEUER = (-.66, -.46, 0)


def rundzelt(kaputt):
    """Rundzelt: Wand aus schweren Bahnen, Kegeldach mit Rippen, Dachkranz ausgefranst, oben Eisendorn mit Schädel und Hörnern."""
    n = 12
    dunkel, team, haut_ = S.leder('#4a3a2c', '#1e150e', '#7a6248'), TEAM(), S.fell('#4e4236', '#7e6c56', '#1c150f')
    wand, dach = {0: [], 1: []}, {0: [], 1: [], 2: []}
    for i in range(n):
        w0, w1 = (i - .02) / n * TAU, (i + 1.02) / n * TAU
        mitte = np.degrees((w0 + w1) / 2)
        tor = abs((mitte - 270 + 180) % 360 - 180) < 16
        rechts = 285 < mitte or mitte < 20
        if not tor and not (kaputt and 285 < mitte < 345):
            g = [[(np.cos(w) * (R0 + .02 + .05 * (1 - h) + .022 * np.sin(w * 40 + h * 2)),
                    np.sin(w) * (R0 + .02 + .05 * (1 - h) + .022 * np.sin(w * 40 + h * 2)), W0 * h + .01) for h in np.linspace(1, 0, 12)]
                    for w in np.linspace(w0, w1, 12)]
            wand[i % 2].append(gitterlappen(g, i, .05, .014))
        if kaputt and rechts and mitte > 285 : continue
        g = []
        for w in np.linspace(w0, w1, 9):
            rippe = np.cos((w * n / TAU % 1) * TAU) * .5 + .5
            sp = []
            for t in np.linspace(0, 1, 24):
                r = (R0 + .13) * t ** 1.12 + .035
                sp.append((np.cos(w) * r, np.sin(w) * r, W0 + D0 * (1 - t) - .10 * np.sin(np.pi * t) - (1 - rippe) * .055 * np.sin(np.pi * t ** .8) + .02))
            sp.append((np.cos(w) * (R0 + .175), np.sin(w) * (R0 + .175), W0 - .12))
            g.append(sp)
        dach[(0, 1, 0, 2)[i % 4]].append(gitterlappen(g, i, .045 if not kaputt else .10, .016, .0 if not kaputt else .05))
    T = [(summe(l), s) for l, s in ((wand[0], dunkel), (wand[1], team), (dach[0], dunkel), (dach[1], team), (dach[2], haut_)) if l]
    zott = summe([pelz(d, 260, .10, .010, (0, 0, -1), i) for i, d in enumerate(dach[2])]) if dach[2] else LEER()
    T.append((zott, S.haar('#40352a', '#7c6a54')))
    T.append((drehteil([(R0 - .06, 0), (R0 - .06, W0), (.05, W0 + D0 * .86)], 30, deckel=False), RUSS()))
    rippen = [rohr([(np.cos(w) * .03, np.sin(w) * .03, W0 + D0 + .10), (np.cos(w) * (R0 * .5), np.sin(w) * (R0 * .5), W0 + D0 * .52 - .06),
            (np.cos(w) * (R0 + .10), np.sin(w) * (R0 + .10), W0 + .02)], [.016, .020, .022], 6, 12) for w in np.arange(n) / n * TAU]
    T.append((summe(rippen), HOLZ()))
    s = W0 + D0
    T.append((zylinder((0, 0, s - .1), (0, 0, s + .52), .032, .004, 8) + ring(.075, .020, 16, 6).verschoben(0, 0, s + .05), S.schwarzstahl()))
    T.append((summe([rohr([(q * .03, 0, s + .22), (q * .16, 0, s + .22), (q * .26, 0, s + .30), (q * .27, 0, s + .44)], [.034, .032, .022, .004],
            8, 14) for q in (-1, 1)]) + schaedel((0, -.05, s + .20), 0, 1.25), S.knochen()))
    # Eingang: zwei zurückgeschlagene Bahnen
    for q in (-1, 1): T.append((haengetuch((q * .16, -R0 - .05, W0 - .01), (q * .30, -R0 + .03, W0 - .01), W0 - .04, 5 + q, .08, .03,
            (q * .09, -.05, 0), .014), team))
    T.append((summe([stamm((q * .20, -R0 - .02, -.05), (q * .19, -R0 - .02, W0 + .04), .030, 0, q + 2) for q in (-1, 1)]), HOLZ()))
    return an(T, ZELT)


def wall(kaputt):
    """Palisade im Halbkreis dahinter und vorn zwei niedrige Stücke mit Lücke als Tor."""
    hinten = np.radians(np.linspace(-8, 188, 40))
    T = [(palisade(np.stack([1.36 * np.cos(hinten), .30 + 1.08 * np.sin(hinten)], 1), .92, .072, 3, (4, 5, 6, 7) if kaputt else (), 5.), HOLZ())]
    for i, (a, b) in enumerate(((186, 236), (302, 352))):
        if kaputt and i: continue
        w = np.radians(np.linspace(a, b, 14))
        T.append((palisade(np.stack([1.36 * np.cos(w), .20 + 1.16 * np.sin(w)], 1), .50, .062, 8 + i, (), 6.), HOLZ()))
    if kaputt: T.append((summe([stamm((1.30, .10, .04), (.96, -.52, .08), .066, .2, 1), stamm((1.42, -.10, .04), (1.18, -.70, .06), .066, .2, 2),
            stamm((1.06, -.62, -.05), (1.10, -.66, .24), .062, 0, 3)]), KOHLE()))
    spitzen = [stamm((1.40 * np.cos(w), .16 + 1.18 * np.sin(w), .02), (1.66 * np.cos(w), .16 + 1.42 * np.sin(w), .40), .034, .14, i)
            for i, w in enumerate(np.radians([196, 212, 228, 312, 328, 344])) if not (kaputt and i > 2)]
    T.append((summe(spitzen), ALTHOLZ()))
    return T


def rammbock(kaputt):
    """Eisenbeschlagener Rammbalken auf Böcken, daneben Steinkugeln."""
    T = [(stamm((-.52, 0, .34), (.44, 0, .34), .098, 0, 3, 12), S.holz('#5a4530', '#20150c', achse=0)),
            (drehteil([(.0, -.02), (.112, -.02), (.118, .16), (.094, .22), (.05, .30), (0, .31)], 14).gedreht('y', 90).verschoben(.38, 0,
            .34) + summe([ring(.104, .016, 18, 6, 1.6).gedreht('y', 90).verschoben(x, 0, .34) for x in (-.40, -.10, .20)]), S.schwarzstahl(rost=.9))]
    T.append((summe([balken((x - .12 * s, y * .20, 0), (x + .10 * s, y * .10, .42), .06) for x in (-.32, .20) for s in (-1, 1)
            for y in (-1, 1)] + [balken((x, -.16, .25), (x, .16, .25), .05) for x in (-.32, .20)]), HOLZ()))
    kugeln = summe([stein((.085, .085, .082), i, .25, 14).verschoben(x, y, z)
            for i, (x, y, z) in enumerate(((-.62, -.28, .07), (-.46, -.32, .07), (-.54, -.16, .07), (-.54, -.26, .20)))])
    T.append((kugeln, S.fels('#76716a', '#34312c')))
    return an(T, (.56, -.78), -16, .90) if not kaputt else an(T[:2], (.56, -.80, -.22), -30, .90, (0, 6)) + an(T[3:], (.56, -.78), -16, .9)


def zeichen(kaputt):
    """Zwei hohe Feldzeichen, Sturmleitern an der Palisade, Köpfe auf Spießen."""
    T = standarte((-1.02, -.10), 1.92, .56, 1.12, -8, 3, True, -3,
            .05) + ([] if kaputt else standarte((1.18, -.16), 1.70, .50, .96, 10, 7, False, 4, .05))
    for i, (x, y, w) in enumerate(((-.62, .92, 24), (-.42, 1.00, 12))):
        leiter = summe([stamm((s * .12, 0, 0), (s * .10, 0, 1.36), .022, 0, i)
                for s in (-1, 1)] + [zylinder((-.13, 0, h), (.13, 0, h), .014, n=6) for h in np.linspace(.14, 1.24, 7)])
        T.append((leiter.gedreht('x', -14).gedreht('z', w).verschoben(x, y + .14, 0), ALTHOLZ()))
    for i, (x, y, h) in enumerate(((-.30, -1.02, .74), (.20, -1.10, .66))):
        if kaputt and i: continue
        T += [(zylinder((x, y, 0), (x, y, h), .018, .012, 7), HOLZ()), (schaedel((x, y - .01, h + .02), -14 + 30 * i, 1.1), S.knochen())]
    T += an(schild('dreieck', .95), (-.14, -.66, .25), 10, 1., (-24, 0))
    return T


def koerper(z):
    T = [(dreck(1.52, 41, .05), ERDE())]
    if z == 'truemmer':
        w = np.radians(np.linspace(-8, 188, 40))
        T += [(palisade(np.stack([1.36 * np.cos(w), .30 + 1.08 * np.sin(w)], 1), .34, .072, 3, (4, 5, 6, 7, 13, 14, 15, 21, 22, 27, 28, 29), 9.),
                KOHLE())]
        T += an([(plane(.86, .40, 3), S.leder('#4a3a2c', '#1e150e', '#7a6248')),
                (plane(.50, .34, 6, streck=(1.2, .8)).verschoben(-.22, -.24, .08), TEAM()),
                (plane(.36, .30, 9).verschoben(.42, .22, .12), S.fell('#4e4236', '#7e6c56', '#1c150f'))], ZELT)
        T += [(summe([stamm((-.50, .06, .10), (.70, .52, .52), .032, 0, 1), stamm((.92, -.06, .08), (-.10, .62, .50), .032, 0, 2)]), HOLZ()),
                (summe([stamm((.10, -.42, .08), (.36, .60, .54), .032, 0, 3), stamm((-1.28, -.30, .05), (-.76, -.78, .08), .066, .2, 4)]), KOHLE())]
        T += an(rammbock(True), (0, 0, 0)) + [(plane(.30, .06, 5, streck=(.8, 1.3)).verschoben(-.92, -.10, .02), TEAM()),
                (schaedel((-.16, -.84, .10), -12, 1.25) + schaedel((-.62, -.96, .08), 30, 1.1), S.knochen())]
        return T + an(feuerstelle(.86, 3, True), FEUER)
    kaputt = z == 'schaden'
    T += wall(kaputt) + rundzelt(kaputt) + rammbock(kaputt) + zeichen(kaputt) + an(feuerstelle(.86, 3), FEUER)
    if kaputt: T.append((summe([stamm((.50, .10, .90), (1.10, -.34, .10), .032, 0, 5), stamm((.80, .16, .80), (1.22, .06, .30), .030, 0, 6)]),
            KOHLE()))
    T += an(tonne(.72), (-.30, -.20)) + an(tonne(.66), (-.12, -.42 + .1))
    T.append((steine((0, 0), 1.42, 24, (.025, .06), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    x, y, _ = FEUER
    f = Flammen(zungen((x, y, .07), .20, .50, 9, 8), 8)
    return Bauwerk(koerper, 2.2, Oben(f, flackern(5), dirs=1), feuer=[(.6, .1, 1.0), (.1, .4, 1.5), (-.2, .1, .8)], licht=[(x, y, .25, .7)])
