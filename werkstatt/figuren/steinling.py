"""Kleiner Golem: Bruchstück des Steingolems – ein gespaltener Rumpf ohne Kopf, ein riesiger rechter Arm, links nur ein Stumpf. Stützt sich beim Gehen auf die Faust und schlägt weit von der Seite."""
from kit import *
from figuren.teile_g import *


def gerippe():
    w = Wesen([('huefte', None, (0, .02, .32), (0, 0, .46)), ('brust', 'huefte', (0, 0, .46), (-.04, -.05, .95)),
               ('oarm.L', 'brust', (.30, .0, .80), (.40, -.06, .60)), ('uarm.L', 'oarm.L', (.40, -.06, .60), (.42, -.17, .42)), ('hand.L', 'uarm.L', (.42, -.17, .42), (.42, -.24, .32)),
               ('oschenkel.L', 'huefte', (.15, 0, .32), (.19, -.04, .20)), ('uschenkel.L', 'oschenkel.L', (.19, -.04, .20), (.20, .0, .08)), ('fuss.L', 'uschenkel.L', (.20, .0, .08), (.21, -.13, .0))])
    for n, a, b in (('oarm.R', (-.36, .0, .86), (-.56, -.07, .58)), ('uarm.R', (-.56, -.07, .58), (-.60, -.20, .26)), ('hand.R', (-.60, -.20, .26), (-.60, -.26, .06))):
        w.G[n] = np.array(a), np.array(b)
    w.fuss = ['fuss.L', 'fuss.R']
    return w


