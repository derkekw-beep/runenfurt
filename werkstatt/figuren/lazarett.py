"""Feldlazarett: geflicktes, offenes Leinenzelt mit einer Bahn in Teamfarbe, darunter Tragen mit Verwundeten, davor Waschzuber, Verbände auf der Leine, Krücken und Kiste mit Tiegeln."""
from figuren.teile_lager import *
BLUT = lambda: S.tuch('#6a2018', '#34100c', dreck=.7)
VERBAND = lambda: S.tuch('#b0a68e', '#6e6048', dreck=.8)
B0, T0, H0 = 1.50, 1.12, 1.30
ORT = (.10, .28, 0)


def sonnensegel(kaputt):
    """Hinten bis zum Boden, vorn auf Stangen hochgeschlagen: großes Segel quer über dem First (First entlang x)."""
    bahnen = ((0, .22, 0), (.215, .52, 1), (.51, .74, 0), (.73, 1., 0))     # (von, bis, Teamfarbe)
    def punkt(u, v):   # u quer 0..1, v von hinten am Boden (0) über den First (.55) zur vorderen Traufe (1)
        x = (u - .5) * (B0 + .16)
        durch = .07 * np.sin(np.pi * u * 2) ** 2 + .02 * np.sin(u * 13)
        falte = .020 * np.sin(u * TAU * 5 + v * 4) + .012 * np.sin(u * TAU * 11 - v * 7)
        if v < .55:
            q = v / .55
            return (x, T0 / 2 + .26 - q * (T0 / 2 + .26) + falte * (1 - q), .03 + (H0 - .03) * q - .13 * np.sin(np.pi * q) - durch * q)
        q = (v - .55) / .45
        traufe = .08 * q ** 3 * np.sin(np.pi * u * 2) ** 2
        return (x + falte, -q * (T0 / 2 + .12 + .05 * np.sin(u * 9)),
                H0 - .34 * q - .13 * np.sin(np.pi * q) * (.4 + .6 * np.sin(np.pi * u * 2) ** 2) - durch - traufe + falte * .8)
    leinen_, grob, team = LEINEN(), S.tuch('#7c7058', '#40362a', dreck=.8), TEAM()
    N = []
    for i, (u0, u1, art) in enumerate(bahnen):
        if kaputt and i == 2: continue
        g = np.array([[punkt(u, v) for v in np.linspace(1.02, 0, 44)] for u in np.linspace(u0, u1, 16)])
        N.append((gitterlappen(g, i, .03 if not (kaputt and i == 3) else .4, .013, .0 if not kaputt else .10),
                team if art else grob if i == 3 else leinen_))
    flicken = [gitterlappen(np.array([[np.array(punkt(u0 + .11 * x + .01 * np.sin(y * 9), v0 + .11 * y)) + (0, -.012, .018)
            for y in np.linspace(0, 1, 7)] for x in np.linspace(0, 1, 7)]), i, .10, .008)
            for i, (u0, v0) in enumerate(((.06, .70), (.60, .80), (.86, .66), (.80, .84))) if not (kaputt and i in (1, 2))]
    N.append((summe(flicken), S.tuch('#5e5140', '#30271c', dreck=.8)))
    for u in (.22, .52, .735):       # überwendliche Nähte zwischen den Bahnen
        if kaputt and u > .5: continue
        N.append((summe([kapsel(np.array(punkt(u - .012, v)) + (0, -.006, .022), np.array(punkt(u + .012, v + .008)) + (0, -.006, .022), .005,
                n=5, m=3) for v in np.linspace(.58, .98, 13)]), STRICK()))
    seite = []      # linke Seitenwand, vom First schräg zum hinteren Saum
    for y in np.linspace(0, 1, 14):
        oben = punkt(0., .55 * (1 - y))
        seite.append([(-(B0 / 2 + .05) + .02 * np.sin(y * 20), oben[1], max(.02, oben[2] * h)) for h in np.linspace(1, 0, 12)])
    N.append((gitterlappen(seite, 3, .06, .010), leinen_))
    stangen = [stamm((s * (B0 / 2 + .02), -T0 / 2 - .14, -.05), (s * (B0 / 2 + .02), -T0 / 2 - .16, H0 - .30), .028, 0, s + 2)
            for s in (-1, 1) if not (kaputt and s > 0)] + [stamm((s * (B0 / 2 + .02), 0, -.05), (s * (B0 / 2 + .02), 0, H0 + .12), .034, .08,
            s + 5) for s in (-1, 1)] + [stamm((-B0 / 2 - .10, 0, H0 - .01), (B0 / 2 + .10, 0, H0 - .01), .028, 0, 9)]
    N.append((summe(stangen), HOLZ()))
    s_, p_ = leinen_abspannung([((s * (B0 / 2 + .02), -T0 / 2 - .16, H0 - .32), (s * (B0 / 2 + .22), -T0 / 2 - .52, .02))
            for s in (-1, 1) if not (kaputt and s > 0)] + [((s * B0 * .3, T0 / 2 + .10, .30), (s * B0 * .32, T0 / 2 + .46, .02)) for s in (-1, 1)])
    return N + [(s_, STRICK()), (p_, HOLZ())]


