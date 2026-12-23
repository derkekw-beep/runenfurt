"""Karren der Flüchtlinge: zweirädriger Bauernkarren, hoch beladen mit Hausrat unter einer Plane in Teamfarbe; eine Frau mit Bündel steht davor, an ihrem Rock ein Kind."""
from figuren.teile_lager import *


def wagen(kaputt):
    """Wagenkasten mit Rungen, Deichsel auf einer Stütze, zwei große Räder. Fahrtrichtung -x."""
    T = [(bretter(.86, 1.36, .56, .15, .05, 3, (4,) if kaputt else ()).gedreht('z', 90), S.holz('#5e4830', '#24170d', achse=0))]
    T.append((summe([balken((-.98 if s < 0 else -1.0, s * .30, .40), (.72, s * .36, .50), .075)
            for s in (-1, 1)] + [balken((x, -.44, .50), (x, .44, .50), .07)
            for x in (-.56, 0, .56)] + [balken((-1.0, -.32, .40), (-1.0, .32, .40), .06)]), HOLZ()))
    rungen = [balken((x, s * .42, .52), (x, s * .52, .98), .05) for x in (-.60, -.05, .52) for s in (-1, 1) if not (kaputt and s < 0 and x > .3)]
    leiter = [balken((-.68, s * (.44 + .05 * i), .68 + .22 * i), (.62 if not (kaputt and s < 0) else .10, s * (.44 + .05 * i), .68 + .22 * i),
            .036) for s in (-1, 1) for i in range(2)]
    hinten = [balken((.62, -.42, .60 + .18 * i), (.64, .42, .60 + .18 * i), .045) for i in range(2)]
    T.append((summe(rungen + leiter + hinten), ALTHOLZ()))
    T.append((zylinder((.08, -.62, .40), (.08, .62, .40), .040, n=10), HOLZ()))
    T.append((summe([stamm((-.82, .02, .0), (-.90, 0, .40), .035, 0, 2)]), HOLZ()))
    for s in (-1, 1):
        r = rad(.40, .075, 8, (1, 2) if kaputt and s < 0 else ())
        if kaputt and s < 0: r = an(r, (0, 0, 0), 0, 1., (0, -14))
        T += an(r, (.08, s * .57, .40), 90)
    return T


