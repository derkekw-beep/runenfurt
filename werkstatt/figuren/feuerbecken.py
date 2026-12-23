"""Feuerbecken: eiserner Feuerkorb auf gemauertem Sockel, von drei Klauenbeinen gehalten, mit Holzvorrat und Teamtuch; die Flammen lodern als Oberteil."""
from figuren.teile_lager import *
MAUER = lambda: S.fels('#7d776a', '#3a362e', .15, 1.6, .4)
KORB = (0, 0, .92)


def sockel(kaputt):
    """Achteckiger Quadersockel, oben ausgetreten und verrußt."""
    fehlt = (lambda a, q: abs((a - 320 + 180) % 360 - 180) < 34 and q > .16) if kaputt else None
    T = [(rundmauer(.50, .42, .14, .25, .18, 5, 0, .12, fehlt, None, .014), MAUER()), (rundmauer(.58, .14, .14, .30, .20, 6), MAUER())]
    T.append((drehteil([(.36, .30), (.36, .43)], 20), S.fels('#3a342e', '#12100d', 0., 2., .4)))
    return T


def korb(kaputt):
    """Schmiedeeiserner Korb: Reifen, gebogene Bänder mit Spitzen, Schale mit Glut."""
    x, y, z = KORB
    bander = []
    for i in range(12):
        w = i / 12 * TAU
        u = v3(np.cos(w), np.sin(w), 0)
        if kaputt and i in (10, 11):
            bander.append(rohr([u * .12 + (0, 0, -.20), u * .30 + (0, 0, -.10), u * .52 + (0, 0, -.10)], [.018, .017, .008], 6, 10))
            continue
        bander.append(rohr([u * .10 + (0, 0, -.22), u * .26 + (0, 0, -.14), u * .35 + (0, 0, .04), u * .39 + (0, 0, .22), u * .46 + (0, 0, .34)],
                [.018, .018, .018, .016, .003], 6, 16))
    reifen = [ring(r, .017, 34, 6, 1.6).verschoben(0, 0, h) for r, h in ((.265, -.13), (.355, .06), (.395, .22))]
    schale = drehteil([(0, -.20), (.18, -.18), (.30, -.08), (.335, .02), (.315, .02), (.28, -.06), (.17, -.15), (0, -.16)], 28, deckel=False)
    beine_ = [rohr([(np.cos(w) * .16, np.sin(w) * .16, -.18), (np.cos(w) * .10, np.sin(w) * .10, -.34), (np.cos(w) * .30, np.sin(w) * .30, -.46),
            (np.cos(w) * .34, np.sin(w) * .34, -.50)], [.030, .034, .028, .036], 8, 16) for w in (-1.57, .52, 2.62)]
    glut_ = summe([stein((s, s, s * .8), i, .5, 9).verschoben(np.cos(a) * q, np.sin(a) * q, .03 + h)
            for i, (s, a, q, h) in enumerate(zip(np.random.default_rng(2).uniform(.05, .09, 22), np.linspace(0, 20, 22),
            np.linspace(.03, .27, 22), np.linspace(.07, 0, 22)))])
    scheit = summe([stamm((np.cos(a) * .30, np.sin(a) * .30, .06), (-np.cos(a) * .10, -np.sin(a) * .10, .30), .036, 0, i)
            for i, a in enumerate(np.linspace(.3, 6.0, 6))])
    T = [(summe(bander + reifen + beine_) + schale, S.schwarzstahl(rost=.9)), (glut_, GLUTBETT()), (scheit, KOHLE())]
    return an(T, (x, y, z), 0, 1., (6, -7) if kaputt else (0, 0))


def beiwerk(kaputt):
    """Scheitstapel, Pechtopf, Zunderkorb; ein Pfahl mit großem Tuch in Teamfarbe."""
    T = []
    rg = np.random.default_rng(3)
    lage = [(x, h) for h, n in ((0, 5), (1, 4), (2, 2)) for x in np.arange(n) * .105 - (n - 1) * .0525]
    T += an([(summe([zylinder((x, -.19 + rg.normal() * .02, .055 + h * .092), (x, .19 + rg.normal() * .02, .055 + h * .092), .052, .048,
            9).genarbt(.006, 12, i) for i, (x, h) in enumerate(lage)]), S.holz('#74583a', '#2c1c10', achse=1))], (.76, -.38), 24)
    T += an([(drehteil([(.05, 0), (.105, .05), (.115, .13), (.085, .19), (.095, .21), (.075, .21), (.07, .16), (0, .16)], 18, deckel=False),
            S.schwarzstahl(rost=.7)), (drehteil([(0, .165), (.074, .165)], 14), S.glatt('#080706', .15))], (-.62, -.60))
    T += standarte((-.74, .16), 1.62, .50, .92, -10, 4, False, -4, .03 if not kaputt else .16, .22 if not kaputt else .5)
    if not kaputt: T += [(haengetuch((.17, -.565, .40), (-.17, -.565, .40), .34, 6, .22, .02, (0, -.03, 0), .012), TEAM())]
    T += an(ohne_namen(R.axt(.60)), (.50, -.72, .05), -50, 1., (-70, 0))
    return T


def koerper(z):
    T = [(dreck(.98, 27, .05), ERDE()), (stein((.62, .52, .012), 3, .4, 26).verschoben(0, -.05, .045), S.fels('#2c2722', '#14110e', 0., 3., .2))]
    if z == 'truemmer':
        T += [(rundmauer(.56, .28, .14, .28, .20, 6, 0, 0, lambda a, q: q > .14 and np.sin(np.radians(a * 3)) > -.2), MAUER()),
                (quaderschutt(.72, 18, 4, .10, (.24, .18, .13)), MAUER())]
        k = korb(True)
        T += [(n.verschoben(0, 0, -.86).gedreht('x', 74).gedreht('z', 28).verschoben(.10, -.10, .28),
                S.fels('#2a2624', '#0c0a09') if i == 1 else s) for i, (n, s) in enumerate(k)]
        T += [(stamm((-.92, .40, .06), (.10, .52, .16), .032, .1, 2), HOLZ()),
                (plane(.34, .10, 5, streck=(1.2, .8)).verschoben(-.42, .34, .10), TEAM())]
        return T + [(summe([stamm((x, y, .05), (x + .26, y + .1, .07), .04, 0, i)
                for i, (x, y) in enumerate(((.42, -.56), (.56, -.30), (-.72, -.40)))]), KOHLE())]
    kaputt = z == 'schaden'
    T += sockel(kaputt) + korb(kaputt) + beiwerk(kaputt)
    if kaputt: T.append((quaderschutt(.24, 7, 3, .06, (.22, .17, .13)).verschoben(.50, -.52, 0), MAUER()))
    T.append((steine((0, 0), .92, 18, (.025, .05), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    x, y, z = KORB
    f = Flammen(zungen((x, y, z + .06), .30, .86, 13, 5), 5, funken=14)
    return Bauwerk(koerper, 1.7, Oben(f, flackern(6), dirs=1), feuer=[(0, 0, .5)], licht=[(x, y, z + .3, 1.5)])
