"""Wachtglocke: schwere Bronzeglocke in einem offenen Eichengerüst mit schmaler Wetterhaube; die Glocke schwingt langsam am Seil."""
from figuren.teile_lager import *
B0, H0 = 1.06, 1.66
JOCH = v3(0, 0, 1.40)


def geruest(kaputt):
    """Vier schräge Pfosten auf Schwellen, Riegel, Kopfbänder, oben der Glockenbalken."""
    x, y = B0 / 2, .34
    T = [balken((a * (x + .10), b * (y + .10), .0), (a * (x - .06), b * (y - .06), H0 - .04), .105) for a in (-1, 1)
            for b in (-1, 1) if not (kaputt and a > 0 and b < 0)]
    if kaputt: T.append(balken((x + .10, -y - .10, 0), (x + .02, -y - .02, .66), .105))
    T += [balken((a * (x + .08), -y - .26, .05), (a * (x + .08), y + .26, .05), .12)
            for a in (-1, 1)] + [balken((-x - .24, b * (y + .08), .13), (x + .24, b * (y + .08), .13), .10) for b in (-1, 1)]
    T += [balken((a * (x + .01), -y, .72), (a * (x + .01), y, .72), .075) for a in (-1, 1)] + [balken((-x, y, .72), (x, y, .72), .075)]
    T += [balken((a * (x - .05), -y - .02, H0 - .12), (a * (x - .05), y + .02, H0 - .12), .09)
            for a in (-1, 1)] + [balken((-x - .12, 0, JOCH[2] + .16), (x + .12, 0, JOCH[2] + .16), .14)]
    T += [balken((a * x * .98, .0, .98), (a * x * .60, 0, H0 - .12), .06)
            for a in ((-1, 1) if not kaputt else (-1,))] + [balken((a * x * .96, 0, .70), (a * x * .94, 0, H0 - .10), .08) for a in (-1, 1)]
    return [(summe(T).genarbt(.007, 9), HOLZ()), (summe([kasten(.15, .16, .05, .01).verschoben(a * (x - .02), 0, JOCH[2] + .16)
            for a in (-1, 1)]), ROSTEISEN())]


def haube(kaputt):
    """Schmale Wetterhaube aus Bohlen über dem Glockenbalken, mit eisernen Dornen an den Enden."""
    bohlen = [kasten(B0 + .40 - (.62 if kaputt and s > 0 else 0), .20, .035, .010).verschoben(-.31 if kaputt and s > 0 else 0, 0, 0).gedreht('x',
            s * 42).verschoben(0, s * .068, H0 + .055) for s in (-1, 1)]
    dorn = [zylinder((a * (B0 / 2 + .19), 0, H0 + .08), (a * (B0 / 2 + .23), 0, H0 + .34), .030, .003, 8) for a in (-1, 1)]
    return [(summe(bohlen).genarbt(.005, 10), S.holz('#5c5244', '#241e16', achse=0, alt=.9)), (summe(dorn), ROSTEISEN())]


def beiwerk(kaputt):
    """Seil, Hornbläserbank, Schild und Banner der Wache."""
    T = [(seil([(.30, -.10, JOCH[2] + .04), (.34, -.30, .84), (.32, -.44, .36), (.38, -.60, .05), (.56, -.66, .03), (.52, -.80, .03)], .017, 40),
            STRICK())]
    T += [(haengetuch((-B0 / 2 - .16, -.06, H0 - .08), (-B0 / 2 - .60, -.12, H0 - .04), 1.04 if not kaputt else .66, 3, .22 if not kaputt else .5,
            .035, (0, -.05, 0), .013, .02 if not kaputt else .14), TEAM())]
    T.append((stamm((-B0 / 2 + .05, -.05, H0 - .06), (-B0 / 2 - .66, -.11, H0 - .02), .026, 0, 3), HOLZ()))
    T += an(schild('dreieck', 1.0), (.70, -.52, .27), 24, 1., (-22, 0)) + an(tonne(.62), (-.80, -.42)) + an(ohne_namen(R.speer(1.55)),
            (.80, -.36, .72), 0, .9, (-12, 14))
    hornbogen = rohr([(0, 0, 0), (.08, 0, -.05), (.17, 0, -.03), (.24, 0, .06)], [.012, .022, .034, .050], 9, 14)
    T.append((hornbogen.gedreht('z', -20).verschoben(-.90, -.42, .40), S.knochen('#a08c64', '#4a3a26')))
    return T