def fracht(kaputt):
    """Hausrat: Truhe, Fässer, Säcke, Bettzeug, Käfig mit Huhn, Stuhl obenauf, darüber die Plane."""
    T = an(kiste(.44, .34, .30, 1), (-.40, -.18, .585), 4) + an(tonne(.80), (.42, -.20, .585)) + an(tonne(.66), (.46, .22, .585))
    sk = S.tuch('#8a7a58', '#463a26', faden=200.)
    T.append((summe([sack(.95, 1).verschoben(-.44, .22, .585), sack(.85, 2).verschoben(-.10, -.28, .585),
            sack(.90, 3, True).gedreht('z', 70).verschoben(-.02, .30, .60)]), sk))
    rolle = rohr([(-.10, -.36, 1.10), (-.10, 0, 1.13), (-.10, .36, 1.10)], .105, 14, 12).genarbt(.012, 7)
    T += [(rolle, S.tuch('#6a4a3a', '#33211a')), (wicklung((-.10, -.18, 1.115), .108, (0, 1, 0), 2, .010) + wicklung((-.10, .18, 1.115), .108,
            (0, 1, 0), 2, .010), STRICK())]
    stuhl = summe([balken((x, y, 0), (x, y, .22 if y < 0 else .50), .032) for x in (-.11, .11)
            for y in (-.11, .11)] + [kasten(.27, .27, .03, .006).verschoben(0, 0, .22), balken((-.11, .11, .46), (.11, .11, .46), .03),
            balken((-.11, .11, .36), (.11, .11, .36), .03)])
    T.append((stuhl.gedreht('x', 158).gedreht('z', 30).verschoben(-.46, .06, 1.22), HOLZ()))
    # Plane über der hinteren Hälfte
    g = []
    for u in np.linspace(0, 1, 24):
        x = -.02 + .74 * u
        sp = []
        for v in np.linspace(-1, 1, 34):
            a = abs(v)
            y = np.sign(v) * min(1, a * 1.5) * .47
            h = 1.16 + .06 * np.sin(u * 7) - .10 * (min(1, a * 1.5)) ** 3 - .05 * np.sin(np.pi * u) * (a < .3)
            if a > .667: y, h = np.sign(v) * (.50 + .05 * np.sin(u * 17)), h - (a - .667) * 1.25
            sp.append((x + .03 * np.sin(v * 9), y, h + .012 * np.sin(u * 23 + v * 11)))
        g.append(sp)
    g = np.array(g)
    T.append((summe([gitterlappen(g[:, 17:], 3, .16 if not kaputt else .3, .014, .02 if not kaputt else .10),
            gitterlappen(g[:, 16::-1], 5, .16 if not kaputt else .55, .014, .02 if not kaputt else .16),
            Netz(g[:, 16:18].reshape(-1, 3), gitter(g[:, 16:18]).f).verdickt(.014)]), TEAM()))
    T.append((summe([seil([(x, -.54, .80), (x, -.46, 1.10), (x + .02, 0, 1.225), (x, .46, 1.10), (x, .54, .80)], .013) for x in (.14, .52)]),
            STRICK()))
    k = [(summe([zylinder((x, y, 0), (x, y, .20), .005, None, 5) for x in np.linspace(-.11, .11, 5)
            for y in (-.09, .09)] + [zylinder((x, y, 0), (x, y, .20), .005, None, 5) for x in (-.11, .11)
            for y in (-.03, .03)] + [kasten(.25, .21, .015, .004).verschoben(0, 0, h) for h in (0, .20)]), HOLZ()),
            (kugel((.07, .05, .055), 12, 8, (0, 0, .08)) + kugel((.028, .024, .03), 8, 6, (-.07, 0, .14)), S.haar('#6a4a30', '#a08058')),
            (stein((.012, .008, .016), 1, 0, 6).verschoben(-.075, 0, .172), S.glatt('#7a1c14'))]
    T += an(k, (.82, -.02, .60), 90, 1.)
    T += an([(drehteil([(.06, 0), (.10, .05), (.11, .12), (.10, .12), (.085, .05), (0, .02)], 16, deckel=False), S.schwarzstahl(rost=.8))],
            (-.68, -.46, .62), 0, 1., (70, 0))
    return T


def fluechtling(hoehe, rock_, mantel, tuch_, kind=False, saat=1):
    """Frau oder Kind in langem Rock, Schultertuch und Kopftuch."""
    fig = Mensch('frau', hoehe=hoehe, haut=S.haut('#a87c60', '#8a5240', '#4a2e22'),
            masse={'kopf': 1.42 if kind else 1.2, 'hand': 1.3, 'fuss': 1.2, 'hals': (.8, 1.)})
    fig.teil('augen', fig.augen, S.auge())
    hemd(fig, mantel, .016, 1.5, .45, .02)
    stiefel(fig, S.leder('#33241a'), .4)
    fig.teil('rock', fig.rock(.62, .05, weite=.15, falten=9, tiefe=.03, ab=.030, saat=saat, zipfel=.03), rock_)
    fig.teil('schuerze', fig.rock(.61, .16, weite=.13, falten=5, tiefe=.018, ab=.055, bogen=(-38, 38), nu=26, saat=saat + 2, zipfel=.04),
            S.tuch('#8a7f68', '#4c4232', dreck=.8))
    fig.teil('schultertuch', fig.umhang(.83, .50, .36, .50, .10, 5, .022, zipfel=.10, saat=saat), tuch_)
    R.kapuze(fig, tuch_, 1.22, .08, .05)
    return fig


