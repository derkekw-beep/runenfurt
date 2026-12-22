"""Goblinhütte: Kegel aus krummen Stangen, mit zusammengenähten Häuten und geraubtem Tuch behängt, davor Schädelpfähle, Kessel und Abfall."""
from figuren.teile_lager import *
R0, H0 = 1.0, 1.62


def mantel(w, t, ab=0.):
    """Punkt auf dem Hüttenkegel: Winkel w (0 = vorn, im Gegenuhrzeigersinn), Höhe t 0..1, Abstand ab nach außen."""
    r = R0 * (1 - t) ** .92 + .05 + ab
    return v3(np.sin(w) * r, -np.cos(w) * r, H0 * t)


def stangen(kaputt):
    """Tragende Stangen, die oben kreuz und quer herausragen; im Schaden sind die rechten verkohlt und abgebrochen."""
    rg = np.random.default_rng(3)
    ganz, schwarz = [], []
    for i in range(15):
        w = np.radians(i * 24 + rg.uniform(-6, 6))
        if abs((i * 24 + 180) % 360 - 180) < 20: continue
        aus = v3(np.sin(w), -np.cos(w), 0)
        lang = rg.uniform(.22, .62)
        ende = -aus * rg.uniform(.10, .36) + v3(rg.normal() * .05, 0, H0 + lang)
        brand = kaputt and 1 <= i <= 5
        P = [aus * (R0 + .05) - (0, 0, .1), aus * R0 * .54 + rg.normal(size=3) * .045 + (0, 0, H0 * .47), aus * .07 + (0, 0, H0 * .97), ende]
        if brand: P = P[:2] + [P[2] * .55 + P[1] * .45]
        (schwarz if brand else ganz).append(rohr(P, [.046, .044, .034, .016] if not brand else [.046, .040, .012], 8, 16).genarbt(.010, 9, i))
    T = [(summe(ganz), HOLZ())]
    if schwarz: T.append((summe(schwarz), KOHLE()))
    T.append((wicklung((0, 0, H0 * .965), .105, (0, .1, 1), 6, .017), STRICK()))
    return T


def haeute(kaputt):
    """Drei überlappende Reihen von Häuten und Tuchbahnen, an den Rändern vernäht. Vorn bleibt der Eingang offen."""
    bahnen, naehte = {k: [] for k in range(4)}, []
    team = {(0, 1), (0, 5), (1, 3), (1, 0), (2, 2)}
    for j, (t0, t1) in enumerate(((.0, .44), (.33, .73), (.62, .95))):
        n = 7 - j
        for i in range(n):
            w0 = (i / n + .055 * j + .04) * TAU
            w1 = w0 + TAU / n * 1.16
            mitte = np.degrees((w0 + w1) / 2) % 360
            if kaputt and 25 < mitte < 130 and (j > 0 or i == 1): continue
            u, v = np.linspace(0, 1, 15), np.linspace(0, 1, 12)
            saum = .045 * np.sin(u * 11 + i * 2 + j) + .03 * np.sin(u * 23 + i)
            g = np.array([[mantel(w0 + (w1 - w0) * x, t1 + (t0 + s - t1) * y,
                    .035 + .022 * j + .016 * (i % 2) - .05 * np.sin(np.pi * x) * np.sin(np.pi * y)) for y in v] for x, s in zip(u, saum)])
            g[..., 2] = np.maximum(g[..., 2], .015)
            N = gitter(g).genarbt(.016, 5, i + 9 * j)
            tor = (np.abs(N.v[:, 0]) < .27 - .20 * glattstufe(.42, .80, N.v[:, 2])) & (N.v[:, 1] < 0) & (N.v[:, 2] < .78)
            N = N.teil(~tor)
            if not len(N.v): continue
            bahnen[3 if (j, i) in team else (i * 2 + j) % 3].append(N.verdickt(.014))
            kante = g[-1]
            naehte += [kapsel(p * (1.03, 1.03, 1) - (.028, 0, 0), p * (1.03, 1.03, 1) + (.028, 0, .015), .0085, n=6, m=3)
                    for p in kante[1::2] if not (abs(p[0]) < .3 and p[1] < 0)]
    st = (*HAEUTE(), TEAM())
    T = [(summe(b), st[k]) for k, b in bahnen.items() if b]
    return T + [(summe(naehte), S.tuch('#a08c62', '#4a3c26'))]


def eingang():
    """Dunkler Schlund mit Stangenbogen, zurückgeschlagenem Fell und Schädel darüber."""
    innen = drehteil([(R0 * .95, 0), (R0 * .52, H0 * .45), (.02, H0 * .92)], 30, deckel=False)
    bogen = rohr([(-.30, -1.12, -.02), (-.27, -.96, .44), (-.08, -.74, .86), (.08, -.74, .86), (.27, -.96, .44), (.30, -1.12, -.02)], .036, 8,
            28).genarbt(.010, 9)
    klappe = haengetuch((.10, -.80, .80), (.36, -.97, .50), .46, 5, .2, .03, (.10, -.10, 0), .018)
    return [(innen, RUSS()), (bogen, ALTHOLZ()), (klappe, HAEUTE()[1]), (schaedel((0, -.86, .92), 0, 1.35, 16), S.knochen()),
            (rohr([(-.09, -.80, .95), (-.24, -.84, 1.10), (-.30, -.96, 1.28)], [.034, .028, .006], 9,
            12) + rohr([(.09, -.80, .95), (.24, -.84, 1.10), (.30, -.96, 1.28)], [.034, .028, .006], 9, 12), S.knochen('#8a7a5e', '#4a3a28'))]


