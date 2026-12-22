"""Gruft: halb versunkener Grabbau mit Steinplattendach und offenem Tor, darüber ein zerrissenes Bahrtuch, ringsum schiefe Grabsteine und ein toter Baum."""
from figuren.teile_lager import *
from figuren.teile_d import grabstein, aufbruch
MAUER = lambda: S.fels('#7e796d', '#3b372f', .14, 1.5)
GLATT = lambda: S.fels('#918a7a', '#4a463c', .06, 1.6, .4)
PLATTEN = lambda: S.fels('#6b675e', '#2e2c27', .30, 1.5, .5)
B0, T0, W0, F0 = 1.30, 1.16, .86, .50      # Breite, Tiefe, Wandhöhe, Firsthöhe darüber
VORN = -.52


def gruft(kaputt):
    """Grabbau um den Ursprung, Schauseite bei y = VORN."""
    hinten = VORN + T0
    loch = (lambda t, q: t > .62 and q > .40 + .5 * (1 - t)) if kaputt else None
    T = [(mauer((-B0 / 2, VORN + .10), (B0 / 2, VORN + .10), W0, .17, .30, .20, 3, 0, loch, (.5, .52, .68), .014), MAUER())]
    T += [(summe([mauer((x, VORN + .10), (x, hinten), W0, .17, .32, .20, 5 + i, 0, (lambda t, q: q > .45 and t < .45) if kaputt and i else None)
            for i, x in enumerate((-B0 / 2 + .06, B0 / 2 - .06))] + [mauer((-B0 / 2, hinten - .08), (B0 / 2, hinten - .08), W0, .17, .32, .20,
            9)]), MAUER())]
    saeulen = summe([kasten(.20, .22, W0 - .10, .035).verschoben(s * .39, VORN - .02, W0 / 2 - .02) + kasten(.27, .28, .10,
            .025).verschoben(s * .39, VORN - .02, W0 - .06) + kasten(.27, .28, .12, .025).verschoben(s * .39, VORN - .02, .05) for s in (-1, 1)])
    T.append((saeulen + kasten(B0 + .16, .32, .15, .03).verschoben(0, VORN + .03, W0 + .04) + kasten(1.02, .30, .09, .025).verschoben(0,
            VORN - .20, .045) + kasten(.80, .20, .09, .025).verschoben(0, VORN - .10, .13), GLATT()))
    giebel = umriss([(-B0 / 2 - .10, 0), (B0 / 2 + .10, 0), (0, F0 + .02)], .22, .02).genarbt(.010, 6).verschoben(0, VORN + .06, W0 + .10)
    T.append((giebel, MAUER()))
    T.append((summe([balken((s * (B0 / 2 + .16), VORN - .04, W0 + .10), (0, VORN - .04, W0 + F0 + .16), .10)
            for s in ((-1, 1) if not kaputt else (-1,))]), GLATT()))
    T.append((schaedel((0, VORN - .09, W0 + .30), 0, 1.75, 4).genarbt(.006, 14), S.fels('#a39c8a', '#544d40', .1)))
    # Dach aus Steinplatten, First von vorn nach hinten
    neig = np.degrees(np.arctan2(F0, B0 / 2 + .10))
    rg = np.random.default_rng(2)
    platten = []
    for s in (-1, 1):
        for j in range(3):
            for i in range(4):
                if kaputt and s > 0 and (i, j) in ((0, 1), (0, 2), (1, 1), (1, 2), (0, 0), (2, 2)): continue
                k = kasten(.34, .355 * rg.uniform(.93, 1.0), .065, .018)
                k.v += rg.normal(size=k.v.shape) * .007
                v = (j + .5) / 3
                k = k.gedreht('x', rg.normal() * 2).gedreht('y', rg.normal() * 1.5 + 5).verschoben((v - .5) * .86, 0, 0).gedreht('y',
                        neig).verschoben((B0 / 2 + .10) / 2, 0, W0 + .16 + F0 / 2)
                platten.append((k if s > 0 else k.skaliert(-1, 1, 1)).verschoben(0, VORN + .22 + i * .335 - .04, 0))
    T.append((summe(platten), PLATTEN()))
    T.append((summe([kasten(.20, .30, .11, .04).gedreht('y', rg.normal() * 5).verschoben(0, VORN + .10 + i * .29, W0 + F0 + .19)
            for i in range(5) if not (kaputt and i in (1,))]), GLATT()))
    # Inneres: Dunkel und ein fahler Schein aus der Tiefe
    T.append((kasten(B0 - .40, .04, W0).verschoben(0, VORN + .62,
            W0 / 2) + summe([kasten(.04, .60, W0).verschoben(x, VORN + .40, W0 / 2) for x in (-.40, .40)]), RUSS()))
    T.append((kasten(.78, .62, .05, .01).verschoben(0, VORN + .36, .13).genarbt(.01, 7), S.fels('#55524c', '#2a2824')))
    T.append((kasten(.34, .06, .12).verschoben(0, VORN + .34, W0 - .04),
            S.glut('#3f9c84', '#9ce0c8', 40.)))     # verborgenes Licht hinter dem Sturz: der Boden der Kammer schimmert fahl
    fl = summe([kasten(.075, .035, .62, .010).verschoben(.045 + i * .082, 0, .33) for i in range(3)])
    bd = summe([kasten(.25, .05, .045, .008).verschoben(.125, 0, z) for z in (.16, .50)])
    for x, w in ((-.255, -124), (.255, -52)):
        if kaputt and x > 0: continue
        T += [(fl.gedreht('z', w).verschoben(x, VORN - .02, .08), S.holz('#4a3524', '#1e130b', alt=.6)),
                (bd.gedreht('z', w).verschoben(x, VORN - .02, .08), ROSTEISEN())]
    # Bahrtuch: liegt quer über dem Dach und hängt an beiden Seiten herab
    bahn = []
    for y in np.linspace(0, 1, 22):
        sp = []
        for v in np.linspace(-1, 1, 41):
            a = abs(v) * 1.18
            x, h = (B0 / 2 + .16) * min(a, 1), W0 + .25 + F0 * (1 - min(a, 1))
            if a > 1: h, x = W0 + .25 - (a - 1) * 1.9, x + .04 + .02 * np.sin(y * 13)
            sp.append((np.sign(v) * x, .10 + (y - .5) * (.50 + .10 * abs(v)) + .03 * np.sin(v * 8),
                    h + .012 * np.sin(y * 19 + v * 3) + (.05 if a < .12 else 0)))
        bahn.append(sp)
    bahn = np.array(bahn)
    haelften = [bahn[:, 20:]] if not kaputt else []
    T.append((summe([gitterlappen(b, 4 + i, .20, .014, .03) for i, b in enumerate(haelften + [bahn[:, 20::-1]])]), TEAM()))
    T.append((summe([haengetuch((s * .39 - .115, VORN - .16, W0 - .08), (s * .39 + .115, VORN - .16, W0 - .08), .56, 7 + s, .3, .02, (0, -.03, 0),
            .010) for s in ((-1, 1) if not kaputt else (-1,))]), TEAM()))
    return an(T, (.0, .10, -.05), 4, 1., (-2, -4))


