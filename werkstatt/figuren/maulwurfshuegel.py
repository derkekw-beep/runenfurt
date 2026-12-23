"""Goblintunnel: der Boden ist aufgebrochen, über dem Schacht steht ein Dreibein mit eiserner Bohrschnecke, die sich weiterdreht."""
from figuren.teile_lager import *
ERDREICH = lambda: S.fels('#6e553a', '#33261a', 0., 2.6, .3)
STEINE = lambda: S.fels('#6e6456', '#2e2820')
SPITZE = v3(.02, .16, 1.62)
K0 = .84      # das Ganze etwas kleiner gebaut: der Hügel ist nur ein halbes Feld im Radius
FUESSE = (v3(-.66, -.10, 0), v3(.68, -.06, 0), v3(.06, .78, 0))


def erdwall(r=.62, hoch=.44, saat=2):
    """Aufgeworfener Erdring, vorn niedergetreten, mit dunklem Schacht in der Mitte."""
    a = np.linspace(0, TAU, 84, endpoint=False)
    q = np.linspace(0, 1.62, 40)
    aussen = 1 + .16 * fraktal(np.stack([np.cos(a) * 2.4, np.sin(a) * 2.4, a * 0], 1), 1., 3, saat)
    g = []
    for w, k in zip(a, aussen):
        vorn = glattstufe(.62, .0, abs((w + np.pi / 2 + np.pi) % TAU - np.pi) / np.pi)
        g.append([(np.cos(w) * r * s * (1 + (k - 1) * s * s), np.sin(w) * r * s * (1 + (k - 1) * s * s),
                .015 + hoch * (1 - .70 * vorn) * np.exp(-(abs(s - .84) / .34) ** 2.2) * glattstufe(.36, .60, s) + .02 * (s < 1.5)) for s in q])
    N = gitter(np.array(g), True)
    u = np.hypot(N.v[:, 0], N.v[:, 1]) / r
    grob, fein = fraktal(N.v, 5., 4, saat), 1 - np.abs(fraktal(N.v, 9., 3, saat + 3)) * 2
    N.v[:, 2] += (.050 * grob + .035 * fein) * glattstufe(.40, .62, u) * glattstufe(1.62, 1.35, u)
    N.v[:, 2] = np.maximum(N.v[:, 2], .006)
    return N


def schollen():
    """Hochgekippte Grassoden und Brocken rund um den Schacht."""
    rg = np.random.default_rng(6)
    T = []
    for i in range(15):
        w = i / 15 * TAU + rg.uniform(-.15, .15)
        if abs((np.degrees(w) + 90 + 180) % 360 - 180) < 26: continue
        r = rg.uniform(.58, .84)
        k = kasten(rg.uniform(.14, .26), rg.uniform(.12, .20), .065, .02).genarbt(.018, 8, i).gedreht('y', rg.uniform(-18, 18)).gedreht('x',
                rg.uniform(18, 52)).gedreht('z', np.degrees(w) + 90)
        T.append(k.verschoben(np.cos(w) * r, np.sin(w) * r, .27 * np.exp(-((r / .62 - .84) / .5) ** 2) + .05))
    return summe(T)