def koerper(z):
    T = [(dreck(1.06, 31, .05), ERDE())]
    if z == 'truemmer':
        x, y = B0 / 2, .34
        T += [(summe([balken((-.70, -.42, .08), (.30, .36, .34), .105), balken((.76, -.36, .07), (-.18, .42, .30), .105),
                balken((-.62, .46, .06), (.66, .40, .10), .12)]), HOLZ()),
                (summe([balken((-.24, -.62, .07), (.52, -.14, .28), .10), balken((-.82, -.02, .07), (-.40, .42, .20), .09)]), KOHLE())]
        T += [(summe([kasten(.95, .20, .035, .01).gedreht('x', 20).gedreht('z', w).verschoben(x, y, h)
                for x, y, h, w in ((-.24, .10, .30, 34), (.18, .30, .22, -14))]), S.holz('#5c5244', '#241e16', achse=0, alt=.9))]
        g = glockennetz()
        T += [(g.gedreht('x', 98).gedreht('z', -34).verschoben(.26, -.36, .30), BRONZE()),
                (plane(.32, .10, 5, streck=(1.2, .8)).verschoben(-.56, -.36, .05), TEAM())]
        return T + [(steine((0, 0), .95, 18, (.03, .06), 5, .04), S.fels('#5a544a', '#24201c'))]
    kaputt = z == 'schaden'
    T += geruest(kaputt) + haube(kaputt) + beiwerk(kaputt)
    if kaputt: T += [(summe([balken((.44, -.62, .05), (.92, -.20, .09), .08), kasten(.13, .17, .03).verschoben(.24, -.78, .04),
            kasten(.13, .17, .03).gedreht('z', 40).verschoben(.02, -.70, .04)]), KOHLE())]
    T.append((steine((0, 0), 1.0, 18, (.025, .05), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


BRONZE = lambda: S.bronze(farbe='#5e4c34', dunkel='#26332b', rost=.55, rauh=.60)


def glockennetz():
    """Glocke, Aufhängung im Ursprung, Schlagring unten."""
    k = drehteil([(0, -.10), (.09, -.105), (.15, -.14), (.175, -.22), (.19, -.36), (.225, -.48), (.285, -.575), (.292, -.61), (.265, -.61),
            (.21, -.50), (.17, -.36), (.15, -.22), (0, -.16)], 36, deckel=False)
    r = summe([ring(a, .012, 36, 6).verschoben(0, 0, h) for a, h in ((.178, -.20), (.194, -.35), (.255, -.52), (.263, -.535))])
    return (k + r + summe([rohr([(-.05, y, -.10), (-.05, y, .0), (.05, y, .0), (.05, y, -.10)], .018, 6, 12) for y in (-.035, .035)])).skaliert(1.24)


def glocke():
    joch = kasten(.52, .11, .11, .02).verschoben(0, 0, .035) + rohr([(.24, 0, .04), (.32, -.06, .05), (.30, -.10, -.02)], .022, 7, 8)
    kloeppel = rohr([(0, 0, -.14), (0, 0, -.66)], .016, 7) + kugel((.055, .055, .068), 12, 8, (0, 0, -.73))
    w = lambda g, t: 15 * np.sin(TAU * t) if g == 'glocke' else -9 * np.sin(TAU * t - .7)
    return Ding([('glocke', glockennetz(), BRONZE(), 'glocke'), ('joch', joch, S.holz('#4a3624', '#1c120a', achse=0), 'glocke'),
            ('kloeppel', kloeppel, S.schwarzstahl(), 'kloeppel')], lambda g, t: (rot('x', w(g, t)), JOCH), 1.6)


def bau():
    return Bauwerk(koerper, 1.9, Oben(glocke(), {'idle': (6, lambda t: t)}, dirs=1), feuer=[(.3, 0, 1.7), (-.3, .1, .8)])