def toter_baum(ort, k=1., saat=4):
    """Kahler, verdrehter Baum."""
    rg = np.random.default_rng(saat)
    T = []
    def ast(a, d, l, r, t):
        m = a + d * l * .5 + rg.normal(size=3) * l * .10
        b = a + d * l + rg.normal(size=3) * l * .06
        T.append(rohr([a, m, b], [r, r * .85, r * .62], 7, 7))
        if t:
            for _ in range(2 if t < 3 else 3): ast(b, norm(d + rg.normal(size=3) * .62 + (0, 0, .10)), l * rg.uniform(.58, .80), r * .60, t - 1)
    ast(v3(0, 0, -.05), norm(v3(.16, 0, 1)), .50, .075, 4)
    T += [rohr([(0, 0, .10), (np.cos(w) * .14, np.sin(w) * .14, .03), (np.cos(w) * .27, np.sin(w) * .27, -.02)], [.050, .034, .012], 6, 7)
            for w in (.4, 2.2, 3.7, 5.2)]
    return summe(T).genarbt(.010, 9, saat).skaliert(k).verschoben(*ort)


def friedhof(kaputt, baum=True):
    st = S.fels('#7a766c', '#38352d', .20)
    steine_ = summe([grabstein((-1.02, -.46), 0, .62, 16, (-7, -8), 1), grabstein((-.74, -.98), 3, .66, 6, (-10, 4), 5),
            grabstein((1.06, -.32), 1, .60, -14, (4, 12), 2), grabstein((.78, -.92), 0, .58, -10, (-8, 6), 3),
            grabstein((-1.12, .28), 2, .58, 22, (5, -6), 4)][:4 if kaputt else 5])
    erde = S.fels('#4c3e2c', '#231a10', 0., 3., .2)
    huegel = summe([stein((.17, .30, .10), i, .3, 16).gedreht('z', w).verschoben(x, y, .0)
            for i, (x, y, w) in enumerate(((-.94, -.70, 8), (1.04, -.60, -8), (-1.02, .06, 12)))])
    T = [(steine_, st), (huegel.genarbt(.02, 9), erde),
            (toter_baum((0, 0, 0), .92).gedreht('x', 0 if baum else -80).gedreht('z', 0 if baum else 50).verschoben(.98, .66, 0 if baum else .06),
            S.holz('#4a4036', '#1c1610', alt=.7))]
    T += aufbruch((.40, -1.02), .17, 3, .07)
    arm = rohr([(.40, -1.00, -.02), (.41, -1.01, .13), (.38, -1.05, .27)], [.022, .017, .020], 7, 10)
    finger = summe([rohr([(.38, -1.05, .27), (.38 + np.cos(w) * .035, -1.05 + np.sin(w) * .03, .335),
            (.38 + np.cos(w) * .065, -1.07 + np.sin(w) * .05, .37 - .02 * (i % 2))], [.010, .008, .004], 5, 7)
            for i, w in enumerate(np.linspace(-.4, 3.6, 5))])
    T.append((arm + finger + schaedel((-.42, -1.08, .08), -20, 1.0) + knochenstueck((-.62, -1.16, .03), (-.46, -1.22, .04), .012), S.knochen()))
    T.append((summe([kasten(.024, .024, .46, .006).gedreht('y', k).verschoben(x, y, .20)
            for x, y, k in ((1.24, .02, 4), (1.26, .16, -6), (1.22, .30, 12), (-1.28, .52, -3), (-1.24, .66, 5))] + [balken((1.23, -.04, .34),
            (1.24, .36, .31), .022), balken((-1.29, .46, .33), (-1.23, .74, .33), .022)]), ROSTEISEN()))
    return T


