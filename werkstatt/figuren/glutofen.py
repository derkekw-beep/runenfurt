"""Ofengolem: wandelnder Schmiedeofen aus gebrannten Ziegeln und Eisen – Rost als Gebiss, schiefer Schornstein, Zange links, Hammerkopf rechts. Speit Glut aus dem Maul; zerbricht in Ziegel."""
from kit import *
from figuren.teile_g import *

PROFIL = ((.46, .440), (.56, .470), (.70, .478), (.84, .452), (.98, .395), (1.10, .318), (1.20, .245), (1.27, .200))   # (Höhe, Radius) des Mantels
MAUL = (.60, .94, 37.)   # unten, oben, halber Winkel


def radius(z):
    return np.interp(z, *zip(*PROFIL))


def gerippe():
    w = Wesen([('huefte', None, (0, 0, .42), (0, 0, .52)), ('brust', 'huefte', (0, 0, .52), (0, 0, 1.24)), ('kiefer', 'brust', (0, -.36, .93), (0, -.52, .78)), ('schlot', 'brust', (.04, .12, 1.18), (.10, .20, 1.72)),
               ('oarm.L', 'brust', (.45, .0, 1.00), (.64, .0, .76)), ('uarm.L', 'oarm.L', (.64, .0, .76), (.66, -.20, .50)), ('hand.L', 'uarm.L', (.66, -.20, .50), (.66, -.34, .32)),
               ('oschenkel.L', 'huefte', (.21, 0, .42), (.28, -.05, .27)), ('uschenkel.L', 'oschenkel.L', (.28, -.05, .27), (.28, .02, .11)), ('fuss.L', 'uschenkel.L', (.28, .02, .11), (.29, -.16, .0))])
    w.fuss = ['fuss.L', 'fuss.R']
    return w


def bogenplatte(z0, z1, a0, a1, ab, dick=.018, n=12):
    """Blech, das dem Ofenmantel folgt (Winkel in Grad, 0 = vorn)."""
    A_, Z = np.radians(np.linspace(a0, a1, n)), np.linspace(z0, z1, 5)
    g = gitter(np.array([[(np.sin(a) * (radius(z) + ab), -np.cos(a) * (radius(z) + ab), z) for z in Z] for a in A_]))
    return g.verdickt(dick)


def reif(z, ab=.012, r=.016, hoch=2.2):
    return ring(radius(z) + ab, r, 44, 7, hoch).verschoben(0, 0, z)


def nieten(z, n, ab=.03, r=.013):
    return summe(kugel(r, 7, 5, (np.sin(a) * (radius(z) + ab), -np.cos(a) * (radius(z) + ab), z)) for a in np.linspace(0, TAU, n, endpoint=False))