def beiwerk(kaputt):
    """Schädelpfähle mit Lumpen, Kochkessel am Dreibein, Knochenhaufen, gespannte Haut zum Trocknen."""
    T = []
    for i, (x, y, h, kipp) in enumerate(((-.92, -.72, .98, -9), (.60, -1.06, .74, 8))):
        if kaputt and i == 1: continue
        o = (x, y)
        T += an([(zaunpfahl((0, 0), h, .030, (0, 0), i), HOLZ()), (schaedel((0, -.01, h - .02), 0, 1.15), S.knochen()),
                (haengetuch((-.11, -.045, h - .16), (.11, -.045, h - .13), .46, i, .35, .03, (0, -.03, 0), .010), TEAM())], o, -x * 16, 1., (0, kipp))
    k = (-.44, -1.10)
    kessel = drehteil([(0, .10), (.10, .115), (.145, .19), (.13, .27), (.15, .285), (.135, .29), (.115, .20), (0, .20)], 20, deckel=False)
    T += an([(summe([stamm((np.cos(a) * .24, np.sin(a) * .24, 0), (-np.cos(a) * .04, -np.sin(a) * .04, .62), .016, 0, i)
            for i, a in enumerate((.4, 2.5, 4.6))]), HOLZ()), (kette((0, 0, .57), (0, 0, .30), 0, .035, .008), ROSTEISEN()),
            (kessel, S.schwarzstahl(rost=.9)), (drehteil([(0, .255), (.12, .255)], 16), S.glatt('#4a5222', .35)),
            (scheite(5, .15, .022, .07, 2), KOHLE())], k)
    rg = np.random.default_rng(8)
    knochen_ = [knochenstueck(p, p + v3(np.cos(w) * .16, np.sin(w) * .16, .03), .012)
            for p, w in zip(np.c_[rg.uniform(.62, 1.08, 9), rg.uniform(-.86, -.50, 9), rg.uniform(.05, .12, 9)], rg.uniform(0, TAU, 9))]
    T.append((summe(knochen_) + schaedel((.86, -.66, .12), 34, 1.1) + schaedel((1.04, -.80, .08), -10, .95, 10), S.knochen()))
    rahmen = [stamm((-.24, 0, -.05), (-.20, 0, .82), .024, 0, 1), stamm((.24, 0, -.05), (.20, 0, .82), .024, 0, 2),
            stamm((-.30, 0, .72), (.30, 0, .72), .020, 0, 3), stamm((-.30, 0, .16), (.30, 0, .16), .020, 0, 4)]
    haut_ = gitter(np.array([[(x * (.155 + .02 * np.cos(z * 9)), .01 * np.sin(x * 4 + z * 8), .44 + z * .25) for z in np.linspace(-1, 1, 12)]
            for x in np.linspace(-1, 1, 10)])).verdickt(.012)
    T += an([(summe(rahmen), HOLZ()), (haut_, S.leder('#8a6a4c', '#4a2e20', '#a8845c')),
            (summe([zylinder((x * .15, 0, .44 + z * .24), (x * .22, 0, .44 + z * .28), .006, None, 5) for x in (-1, 1)
            for z in (-1, -.3, .3, 1)]), STRICK())], (-1.10, .30), -58, 1., (-10, 0))
    return T


def koerper(z):
    T = [(dreck(1.34, 8, .06), ERDE())]
    if z == 'truemmer':
        rg = np.random.default_rng(4)
        st = []
        for i in range(10):   # Stangen liegen kreuz und quer auf den Häuten
            w, m, l = rg.uniform(0, TAU), rg.uniform(-.55, .55, 2), rg.uniform(.45, .80)
            d = v3(np.cos(w), np.sin(w), 0) * l
            st.append(rohr([v3(*m, .10) - d, v3(*m, .30) + rg.normal(size=3) * .05, v3(*m, rg.uniform(.12, .42)) + d], [.044, .038, .016], 8,
                    12).genarbt(.010, 9, i))
        h = HAEUTE()
        T += [(summe(st[:6]), HOLZ()), (summe(st[6:]), KOHLE()), (plane(.72, .34, 3).verschoben(-.24, .16, 0), h[0]),
                (plane(.56, .30, 6).verschoben(.38, .30, .02), h[1]), (plane(.46, .26, 9).verschoben(.20, -.34, .02), TEAM()),
                (plane(.40, .16, 12).verschoben(-.60, -.38, 0), h[2])]
        return T + [(schaedel((-.10, -.78, .10), 12, 1.35, -14) + schaedel((.70, -.66, .08), 40,
                1.1) + summe([knochenstueck((x, y, .05), (x + .15, y + .05, .07), .012) for x, y in ((-.62, -.86), (.36, -.92), (.86, -.42))]),
                S.knochen()), (steine((0, 0), 1.2, 16, (.03, .06), 5, .02), S.fels('#5a544a', '#24201c'))]
    kaputt = z == 'schaden'
    T += stangen(kaputt) + haeute(kaputt) + eingang() + beiwerk(kaputt)
    if kaputt: T += [(plane(.42, .12, 3).verschoben(.86, -.34, 0), HAEUTE()[2]),
            (summe([stamm((.55, -.75, .04), (1.12, -.20, .08), .034, 0, 7), stamm((.95, -.78, .05), (.72, -.05, .30), .030, 0, 9)]), KOHLE())]
    return T


def bau():
    return Bauwerk(koerper, 2.0, feuer=[(.35, -.25, .8), (.1, .1, 1.5)])