def bau():
    w = gerippe()
    basalt, hell = S.fels('#4e4d4f', '#1f1f23', .18, 1.9, .6), S.fels('#66625e', '#2d2b2a', .30, 1.8, .6)
    glimm = S.glut('#f04808', '#ff9a3c', 1.9, 5.)
    f = w.form
    f('brust', 'kugel', (-.02, 0, .70), (.24, .17, .24))
    f('huefte', 'kugel', (0, 0, .40), (.17, .13, .12))
    f('oarm.R', 'kapsel', (-.32, 0, .84), (-.56, -.07, .58), .10, .09)
    f('uarm.R', 'kapsel', (-.56, -.07, .58), (-.60, -.20, .26), .09, .08)
    f('oarm.L', 'kapsel', (.26, 0, .80), (.40, -.06, .60), .07, .06)
    f('uarm.L', 'kapsel', (.40, -.06, .60), (.42, -.17, .42), .06, .05)
    f('oschenkel.L', 'kapsel', (.14, 0, .32), (.19, -.04, .20), .08, .07)
    w.koerper('kern', S.lava('#1b1412', '#d83c08', 5., 2.6, .05), .05, .028, 0., schwung=verloeschen)
    s = Stuecke(w, .4, 6)
    # Rumpf: zwei Hälften, dazwischen klafft der Spalt mit den Augen
    s.neu('brust', stein((.060, .06, .20), 3, .5, 14).verschoben(.045, -.135, .72), glimm)
    s.neu('brust', block(.34, .40, .52, 2, .06, .2, 9).gedreht('y', -9).verschoben(-.20, -.02, .74), hell, (rune(5, .10, .19, .035).gedreht('z', -4).verschoben(-.22, -.232, .66), glimm))
    s.neu('brust', block(.24, .38, .42, 5, .06, .20, 8).gedreht('y', 11).verschoben(.170, -.01, .68), basalt)
    s.neu('brust', block(.40, .20, .14, 7, .06, .22).gedreht('y', 7).gedreht('x', 14).verschoben(-.03, -.17, .985), basalt)
    s.neu('brust', block(.34, .20, .36, 8, .05, .2).verschoben(-.02, .19, .72), basalt)
    augen = summe(kasten(.055, .03, .024, .004).gedreht('y', g * 16).verschoben(-.03 + g * .062, -.232, .885) for g in (1, -1))
    s.neu('brust', block(.24, .13, .13, 9, .05, .2).verschoben(-.03, -.165, .885), hell, (augen, glimm))
    # abgebrochene Säulen nur auf der rechten Seite
    for i, (x, y, h) in enumerate(((-.38, .06, .44), (-.26, .15, .56), (-.13, .20, .40), (-.40, .20, .30), (-.22, .28, .34), (.0, .24, .20), (.14, .20, .13))):
        s.neu('brust', richte(saeule(h, .075, 60 + i), (x * .9, y, .80), (x * .7, .34, 1), i * 23), basalt if i % 3 else hell)
    # der große Arm
    for i, n in enumerate(buendel(.32, .070, 7, 12, .4)):
        s.neu('oarm.R', richte(n, (-.40, 0, .76), (-.55, .02, 1)), hell if i % 3 == 0 else basalt)
    s.neu('oarm.R', block(.23, .25, .30, 13, .05, .2).gedreht('y', 34).verschoben(-.49, -.04, .68), basalt)
    for i, n in enumerate(buendel(.42, .076, 7, 14, .2)):
        s.neu('uarm.R', richte(n, (-.605, -.225, .17), (.09, .38, 1)), basalt if i % 4 else hell)
    s.neu('hand.R', block(.34, .36, .25, 15, .05, .2, 9).verschoben(-.60, -.25, .14), hell, (rune(4, .085, .19, .035).verschoben(-.60, -.45, .16), glimm))
    for i in range(3):
        s.neu('hand.R', block(.105, .13, .17, 16 + i, .05, .2, 6).verschoben(-.71 + .11 * i, -.40, .09), basalt)
    # der Stumpf links
    s.neu('oarm.L', block(.18, .20, .22, 21, .06, .22).gedreht('y', -26).verschoben(.345, -.02, .72), hell)
    s.neu('uarm.L', block(.15, .17, .24, 22, .06, .24).gedreht('x', -28).verschoben(.41, -.12, .50), basalt)
    s.neu('hand.L', block(.13, .14, .12, 23, .06, .24, 6).verschoben(.42, -.22, .37), hell)
    # Hüfte und Beine
    s.neu('huefte', block(.34, .27, .15, 24, .05, .2).verschoben(0, .01, .42), basalt)
    for q, g in (('.L', 1), ('.R', -1)):
        s.neu('oschenkel' + q, block(.19, .22, .18, 25 + g, .05, .2).verschoben(g * .175, -.02, .26), hell if g > 0 else basalt)
        s.neu('uschenkel' + q, block(.20, .22, .14, 27 + g, .05, .2).verschoben(g * .20, -.01, .14), basalt)
        s.neu('fuss' + q, block(.23, .33, .11, 29 + g, .05, .2).verschoben(g * .205, -.07, .054), basalt if g > 0 else hell)
    s.fertig()
    team, eisen = S.tuch(team='haupt'), S.eisen(rost=1., dunkel='#3a3533')
    haengetuch(w, 'tuch_v', lappen(.34, .33, 3, .03, .3, 1), 'huefte', (.02, -.20, .47), team, 0, .5)
    haengetuch(w, 'tuch_h', lappen(.62, .58, 4, .04, .3, 2, 20, 12, .9), 'brust', (.02, .40, .86), team, 176, .5)
    haengetuch(w, 'tuch_s', lappen(.30, .40, 3, .03, .35, 3, weit=.8), 'brust', (.27, -.20, .87), team, 20, .2)
    ringe = summe(glied(.040, .011).gedreht('y', 90).gedreht('x', 90 * (i % 2)).verschoben(x, .395 - .10 * abs(x), .87) for i, x in enumerate(np.linspace(-.36, .36, 13)))
    w.starr('kette', ringe, 'brust', eisen, schwung=verloeschen)
    w.h = 1.22

    ruhe = Haltung().dreh('brust', 'x', 8).dreh('brust', 'y', 2).dreh('uarm.R', 'x', -10).dreh('oarm.L', 'x', -14).dreh('uarm.L', 'x', -20)
    aus = (Haltung(ruhe)
           .dreh('brust', 'z', -52).dreh('brust', 'x', -4).dreh('oarm.R', 'y', 52).dreh('oarm.R', 'x', 30).dreh('uarm.R', 'y', 18)
           .dreh('uarm.R', 'x', -20).dreh('oarm.L', 'x', -40).dreh('oschenkel.R', 'x', 20).dreh('oschenkel.L', 'x', -14).dreh('uschenkel.L', 'x', 14))
    trifft = (Haltung(ruhe)
              .dreh('brust', 'z', 48).dreh('brust', 'x', 14).dreh('oarm.R', 'y', 40).dreh('oarm.R', 'x', -66).dreh('uarm.R', 'y', 6)
              .dreh('uarm.R', 'x', -26).dreh('oarm.L', 'x', 46).dreh('oschenkel.L', 'x', -26).dreh('uschenkel.L', 'x', 30)
              .dreh('oschenkel.R', 'x', 26))

    def stuetz(k):
        """Die große Faust setzt auf dem Boden auf, statt einzusinken."""
        for _ in range(14):
            w.stell(k)
            if w.punkt('hand.R', w.G['hand.R'][1] + (0, .05, -.03))[2] > 0:
                break
            k.dreh('oarm.R', 'y', 1.5).dreh('uarm.R', 'x', -3)
        return k

    def humpeln(t):
        """Dreibeinig: die große Faust setzt auf, dann zieht der Rumpf nach."""
        k = stapfen(ruhe, 24, 38, 9, 14, 0, 6)(t)
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        k.dreh('oarm.R', 'x', 30 * s - 6).dreh('uarm.R', 'x', -26 * max(0, c)).dreh('oarm.L', 'x', -18 * s)
        k.ort = v3(0, 0, .035 * abs(np.sin(TAU * t + .4)))
        return stuetz(k)

    def stehen(t):
        return stuetz(Haltung(ruhe).dreh('brust', 'x', 2.2 * np.sin(TAU * t)).dreh('oarm.R', 'x', -2.2 * np.sin(TAU * t)))
    schlag = A.folge((0, stuetz(Haltung(ruhe))), (1, aus)), A.folge((0, aus), (.40, trifft), (.58, trifft), (1, misch(trifft, ruhe, .7)))
    return Einheit(w, 1.8, {'idle': (4, stehen), 'walk': (8, humpeln), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerbrechen(ruhe))}, schritt=.42)