def leute():
    """Mutter mit Bündel im Arm, das Kind klammert sich an ihren Rock."""
    m = fluechtling(1.66, S.tuch('#4e4438', '#2a231b', boden=.35), S.tuch('#6a5a48', '#382e23'), S.tuch('#7a4636', '#3c211a'))
    k = fluechtling(1.12, S.tuch('#6a5c42', '#362d1f', boden=.3), S.tuch('#5a4e3e', '#2f281f'), S.tuch('#80755e', '#453d2e'), True, 4)
    haelt = Haltung().rumpf(10, dreh=8).kopf(10, dreh=-16, neig=6).bein('L', vor=8, knie=8).bein('R', vor=-6, knie=8)
    haelt.greif('L', (-.22, -.40, -.30), (-1, -.1, .2)).greif('R', (-.18, -.42, -.42), (-1, -.1, .1)).faust('L', .5).faust('R', .5)
    klammert = Haltung().rumpf(8, neig=6, dreh=20).kopf(-14, dreh=22).bein('L', vor=6, knie=8).bein('R', vor=-6, knie=8)
    klammert.arm('L', vor=62, seit=34, beuge=30).arm('R', vor=48, seit=-6, beuge=62).faust('L', .7).faust('R', .7)
    T = gestalt(m, haelt, (-.46, -.72, 0), 12) + gestalt(k, klammert, (-.80, -.86, 0), 26)
    buendel = summe([stein((.115, .075, .075), 3, .1, 16), stein((.05, .05, .05), 1, .1, 12).verschoben(-.10, -.01, .025)]).gedreht('y',
            12).gedreht('z', 12).verschoben(-.44, -.92, .80)
    return T + [(buendel, LEINEN())]


def koerper(z):
    T = [(dreck(1.30, 37, .04), ERDE())]
    if z == 'truemmer':
        T += [(bretter(.80, 1.10, .0, .15, .05, 3, (1, 4)).gedreht('z', 90).gedreht('x', 16).gedreht('z', 14).verschoben(.02, .06, .20), KOHLE())]
        T += an(rad(.40, .075, 8, (1, 2, 5)), (.62, -.48, .10), 0, 1., (0, 78)) + an(rad(.40, .075, 8, (3,)), (-.62, .46, .14), 40, 1., (0, 66))
        T += [(summe([balken((-1.0, -.30, .06), (.30, .30, .34), .075), balken((-.30, -.62, .06), (.80, .18, .20), .07)]), HOLZ()),
                (plane(.52, .20, 5, streck=(1.2, .8)).verschoben(.10, .14, .20), TEAM())]
        T += an(kiste(.44, .34, .28, 1), (-.52, -.44, .02), 24) + an([(n.gedreht('x', 90), s) for n, s in tonne(.80)], (.20, -.52, .17), 40)
        return T + [(sack(.9, 2, True).verschoben(-.10, -.86, .02), S.tuch('#8a7a58', '#463a26', faden=200.)),
                (plane(.16, .04, 7).verschoben(-.76, -.72, .02), S.tuch('#7e735c', '#40382a'))]
    kaputt = z == 'schaden'
    w = an(wagen(kaputt) + fracht(kaputt), (.04, .12, 0), 0, 1., (-7, 0) if kaputt else (0, 0))
    T += w + leute()
    T += an(ohne_namen(R.fass(.40, .15)), (.92, -.42, .20), 0,
            1.) + an([(drehteil([(0, .0), (.10, .0), (.13, .12), (.115, .12), (.09, .02)], 16, deckel=False), HOLZ())], (.66, -.76, .02), 0, 1.,
            (0, 74))
    if kaputt: T += [(summe([balken((.40, -.72, .05), (.88, -.62, .07), .05), balken((.20, -.92, .05), (.62, -.94, .06), .045)]), KOHLE()),
            (sack(.8, 5, True).verschoben(.10, -.80, .02), S.tuch('#8a7a58', '#463a26', faden=200.))]
    T.append((steine((0, 0), 1.2, 16, (.025, .05), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    return Bauwerk(koerper, 1.5, feuer=[(.35, -.2, 1.1), (-.3, .2, .9)])
