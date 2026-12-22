"""Moorschleim (klein): hüpfender Tropfen mit dem Schädel eines Toten; auf dem Rücken klebt ein geborstener Schild, eine Knochenhand ragt heraus. Springt sein Ziel an."""
from kit import *
from figuren.teile_g import *


def bau():
    s = Schleim([('huefte', None, (0, 0, 0), (0, 0, .30)), ('kopf', 'huefte', (0, 0, .30), (0, -.03, .62))], .66)
    f = s.w.form
    f('huefte', 'kugel', (0, 0, .13), (.36, .34, .13))
    f('huefte', 'kugel', (0, 0, .27), (.29, .28, .23))
    f('kopf', 'kugel', (.0, .0, .42), (.21, .20, .17))
    for x, y, r in ((.28, .16, .12), (-.29, -.10, .11), (.08, -.32, .09), (-.10, .31, .11)):
        f('huefte', 'kugel', (x, y, .05), (r, r, .07))
    s.leib(schleimhaut('#5a5a2a', '#918a46', '#1e1e10'), weichheit=.10, feinheit=.024, rauh=.018, rauh_skala=7., streuung=.10)
    s.glimmen((.39, .37))
    knochen, rost = S.knochen('#b3a274', '#5b5030', '#1c1c0e'), S.eisen(rost=1., dunkel='#3a372e')
    # geborstener Schädel als Gesicht, auf dem Rücken ein halber Schild in Teamfarbe
    n, fig = gerippeteil(Haltung().kopf(-10, neig=14), lambda q: q.g('kopf') > .5, 1.5)
    n = n.verschoben(*(-n.v.mean(0)))
    s.ding('schaedel', n.gedreht('x', -12).verschoben(.02, -.115, .505), 'kopf', knochen, liegt=30)
    holz = [(a, z, st) for a, z, st, *_ in R.rundschild(.29, .065, True, rost) if a != 'niete']
    bruch = lambda z: z.teil(z.v[:, 0] * .9 + z.v[:, 2] * .35 + .025 * np.sin(z.v[:, 2] * 60) > -.13)
    s.dinge([(a, bruch(z).matrix(rot('z', 174) @ rot('x', -15), (.02, .115, .56)), st) for a, z, st in holz], 'kopf', liegt=22)
    n, fig = gerippeteil(Haltung().arm('R', beuge=10).faust('R', .4, .3), lambda q: (q.g('hand.R', 'fingA.R', 'fingB.R', 'fingC.R', 'daumA.R', 'daumB.R') > .4) | ((q.g('uarm.R') > .5) & (q.laengs('uarm.R') > .45)))
    s.ding('hand', n.verschoben(*(-n.v.mean(0))).gedreht('x', 205).gedreht('y', -38).verschoben(-.27, -.13, .36), 'huefte', knochen)
    s.dinge([(a, z.skaliert(.9).matrix(rot('z', 40) @ rot('x', 116), (.25, -.08, .24)), st) for a, z, st, *_ in R.dolch(eis=rost)], 'huefte')
    w = s.w
    w.h = .74

    ruhe = Haltung()
    ruhe.extra.update(hoch=1., vor=.02, welle=.02, lache=0.)
    duckt = Haltung(ruhe)
    duckt.extra.update(hoch=.62, vor=-.10, welle=.05)
    springt = Haltung(ruhe)
    springt.extra.update(hoch=1.30, vor=.34, welle=.04)
    springt.ort = v3(0, -.26, .20)
    klatscht = Haltung(ruhe)
    klatscht.extra.update(hoch=.66, vor=.22, welle=.10)
    klatscht.ort = v3(0, -.34, 0)

    def wabern(t):
        k = Haltung(ruhe)
        k.extra.update(hoch=1 + .06 * np.sin(TAU * t), vor=.02 + .03 * np.sin(TAU * t + 1), welle=.04)
        return k

    def huepfen(t):
        """Ein Satz je Runde: ducken, strecken, fliegen, platt aufkommen."""
        k = Haltung(ruhe)
        luft = max(0., np.sin(np.pi * np.clip((t - .20) / .60, 0, 1)))
        hoch = np.interp(t, [0, .14, .30, .50, .72, .84, 1], [.76, .66, 1.28, 1.08, 1.16, .68, .76])
        k.extra.update(hoch=hoch, vor=np.interp(t, [0, .14, .30, .72, 1], [.04, -.02, .24, .10, .04]), welle=.05)
        k.ort = v3(0, 0, .30 * luft)
        return k

    def zerfliessen(t):
        k = Haltung(ruhe)
        b = A.weg(t)
        k.extra.update(lache=b, hoch=1 - .1 * b, vor=0., welle=.05)
        return k
    schlag = A.folge((0, ruhe), (1, duckt)), A.folge((0, duckt), (.24, springt), (.44, klatscht), (.60, klatscht), (1, ruhe))
    return Einheit(w, .84, {'idle': (4, wabern), 'walk': (8, huepfen), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerfliessen)}, schritt=1.25)
