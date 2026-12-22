"""Moorschleim (mittel): flacher, kriechender Haufen, aus dem der Brustkorb eines Pferdes ragt – die Rippen klappen auf und zu wie ein Maul. Schnappt nach vorn."""
from kit import *
from figuren.teile_g import *


def bau():
    s = Schleim([('huefte', None, (0, 0, 0), (0, 0, .30)), ('kopf', 'huefte', (0, -.14, .26), (0, -.42, .30)), ('rippen.L', 'huefte', (.10, .02, .24), (.34, .02, .60))], .78)
    f = s.w.form
    f('huefte', 'kugel', (0, .06, .10), (.50, .54, .13))
    f('huefte', 'kugel', (.02, .12, .25), (.36, .38, .22))
    f('kopf', 'kugel', (.0, -.26, .25), (.24, .24, .19))
    f('rippen.L', 'kapsel', (.16, .05, .26), (.33, .05, .48), .15, .075)
    for x, y, r in ((.44, .28, .14), (-.46, -.06, .15), (.30, -.40, .12), (-.20, .56, .15), (-.26, -.42, .10)):
        f('huefte', 'kugel', (x, y, .05), (r, r, .08))
    s.leib(schleimhaut('#4f5025', '#87823f', '#1a1b0d'), weichheit=.13, feinheit=.030, rauh=.020, rauh_skala=6., streuung=.09)
    s.glimmen((.50, .55))
    knochen, rost = S.knochen('#b3a274', '#5b5030', '#1c1c0e'), S.eisen(rost=1.1, dunkel='#36342c')
    # Rippen und Wirbelsäule
    rg = np.random.default_rng(3)
    for q, g in (('L', 1), ('R', -1)):
        for i, y in enumerate(np.linspace(-.20, .40, 6)):
            l = (1.05, 1.12, 1.08, .98, .84, .66)[i] * (.55 if (q, i) in (('R', 2), ('L', 4)) else 1)   # zwei sind abgebrochen
            P = np.array([(.06, y, .26), (.25, y - .01, .38), (.335, y - .03, .60), (.25, y - .06, .80), (.10, y - .09, .90)])
            P = kurve(P, 20)[:max(6, int(20 * min(1, l)))] * (g, 1, 1)
            P[:, 2] = .26 + (P[:, 2] - .26) * min(1.12, l)
            s.ding(f'rippe{q}{i}', rohr(P + rg.normal(size=3) * .008, [.021, .024, .022, .017, .009 if l > .6 else .015], 7), 'rippen.' + q, knochen, liegt=48)
    wirbel = summe(block(.075, .070, .075, i, .05, .25, 5).verschoben(0, y, .30 + .05 * np.sin(i)) + kasten(.022, .045, .11, .008).gedreht('x', -25).verschoben(0, y + .03, .37 + .05 * np.sin(i)) for i, y in enumerate(np.linspace(.02, .60, 8)))
    s.ding('wirbel', wirbel, 'huefte', knochen, liegt=12)
    n, fig = gerippeteil(Haltung().rumpf(10).kopf(-6, neig=-16, dreh=-10), lambda q: q.g('kopf', 'kiefer') > .5, 1.35)
    s.ding('schaedel', n.verschoben(*(-n.v.mean(0))).gedreht('x', -14).verschoben(.02, -.455, .285), 'kopf', knochen, liegt=30)
    # Schild und Stofffetzen in Teamfarbe, Axt
    s.dinge([(a, z.matrix(rot('z', -38) @ rot('x', -32), (-.34, -.20, .33)), st) for a, z, st, *_ in R.rundschild(.27, .065, True, rost)], 'huefte', liegt=45)
    s.dinge([('fetzen', lappen(.60, .56, 4, .03, .4, 6, 20, 12, .9).gedreht('x', 50).gedreht('z', 176).verschoben(.04, .24, .53), S.tuch(team='haupt'))], 'huefte', liegt=20)
    s.dinge([(a, z.skaliert(.95).matrix(rot('y', 150) @ rot('x', -30), (.40, .30, .50)), st) for a, z, st, *_ in R.axt(.70, .22, .17, eis=rost)], 'huefte')
    w = s.w
    w.h = .92

    ruhe = Haltung()
    ruhe.extra.update(hoch=1., vor=.02, welle=.02, lache=0.)
    offen = Haltung(ruhe).dreh('rippen.L', 'y', 34).dreh('rippen.R', 'y', -34).dreh('kopf', 'x', -26)
    offen.extra.update(hoch=1.16, vor=-.26, welle=.05)
    offen.ort = v3(0, .10, 0)
    schnappt = Haltung(ruhe).dreh('rippen.L', 'y', -20).dreh('rippen.R', 'y', 20).dreh('rippen.L', 'x', 24).dreh('rippen.R', 'x', 24).dreh('kopf', 'x', 16)
    schnappt.extra.update(hoch=.84, vor=.50, welle=.08)
    schnappt.ort = v3(0, -.20, 0)

    def klappen(k, a):
        return k.dreh('rippen.L', 'y', a).dreh('rippen.R', 'y', -a)

    def wabern(t):
        k = Haltung(ruhe)
        k.extra.update(hoch=1 + .04 * np.sin(TAU * t), welle=.03)
        return klappen(k, 5 * np.sin(TAU * t))

    def schwappen(t):
        """Kriecht wie eine Raupe: schiebt den Kopflappen vor und zieht das Gerippe nach."""
        k = Haltung(ruhe)
        a, b = np.sin(TAU * t), np.cos(TAU * t)
        k.extra.update(hoch=1 + .10 * b, vor=.10 + .16 * a, welle=.06)
        k.ort = v3(.03 * a, 0, 0)
        return klappen(k, 10 * b).dreh('kopf', 'x', -12 * a).dreh('huefte', 'y', 5 * a)

    def zerfliessen(t):
        k = klappen(Haltung(ruhe), 46 * t)
        b = A.weg(t)
        k.extra.update(lache=b, hoch=1 - .1 * b, vor=0., welle=.04)
        return k
    schlag = A.folge((0, ruhe), (1, offen)), A.folge((0, offen), (.36, schnappt), (.55, schnappt), (1, misch(schnappt, ruhe, .7)))
    return Einheit(w, 1.23, {'idle': (4, wabern), 'walk': (8, schwappen), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerfliessen)}, schritt=.75)
