"""Fluchkeiler: was der Fluch der Moorhexe von einem Krieger übrig lässt – ein dürres Schwein mit offenen Rippen, halb blankem Schädel
und dem zerrissenen Waffenrock seines früheren Lebens auf dem Rücken."""
from kit import *
from figuren.teile_b import *


def leib():
    w = Tier([('huefte', None, (0, .32, .68), (0, .04, .74)), ('brust', 'huefte', (0, .04, .74), (0, -.30, .74)), ('hals', 'brust', (0, -.28, .78), (0, -.50, .80)),
              ('kopf', 'hals', (0, -.52, .84), (0, -.96, .56)), ('kiefer', 'kopf', (0, -.58, .72), (0, -.90, .50)), ('schwanz', 'huefte', (0, .48, .74), (0, .62, .52)),
              ('vl1.L', 'brust', (.11, -.27, .62), (.115, -.25, .34)), ('vl2.L', 'vl1.L', (.115, -.25, .34), (.115, -.26, .11)), ('vl3.L', 'vl2.L', (.115, -.26, .11), (.115, -.33, 0)),
              ('hl1.L', 'huefte', (.10, .34, .66), (.13, .23, .44)), ('hl2.L', 'hl1.L', (.13, .23, .44), (.12, .44, .28)), ('hl3.L', 'hl2.L', (.12, .44, .28), (.12, .37, 0))],
             ['vl3.L', 'vl3.R', 'hl3.L', 'hl3.R'])
    m = w.m
    m.kugel('brust', (0, -.13, .65), (.150, .27, .195), .05)
    m.zug('huefte', [(0, .02, .72), (0, .18, .71), (0, .34, .70)], [.105, .078, .092], .05)
    m.kugel('huefte', (0, .37, .69), (.112, .13, .115), .05)
    m.kugel('huefte', (.080, .28, .775), (.028, .055, .035), .03, paar=True)
    m.zug('brust', [(0, -.40, .87), (0, -.24, .915), (0, .02, .89)], [.050, .048, .036], .05)
    m.zug('huefte', [(0, .02, .89), (0, .22, .845), (0, .42, .78)], [.036, .034, .036], .04)
    m.kugel('brust', (.100, -.25, .73), (.034, .080, .165), .03, ('x', -14), paar=True)
    m.zug('hals', [(0, -.26, .77), (0, -.42, .80), (0, -.56, .80)], [.125, .100, .088], .05)
    m.zug('vl1.L', [(.112, -.26, .58), (.114, -.255, .46), (.115, -.25, .35)], [.056, .040, .034], .03)
    m.zug('vl2.L', [(.115, -.25, .34), (.115, -.255, .24), (.115, -.26, .12)], [.036, .024, .024], .015)
    m.zug('vl3.L', [(.115, -.262, .11), (.115, -.295, .05)], [.029, .029], .015)
    m.kugel('hl1.L', (.098, .33, .59), (.050, .105, .145), .04, ('x', 18))
    m.zug('hl2.L', [(.127, .25, .46), (.123, .35, .365), (.12, .43, .29)], [.056, .034, .027], .03)
    m.zug('hl3.L', [(.12, .44, .28), (.12, .425, .17), (.12, .40, .05)], [.031, .022, .029], .015)
    m.zug('schwanz', [(0, .46, .75), (0, .56, .66), (0, .60, .52)], [.022, .013, .008], .03)
    M, o = kopfrahmen(w.G['kopf'])
    q = Muskeln(M, o)
    q.kugel('kopf', (0, .06, .000), (.086, .115, .092), .03)
    q.zug('kopf', [(0, .12, .020), (0, .30, .005), (0, .485, -.012)], [.066, .044, .046], .03)
    q.kugel('kopf', (.054, .135, .052), (.030, .050, .020), .02, ('y', 20), paar=True)
    q.zug('kopf', [(.072, .08, -.040), (.070, .18, -.022), (.044, .30, -.018)], [.020, .017, .012], .015, paar=True)
    q.schnitt('kopf', (.080, .150, .020), (.026, .034, .024), .008, paar=True)
    q.schnitt('kopf', (.066, .25, -.050), (.026, .060, .026), .015, paar=True)
    q.kugel('kopf', (.044, .40, -.034), (.022, .055, .024), .02, paar=True)
    m.formen += q.formen
    fell = S.haut('#4f4338', '#3e2a24', '#17110d', .85, .9, falten=1.1, adern=.5)
    w.leib('haut', fell, .0145, 1)
    kn, ei = S.knochen('#b3a27e', '#66502f'), S.eisen(rost=1.)
    ort = lambda x, y, z: o + M @ v3(x, y, z)
    # Rippen und offene Flanken; darin ein kranker Schein
    bogen = rippen(w, [-.285 + .062 * i for i in range(8)], .66, .070, .0125, .002, 146)
    n = oeffnen(w, [((.150, -.05, .645), (.085, .22, .125)), ((-.150, -.10, .650), (.085, .20, .130)), ((.10, .37, .76), (.045, .06, .045))], .0145, S.haut('#3c1814', '#220d0a', '#0c0504', .7, .9, falten=1.2, glanz=.3), .008, .009)
    w.teil('rippen', bogen, kn)
    w.starr('fluchglut', kugel((.055, .13, .055), 14, 10, (0, -.08, .655)).genarbt(.018, 12), 'brust', S.glut('#5f8a2c', '#c8e070', 1.5))
    # Rechte Kopfhälfte und Rüssel: blanker Knochen
    q = (n.v - o) @ M
    kahl = (n.w[:, w.ix['kopf']] > .6) & (q[:, 1] > .07) & (q[:, 0] + .035 * fraktal(n.v, 16., 3, 2) < .006 + .05 * (q[:, 1] > .38))
    haut_ = next(t for t in w.teile if t.name == 'haut')
    haut_.netz = n.teil(~w.offen & ~kahl)
    w.teil('schaedel', n.teil(rand_dazu(n, kahl)).aufgeblasen(-.004), kn)
    ku = Muskeln(M, o)
    ku.zug('kiefer', [(.054, .09, -.105), (.036, .25, -.100), (.014, .42, -.078)], [.030, .020, .019], .02, paar=True)
    ku.zug('kiefer', [(.054, .10, -.100), (.062, .062, -.062), (.064, .050, -.012)], [.027, .024, .015], .02, paar=True)   # aufsteigender Ast zum Gelenk
    w.starr('unterkiefer', ku.netz(.0105, 1), 'kiefer', kn)
    zaehne = lambda z, r: sum((zylinder(ort(g * (.046 - .004 * i), .20 + .030 * i, z), ort(g * (.046 - .004 * i), .20 + .030 * i, z + r * (.026 + .006 * (i % 2))), .010, .002, 6) for g in (1, -1) for i in range(7)), LEER)
    w.starr('zaehne_oben', zaehne(-.046, -1), 'kopf', kn)
    w.starr('zaehne_unten', zaehne(-.082, 1), 'kiefer', kn)
    w.starr('nasenloch', sum((kugel((.010, .007, .015), 8, 6).matrix(M, ort(g * .017, .522, -.004)) for g in (1, -1)), LEER), 'kopf', S.glatt('#060403', .9))
    w.starr('augen', sum((kugel(.0125, 10, 8, ort(g * .061, .153, .022)) for g in (1, -1)), LEER), 'kopf', S.glut('#a07030', '#e4c480', 2.8))
    # Krumme Hauer, einer abgebrochen
    w.starr('hauer', rohr([ort(.034, .38, -.075), ort(.100, .42, -.060), ort(.150, .41, .040), ort(.125, .33, .150)], [.019, .020, .015, .001], 8, 16).genarbt(.0012, 50), 'kiefer', kn)
    w.starr('hauer_ab', rohr([ort(-.034, .38, -.075), ort(-.098, .42, -.060), ort(-.125, .42, -.005)], [.019, .020, .016], 8, 10).genarbt(.002, 60), 'kiefer', kn)
    w.starr('hauer_oben', sum((rohr([ort(g * .046, .32, -.040), ort(g * .085, .34, -.030), ort(g * .095, .33, .035)], [.014, .012, .001], 7, 8) for g in (1, -1)), LEER), 'kopf', kn)
    for g, l in ((1, .17), (-1, .11)):
        w.starr(f'ohr{g}', ohr(l, .046, .7).gedreht('x', 48).gedreht('y', g * 58).verschoben(*ort(g * .070, .00, .055)), 'kopf', fell)
    for k, y in (('vl3', -.305), ('hl3', .385)):
        klaue = sum((drehteil([(.027, 0), (.028, .010), (.014, .062), (0, .070)], 9).skaliert(.72, 1.5, 1).verschoben((.115 if k == 'vl3' else .12) + d, y, 0) for d in (-.018, .018)), LEER)
        w.paar('klaue_' + k, klaue, k, S.fels('#211c17', '#0e0b09', skala=4.))
    # Dornfortsätze durchstoßen die Haut
    for i in range(13):
        y = -.38 + .063 * i
        P = w.auflegen(np.array([[0, y, .70]]), np.array([[0, 0, 1.]]), 0.)[0]
        t = glattstufe(-.09, .17, y)
        lang = .075 - .035 * abs(i - 3) / 9
        w.starr(f'dorn{i}', rohr([P - (0, 0, .02), P + (0, .012, lang * .6), P + (0, .035, lang)], [.016, .011, .002], 6, 6), {'brust': 1 - t, 'huefte': t}, kn)
    # Räudige Borsten
    borsten = S.haar('#17130f', '#6a5e4c')
    kamm = lambda v: np.exp(-(v[:, 0] / .045) ** 2) * (v[:, 2] > .78) * (v[:, 1] < .10)
    w.teil('kamm', zotteln(n, lambda v: .09 + .08 * np.exp(-((v[:, 1] + .40) / .18) ** 2), .0055, 230, (0, .8, .8), kamm, 1, .35, .9, 4), borsten, kante=0)
    fleck = lambda v: (fraktal(v, 7., 3, 5) > .08) * (v[:, 2] > .36) * (v[:, 1] > -.56) * (np.abs(v[:, 1] + .08) > .20)
    w.teil('raeude', zotteln(n, .070, .0050, 420, (0, .8, -.8), fleck, 2, .35, .3, 3), borsten, kante=0)
    ende = kugel(.012, 8, 6, w.G['schwanz'][1])
    ende.w = w.w_starr(len(ende.v), 'schwanz')
    w.starr('quaste', zotteln(ende, .12, .006, 26, (0, .3, -1), None, 3, .3, .4, 4), 'schwanz', borsten, kante=0)
    # Reste des Waffenrocks, Gürtel mit Schnalle, Schelle mit gerissener Kette
    tuch = w.decke([(-.03, 0, 0), (.16, 0, 0), (.34, 6, 0), (.40, 32, 0)], lambda u: .55 + .08 * np.sin(u * 7 + 1), .70, .026, 30, 20, .016, 3, .24, saat=8, dicke=.007)
    w.teil('waffenrock', tuch, S.tuch(team='haupt'), schwung=w.faltenwurf(tuch, .03, .72, .05))
    le = S.leder('#33221a')
    w.teil('guertel', w.riemen((0, .13, .70), (0, 1, .12), .022, .040, .009), le)
    P = w.auflegen(np.array([(0, .13, .70)]), np.array([(.75, 0, .66)]), .052)[0]
    w.starr('schnalle', ring(.034, .007, 14, 6).matrix(ausrichten((0, 0, 1), (.75, 0, .66)), P), 'huefte', S.bronze())
    w.starr('schelle', ring(.040, .012, 18, 8, 1.8).verschoben(.115, -.257, .17) + sum((ring(.018, .0055, 9, 5).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(.162, -.257, .155 - .030 * i) for i in range(4)), LEER), 'vl2.L', ei)
    return w


