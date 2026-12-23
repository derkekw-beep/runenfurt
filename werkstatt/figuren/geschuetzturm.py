"""Kanonenturm: gedrungener, geböschter Geschützturm mit Eisenbändern, Setzschilden und Schanzkörben auf der Brüstung,
Lastkran und Kugelstapel; ein Geschützmeister bedient die schwere Bronzekanone."""
from figuren.teile_tuerme import *

RAD, H = 1.0, 1.42


def boeschung(z): return 1 + .20 * np.clip(1 - z / 1.15, 0, 1) ** 1.2


def haengeschild(winkel, schief=0.):
    """Setzschild, außen an die Brüstung gehängt."""
    return [(n.gedreht('y', schief).gedreht('x', -5).verschoben(0, -RAD - .20, H - .02).gedreht('z', winkel), s) for n, s in setzschild(.64)]


def lastkran(ort):
    """Schwenkbarer Balkenkran mit Rolle, Seil und Kugelnetz."""
    x, y, z = ort
    holz = summe([balken((0, 0, 0), (0, 0, 1.25), .10), balken((.10, 0, 1.18), (-.62, 0, 1.36), .075), balken((0, 0, .72), (-.38, 0, 1.28), .055), balken((-.22, 0, .04), (0, 0, .42), .05), balken((0, .25, .04), (0, 0, .42), .05)])
    eisen = summe([zylinder((-.55, -.05, 1.27), (-.55, .05, 1.27), .055, None, 14, .008), kasten(.12, .12, .05, .008).verschoben(0, 0, 1.16), kasten(.12, .12, .05, .008).verschoben(0, 0, .74), rohr([(-.60, 0, .70), (-.60, 0, .63), (-.64, 0, .60), (-.66, 0, .64)], .012, 6, 10)])
    seil = summe([zylinder((-.60, 0, .68), (-.60, 0, 1.28), .012, None, 6), rohr([(-.52, 0, 1.31), (-.20, 0, 1.30), (.02, -.07, .95), (.02, -.07, .30)], .012, 6, 20)] + [rohr([(-.60, 0, .62), (-.60 + np.cos(a) * .12, np.sin(a) * .12, .46), (-.60 + np.cos(a) * .10, np.sin(a) * .10, .34), (-.60, 0, .27)], .010, 5, 12) for a in np.linspace(0, TAU, 8, endpoint=False)])
    kugeln = summe([kugel(.068, 10, 7, (-.60 + dx, dy, .36 + dz)) for dx, dy, dz in ((.05, .03, 0), (-.05, .03, 0), (0, -.05, .01), (0, .0, .10))])
    return [(n.verschoben(x, y, z), s) for n, s in ((holz, eiche()), (eisen, S.schwarzstahl(rost=.7)), (seil, S.tuch('#8a7a5c', '#4a3f2e')), (kugeln, S.schwarzstahl(rost=.7, rauh=.5)))]


def heil(kaputt=False):
    st, eis = bruchstein(), S.schwarzstahl(rost=.75)
    T = grund(1.50, 5, 190, 26, 1.24)
    loch = (lambda a, z: (abs((a - 316 + 180) % 360 - 180) < 20 + 9 * np.sin(z * 14) and .55 < z < 1.25) or (z > 1.0 and abs((a - 215 + 180) % 360 - 180) < 26 - 40 * (H - z))) if kaputt else None
    w, kern = rundturm(RAD, H, lage=.205, saat=21, fehlt=loch)
    T += gemischt(verzogen(w, boeschung), saat=2) + [(verzogen(kern, boeschung), moertel())]
    # Zwei genietete Eisenbänder halten den Turm zusammen
    for z in (.44, 1.08):
        r = RAD * float(boeschung(np.array([z]))[0]) + .012
        T.append((summe([drehteil([(r + .035, z - .045), (r + .030, z + .045)], 48, deckel=False).verdickt(.03)] + [kugel(.020, 6, 4, (np.cos(a) * (r + .042), np.sin(a) * (r + .042), z)) for a in np.linspace(0, TAU, 30, endpoint=False)]), eis))
    fehlt = (lambda a, z: abs((a - 215 + 180) % 360 - 180) < 24) if kaputt else None
    T += [(kragring(RAD, 24, H + .02, .13, .11, .24), eckstein()), (boden_rund(RAD + .06, H + .06, .08), eckstein())]
    T.append((summe([rundmauer(RAD + .14, .20, .20, .30, .21, 23, H + .04, 0., fehlt), zinnen_rund(RAD + .14, H + .22, 9, .42, .25, .21, 2, (5,) if kaputt else ()).gedreht('z', 20)]), st))
    T.append((bretter(1.36, 1.36, H + .075, .17, .04, 3), altholz(1)))
    T += portal(.44, .62, -1.13, .11, .14)
    T += wappentuch((0, -RAD - .17, H + .20), .62, .78, risse=.5 if kaputt else .08, saat=2, bild=.85)
    for i, a in enumerate((-60, -33, 33, 60)):
        if not (kaputt and a == 33): T += haengeschild(a, (3, -4, 2, 24 if kaputt else -3)[i])
    # Vorräte stehen dort, wo die Bedienung beim Schwenken nicht hintritt
    T += schanzkorb((-.80, .66, H + .06), .20, .42, 1) + faesser([(.70, .74, H + .06), (.52, .90, H + .06)], .95) + [kugelstapel((-.10, 1.0, H + .06), .060, 3)]
    T.append(ueberwurf(.60, 1.02, H + .45, .50, .10, .34, .23, -33, 3))
    return T + lastkran((1.02, .12, H + .04)) + wandfackel((-.40, -1.17, .48), 1.05, 1) + wandfackel((.40, -1.17, .48), 1.05, 2)