def bau():
    w = gerippe()
    ziegel = [S.fels('#7a4632', '#3a1e16', 0., 2.6, .35), S.fels('#8d5a40', '#4a281c', 0., 2.6, .35), S.fels('#54382d', '#1e1310', 0., 2.6, .35)]
    rost, stahl = S.eisen(rost=1.1, dunkel='#403631'), S.schwarzstahl(rost=.7, rauh=.5)
    glut = S.glut('#f04606', '#ffb050', 3.2, 7.)
    lack = S.teammetall()
    s = Stuecke(w, .35, 4)
    rg = np.random.default_rng(2)
    # Mantel: einzelne Ziegel im Verband, Maul ausgespart
    lage = .078
    for j, z in enumerate(np.arange(.46, 1.25, lage)):
        r = radius(z + lage / 2)
        n = max(8, int(round(TAU * r / .165)))
        schraeg = np.degrees(np.arctan2(radius(z + lage) - radius(z), lage))
        for i in range(n):
            a = (i + .5 * (j % 2)) / n * 360
            vorn = abs((a + 180) % 360 - 180)
            if MAUL[0] - .03 < z + lage / 2 < MAUL[1] and vorn < MAUL[2] + 4 or rg.uniform() < .07:
                continue
            k = kasten(TAU * r / n * .95, .11, lage * .90, .012).gedreht('x', -schraeg + rg.normal() * 1.5).verschoben(0, -r + .045 - rg.uniform(0, .014), z + lage / 2).gedreht('z', a + rg.normal() * .8)
            s.neu('brust', k, ziegel[rg.choice(3, p=(.5, .3, .2))])
    # Maulbogen aus Keilsteinen
    mitte = (MAUL[0] + MAUL[1]) / 2 - .02
    for a in np.linspace(-90, 90, 9):
        x, z = np.sin(np.radians(a)) * .285, mitte + .03 + np.cos(np.radians(a)) * .20
        s.neu('brust', kasten(.085, .15, .105, .014).gedreht('y', a).verschoben(x, -np.sqrt(max(.01, (radius(z) + .035) ** 2 - x * x)) + .01, z), ziegel[1])
    # Innenraum
    w.starr('innen', drehteil([(.0, .44)] + [(r - .055, z) for z, r in PROFIL], 34, deckel=False), 'brust', S.glut('#2a0803', '#ff641a', 1.5, 16.), schwung=verloeschen)
    kohle = summe(stein((.07, .06, .05), i, .5, 10).verschoben(x, y, z) for i, (x, y, z) in enumerate(((-.17, -.33, .65), (-.06, -.36, .64), (.06, -.37, .65), (.17, -.33, .64), (-.11, -.28, .70), (.02, -.29, .71), (.12, -.27, .70), (0, -.22, .76))))
    w.starr('glutbett', kugel((.30, .20, .20), 22, 14, (0, -.20, .76)).genarbt(.05, 6) + kohle, 'brust', glut, schwung=verloeschen)
    # Rost: Eisenzähne unten fest, oben an der Klappe
    zahn = lambda x, y, z, l, auf: zylinder((x, y, z), (x * 1.02, y - .012, z + l * auf), .022, .006, 6)
    s.neu('brust', summe(zahn(x, -np.sqrt(.482 ** 2 - x * x), .595, l, 1) for x, l in ((-.22, .10), (-.13, .15), (-.045, .12), (.045, .16), (.13, .12), (.22, .11))) + bogenplatte(.565, .605, -34, 34, .025), rost)
    obere = summe(zahn(x, -np.sqrt(.492 ** 2 - x * x), z, l, -1) for x, l, z in ((-.18, .10, .885), (-.09, .15, .925), (0, .12, .94), (.09, .15, .925), (.18, .11, .885)))
    bogen = [(np.sin(a) * .29, -np.sqrt(.50 ** 2 - (np.sin(a) * .29) ** 2) - .01, .735 + np.cos(a) * .215) for a in np.radians(np.linspace(-72, 72, 14))]
    s.neu('kiefer', obere + rohr(bogen, .020, 6), rost)
    # Zuglöcher als Augen, darüber ein Eisenwulst
    for g in (1, -1):
        s.neu('brust', kasten(.105, .06, .034, .006).gedreht('y', g * 20).gedreht('z', g * 17).verschoben(g * .118, -.352, 1.055), glut)
        s.neu('brust', kasten(.19, .10, .050, .014).gedreht('y', g * 20).gedreht('z', g * 17).verschoben(g * .122, -.350, 1.105), rost)
        s.neu('brust', kasten(.15, .07, .022, .008).gedreht('y', g * 16).gedreht('z', g * 17).verschoben(g * .120, -.375, 1.018), rost)
    # Eisenbänder und Bodenplatte
    s.neu('brust', reif(.505, .02, .020, 1.8) + nieten(.505, 18, .040), rost)
    s.neu('brust', reif(1.175, .02, .018, 2.2) + nieten(1.175, 12, .038), rost)
    s.neu('brust', summe(bogenplatte(.90, .965, a, a + 118, .030, .02) for a in (62, 180)) + summe(kugel(.013, 7, 5, (np.sin(a) * .50, -np.cos(a) * .50, .932)) for a in np.radians(np.arange(70, 292, 24))), rost)
    s.neu('huefte', drehteil([(.0, .36), (.26, .37), (.33, .42), (.345, .475), (.0, .475)], 24), stahl)
    # Schornstein mit Haube
    lage_ = lambda n: richte(n, (.05, .13, 1.17), (.10, .13, 1))
    rohr_ = drehteil([(.165, -.02), (.170, .0), (.150, .05), (.140, .20), (.138, .42), (.162, .43), (.165, .49), (.142, .50), (.118, .49), (.112, .1)], 22, deckel=False)
    s.neu('schlot', lage_(rohr_), stahl, (lage_(summe(ring(.148, .013, 24, 6, 1.6).verschoben(0, 0, z) for z in (.14, .30))), rost), (lage_(drehteil([(.0, .36), (.115, .36)], 16)), glut))
    kappe = lage_(drehteil([(.172, .43), (.178, .48), (.170, .53)], 22, 250, False).verdickt(.014).verformt(lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], .05 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 6) * (v[:, 2] > .5)], 1)))
    s.neu('schlot', kappe, rost)
    s.neu('brust', richte(drehteil([(.075, 0), (.070, .16), (.082, .17), (.080, .21), (.055, .21), (.052, .05)], 14, deckel=False), (-.12, .13, 1.16), (-.35, .2, 1)), rost)
    # Lackierte Schürzenbleche und Schulterkappen in Teamfarbe
    for i, (a0, a1) in enumerate(((-33, -2), (2, 33), (52, 112), (248, 308))):
        blech = bogenplatte(.47, .515, a0, a1, .045) + gitter(np.array([[(np.sin(a) * (.49 + .09 * t), -np.cos(a) * (.49 + .09 * t), (.485 - .19 * t - (.04 * np.cos((a - np.radians((a0 + a1) / 2)) * 3) * t))) for t in np.linspace(0, 1, 5)] for a in np.radians(np.linspace(a0, a1, 9))])).verdickt(.014)
        s.neu('huefte', blech, lack)
    for q, g in (('.L', 1), ('.R', -1)):
        S0, E = w.G['oarm' + q]
        H = w.G['uarm' + q][1]
        kappe = drehteil([(1.02, -.35), (1.05, -.2), (.95, .25), (.65, .7), (0, .95)], 20, deckel=False).verdickt(.08).skaliert(.165, .185, .15)
        sitz, hinauf = S0 + (g * .055, 0, .02), (g * .7, 0, 1)
        knoepfe = summe(kugel(.013, 6, 4, sitz + ausrichten((0, 0, 1), hinauf) @ v3(np.cos(a) * .17, np.sin(a) * .19, -.03)) for a in np.linspace(0, TAU, 9)[:-1])
        s.neu('oarm' + q, richte(kappe, sitz, hinauf), lack, (knoepfe, rost))
        s.neu('oarm' + q, zylinder(S0, E, .060, .052, 12, .008) + kugel(.082, 12, 9, E), stahl)
        s.neu('uarm' + q, zylinder(E, H, .058, .080, 12, .01) + zylinder(E + (g * .062, .03, 0), H + (g * .07, .03, .04), .018, .018, 7) + summe(richte(ring(.078, .014, 18, 6, 1.5), E + (H - E) * t, H - E) for t in (.45, .72, .97)), rost)
        s.neu('oschenkel' + q, zylinder((g * .21, 0, .42), (g * .28, -.05, .26), .072, .062, 12, .008) + kugel(.078, 12, 8, (g * .28, -.05, .27)), stahl)
        s.neu('uschenkel' + q, zylinder((g * .28, -.05, .27), (g * .28, .02, .10), .060, .085, 12, .008) + richte(ring(.085, .014, 18, 6, 1.5), (g * .28, -.005, .16), (0, .07, -.17)), rost)
        s.neu('fuss' + q, kasten(.20, .33, .085, .02).verschoben(g * .285, -.055, .045) + kasten(.13, .12, .07, .02).verschoben(g * .285, .0, .11), stahl, (summe(kasten(.05, .07, .05, .012).verschoben(g * .285 + x, -.235, .032) for x in (-.065, 0, .065)), rost))
    # rechts ein Hammerkopf, links eine Schmiedezange
    c = np.array([-.66, -.27, .41])
    s.neu('hand.R', kasten(.25, .36, .24, .03).gedreht('x', 52).verschoben(*c), stahl, (summe(kasten(.275, .055, .265, .014).verschoben(0, y, 0).gedreht('x', 52).verschoben(*c) for y in (-.13, .12)), rost))
    for g in (1, -1):
        s.neu('hand.L', rohr([(.66 + g * .02, -.18, .52), (.66 + g * .105, -.25, .42), (.66 + g * .095, -.37, .30), (.66 + g * .022, -.45, .20)], [.036, .034, .028, .014], 7, 14, 1.3), rost)
    s.neu('hand.L', zylinder((.66, -.17, .55), (.66, -.22, .46), .060, .055, 10, .008), stahl)
    s.fertig()
    haengetuch(w, 'banner', lappen(.60, .74, 5, .035, .25, 5, 20, 14, 1.1), 'brust', (0, .57, .97), S.tuch(team='haupt'), 180, .6)
    haken = summe(zylinder((x, .40, .965), (x, .60, .985), .018, .010, 6) for x in (-.26, 0, .26))
    w.starr('haken', haken, 'brust', rost, schwung=verloeschen)
    # Feuerstoß aus dem Maul (extra 'feuer')
    flamme = kugel((.15, .40, .14), 26, 18, (0, -.30, 0))
    flamme = flamme.verformt(lambda v: v * (1 + .6 * fraktal(v, 7., 3, 4)[:, None] * np.array([1.2, .5, 1.2])))
    ding(w, 'flamme', flamme, S.glut('#ff6a10', '#ffe0a0', 8., 5.), lambda h, p: (w.R['brust'] * max(1e-4, h.extra.get('feuer', 0)), w.punkt('brust', (0, -.40, .77))))
    w.h = 1.62

    ruhe = (Haltung()
            .dreh('brust', 'x', 6).dreh('oarm.L', 'x', -8).dreh('uarm.L', 'x', -12).dreh('uarm.R', 'x', -4).dreh('oschenkel.L', 'x', -8)
            .dreh('uschenkel.L', 'x', 10).dreh('fuss.L', 'x', -2))
    ruhe.extra['feuer'] = 0
    holt = (Haltung(ruhe)
            .dreh('brust', 'x', -26).dreh('kiefer', 'x', -34).dreh('schlot', 'x', -8).dreh('oarm.L', 'x', 34).dreh('oarm.R', 'x', 38)
            .dreh('oarm.L', 'y', -16).dreh('oarm.R', 'y', 16).dreh('uarm.L', 'x', -40).dreh('uarm.R', 'x', -40).dreh('oschenkel.L', 'x', -14)
            .dreh('uschenkel.L', 'x', 22).dreh('oschenkel.R', 'x', -10).dreh('uschenkel.R', 'x', 24).dreh('fuss.R', 'x', -14).dreh('fuss.L', 'x', -8))
    speit = (Haltung(ruhe)
             .dreh('brust', 'x', 20).dreh('kiefer', 'x', -52).dreh('schlot', 'x', 12).dreh('oarm.L', 'x', 30).dreh('oarm.R', 'x', 34)
             .dreh('oarm.L', 'y', -30).dreh('oarm.R', 'y', 30).dreh('uarm.L', 'x', -10).dreh('uarm.R', 'x', -10).dreh('oschenkel.L', 'x', -22)
             .dreh('uschenkel.L', 'x', 26).dreh('fuss.L', 'x', -4).dreh('oschenkel.R', 'x', 18))
    speit.extra['feuer'] = 1.
    speit.ort = v3(0, -.08, 0)
    aus = Haltung(speit)
    aus.extra['feuer'] = 0

    def stehen(t):
        a = np.sin(TAU * t)
        return Haltung(ruhe).dreh('brust', 'x', 1.4 * a).dreh('kiefer', 'x', -5 - 5 * a).dreh('schlot', 'y', 2 * a).dreh('oarm.L', 'x', 3 * a).dreh('oarm.R', 'x', -3 * a)
    g = stapfen(ruhe, 22, 40, 10, 7, 12, 2)

    def gang(t):
        """Watschelt scheppernd: Klappe und Schornstein wackeln bei jedem Tritt."""
        k = g(t)
        b = np.sin(2 * TAU * t)
        k.dreh('schlot', 'x', 5 * b).dreh('kiefer', 'x', -7 - 7 * b)
        k.ort = v3(0, 0, .025 * abs(np.sin(TAU * t + .4)))
        return k
    schlag = A.folge((0, ruhe), (1, holt)), A.folge((0, holt), (.16, speit), (.36, speit), (.52, aus), (1, misch(aus, ruhe, .75)))
    return Einheit(w, 2.1, {'idle': (4, stehen), 'walk': (8, gang), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerbrechen(ruhe))}, schritt=.40)