def bau():
    w = leib()
    w.h = .98
    ruhe = Haltung().dreh('hals', 'x', 8).dreh('kopf', 'x', 4).dreh('kiefer', 'x', 10)

    def steht(t):
        """Zuckt, hechelt, der Kopf pendelt."""
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        return Haltung(ruhe).dreh('brust', 'x', 2.5 * s).dreh('hals', 'x', 5 * c).dreh('kopf', 'z', 11 * s).dreh('kopf', 'y', 9 * c).dreh('kiefer', 'x', 7 * abs(s)).dreh('schwanz', 'z', 20 * c)

    hetzt = Haltung(ruhe).dreh('hals', 'x', 2).dreh('kopf', 'x', -10).dreh('kiefer', 'x', 8)
    zuckt = lambda k, t: k.dreh('kopf', 'y', 8 * np.sin(TAU * t + .6)).dreh('kiefer', 'x', 9 * abs(np.sin(TAU * t))).dreh('schwanz', 'x', 50)
    lauf = gang(w, hetzt, 'sprung', (56, 42), (44, 52), (92, 74), 8, ruecken=20, hub=.10, wind=.10, zusatz=zuckt)
    # Angriff: Kopf hoch zurück, dann reißender Seitwärtsbiss nach vorn
    holt = Haltung(ruhe).setz('hals').dreh('hals', 'x', -34).dreh('kopf', 'x', -8).dreh('kopf', 'y', -26).dreh('kiefer', 'x', 30).dreh('huefte', 'x', -7).wurzel(0, .12, 0)
    for q in 'LR':
        holt.dreh('vl1.' + q, 'x', -12).dreh('hl1.' + q, 'x', -16).dreh('hl2.' + q, 'x', 24).dreh('hl3.' + q, 'x', -8)
    stoesst = Haltung(ruhe).setz('hals').dreh('hals', 'x', 30).dreh('kopf', 'x', -26).dreh('kopf', 'y', 30).dreh('kiefer', 'x', 4).dreh('huefte', 'x', 9).wurzel(0, -.40, 0)
    reisst = Haltung(stoesst).setz('hals').setz('kopf').dreh('hals', 'x', -6).dreh('hals', 'z', 16).dreh('kopf', 'x', -26).dreh('kopf', 'y', -34).wurzel(0, -.34, 0)
    for k in (stoesst, reisst):
        for q, a in (('L', 1.), ('R', .5)):
            k.dreh('vl1.' + q, 'x', -30 * a).dreh('vl3.' + q, 'x', 18 * a).dreh('hl1.' + q, 'x', 34 * a).dreh('hl3.' + q, 'x', 18)
    tod = sturz(w, ruhe, 1, 'hals')
    return Einheit(w, 1.4, {'idle': (4, steht), 'walk': (8, lauf), 'windup': (4, A.folge((0, ruhe), (1, holt))),
                            'strike': (5, A.folge((0, holt), (.34, stoesst), (.60, reisst), (1, ruhe))), 'die': (6, tod)}, schritt=1.15)
