"""Palisade: leicht gebogene Wehr aus angespitzten Stämmen auf einem Erdwall, dahinter Streben und Querholz, davor schräge Spieße; Schilde und eine Tuchbahn in Teamfarbe."""
from figuren.teile_lager import *
STAEMME = 17


def bogen(t, y=0.):
    """Linie der Wehr: t -1..1 von links nach rechts, die Mitte zum Feind (+y) vorgewölbt."""
    return v3(t * 1.18, .22 - .30 * t * t + y, 0)


def wall():
    """Aufgeschütteter Erdwall entlang der Linie."""
    g = []
    for t in np.linspace(-1.12, 1.12, 44):
        ende = glattstufe(1.12, .86, abs(t))
        breit = .52 * np.sqrt(max(.02, 1 - (t / 1.13) ** 4)) * (1 + .12 * np.sin(t * 9))
        g.append([bogen(t, q * breit) + v3(0, 0, .02 + .17 * ende * np.exp(-(q / .40) ** 2)) for q in np.linspace(-1, 1, 20)])
    N = gitter(np.array(g))
    N.v[:, 2] += .035 * fraktal(N.v, 6., 4, 2) * (N.v[:, 2] > .04)
    N.v[:, 2] = np.maximum(N.v[:, 2], .004)
    N.f = [t[::-1] for t in N.f]
    return N


