"""Segensturm: alter Kapellenturm aus hellem Kalkstein mit Strebepfeilern, Glockengiebel und Kerzen; vor der Glocke steht eine
Ordensfrau mit schwerer Armbrust."""
from figuren.teile_tuerme import *
from figuren.teile_c import schulterkragen, setze
from figuren.bolzenschuetzin import armbrust_an

HX, HY, H = .88, .94, 1.62


KALK = ('#a89f8b', '#8f8673', '#b9b09b')


def kalk(moos=.08): return S.fels('#a89f8b', '#6f6757', moos, .9, .15, '#4b5230')
def boeschung(z): return 1 + .08 * np.clip(1 - z / .45, 0, 1) ** 1.2


def kerzen(orte, saat=0):
    """Abgebrannte Wachskerzen mit kleiner Flamme. orte: [(x, y, z)]"""
    rg = np.random.default_rng(saat)
    wachs, flammen = [], []
    for x, y, z in orte:
        h, r = rg.uniform(.07, .17), rg.uniform(.022, .032)
        wachs.append(drehteil([(r * 1.7, 0), (r * 1.25, .015), (r, .04), (r * .95, h), (r * .5, h - .01), (0, h - .012)], 10, deckel=False).genarbt(.004, 30., len(wachs)).verschoben(x, y, z))
        flammen.append(rohr([(x, y, z + h), (x + .004, y, z + h + .030), (x, y, z + h + .085)], [.008, .017, .001], 7, 9))
    return [(summe(wachs), S.glatt('#b3a687', .55, haut_=.2)), (summe(flammen), S.glut('#ff8a2a', '#ffd080', 2.0))]


def strebepfeiler(x, y, winkel, h=1.42, b=.24, weit=.34):
    """Dreifach abgesetzter Strebepfeiler mit schrägen Wasserschlägen, steht nach -y vor der Mauer."""
    T = []
    for i, (t, z0, z1) in enumerate(((weit, 0, h * .45), (weit * .68, h * .45, h * .78), (weit * .38, h * .78, h))):
        n = int(round((z1 - z0) / .16))
        T += [kasten(b * (1 + .03 * (j % 2)), t + .1, (z1 - z0) / n * .97, .022).verschoben(0, -t / 2 + .05, z0 + (j + .5) * (z1 - z0) / n) for j in range(n)]
        T.append(kasten(b * 1.16, .19, .055, .012).gedreht('x', 38).verschoben(0, -t + .045, z1 + .035))
    return summe(T).gedreht('z', winkel).verschoben(x, y, 0)


def fensterrose(ort, r=.20):
    """Rundfenster mit steinernem Maßwerk, dahinter Kerzenschein."""
    st = [ring(r, .030, 32, 7).gedreht('x', 90), ring(r * .36, .016, 18, 6).gedreht('x', 90)] + [kasten(.024, .03, r * .64, .005).verschoben(0, 0, r * .66).gedreht('y', i * 45) for i in range(8)]
    keile = summe([kasten(TAU * (r + .07) / 14 * .95, .09, .10, .016).verschoben(0, 0, r + .075).gedreht('y', i / 14 * 360) for i in range(14)])
    return [(summe(st).verschoben(*ort), eckstein()), (keile.verschoben(*ort), eckstein()), (zylinder((0, .0, 0), (0, .02, 0), r).verschoben(*ort), S.glut('#a8521a', '#e0a050', 1.1, 7.))]


def flammenreif(ort, r=.17):
    """Ordenszeichen: aufrechte Flamme im eisernen Reif."""
    form = [(0, -.66), (.26, -.56), (.40, -.30), (.38, -.02), (.24, .24), (.20, .48), (.06, .34), (.02, .92), (-.16, .52), (-.30, .22), (-.42, -.06), (-.38, -.36), (-.22, -.58)]
    n = summe([ring(r, .026, 28, 7).gedreht('x', 90), umriss([(x * r, z * r) for x, z in form], .045, .006), kasten(.06, .05, .20, .010).verschoben(0, 0, -r * 1.45)])
    return n.verschoben(*ort), S.schwarzstahl(farbe='#5a5148', dunkel='#2a2520', rost=.6)


