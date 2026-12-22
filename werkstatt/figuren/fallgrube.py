"""Fallgrube: Grube mit angespitzten Pfählen, mit Zweigen, Matten und Erde getarnt. Der Trümmerzustand zeigt sie zugeschnappt: Abdeckung eingebrochen, Spieße blutig."""
from figuren.teile_lager import *
ERDREICH = lambda: S.fels('#665038', '#2c2217', 0., 2.8, .3)
R0 = .80


def rand_(hoch=.17, saat=5):
    """Niedriger Aushubwall rings um die Grube; innen fällt er ins Dunkel ab."""
    a = np.linspace(0, TAU, 90, endpoint=False)
    k = 1 + .13 * fraktal(np.stack([np.cos(a) * 2, np.sin(a) * 2, a * 0], 1), 1., 3, saat)
    g = [[(np.cos(w) * R0 * s * q, np.sin(w) * R0 * s * q * .92, .012 + hoch * (glattstufe(.80, .98, s) * glattstufe(1.42, 1.02, s)))
            for s in np.linspace(.74, 1.42, 26)] for w, q in zip(a, k)]
    N = gitter(np.array(g), True)
    u = N.v[:, 2] / hoch
    N.v[:, 2] += (.05 * fraktal(N.v, 6., 4, saat) + .02 * fraktal(N.v, 16., 2, saat + 1)) * np.clip(u * 1.6, 0, 1)
    N.v[:, 2] = np.maximum(N.v[:, 2], .006)
    return N


def spiesse(hoch):
    """Angespitzte Pfähle, die aus dem Dunkel ragen. → (Pfähle, Spitzen)"""
    rg = np.random.default_rng(9)
    P, Q = [], []
    for i in range(17):
        w, r = i * 2.4, .13 + .15 * np.sqrt(i)
        if r > .62: r = rg.uniform(.2, .6)
        o = v3(np.cos(w) * r, np.sin(w) * r * .9, .01)
        d = norm(v3(-np.cos(w) * .22 + rg.normal() * .16, -np.sin(w) * .22 + rg.normal() * .16, 1))
        h = rg.uniform(.30, .42) * hoch
        P.append(stamm(o, o + d * h * .72, .036, 0, i, 8))
        Q.append(zylinder(o + d * h * .70, o + d * h, .036, .003, 8).genarbt(.002, 9, i))
    return summe(P), summe(Q)


def zweige(n, r, z, saat, dick=.013, loch=None):
    """Kreuz und quer gelegte Ruten."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(n):
        w, p = rg.uniform(0, np.pi) if saat % 2 else (i % 2) * np.pi / 2 + rg.normal() * .16, rg.uniform(-r, r, 2)
        d = v3(np.cos(w), np.sin(w), 0)
        o = np.array([p[0] * (1 - abs(d[0]) * .7), p[1] * (1 - abs(d[1]) * .7), z + rg.uniform(0, .035)])
        l = np.sqrt(max(.04, r * r - (o[0] ** 2 + o[1] ** 2) * .8)) * rg.uniform(.75, 1.1)
        a, b = o - d * l, o + d * l
        if loch and loch(o): continue
        T.append(rohr([a, (a + b) / 2 + rg.normal(size=3) * (.05, .05, .015), b], [dick, dick, dick * .4], 6, 9))
        if rg.uniform() < .5: T.append(rohr([o, o + v3(np.cos(w + .7), np.sin(w + .7), .10) * l * .35], [dick * .7, dick * .2], 5))
    return summe(T)


def laub(n, r, z, saat, r0=0.):
    """Welkes Laub und Grasbüschel als kleine Blätter."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(n):
        w, q = rg.uniform(0, TAU), np.sqrt(rg.uniform((r0 / r) ** 2, 1)) * r
        b, l = rg.uniform(.022, .040), rg.uniform(.05, .09)
        k = Netz([(0, 0, 0), (b, l * .5, .014), (0, l, .004), (-b, l * .5, .014)], [(0, 1, 2, 3)])
        T.append(k.gedreht('x', rg.uniform(-30, 30)).gedreht('y', rg.uniform(-35, 35)).gedreht('z', rg.uniform(0, 360)).verschoben(np.cos(w) * q,
                np.sin(w) * q * .92, z + rg.uniform(0, .05)))
    return summe(T)