def koerper(z):
    kaputt = z == 'schaden'
    T = [(dreck(1.10, 17, .04).skaliert(1.28, .86, 1).verschoben(0, .06, 0), ERDE()), (wall(), S.fels('#665038', '#30251a', 0., 2.6, .3))]
    rg = np.random.default_rng(7)
    ganz, schwarz = [], []
    for i in range(STAEMME):
        t = -1 + 2 * (i + .5) / STAEMME
        h, r = rg.uniform(1.18, 1.46), rg.uniform(.064, .078)
        fuss = bogen(t) + (0, 0, .02)
        neig = v3(rg.normal() * .035, .10 + rg.normal() * .03, 0)
        if z == 'truemmer': h, neig = (rg.uniform(.16, .34), neig * .3) if i % 5 else (0, neig)
        elif kaputt and i in (10, 11, 12, 13): h = (.36, .24, 0, .46)[i - 10]
        if not h: continue
        bruch = z == 'truemmer' or (kaputt and i in (10, 11, 13))
        s = stamm(fuss, fuss + v3(0, 0, h) + neig, r, .07 if bruch else .20, i)
        (schwarz if z == 'truemmer' and i % 2 or kaputt and 9 <= i <= 14 else ganz).append(s)
    T += [(summe(l), s) for l, s in ((ganz, HOLZ()), (schwarz, KOHLE())) if l]
    liegend = lambda n, x0, x1, y0, y1, saat: summe([stamm((g.uniform(x0, x1), g.uniform(y0, y1), .10 + .05 * i),
            (g.uniform(x0, x1), g.uniform(y0, y1), .12 + .05 * i), .066, .2, saat + i) for g in (np.random.default_rng(saat),) for i in range(n)])
    if z == 'truemmer':
        T += [(summe([stamm((-.86, -.30, .10), (-.10, .10, .20), .068, .2, 1), stamm((-.55, .36, .16), (.22, -.22, .24), .068, .2, 2),
                stamm((.95, -.24, .08), (.30, .34, .22), .068, .2, 3)]), HOLZ()),
                (summe([stamm((.10, -.42, .08), (.88, -.02, .24), .066, .2, 4), stamm((-1.08, .02, .10), (-.62, -.46, .08), .066, .2, 5)]), KOHLE())]
        T += [(plane(.36, .12, 3, streck=(1.2, .7)).verschoben(-.30, -.18, .18), TEAM())] + an(schild('rund', .95), (.46, -.42, .12), 10, 1.,
                (-76, 8))
        return T + [(steine((0, 0), 1.0, 26, (.03, .07), 4, .06).skaliert(1, .70, 1), S.fels('#5a544a', '#24201c'))]
    # Querhölzer, Verschnürung und Streben auf der eigenen Seite
    bis = .16 if kaputt else .98
    quer = [rohr([bogen(t, -.085) + (0, .03 * h, h) for t in np.linspace(-.98, bis, 9)], .042, 8) for h in (.42, .92)]
    streben = [balken(bogen(t, -.52) + (0, 0, .02), bogen(t, -.09) + (0, 0, .98), .085) for t in ((-.80, -.27) if kaputt else (-.80, -.27, .27, .80))]
    T += [(summe(quer + streben).genarbt(.006, 9), HOLZ())]
    T.append((summe([wicklung(bogen(t, -.05) + (0, .03 * h, h), .095, (1, 0, 0), 3, .013)
            for t in np.linspace(-.90, bis - .10, 5 if kaputt else 8) for h in (.42, .92)]), STRICK()))
    # Spieße nach vorn, zum Feind, und über die Enden
    sp = [stamm(bogen(t, .16) + (0, 0, .02), bogen(t, .56) + (t * .14, 0, .52), .034, .16, i)
            for i, t in enumerate(np.linspace(-.92, .92, 9)) if not (kaputt and i in (5, 6))]
    sp += [stamm((s * 1.10, -.10, .02), (s * 1.46, -.02, .46), .036, .16, 20 + s) for s in (-1, 1)]
    T.append((summe(sp), ALTHOLZ()))
    # Schilde innen angelehnt und aufgehängt, Tuchbahn über die Spitzen geworfen
    a = bogen(-.55, -.17)
    T += an(schild('rund', .86), a + (0, 0, .66), -14, 1., (-12, 0))
    if not kaputt: T += an(schild('rund', .86), bogen(.55, -.17) + (0, 0, .68), 14, 1., (-12, 0))
    else: T += an(schild('rund', .86), (.62, -.40, .09), 20, 1., (-78, 10)) + [(liegend(3, .15, 1.15, -.45, .10, 5), KOHLE())]
    bahn = []
    for u in np.linspace(-.20, .20, 22):
        o = bogen(u)
        zacke = .05 * abs(np.sin(u * 27))
        bahn.append([o + v3(.015 * np.sin(q * 9), y, h)
                for q, (y, h) in enumerate(kurve([(.24, .92), (.24, 1.20 - zacke), (.16, 1.46 - zacke), (.04, 1.38 - zacke), (-.12, 1.14),
                (-.155, .82), (-.17, .50), (-.20, .24)], 22))])
    if not kaputt: T.append((gitterlappen(bahn, 8, .20, .014, .02), TEAM()))
    else: T.append((gitterlappen(bahn, 8, .5, .014, .12), TEAM()))
    # Vorräte am Wall: Eimer, Pfeilbündel, Beil
    T += an([(summe([zylinder((x, y, 0), (x * 2.2, y * 2.2, .50), .009, .009, 5)
            for x, y in np.random.default_rng(3).normal(size=(9, 2)) * .022]), HOLZ()),
            (summe([klinge(.09, .035, .008, .5, 4).matrix(np.eye(3), (x * 2.2, y * 2.2, .49))
            for x, y in np.random.default_rng(3).normal(size=(9, 2)) * .022]), S.eisen(rost=.6)),
            (wicklung((0, 0, .22), .05, n=3, d=.010), STRICK())], bogen(-.03, -.22) + (.02, 0, 0), 0, 1., (8, 5))
    T += an(ohne_namen(R.axt(.62)), (.34, -.40, .05), 40, 1., (-64, 0))
    T.append((steine((0, -.05), 1.2, 30, (.025, .06), 4, .02).skaliert(1, .62, 1), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    return Bauwerk(koerper, 1.5, feuer=[(.4, .15, .5), (-.6, .1, .7)])