def koerper(z):
    T = [(dreck(1.42, 21, .06), S.fels('#45402f', '#231f16', .06, 2.5, .3))]
    if z == 'truemmer':
        T += [(quaderschutt(.80, 34, 6, .26, (.32, .22, .18)), MAUER()),
                (summe([kasten(.40, .36, .07, .018).gedreht('x', a).gedreht('y', b).gedreht('z', c).verschoben(x, y, h)
                for x, y, h, a, b, c in ((-.42, .20, .32, 20, -14, 20), (.30, .34, .34, -18, 12, 50), (.52, -.22, .18, 8, 24, -20),
                (-.10, -.18, .36, -24, 8, 70), (-.62, -.42, .14, 6, -18, 35))]), PLATTEN())]
        T += [(kasten(.22, .24, .74, .035).gedreht('x', 84).gedreht('z', 34).verschoben(.26, -.72, .16) + kasten(.22, .24, .50, .035).gedreht('x',
                90).gedreht('z', -52).verschoben(-.62, -.72, .13), GLATT()),
                (schaedel((.0, -.52, .36), 16, 1.75, -20), S.fels('#a39c8a', '#544d40', .1)),
                (plane(.44, .16, 5, streck=(1.25, .75)).verschoben(-.06, .10, .30), TEAM())]
        return T + friedhof(True, False)[:3] + [(schaedel((-.42, -1.08, .08), -20, 1.0) + schaedel((.62, -1.0, .08), 30,
                1.0) + summe([knochenstueck((x, y, .04), (x + .14, y + .06, .05), .012) for x, y in ((-.2, -.98), (.3, -1.08), (.8, -.62))]),
                S.knochen())]
    kaputt = z == 'schaden'
    T += gruft(kaputt) + friedhof(kaputt)
    T.append((steine((0, 0), 1.3, 22, (.025, .06), 5, .02), PLATTEN()))
    if kaputt: T.append((quaderschutt(.34, 10, 3, .10, (.30, .20, .16)).verschoben(.84, -.28, 0), MAUER()))
    return T


def bau():
    return Bauwerk(koerper, 1.75, feuer=[(.4, -.1, 1.0), (-.1, .3, 1.2)])