def trage(verletzt=True, saat=0):
    """Trage auf Böcken; darauf ein zugedeckter Verwundeter mit verbundenem Kopf. Kopf bei +y."""
    T = [(summe([stamm((s * .17, -.52, .16), (s * .17, .52, .16), .022, 0, saat + s)
            for s in (-1, 1)] + [balken((-.20, y, .08), (.20, y, .08), .045)
            for y in (-.34, .34)] + [balken((s * .17, y, 0), (s * .17, y, .16), .035) for s in (-1, 1) for y in (-.34, .34)]), HOLZ())]
    T.append((gitter(np.array([[(x, y, .165 - .03 * (1 - (x / .17) ** 2)) for y in np.linspace(-.40, .40, 8)]
            for x in np.linspace(-.17, .17, 8)])).verdickt(.012), LEINEN()))
    if not verletzt: return T + [(stein((.10, .07, .006), 3, .3, 14).verschoben(.02, -.06, .155), BLUT())]
    g = []
    for x in np.linspace(-1, 1, 22):
        sp = []
        for y in np.linspace(-1, 1, 30):
            beine_ = .055 * (np.exp(-((x - .38) / .26) ** 2) + np.exp(-((x + .38) / .26) ** 2)) * (y < .1)
            leib = .115 * np.sqrt(max(0, 1 - x * x * .9)) * glattstufe(-.5, .35, y)
            fuesse = .05 * np.exp(-((y + .82) / .12) ** 2) * np.exp(-((abs(x) - .4) / .3) ** 2)
            sp.append((x * .175, y * .33 - .06, .165 + max(beine_, leib) + fuesse - .02 + .008 * np.sin(y * 17 + x * 6)))
        g.append(sp)
    T.append((gitterlappen(np.array(g)[:, ::-1], saat, .06, .012), S.tuch('#6e6650', '#38301f') if saat % 2 else TEAM()))
    kopf = kugel((.070, .088, .078), 16, 12, (0, .36, .235))
    binde = kugel((.074, .060, .081), 16, 10, (0, .395, .238)) + ring(.074, .014, 18, 6, 2.).gedreht('x', 78).verschoben(0, .372, .238)
    arm = rohr([(.12, .22, .235), (.185, .08, .20), (.215, -.05, .09)], [.030, .026, .020], 8, 10) + kugel((.024, .034, .018), 8, 6,
            (.218, -.075, .068))
    T += [(kopf + arm, S.haut('#a87c60', '#8a5240', '#4a2e22')), (binde, VERBAND()),
            (stein((.030, .022, .020), 2, .2, 9).verschoben(.035, .345, .300), BLUT()),
            (stein((.05, .06, .012), 5, .3, 11).verschoben(-.05, .02, .275), BLUT())]
    return T


