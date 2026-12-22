"""Brutei: ledriger Kokon der Brutmutter, von gefalteten Flughäuten umschlossen, in einem Nest aus Knochen und zerrissenen Fahnen; durch den Spalt pocht es glutrot."""
from figuren.teile_lager import *
SCHLEIM = lambda: S.haut('#4a3228', '#5e2a22', '#1c100c', .6, .7, falten=1.1, glanz=.7, adern=.8)
RIPPE = lambda: S.haut('#5c4a3c', '#3c2a22', '#1a110d', .5, .6, falten=1., glanz=.35)
PULS = lambda: S.glut('#7a1006', '#ff7434', 3.4, 5.)
H0, R0 = .86, .36


@S._merk
def flughaut():
    """Gespannte, ledrige Flughaut in Teamfarbe mit dunklem Adernetz und Flecken."""
    b = S.Bau('flughaut')
    wirr = b.n('ShaderNodeVectorMath', {0: b.ort(), 1: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 7.}).outputs[1]},
            operation='ADD').outputs[0]
    ader = b.zellen(6.5, 'DISTANCE_TO_EDGE', 0, wirr)
    fleck, korn = b.rausch(5, 5, .62), b.rausch(46, 4, .65)
    c = b.misch(b.stufe(fleck, .34, .70), '#b4b4b4', '#6a6a6a')
    c = b.misch(b.stufe(ader, .055, .0, 0, .85), c, '#1c1c1c')
    c = b.misch(b.math('MULTIPLY', b.stufe(korn, .5, .75), .35), c, '#404040')
    c = b.misch(b.stufe(b.hoehlung(.10), .75, .15, 0, .85), c, '#141414')
    return b.fertig(c, .44, relief=b.math('ADD', b.stufe(ader, .10, .0), b.math('MULTIPLY', korn, .4)), relief_staerke=.5, relief_weit=.012,
            team='haupt', glanz=.25)


def krumm(n):
    """Verzieht die gleichmäßige Eiform: geneigt, verbeult, unten schwerer."""
    z = np.clip(n.v[:, 2] / H0, 0, 1.4)
    v = n.v.copy()
    beule = 1 + .16 * fraktal(n.v * (1, 1, .8), 3.2, 2, 5) * np.clip(z * 3, 0, 1)
    v[:, :2] *= beule[:, None]
    v[:, 0] += .13 * z ** 2 - .03 * np.sin(z * 5)
    v[:, 1] += .05 * z ** 2
    return Netz(v, n.f)


def leib(t, w, ab=0.):
    """Punkt auf der Eiform: t 0 (unten) .. 1 (Spitze), w Winkel."""
    r = R0 * np.sin(np.pi * np.clip(t, 0, 1) ** .78) ** .72 + ab
    return v3(np.cos(w) * r, np.sin(w) * r, .06 + H0 * t + ab * (t - .4))


def ei():
    """Das pulsierende Oberteil: Dotterglut, Schleimhaut, sechs Fingerknochen mit gespannter Flughaut, Krallen oben."""
    kern = gitter(np.array([[leib(t, w, -.035) for t in np.linspace(.0, 1, 18)] for w in np.linspace(0, TAU, 24, endpoint=False)]), True)
    n = 7
    haut_, rippen, krallen = [], [], []
    winkel = [np.radians(-90 + 17 + i * (360 - 34) / (n - 1) + (0, 5, -6, 4, 7, -5, 0)[i]) for i in range(n)]     # vorn bleibt ein Spalt offen
    for i in range(n - 1):
        w0, w1 = winkel[i], winkel[i + 1]
        g = []
        for u in np.linspace(0, 1, 11):
            sp = []
            for t in np.linspace(.99, .02, 22):
                bausch = -.045 * np.sin(np.pi * u) * np.sin(np.pi * t) + .012 * np.sin(t * 24 + i) * np.sin(np.pi * u)
                sp.append(leib(t, w0 + (w1 - w0) * u + .22 * np.sin(np.pi * t) * (1 if i < 3 else -1) * .5, .022 + bausch))
            g.append(sp)
        haut_.append(gitterlappen(g, i, .05, .012))
    for i, w in enumerate(winkel):
        s = .22 * .5 * (1 if i < 3 else -1 if i > 3 else 0)
        P = [leib(t, w + s * np.sin(np.pi * t), .036) for t in np.linspace(.0, .97, 14)]
        rippen.append(rohr(P, [.030, .034, .026, .018, .014], 8).genarbt(.005, 14, i))
        rippen += [kugel(.034, 9, 7, P[k]) for k in (5, 10)]
        aus = v3(np.cos(w), np.sin(w), 0)
        o = P[-1]
        krallen.append(rohr([o, o + aus * .05 + (0, 0, .08), o + aus * .13 + (0, 0, .13), o + aus * .19 + (0, 0, .08)], [.018, .017, .012, .002],
                7, 12))
    schleim = gitter(np.array([[leib(t, w, -.012 + .014 * np.sin(w * 9 + t * 14)) for t in np.linspace(.0, .34, 9)]
            for w in np.linspace(0, TAU, 40, endpoint=False)]), True)
    sehnen = []     # zähe Fäden quer über den Spalt
    for t, k, d in ((.24, .10, .012), (.36, -.07, .017), (.50, .05, .010), (.61, -.09, .014), (.74, .06, .010)):
        a, b = leib(t + k, np.radians(-90 - 17 + 9 * np.sin(np.pi * t)), .02), leib(t - k, np.radians(-90 + 17 + 9 * np.sin(np.pi * t)), .02)
        sehnen.append(rohr([a, (a + b) / 2 + (0, .012, -.012), b], [d * 1.8, d * .6, d * 1.6], 7, 9))

    def bewegung(g, t):
        s = np.sin(TAU * t)
        a = {'kern': .035, 'huelle': .022}[g]
        return np.diag([1 + a * s, 1 + a * s, 1 + a * .8 * np.sin(TAU * t - .6)]) @ rot('y', 1.6 * np.sin(TAU * t + .8)), (0, 0, 0)
    return Ding([('kern', krumm(kern), PULS(), 'kern'), ('schleim', krumm(schleim + summe(sehnen)), SCHLEIM(), 'huelle'),
            ('haut', krumm(summe(haut_)), flughaut(), 'huelle'), ('rippen', krumm(summe(rippen)), RIPPE(), 'huelle'),
            ('krallen', krumm(summe(krallen)), S.knochen('#4a4034', '#1c1610'), 'huelle')], bewegung, H0)