def schaden():
    st = bruchstein()
    T = geschwaerzt(heil(True), [(.70, -.85, .95), (-.80, -.62, 1.4), (.6, .75, 1.6)], .42)
    T += [(quaderschutt(.45, 14, 8, .16, (.30, .2, .17)).verschoben(1.0, -1.0, 0), st), (quaderschutt(.35, 8, 9, .10, (.30, .2, .17)).verschoben(-1.05, -.95, 0), st), (steine((.95, -1.15), .5, 14, (.04, .10), 4, .05), st)]
    T += liegt(setzschild(.64), (.30, -1.42, .10), 24, 82)
    return T + [flamme((.74, -.86, .72), 1.2, 7), flamme((.60, .74, 1.78), 1.2, 9)]


def truemmer():
    st = bruchstein(.16)
    T = grund(1.55, 5, 150, 34, 1.3)
    hoch = lambda a: .42 + .22 * np.sin(np.radians(a * 2 + 60)) + .12 * np.sin(np.radians(a * 5))
    w, _ = rundturm(RAD, .9, lage=.205, saat=21, fehlt=lambda a, z: z > hoch(a))
    T += gemischt(verzogen(w, boeschung), saat=2, moos=.16) + gemischt(quaderschutt(.92, 46, 6, .42, (.37, .25, .20)), saat=3, moos=.16) + [(steine((0, 0), 1.15, 55, (.04, .13), 7, .32), st), (steine((.2, -1.25), .55, 20, (.04, .11), 9, .03), st)]
    T += [(balkenschutt(.8, 8, 5, .10, (.6, 1.2), .50), verbrannt()), (balkenschutt(1., 4, 8, .09, (.5, .9), .34), altholz())]
    lauf, seele = rohrlauf(1.45, .15)
    lage = lambda n: n.gedreht('x', -12).gedreht('z', -48).verschoben(.12, -.42, .62)
    T += [(lage(lauf), S.bronze(rost=.35)), (lage(seele), finster())]
    T += liegt(wappentuch((0, 0, 0), .60, .70, risse=.45, saat=5), (-.55, -.30, .66), 24, 66)
    T += liegt(setzschild(.62), (.98, -.98, .22), -50, 68)
    return geschwaerzt(T + [flamme((.45, .35, .52), 1.1, 3)], [(.4, .3, .5), (-.4, .1, .45)], .42)


def besatzung():
    """Bronzekanone, links hinter dem Bodenstück der Geschützmeister mit dem Luntenstock."""
    rohr_ = geschuetz(2.10, .230, S.bronze(farbe='#96693a', dunkel='#432c17', rost=.22), (), .82, 2., .30, .62)
    m = kanonier('meister', 1.85)
    gib(m, 'R', luntenstock(), 1.15)
    platz = (-.52, 1.08)
    m0, m1, m2 = meister_haltungen(m, platz, (0, .69, 1.10))
    fig = Verbund((rohr_, None, None, None), (m, None, None, (*platz, 0)))
    meister = A.folge((0, m1), (.25, m2), (.6, m2), (1, m0))
    return fig, {'idle': (1, lambda t: Gruppe({}, m0)), 'windup': (1, lambda t: Gruppe({}, m1)), 'strike': (4, lambda t: Gruppe(ruecklauf(t), meister(t)))}


def bau():
    fig, anims = besatzung()
    return Bauwerk(lambda z: {'heil': heil, 'schaden': schaden, 'truemmer': truemmer}[z](), 3.0, Oben(fig, anims, (0, 0, H + .10), .70),
                   feuer=[(.74, -.90, .95), (.60, .70, 2.0)], licht=[(-.40, -1.25, .78, .42), (.40, -1.25, .78, .42)])