def glockengiebel(kaputt=False):
    """Freistehende Giebelwand mit spitzbogiger Öffnung, darin die große Glocke am Joch."""
    y, bo, ho, b = .70, .74, 1.02, .82
    P = np.array(spitzbogen(bo, ho, 9))
    halb = len(P) // 2
    bogen = lambda x: np.interp(abs(x), P[halb:, 0], P[halb:, 1]) if abs(x) < bo / 2 else -1

    def fehlt(t, z):
        x = -b + 2 * b * t
        first = 1.46 + .74 * (1 - abs(x) / b)
        if kaputt and x > .12 and z - H > 1.52 - .9 * (x - .12): return True
        return z - H < bogen(x) + .02 or z - H > first
    T = gemischt(mauer((-b, y), (b, y), 2.3, .185, .30, .34, 5, H, fehlt), KALK, 7, .08) + [(gewaende(bo, ho, y - .17, .13, .20, H), eckstein())]
    decke = [kasten(.17, .46, .075, .016).verschoben(-.09 + .175 * i, 0, 0) for i in range(7)]
    w = np.degrees(np.arctan2(.74, b))
    for g in (1, -1):
        d = summe(decke[:3] if kaputt and g > 0 else decke).verschoben(-.98, 0, 0)
        if kaputt and g > 0: d = d.verschoben(.60, 0, 0)
        d = d if g < 0 else d.gespiegelt()
        T.append((d.gedreht('y', w * g).verschoben(0, y, H + 2.24), S.fels('#5c5c5a', '#383836', .34, .9, .15, '#4b5230')))
    if not kaputt: T.append(flammenreif((0, y, H + 2.60), .15))
    # Glocke mit Schlagring, Klöppel, Joch
    r = .30
    pr = [(r * 1.0, 0), (r * 1.02, .02), (r * .92, .06), (r * .74, .16), (r * .64, .30), (r * .58, .38), (r * .42, .45), (r * .14, .48), (0, .48)]
    glocke = drehteil(pr, 34, deckel=False).verdickt(.022) + summe([ring(q, .010, 34, 5).verschoben(0, 0, z) for q, z in ((r * .93, .065), (r * .67, .27), (r * .60, .37))]) + ring(.045, .014, 14, 6).gedreht('x', 90).verschoben(0, 0, .51)
    kloeppel = zylinder((0, 0, .40), (.02, -.02, -.02), .014, None, 6) + kugel(.045, 9, 7, (.02, -.02, -.03))
    lage = lambda n: n.gedreht('y', 16 if kaputt else 0).verschoben(0, y - .02, H + .26)
    T += [(lage(glocke), S.bronze(farbe='#86643a', dunkel='#3a2b18', rost=.25)), (lage(kloeppel), S.schwarzstahl()), (kasten(bo + .10, .12, .11, .015).verschoben(0, y - .02, H + .82) + kasten(.05, .15, .16, .008).verschoben(-.12, y - .02, H + .80) + kasten(.05, .15, .16, .008).verschoben(.12, y - .02, H + .80), eiche(0)),
          (rohr([(.20, y - .12, H + .80), (.30, y - .20, H + .50), (.27, y - .22, H + .12)], .011, 6, 14), S.tuch('#8a7a5c', '#4a3f2e'))]
    return T