def beiwerk(kaputt):
    """Waschzuber mit rotem Wasser, Verbände auf der Leine, Kiste mit Tiegeln, Säge, Krücken."""
    zuber = drehteil([(0, .03), (.15, .03), (.175, .0), (.205, .20), (.185, .20), (.165, .08), (0, .08)], 22, deckel=False)
    T = an([(zuber, HOLZ()), (ring(.196, .010, 24, 6, 2.).verschoben(0, 0, .13), ROSTEISEN()),
            (drehteil([(0, .155), (.178, .155)], 20), S.glatt('#4a120e', .12)),
            (gitterlappen(np.array([[(-.10 + .20 * u, -.24 + .20 * v, .215 - .16 * abs(v - .8) * (v < .8)) for v in np.linspace(0, 1, 12)]
            for u in np.linspace(0, 1, 9)]), 4, .2, .010), VERBAND())], (-.50, -.80))
    pf = (v3(-1.20, -.52, 0), v3(-1.06, .34, 0))
    T.append((summe([stamm(p - (0, 0, .05), p + (0, 0, .92), .026, 0, i) for i, p in enumerate(pf)]), HOLZ()))
    a, b = pf[0] + (0, 0, .88), pf[1] + (0, 0, .88)
    if not kaputt:
        T.append((seil([a, (a + b) / 2 - (0, 0, .05), b], .008), STRICK()))
        for i, (t, w, l) in enumerate(((.16, .13, .50), (.38, .09, .62), (.56, .15, .40), (.80, .10, .56))):
            o = a + (b - a) * t - (0, 0, .045 * np.sin(np.pi * t) + .0)
            d = norm(b - a)
            T.append((haengetuch(o - d * w / 2, o + d * w / 2, l, i, .10, .02, (-.02, 0, 0), .008, nu=10, nv=12), VERBAND()))
    else: T.append((plane(.20, .05, 4).verschoben(-1.04, -.12, .02), VERBAND()))
    T += an(kiste(.42, .28, .22, 3), (.62, -.80), -14)
    for i, (x, y, r) in enumerate(((.50, -.74, .045), (.62, -.80, .036), (.74, -.80, .050), (.66, -.70, .030))):
        T.append((drehteil([(r * .7, 0), (r, r * .8), (r * .8, r * 1.8), (r * .5, r * 2.1), (r * .62, r * 2.4), (0, r * 2.4)], 12,
                deckel=False).verschoben(x, y, .25), S.fels('#7a5a3c' if i % 2 else '#4a5a4a', '#33261a', 0., 4., .1)))
    kruecke = lambda: summe([zylinder((0, 0, 0), (0, 0, .78), .016, .014, 7), balken((-.10, 0, .79), (.10, 0, .79), .035),
            balken((-.02, 0, .46), (.08, 0, .46), .024)])
    T += an([(kruecke(), HOLZ())], (.92, -.46, 0), -20, 1., (-16, 6)) + an([(kruecke(), HOLZ())], (1.02, -.38, 0), 20, 1., (-14, -5))
    T.append((summe([stein((s, s * .8, .006), i, .3, 9).verschoben(x, y, .055)
            for i, (x, y, s) in enumerate(((-.12, -.86, .07), (.04, -.74, .05), (.16, -.92, .035), (.0, -.58, .06)))]), S.glatt('#3a100c', .3)))
    return T


def koerper(z):
    T = [(dreck(1.34, 33, .045), ERDE()), (stein((.82, .62, .02), 5, .3, 26).verschoben(.08, .10, .04), S.haar('#5a4c2c', '#8a7644'))]
    if z == 'truemmer':
        T += an([(plane(.72, .28, 5, streck=(1.15, .85)), LEINEN()), (plane(.46, .28, 8, streck=(1.2, .7)).verschoben(.24, -.22, .05), TEAM())], ORT)
        T += [(summe([stamm((-.80, .10, .08), (.52, .52, .34), .034, 0, 1), stamm((.86, .02, .06), (-.10, .40, .36), .032, 0, 2),
                stamm((-.42, -.52, .06), (.20, .30, .32), .030, 0, 3)]), HOLZ())]
        T += an(trage(False, 2), (-.62, -.44, 0), 62, 1., (0, 24)) + an(kiste(.40, .28, .22, 3), (.62, -.66, 0), -14)
        return T + [(plane(.18, .04, 4).verschoben(-.10, -.76, .02), VERBAND()),
                (summe([stamm((.30, -.90, .05), (.92, -.36, .08), .030, 0, 5)]), KOHLE())]
    kaputt = z == 'schaden'
    T += an(sonnensegel(kaputt), ORT)
    for i, (x, w) in enumerate(((-.42, 6), (.06, -4), (.54, 5))):
        T += an(trage(not (kaputt and i == 2), i), (ORT[0] + x, -.22 + .05 * (i % 2), 0), 180 + w, .92)
    T += beiwerk(kaputt)
    if kaputt: T.append((summe([stamm((.40, .10, .78), (.98, -.52, .06), .030, 0, 8), balken((.70, .50, .04), (1.16, .10, .10), .06)]), KOHLE()))
    T.append((steine((0, 0), 1.25, 16, (.025, .05), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    return Bauwerk(koerper, 1.5, feuer=[(.5, .2, 1.0), (-.3, .3, 1.1)])