def dreibein(kaputt):
    """Drei Stämme mit Querhölzern, oben verschnürt; daran Wimpel und eine Plane in Teamfarbe."""
    T = []
    for i, f in enumerate(FUESSE):
        ende = SPITZE + (SPITZE - f) * .11
        if kaputt and i == 1: ende = f + (SPITZE - f) * .46
        T.append(stamm(f - (0, 0, .06), ende, .045, 0 if not (kaputt and i == 1) else .10, i))
    auf = lambda i, t: FUESSE[i] + (SPITZE - FUESSE[i]) * t
    T.append(stamm(auf(0, .34) - (.10, 0, 0), auf(2, .36) + (.05, .05, 0), .030, 0, 5))
    if not kaputt: T += [stamm(auf(1, .34) + (.10, 0, 0), auf(2, .32) + (-.05, .05, 0), .030, 0, 6),
            stamm(auf(0, .60) - (.08, 0, 0), auf(1, .60) + (.08, 0, 0), .028, 0, 7)]
    N = [(summe(T).genarbt(.006, 9), HOLZ()), (wicklung(SPITZE, .092, (0, 0, 1), 5, .017), STRICK())]
    # Schutzdach: Plane vom Gestell zu zwei Stangen links
    pf = (v3(-1.04, -.24, .60), v3(-.80, .56, .66))
    ecken = np.array([auf(0, .66), auf(2, .66), pf[1], pf[0]])
    plane_ = np.array([[(ecken[0] * (1 - u) + ecken[1] * u) * (1 - v) + (ecken[3] * (1 - u) + ecken[2] * u) * v - v3(0, 0,
            .13 * np.sin(np.pi * v) * (.4 + .6 * np.sin(np.pi * u))) + v3(0, 0, .018) * np.sin(u * 15 + v * 4) + v3(-.10, 0, -.10) * max(0,
            v - .86) / .14 for v in np.linspace(0, 1, 20)] for u in np.linspace(-.04, 1.04, 24)])
    N.append((summe([stamm(p * (1.02, 1.02, 0) - (0, 0, .05), p + (0, 0, .07), .022, 0, i) for i, p in enumerate(pf)]), HOLZ()))
    N.append((gitterlappen(plane_, 5, .16 if not kaputt else .5, .012, .02 if not kaputt else .14), TEAM()))
    if not kaputt:
        w = np.array([[SPITZE + (u * .62 + .03, .03 * np.sin(u * 8), .20 - u * .10 - v * .32 * (1 - u * .72) + .04 * np.sin(u * 7))
                for v in np.linspace(0, 1, 8)] for u in np.linspace(0, 1, 18)])
        N += [(zylinder(SPITZE, SPITZE + (0, 0, .30), .016, .012, 7), HOLZ()), (gitterlappen(w.transpose(1, 0, 2), 3, .22, .010), TEAM())]
    return N


def beiwerk(kaputt):
    """Laterne, Spitzhacken, Eimer, Bohle über den Rand und ausgeworfene Knochen."""
    T = [(summe([kasten(.15, .62, .035, .008).gedreht('x', 17).verschoben(x, -.68, .20) for x in (-.17, .0)]), S.holz('#6a5038', '#2c1c10', achse=1))]
    hacke = [(zylinder((0, 0, 0), (0, 0, .52), .016, .014, 7), HOLZ()),
            (rohr([(-.20, 0, .40), (-.09, 0, .48), (0, 0, .50), (.09, 0, .48), (.20, 0, .40)], [.004, .018, .026, .018, .004], 6, 12), ROSTEISEN())]
    T += an(hacke, (.52, -.60, .02), 30, 1., (-28, 20)) + an(hacke, (.72, -.44, .02), -30, 1., (-24, -14))
    eimer = drehteil([(.065, 0), (.095, .15), (.082, .15), (.060, .02)], 14, deckel=False)
    T += an([(eimer, HOLZ()), (stein((.085, .085, .05), 3, .5, 12).verschoben(0, 0, .13), ERDREICH()),
            (ring(.092, .008, 16, 5).verschoben(0, 0, .12), ROSTEISEN())], (-.62, -.62))
    p = FUESSE[1] + (SPITZE - FUESSE[1]) * .34 + (.05, -.05, 0) if not kaputt else v3(.42, -.80, .22)
    T += [(stein((.034, .034, .055), 2, .2, 10).verschoben(*(p - (0, 0, .13))), S.glut('#ff8a2a', '#ffe0a0', 14.)),
            (summe([zylinder(p + (x, y, -.21), p + (x, y, -.05), .007) for x in (-.05, .05) for y in (-.05, .05)]) + kasten(.13, .13, .022,
            .005).verschoben(*(p - (0, 0, .22))) + drehteil([(.09, 0), (.035, .06), (0, .065)], 4, deckel=False).gedreht('z',
            45).verschoben(*(p - (0, 0, .05))) + ring(.035, .007, 12, 5).gedreht('x', 90).verschoben(*(p + (0, 0, .03))), S.schwarzstahl())]
    T.append((schaedel((-.36, -.82, .08), -16, 1.0) + knochenstueck((.24, -.86, .04), (.38, -.92, .05), .012), S.knochen()))
    return T