def heil(kaputt=False):
    st = kalk()
    T = grund(1.62, 9, 200, 26, 1.24)
    loch = (lambda s, x, z: s == 0 and ((x - .56) / .24) ** 2 + ((z - 1.02) / .34) ** 2 < 1 + .4 * np.sin(x * 21 + z * 15)) if kaputt else None
    w, q, kern = viereck(HX, HY, H, lage=.20, block=.36, saat=41, fehlt=loch, ecke=(.32, .20))
    T += gemischt(verzogen(w, boeschung), KALK, 3, .08) + [(verzogen(q, boeschung), eckstein()), (verzogen(kern, boeschung), moertel())]
    T.append((summe([strebepfeiler(g * (HX - .10), -HY, 0) for g in (1, -1)] + [strebepfeiler(g * HX, y, g * 90) for g in (1, -1) for y in (-.48, .30)]), eckstein(.12)))
    # Tür, Stufen, Fensterrose, Kerzen
    T += portal(.36, .62, -HY - .03, .10, .12)
    T.append((summe([kasten(.62 + .16 * i, .20, .075, .016).verschoben(0, -HY - .14 - .15 * i, .12 - .05 * i) for i in range(3)]), eckstein(.10)))
    T += fensterrose((0, -HY - .035, 1.10), .19)
    T += kerzen([(-.30, -HY - .16, .13), (-.36, -HY - .23, .06), (-.27, -HY - .28, .06), (.31, -HY - .15, .13), (.37, -HY - .25, .05), (.27, -HY - .27, .06), (.44, -HY - .20, .03)], 2)
    # Gesims, Brüstung mit Fialen, Plattenboden
    a, b = HX + .07, HY + .07
    T.append((summe([kasten(2 * a, 2 * b, .09, .025).verschoben(0, 0, H + .0), kasten(2 * a - .08, 2 * b - .08, .06, .02).verschoben(0, 0, H - .08)]), eckstein(.10)))
    rg = np.random.default_rng(12)
    platten = summe([kasten(.29, .31, .03, .010).verschoben(-.72 + .29 * i + .1 * (j % 2), -.78 + .32 * j, H + .052 + rg.normal() * .004) for i in range(6) for j in range(4) if abs(-.72 + .29 * i + .1 * (j % 2)) < .82])
    T += gemischt(platten, ('#6d675b', '#5c574c', '#7a7365'), 4, .10)
    brust = [mauer((-a + .08, -b + .08), (a - .08, -b + .08), .24, .12, .30, .13, 60, H + .04, (lambda t, z: t > .72) if kaputt else None)] + [mauer((g * (a - .07), -g * (b - .08)), (g * (a - .07), g * (b - .40)) if g > 0 else (g * (a - .07), .20 - b), .24, .12, .30, .13, 61 + g, H + .04) for g in (1, -1)]
    T.append((summe(brust), st))
    T.append((summe([kasten(.30, .19, .05, .012).verschoben(-a + .24 + .32 * i, -b + .08, H + .30) for i in range(6 if not kaputt else 4)]), eckstein(.12)))
    fiale = summe([kasten(.21, .21, .40, .022).verschoben(0, 0, .20), kasten(.26, .26, .05, .014).verschoben(0, 0, .42), drehteil([(.15, 0), (.10, .12), (.045, .30), (.0, .36)], 4, deckel=False).gedreht('z', 45).verschoben(0, 0, .44), kugel(.030, 7, 5, (0, 0, .80))])
    T.append((summe([fiale.verschoben(g * (a - .08), -b + .08, H + .02) for g in ((-1,) if kaputt else (1, -1))]), eckstein(.08)))
    T += kerzen([(-.62, -b + .08, H + .325), (-.52, -b + .09, H + .325), (.60, -b + .08, H + .325)][:2 if kaputt else 3] + [(-.70, .42, H + .05), (-.62, .47, H + .05), (.68, .45, H + .05), (.61, .40, H + .05)], 5)
    T += glockengiebel(kaputt)
    # Banner in den Seitenfeldern, Altartuch über der Brüstung
    for i, x in enumerate((-.49, .49)): T += wappentuch((x, -HY - .075, H - .08), .40, 1.06, risse=.6 if kaputt and x > 0 else .07, saat=4 + i, bild=.95)
    T.append(ueberwurf(0, -b + .08, H + .335, .52, .30, .14, .20, 0, 2))
    return T