def matte(kaputt):
    """Geflochtene Binsenmatten und ein Stück Tuch in Teamfarbe als Merkzeichen für die eigenen Leute."""
    T = []
    for i, (x, y, w, b, l) in enumerate(((-.24, .20, 14, .74, .60), (.28, -.10, -22, .70, .62), (-.20, -.38, 40, .52, .42))):
        if kaputt and i == 1: continue
        g = np.array([[(u * b / 2, v * l / 2, .20 + .012 * np.sin(u * 40) * np.sin(v * 40) - .05 * (1 - u * u) * (1 - v * v))
                for v in np.linspace(-1, 1, 26)] for u in np.linspace(-1, 1, 30)])
        T.append(gitterlappen(g, i, .10, .014, .05).gedreht('z', w).verschoben(x, y, 0))
    return summe(T)


def koerper(z):
    T = [(dreck(1.22, 23, .02), ERDE()), (rand_(), ERDREICH()), (drehteil([(0, .010), (R0 * .90, .012)], 40), RUSS())]
    offen = z == 'truemmer'
    pf, spi = spiesse(1.1 if offen else .52)
    T += [(pf, S.holz('#4a3826', '#1a110a')), (spi, S.holz('#6a2a1c', '#2a0c08', alt=.1) if offen else S.holz('#94795a', '#54402a'))]
    rg = np.random.default_rng(4)
    pfloecke = []
    for i, w in enumerate(np.radians([200, 250, 292, 342])):   # Merkpflöcke mit Lappen: nur die eigene Seite kennt sie
        o = v3(np.cos(w) * 1.06, np.sin(w) * .98, 0)
        pfloecke.append(stamm(o - (0, 0, .04), o + (rg.normal() * .03, rg.normal() * .03, .34), .022, .08, i))
        T.append((haengetuch(o + (-.10, -.026, .31), o + (.10, -.026, .31), .24, i, .3, .02, (0, -.02, 0), .010, nu=16, nv=10), TEAM()))
    T += [(summe(pfloecke), HOLZ()), (summe([stein((s, s * .9, s * .7), i, .5, 9).verschoben(np.cos(w) * q, np.sin(w) * q * .92, .07)
            for i, (s, w, q) in enumerate(zip(rg.uniform(.025, .06, 30), rg.uniform(0, TAU, 30), rg.uniform(.86, 1.15, 30)))]),
            S.fels('#6e6456', '#2e2820'))]
    if offen:   # eingebrochen: nur am Rand hängen noch Ruten und Mattenfetzen
        am_rand = lambda o: np.hypot(o[0], o[1]) < .42
        T += [(zweige(26, .92, .15, 3, .014, am_rand), HOLZ()), (laub(120, 1.12, .12, 5, .74), S.tuch('#5a5230', '#2e2a18')),
                (gitterlappen(np.array([[(-.74 + .30 * u + .30 * v, .46 - .62 * u, .20 - .16 * v * v) for v in np.linspace(0, 1, 14)]
                for u in np.linspace(0, 1, 20)]), 4, .4, .014, .08), S.tuch('#8a7848', '#42361e', faden=60.))]
        T.append((summe([rohr([(np.cos(w) * .62, np.sin(w) * .56, .18), (np.cos(w) * .40, np.sin(w) * .36, .13),
                (np.cos(w) * .24, np.sin(w) * .22, .04)], [.014, .012, .006], 6, 8) for w in np.linspace(.2, 6., 8)]), HOLZ()))
        return T
    kaputt = z == 'schaden'
    luecke = (lambda o: o[0] > .05 and o[1] < .15) if kaputt else (lambda o: np.hypot(o[0] - .34, o[1] + .30) < .24)
    T += [(zweige(20, .90, .155, 2, .020, luecke), HOLZ()), (zweige(46, .84, .185, 7, .011, luecke), ALTHOLZ()),
            (matte(kaputt), S.tuch('#8a7848', '#42361e', faden=60.))]
    erde_ = summe([stein((s, s, .018), i, .4, 10).verschoben(x, y, .215)
            for i, (x, y, s) in enumerate(((-.36, .30, .20), (-.10, -.44, .16), (.26, .26, .22), (-.52, -.10, .14), (.02, .06, .15),
            (.52, .02, .12)) if not kaputt else ((-.36, .30, .20), (-.52, -.10, .14)))])
    T += [(erde_.genarbt(.012, 14), ERDREICH()), (laub(230, .92, .20, 5) if not kaputt else laub(110, .92, .18, 5, .5),
            S.tuch('#5a5a30', '#2e2e18')), (laub(130, 1.12, .12, 8, .7), S.tuch('#6a5230', '#382a18'))]
    return T


def bau():
    return Bauwerk(koerper, .5, feuer=[(.3, 0, .2)])