def bohrer():
    """Bohrschnecke mit Kurbelstange, dreht sich um ihre Achse."""
    t = np.linspace(0, 1, 110)
    r = .20 * (1 - t) ** .6 + .02
    a = t * TAU * 4.5
    P = np.stack([np.stack([.025 * np.cos(a), .025 * np.sin(a), 1.00 - .92 * t], 1), np.stack([r * np.cos(a), r * np.sin(a), .965 - .92 * t], 1)], 1)
    schnecke = gitter(P).verdickt(.018) + rohr([(0, 0, 1.44), (0, 0, .5), (0, 0, .06)], [.030, .032, .006], 9, 12)
    kurbel = rohr([(0, 0, 1.12), (.17, 0, 1.12), (.30, 0, 1.13)], .020, 7, 8) + zylinder((.29, 0, 1.13), (.29, 0, 1.27), .020, .018, 8)
    kopf = kasten(.10, .10, .10, .015).verschoben(0, 0, 1.12) + ring(.05, .014, 14, 6).gedreht('x', 90).verschoben(0, 0, 1.46)
    return Ding([('schnecke', schnecke, S.eisen(farbe='#6a6660', dunkel='#2e2824', rost=1.1, rauh=.5), 'dreht'),
            ('kurbel', kurbel, HOLZ(), 'dreht'), ('kopf', kopf, S.schwarzstahl(), 'dreht')], lambda g,
            w: (rot('z', -360 * w), (.02, .13, .03 + .015 * np.sin(TAU * w * 2))), 1.5)


def koerper(z):
    return an(teile(z), k=K0)


def teile(z):
    schacht = (drehteil([(0, .014), (.40, .016)], 30), RUSS())
    if z == 'truemmer':
        T = [(erdwall(.60, .20, 4), ERDREICH()), (stein((.34, .32, .13), 5, .5, 24).genarbt(.03, 6).verschoben(0, .02, .03), ERDREICH()),
                (steine((0, 0), .72, 40, (.04, .10), 3, .14), STEINE())]
        T += [(summe([stamm((-.62, -.34, .10), (.48, .30, .34), .045, 0, 1), stamm((.62, -.40, .08), (-.30, .46, .30), .045, 0, 2),
                stamm((-.10, -.66, .10), (.14, .30, .32), .040, .1, 3)]), HOLZ()), (plane(.40, .16, 4).verschoben(-.26, .16, .16), TEAM())]
        return T + [(bohrer().teile[0].netz.skaliert(.72).verschoben(0, 0, -.4).gedreht('x', 78).gedreht('z', 60).verschoben(.30, -.12, .26),
                ROSTEISEN()), (schaedel((-.36, -.72, .10), -16, 1.0), S.knochen())]
    kaputt = z == 'schaden'
    T = [(erdwall(), ERDREICH()), schacht, (schollen(), S.fels('#4c4630', '#241d12', .35, 3., .2)),
            (steine((0, 0), .98, 44, (.025, .075), 7, .06), STEINE())]
    T += dreibein(kaputt) + beiwerk(kaputt)
    T.append((summe([balken((s * .36, -.36, .02), (s * .33, -.34, .42), .065)
            for s in (-1, 1)] + [balken((-.42, -.35, .41), (.42, -.35, .41), .065)]) if not kaputt else summe([balken((-.36, -.36, .02),
            (-.33, -.34, .42), .065), balken((-.42, -.35, .41), (.20, -.52, .14), .065)]), ALTHOLZ()))
    if kaputt: T.append((summe([stamm((.30, -.30, .30), (.86, -.60, .10), .042, .1, 8)]), KOHLE()))
    return T


def bau():
    return Bauwerk(koerper, 1.45, Oben(bohrer(), {'idle': (8, lambda t: t)}, k=K0, dirs=1), feuer=[(.25, 0, .5), (-.25, .2, .75)],
            licht=[(.44, -.08, .4, .35)])