def schaden():
    st = kalk()
    T = geschwaerzt(heil(True), [(.56, -1.0, 1.05), (.55, .6, H + 1.6), (.7, -.8, H + .1)], .42)
    return T + [(quaderschutt(.42, 16, 8, .18, (.28, .18, .15)).verschoben(1.06, -1.28, 0), st), (steine((.95, -1.35), .5, 14, (.04, .10), 4, .05), st), (balkenschutt(.3, 3, 3, .07, (.4, .7), .18).verschoben(1.05, -1.2, .02), verbrannt()), flamme((.56, -.98, .78), 1.15, 7), flamme((.52, .62, H + 1.36), 1.1, 9)]


def truemmer():
    st = kalk(.14)
    T = grund(1.66, 9, 170, 32, 1.28)
    zacken = lambda s, x, z: z > .40 + .24 * np.sin(x * 2.4 + s * 1.7) + .12 * np.sin(x * 10 + s)
    w, q, _ = viereck(HX, HY, .9, lage=.20, block=.36, saat=41, fehlt=zacken, ecke=(.32, .20))
    T += gemischt(verzogen(w, boeschung), KALK, 3, .14) + gemischt(quaderschutt(.98, 54, 6, .44, (.35, .22, .18)), KALK, 5, .14) + [(verzogen(q, boeschung), eckstein(.12)), (strebepfeiler(-HX + .10, -HY, 0, .55), eckstein(.14)), (strebepfeiler(HX, .30, 90, .40), eckstein(.14))]
    T += [(steine((0, 0), 1.25, 60, (.04, .13), 7, .34), st), (balkenschutt(.8, 7, 5, .08, (.5, 1.1), .52), verbrannt())]
    r = .30
    glocke = drehteil([(r * 1.0, 0), (r * 1.02, .02), (r * .92, .06), (r * .74, .16), (r * .64, .30), (r * .58, .38), (r * .42, .45), (r * .14, .48), (0, .48)], 34, deckel=False).verdickt(.024) + summe([ring(q, .010, 34, 5).verschoben(0, 0, z) for q, z in ((r * .93, .065), (r * .67, .27))])
    T.append((glocke.gedreht('x', 62).gedreht('z', 28).verschoben(.12, -.22, .60), S.bronze(farbe='#86643a', dunkel='#3a2b18', rost=.35)))
    T += [(n.gedreht('x', 70).gedreht('z', -25).verschoben(-.55, -.55, .52), s) for n, s in [flammenreif((0, 0, 0), .16)]]
    T += liegt(wappentuch((0, 0, 0), .50, .75, risse=.45, saat=5), (.62, -.45, .62), -34, 66)
    return geschwaerzt(T + [flamme((-.35, .35, .50), 1.05, 3)], [(-.3, .3, .5), (.5, .3, .4)], .42)


