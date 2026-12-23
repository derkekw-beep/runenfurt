"""Steingolem: Hüne aus Basaltblöcken und sechskantigen Säulen, Runen in den Platten, in der gespaltenen Brust ein glimmender Kern. Hämmert mit einer Faust von oben; zerbricht am Ende in Brocken."""
from kit import *
from figuren.teile_g import *


def gerippe():
    w = Wesen([('huefte', None, (0, 0, .62), (0, 0, .80)), ('brust', 'huefte', (0, 0, .80), (0, -.04, 1.36)), ('kopf', 'brust', (0, -.20, 1.44), (0, -.34, 1.70)),
               ('oarm.L', 'brust', (.47, 0, 1.36), (.64, -.02, .98)), ('uarm.L', 'oarm.L', (.64, -.02, .98), (.70, -.10, .52)), ('hand.L', 'uarm.L', (.70, -.10, .52), (.70, -.14, .24)),
               ('oschenkel.L', 'huefte', (.21, 0, .62), (.27, -.04, .38)), ('uschenkel.L', 'oschenkel.L', (.27, -.04, .38), (.29, .0, .14)), ('fuss.L', 'uschenkel.L', (.29, .0, .14), (.31, -.18, .0))])
    w.fuss = ['fuss.L', 'fuss.R']
    return w