def nest(leer=False):
    """Kranz aus Knochen, Ästen und Fahnenfetzen, durch zähe Fäden mit dem Boden verklebt."""
    rg = np.random.default_rng(6)
    kn, ae = [], []
    for i in range(34):
        w, r, h = rg.uniform(0, TAU), rg.uniform(.34, .54), rg.uniform(.05, .20)
        d = v3(-np.sin(w), np.cos(w), rg.normal() * .22) * rg.uniform(.12, .22) + v3(np.cos(w), np.sin(w), 0) * rg.normal() * .07
        o = v3(np.cos(w) * r, np.sin(w) * r, h * (1.25 - abs(r - .42) * 4))
        if i % 3: ae.append(rohr([o - d, o + rg.normal(size=3) * .02, o + d], [.020, .018, .008], 6, 7).genarbt(.005, 16, i))
        else: kn.append(knochenstueck(o - d * .7, o + d * .7, .016))
    faeden = [rohr([leib(.45, w, .02) * (1, 1, .7), v3(np.cos(w) * .46, np.sin(w) * .46, .20), v3(np.cos(w) * l, np.sin(w) * l, .01)],
            [.012, .020, .040], 7, 10) for w, l in zip(np.linspace(.3, TAU + .1, 9)[:8], rg.uniform(.62, .80, 8))]
    polster = drehteil([(0, .02), (.40, .03), (.50, .12), (.44, .20), (.30, .13), (0, .08)], 30, deckel=False).genarbt(.05, 5, 3)
    T = [(polster, S.haar('#3a2e20', '#6a583e')), (summe(ae), S.holz('#4a3a2a', '#1c140d')),
            (summe(kn) + schaedel((-.44, -.36, .15), -24, 1.1, 10) + schaedel((.52, -.22, .11), 38, 1.0, -8), S.knochen()),
            (summe(faeden[2:] if leer else faeden), SCHLEIM())]
    lappen = [haengetuch((x, y, h), (x + .22 * np.cos(w), y + .22 * np.sin(w), h), .24, i, .35, .03, (.05 * x, -.16 if y < 0 else .10, 0), .012,
            .04, 18, 10) for i, (x, y, h, w) in enumerate(((-.12, -.46, .21, .0), (-.55, .06, .20, 1.9), (.34, -.40, .20, .5)))]
    return T + [(summe(lappen), TEAM())]


def koerper(z):
    T = [(dreck(.86, 43, .03), S.fels('#3a3024', '#1c1610', 0., 2.5, .3)),
            (stein((.62, .54, .012), 4, .4, 26).verschoben(.02, -.02, .032), S.haut('#3a2620', '#4a201a', '#160c09', .6, .6, falten=.8, glanz=.8))]
    T += nest(z == 'truemmer')
    if z == 'truemmer':
        fetzen_ = [gitterlappen([[leib(t, w0 + .9 * u, .02 + .10 * (t / .5) ** 2) for t in np.linspace(.05, .42 + .06 * np.sin(u * 5), 9)]
                for u in np.linspace(0, 1, 10)], i, .35, .014) for i, w0 in enumerate((-.3, 1.0, 2.3, 3.7))]
        T += [(summe(fetzen_[:2]), flughaut()), (summe(fetzen_[2:]), SCHLEIM()), (drehteil([(0, .13), (.24, .15)], 22), S.glatt('#2e0c0a', .12)),
                (summe([rohr([leib(.05, w, .03), leib(.22, w, .05), leib(.34, w, .15)], [.026, .024, .004], 7, 8) for w in (.6, 1.9, 3.4, 4.6)]),
                RIPPE())]
        return T
    if z == 'schaden': T += [(summe([stein((s, s * .8, .008), i, .3, 10).verschoben(x, y, .045)
            for i, (x, y, s) in enumerate(((.16, -.62, .11), (-.22, -.66, .07), (.40, -.52, .06)))]), S.glatt('#4a120c', .12))]
    T.append((steine((0, 0), .8, 12, (.02, .05), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    return Bauwerk(koerper, 1.1, Oben(ei(), {'idle': (6, lambda t: t)}, dirs=1), feuer=[(0, 0, .5)], licht=[(0, -.3, .4, .3)])