def ordensfrau():
    """Wehrhafte Nonne: dunkles Habit, Schleier und Skapulier in Teamfarbe, Kettenkragen, Belagerungsarmbrust."""
    fig = Mensch('frau', hoehe=1.72, haut=S.haut('#b8937a', '#9a6552', '#5d4334', .4, .5, falten=.25), formen=Gesicht().wangen(.5, .5).braue(.3, .2).nase(.1, 0, .15), masse={'kopf': 1.18, 'hals': (.85, 1.1), 'hand': 1.3, 'oarm': (.98, 1.15), 'uarm': (.98, 1.15), 'brust': (1., 1.05, 1.04), 'fuss': 1.15})
    f = fig.h / 1.8
    habit, team, leinen, kt = S.tuch('#3d352d', '#1b1612', boden=.3), S.tuch(team='haupt'), S.tuch('#b3a68e', '#75684f', dreck=.6), S.kette()
    fig.teil('augen', fig.augen, S.auge('#56656a', '#b3a998'))
    hemd(fig, habit, .018, 1.90, .50, .02)
    fig.teil('habit', fig.rock(.62, .03, weite=.17, falten=11, tiefe=.026, ab=.026, nu=90, nv=20, zipfel=.015), habit, schwung=wehen(.012))
    for a, b in ((-36, 36), (142, 218)): fig.teil(f'skapulier{a}', fig.rock(.72, .10, weite=.19, falten=11, tiefe=.024, ab=.046, bogen=(a, b), nu=28, nv=20, zipfel=.03), team, schwung=wehen(.018))
    stiefel(fig, S.leder('#2c1d13', boden=.12), .35)
    brustplatte(fig, S.eisen(rost=.5), .034, False, 14)
    fig.teil('gurt', fig.guertel(.612, .050, .014, ab=.052), S.leder('#33221a'))
    schulterkragen(fig, kt, .85, .735, .03, .040, 5, 0, 0, .8, 'kettenkragen')
    helm(fig, 'haube', leinen, zu=1.22)
    kapuze(fig, team, 1.24, .10, .05)
    fig.teil('schleier', fig.umhang(.84, .46, .34, .56, .06, 5, .024, zipfel=.03), team, schwung=wehen(.03))
    handschuh(fig, S.leder('#4a3322'), .35, .010)
    trage(fig, 'brust', [('zeichen', flammenreif((0, 0, 0), .045)[0], S.bronze())], (0, -.200 * f, fig.z(.735)), 1.)
    haut_unter_kleidung_weg(fig)
    armbrust_an(fig, 1.42)
    ruhe = Haltung().rumpf(3, dreh=10).kopf(2, dreh=-12).bein('L', vor=10, seit=8, knie=10).bein('R', vor=-8, seit=8, knie=8, ein=-20)
    ruhe.greif('R', (-.02, -.44, -.52), (-.62, -.52, .58), pol=(1, .5, -.6)).mitgreifen('L', .34).faust('R').faust('L', .8, .8)
    ruhe.extra.update(sehne=1, pfeil=1)
    stand = Haltung(ruhe).dreh('huefte', 'z', -14).rumpf(8, dreh=-20).kopf(8, neig=14, dreh=30).bein('L', vor=24, seit=9, knie=22, ein=-6).bein('R', vor=-18, seit=12, knie=10, ein=-26)

    def anschlag(ort, stiel, koerper=stand, **extra):
        k = setze(fig, Haltung(koerper), 'R', np.array(ort) * f, stiel, (1, .4, -.35)).mitgreifen('L', .36, (.5, .2, -1))
        k.extra.update(extra)
        return k
    ziel = anschlag((-.095, -.36, 1.48), (.01, -1, .0), sehne=1, pfeil=1)
    stoss = anschlag((-.11, -.23, 1.52), (.02, -1, .28), Haltung(stand).rumpf(-6, dreh=-28).kopf(4, neig=8, dreh=32), sehne=0, pfeil=0)
    laden = anschlag((-.12, -.38, 1.20), (.02, -1, -.20), sehne=0, pfeil=0)
    return fig, {'idle': (1, A.stehen(ruhe)), 'windup': (1, lambda t: Haltung(ziel)), 'strike': (4, A.folge((0, ziel), (.12, stoss), (.40, stoss), (.75, laden), (1, laden)))}


def bau():
    fig, anims = ordensfrau()
    return Bauwerk(lambda z: {'heil': heil, 'schaden': schaden, 'truemmer': truemmer}[z](), 4.2, Oben(fig, anims, (0, -.26, H + .05), .72),
                   feuer=[(.56, -1.0, 1.1), (.52, .60, H + 1.7)], licht=[(0, -1.0, 1.10, .5), (-.32, -1.2, .20, .25), (.34, -1.2, .20, .25)])