def bau():
    w = gerippe()
    basalt, hell = S.fels('#4e4d4f', '#1f1f23', .18, 1.5, .5), S.fels('#66625e', '#2d2b2a', .30, 1.4, .5)
    glimm = S.glut('#f04808', '#ff9a3c', 1.9, 5.)
    # Kern: erkaltete Lava, die zwischen den Blöcken durchscheint
    f = w.form
    f('brust', 'kugel', (0, 0, 1.08), (.30, .22, .32))
    f('huefte', 'kugel', (0, 0, .72), (.22, .17, .17))
    f('oarm.L', 'kapsel', (.44, 0, 1.30), (.64, -.02, .98), .11, .09)
    f('uarm.L', 'kapsel', (.64, -.02, .98), (.70, -.10, .52), .09, .08)
    f('oschenkel.L', 'kapsel', (.21, 0, .62), (.27, -.04, .38), .11, .10)
    f('uschenkel.L', 'kapsel', (.27, -.04, .38), (.29, .0, .16), .10, .09)
    w.koerper('kern', S.lava('#1b1412', '#d83c08', 5., 2.6, .05), .06, .035, 0., schwung=verloeschen)
    s = Stuecke(w, .32, 3)
    r = lambda art, g, ort, *dreh: (rune(art, g, .19, .035).gedreht('x', dreh[1] if len(dreh) > 1 else 0).gedreht('z', dreh[0] if dreh else 0).verschoben(*ort), glimm)
    # Brust: zwei Platten mit Spalt, darin die Glut
    s.neu('brust', stein((.10, .07, .17), 3, .4, 14).verschoben(0, -.215, 1.13), glimm)
    for g, a, b, c in ((1, 2, 4, 7), (-1, 5, 1, 3)):
        s.neu('brust', block(.36, .22, .38, a, .06, .17).gedreht('y', g * 9).gedreht('z', g * 13).verschoben(g * .235, -.235, 1.20), hell, r(c, .095, (g * .245, -.350, 1.20), g * 13))
        s.neu('brust', block(.30, .22, .22, b, .06, .17).gedreht('y', -g * 6).gedreht('z', g * 10).verschoben(g * .175, -.225, .91), basalt)
        s.neu('brust', block(.19, .36, .44, a + 20, .05, .16).verschoben(g * .385, .02, 1.10), basalt)
        s.neu('brust', block(.30, .30, .17, b + 20, .05, .2).gedreht('y', g * 16).verschoben(g * .25, -.05, 1.43), basalt)
    s.neu('brust', block(.62, .22, .52, 9, .05, .16).verschoben(0, .23, 1.07), basalt)
    # Säulenkamm auf dem Rücken
    rg = np.random.default_rng(5)
    for i, x in enumerate(np.linspace(-.44, .44, 7)):
        for reihe in (0, 1):
            h = (.80 - .55 * abs(x) ** 1.2 - .17 * reihe) * rg.uniform(.84, 1.08)
            s.neu('brust', richte(saeule(h, .092, 30 + i + 10 * reihe), (x * .92 + .045 * reihe, .20 + .135 * reihe, 1.10 - .16 * reihe), (x * .42, .30 + .16 * reihe, 1), rg.uniform(0, 60)), basalt if (i + reihe) % 3 else hell)
    # Kopf: Block mit Brauenplatte und zwei Augenschlitzen
    augen = summe(kasten(.070, .03, .024, .004).gedreht('y', g * 14).verschoben(g * .072, -.520, 1.575) for g in (1, -1))
    s.neu('kopf', block(.30, .30, .30, 11, .05, .2).verschoben(0, -.375, 1.56), hell, (augen, glimm))
    s.neu('kopf', block(.36, .17, .095, 12, .06, .2).gedreht('x', 10).verschoben(0, -.485, 1.665), basalt)
    s.neu('kopf', block(.26, .17, .11, 13, .06, .22).verschoben(0, -.475, 1.445), basalt)
    # Hüfte
    s.neu('huefte', block(.46, .36, .19, 14, .05, .16).verschoben(0, 0, .75), basalt)
    s.paar('huefte', block(.17, .32, .20, 15, .05, .18).gedreht('y', -10).verschoben(.29, 0, .66), hell)
    # Arme: Säulenbündel als Schulter und Unterarm, dazwischen Blöcke
    for q, g in (('.L', 1), ('.R', -1)):
        for i, n in enumerate(buendel(.40, .088, 7, 4 + (g > 0), .4)):
            s.neu('oarm' + q, richte(n, (g * .485, .0, 1.27), (g * .55, .06, 1)), basalt if i % 3 else hell)
        s.neu('oarm' + q, block(.25, .27, .34, 16 + g, .05, .18).gedreht('y', -g * 24).verschoben(g * .575, -.01, 1.12), basalt)
        for i, n in enumerate(buendel(.52, .082, 7, 7 + (g > 0), .22)):
            s.neu('uarm' + q, richte(n, (g * .712, -.115, .44), (-g * .11, .15, 1)), hell if i % 4 == 1 else basalt)
        s.neu('uarm' + q, block(.20, .22, .16, 18 + g, .05, .2).verschoben(g * .64, -.02, .97), hell)
        s.neu('hand' + q, block(.31, .35, .27, 22 + g, .05, .2).verschoben(g * .71, -.13, .33), basalt, r(6 if g > 0 else 4, .085, (g * .71, -.325, .34)))
        for i in range(3):
            s.neu('hand' + q, block(.10, .13, .19, 40 + i, .06, .2, 6).gedreht('x', -14).verschoben(g * (.61 + .10 * i), -.27, .20), hell)
        # Beine
        s.neu('oschenkel' + q, block(.27, .31, .28, 24 + g, .05, .18).verschoben(g * .25, -.02, .49), basalt)
        s.neu('uschenkel' + q, block(.30, .32, .27, 26 + g, .05, .18).verschoben(g * .285, -.02, .25), hell)
        s.neu('uschenkel' + q, block(.20, .10, .17, 28 + g, .05, .2).verschoben(g * .285, -.20, .34), basalt)
        s.neu('fuss' + q, block(.34, .48, .17, 30 + g, .05, .18).verschoben(g * .30, -.09, .083), basalt)
    s.fertig()
    # Kette mit geraubten Bannern in Teamfarbe
    team, eisen = S.tuch(team='haupt'), S.eisen(rost=1., dunkel='#3a3533')
    ringe = summe(glied(.050, .013).gedreht('x', 90).gedreht('z', 90 * (i % 2)).gedreht('y', 0).matrix(rot('z', np.degrees(a))).verschoben(np.sin(a) * .345, -np.cos(a) * .285, .735 + .02 * np.cos(2 * a)) for i, a in enumerate(np.linspace(0, TAU, 26, endpoint=False)))
    w.starr('kette', ringe, 'huefte', eisen, schwung=verloeschen)

    for name, knochen, ort, dreh, steif, tuch in (('v', 'huefte', (0, -.30, .735), 0, .5, lappen(.52, .56, 4, .035, .22, 1, weit=1.12)), ('h', 'huefte', (0, .30, .735), 180, .5, lappen(.60, .58, 4, .035, .22, 2)),
                                                  ('l', 'huefte', (.37, 0, .73), 90, .5, lappen(.34, .40, 3, .03, .2, 3)), ('r', 'huefte', (-.37, 0, .73), -90, .5, lappen(.34, .46, 3, .03, .2, 4)),
                                                  ('schulter', 'brust', (.50, -.27, 1.47), 14, .15, lappen(.40, .66, 4, .04, .3, 5, weit=.85)), ('ruecken', 'brust', (0, .67, 1.50), 180, .45, lappen(.86, .84, 5, .05, .28, 7, 22, 14, .92))):
        haengetuch(w, 'banner_' + name, tuch, knochen, ort, team, dreh, steif)
    w.starr('bannerkette', summe(glied(.050, .013).gedreht('y', 90).gedreht('x', 90 * (i % 2)).verschoben(x, .66 - .10 * abs(x), 1.50 + .10 * x * x) for i, x in enumerate(np.linspace(-.52, .52, 15))), 'brust', eisen, schwung=verloeschen)
    w.h = 1.80

    ruhe = (Haltung()
            .dreh('brust', 'x', 7).dreh('kopf', 'x', -4).dreh('oarm.L', 'x', -8).dreh('oarm.R', 'x', 6).dreh('uarm.L', 'x', -14)
            .dreh('uarm.R', 'x', -10).dreh('oschenkel.L', 'x', -10).dreh('uschenkel.L', 'x', 12).dreh('fuss.L', 'x', -2))
    hoch = (Haltung(ruhe)
            .dreh('brust', 'z', -34).dreh('brust', 'x', -16).dreh('kopf', 'z', 26).dreh('oarm.R', 'y', 30).dreh('oarm.R', 'x', -176)
            .dreh('uarm.R', 'x', -36).dreh('oarm.L', 'x', -34).dreh('uarm.L', 'x', -26).dreh('oschenkel.R', 'x', 14).dreh('oschenkel.L', 'x', -12)
            .dreh('uschenkel.L', 'x', 10))
    tief = (Haltung(ruhe)
            .dreh('brust', 'z', 30).dreh('brust', 'x', 40).dreh('kopf', 'x', -30).dreh('kopf', 'z', -16).dreh('oarm.R', 'y', 16)
            .dreh('oarm.R', 'x', -92).dreh('uarm.R', 'x', 6).dreh('oarm.L', 'x', 46).dreh('uarm.L', 'x', -20).dreh('oschenkel.L', 'x', -40)
            .dreh('uschenkel.L', 'x', 56).dreh('fuss.L', 'x', -16).dreh('oschenkel.R', 'x', 24).dreh('uschenkel.R', 'x', 20).dreh('fuss.R', 'x', -44))

    def stehen(t):
        k = Haltung(ruhe)
        return k.dreh('brust', 'x', 1.6 * np.sin(TAU * t)).dreh('oarm.L', 'x', 2 * np.sin(TAU * t)).dreh('oarm.R', 'x', 2 * np.sin(TAU * t + .6))
    schlag = A.folge((0, ruhe), (1, hoch)), A.folge((0, hoch), (.40, tief), (.62, tief), (1, misch(tief, ruhe, .7)))
    return Einheit(w, 3.5, {'idle': (4, stehen), 'walk': (8, stapfen(ruhe, 19, 30, 7, 9, 13)), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerbrechen(ruhe))}, schritt=.36, ppu=48)
