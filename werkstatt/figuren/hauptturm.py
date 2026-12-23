"""Bergfried: uralter Vierecksturm mit vier runden Ecktürmen über geböschtem Sockel, Torvorbau mit Fallgatter,
Schieferhelm, Feuerkörben und großem Banner; oben steht eine eisenbereifte Turmkanone mit zwei Mann Bedienung."""
from figuren.teile_tuerme import *

HX, ECK, R_ECK = 1.05, 1.06, .47       # halbe Breite des Kerns, Mitte und Halbmesser der Ecktürme
PLATT = 2.55                           # Höhe der Geschützplattform
TUERME = {'vl': (-ECK, -ECK, 2.86), 'vr': (ECK, -ECK, 2.86), 'hl': (-ECK, ECK, 3.42), 'hr': (ECK, ECK, 3.02)}
FEHLT = {'vr': (4,), 'hr': (2,)}        # längst herausgebrochene Zinnen


def boeschung(z): return 1 + .115 * np.clip(1 - z / .80, 0, 1) ** 1.3


def eckturm(name, kaputt=False):
    """Runder Eckturm mit vorkragender Krone; hinten links trägt er einen Schieferhelm, hinten rechts die Fahne, vorn brennen Feuerkörbe."""
    x, y, h = TUERME[name]
    saat = sum(map(ord, name))
    st = bruchstein()
    bruch = kaputt and name == 'vr'
    ab = (lambda a, z: z > 2.02 + .42 * np.sin(np.radians(a * 1.5 + 30)) + .16 * np.sin(np.radians(a * 5)))
    w, kern = rundturm(R_ECK, h, saat=saat, fehlt=ab if bruch else None)
    if bruch: kern = drehteil([(R_ECK - .045, z) for z in np.linspace(0, 1.72, 12)] + [(R_ECK - .10, 1.80)], 30)
    T = gemischt(verzogen(w.verschoben(x, y, 0), boeschung), saat=saat) + [(verzogen(kern.verschoben(x, y, 0), boeschung), moertel())]
    if bruch: return T + [(steine((x, y), .34, 16, (.06, .14), 5, .16).verschoben(0, 0, 1.74), st)]
    T.append((summe([kragring(R_ECK, 13, h + .02, .13, .10, .26, .5), rundkrone(R_ECK + .13, h, .20, .25, 8, saat, weg=FEHLT.get(name, ()), versatz=22.5, breit=.27)]).verschoben(x, y, 0), st))
    T.append((boden_rund(R_ECK + .05, h + .04, .06).verschoben(x, y, 0), moertel()))
    T += scharte((x, y - R_ECK - .005, h - .62), 0, .40) + scharte((x, y - R_ECK - .005, 1.02), 0, .40)
    if name == 'hl':
        fenster = [scharte((x + np.sin(np.radians(a)) * (R_ECK - .03), y - np.cos(np.radians(a)) * (R_ECK - .03), h + .22), a, .22, .10, False)[0] for a in (-52, 0, 52)]
        T += [(rundmauer(R_ECK - .02, .42, .14, .24, .16, 9, h).verschoben(x, y, 0), st)] + fenster
        T += kegeldach((x, y, h + .38), R_ECK + .17, .80, 3, (lambda u, v: (.55 < u < .86 and v < .62) or (abs(u - .30) < .05 and v > .3)) if kaputt else None)
    elif name == 'hr': T += fahnenmast((x, y, h), 1.42, .92, .50, kaputt)
    else: T += feuerkorb((x, y, h + .34), 1.25, saat)
    return T


def fahnenmast(ort, h, b, l, zerrissen=False):
    """Mast mit schwerer, ausgefranster Fahne im Wind."""
    x, y, z = ort
    rg = np.random.default_rng(4)
    ende = 1 - (.45 if zerrissen else .16) * rg.uniform(.2, 1, 11)
    P = np.array([[(t * e * b + .03, np.sin(t * 6.5 + s) * .07 * (.25 + t), h - .10 - l * s - .16 * t * t - .03 * np.sin(t * 5)) for t in np.linspace(0, 1, 18)] for s, e in zip(np.linspace(0, 1, 11), ende)])
    return [(zylinder((0, 0, 0), (0, 0, h), .032, .022, 8).verschoben(x, y, z), eiche()), (drehteil([(.028, 0), (.040, .02), (.0, .16)], 8, deckel=False).verschoben(x, y, z + h), S.schwarzstahl()), (gitter(P).verdickt(.014).verschoben(x, y, z), S.tuch(team='haupt'))]


def torvorbau():
    """Vorspringendes Torhaus mit Pultdach aus Steinplatten, Freitreppe, Fackeln und Ketten."""
    vorn = -1.40
    w, q, _ = viereck(.56, .30, 1.18, lage=.20, block=.30, saat=31, tor=(.70, .92), ecke=(.26, .17))
    versatz = lambda n: n.verschoben(0, vorn + .30, 0)
    T = gemischt(versatz(w), saat=5) + [(versatz(q), eckstein()), (versatz(kasten(1.06, .40, 1.14, 0, (0, .07, .57))), moertel())]
    T += portal(.62, .90, vorn + .06, .13, .20, gitter_=.62)
    T.append((summe([kasten(1.26 / 5 * .97, .60, .07, .014).gedreht('x', 24).verschoben((i - 2) * 1.26 / 5, vorn + .24, 1.28) for i in range(5)]), eckstein(.14)))
    T.append((summe([kasten(.98 - .02 * i, .24, .085, .018).verschoben(0, vorn - .06 - .17 * i, .14 - .055 * i) for i in range(3)]), eckstein(.10)))
    T += wandfackel((-.47, vorn - .02, .62), 1.15, 1) + wandfackel((.47, vorn - .02, .62), 1.15, 2)
    return T


def heil(kaputt=False):
    st, eck, eis = bruchstein(), eckstein(), S.schwarzstahl(rost=.7)
    T = grund(1.92, 2, 260, 34, 1.66)
    loch = (lambda s, x, z: s == 0 and ((x - .50) / .30) ** 2 + ((z - 2.0) / .42) ** 2 < 1 + .5 * np.sin(x * 23 + z * 17)) if kaputt else None
    w, _, kern = viereck(HX, HX, PLATT, saat=11, fehlt=loch)         # die Ecken stecken in den Türmen
    if kaputt: kern = kern.verformt(lambda v: np.c_[v[:, 0], np.where((v[:, 1] < 0) & (v[:, 2] > 1.45), v[:, 1] + .30, v[:, 1]), v[:, 2]])      # hinter der Bresche klafft ein Hohlraum
    T += gemischt(verzogen(w, boeschung), saat=1) + [(verzogen(kern, boeschung), moertel())]
    for name in TUERME: T += eckturm(name, kaputt)
    # Efeu frisst sich am linken Turm hinauf, ein Ausläufer am rechten
    for (x, y, _), von, bis, hoch, dicht in ((TUERME['vl'], -86, 10, 2.75, 1500), (TUERME['vr'], 30, 88, 1.35, 520)): T += [(verzogen(n, boeschung), s) for n, s in efeu((x, y, 0), R_ECK, von, bis, hoch, 6, dicht)]
    # Auskragung, Plattform, Brüstung zwischen den Ecktürmen
    a, z = HX + .24, PLATT
    T.append((summe([kragsteine((-.62, -HX), (.62, -HX), 6, z, .24).verschoben(0, 0, 0), kragsteine((.62, HX), (-.62, HX), 6, z, .24), kragsteine((HX, -.62), (HX, .62), 6, z, .24), kragsteine((-HX, .62), (-HX, -.62), 6, z, .24)]), eck))
    T.append((kasten(2 * a - .1, 2 * a - .1, .10, .02, (0, 0, z + .02)), eck))
    brust, zi = [], []
    for s in range(4):
        fehlt = (lambda t, zz: t > .62 + .1 * np.sin(zz * 40)) if kaputt and s == 0 else None
        brust.append(mauer((-.78, -a + .10), (.78, -a + .10), .22, .22, .32, .20, 50 + s, z + .06, fehlt).gedreht('z', 90 * s))
        zi.append(zinnen((-.66, -a + .10), (.66, -a + .10), z + .27, .27, .27, .20, s, (2, 3) if kaputt and s == 0 else ()).gedreht('z', 90 * s))
    T.append((summe(brust + zi), st))
    T.append((bretter(2 * a - .4, 2 * a - .4, z + .09, .17, .04, 3), altholz(1)))
    T += [(drehteil([(.84, 0), (.84, .13), (.78, .15)], 40).verschoben(0, 0, z + .10), altholz(1)), (summe([ring(.845, .022, 48, 6, 1.6).verschoben(0, 0, z + .19), ring(.30, .018, 30, 6).verschoben(0, 0, z + .255)]), eis)]
    # Maueranker, Gesims
    T.append((summe([kasten(2 * HX + .02, .10, .09, .015).verschoben(0, -HX - .03, 1.52)]), eck))
    T.append((summe([kasten(.045, .03, .40, .006).gedreht('y', g * 45).verschoben(x, -HX - .035, 1.75) for x in (-.50, .50) for g in (1, -1)]), eis))
    T += torvorbau()
    T += wappentuch((0, -a - .03, z + .36), .98, 1.52, risse=.55 if kaputt else .10, saat=3)
    T += [ueberwurf(x, -a + .10, z + .29, .34, .52, .16, .20, 0, i) for i, x in enumerate((-.72, .72)) if not (kaputt and x > 0)]
    T += faesser([(-.80, .95, z + .09)], .9) + [kugelstapel((.72, 1.0, z + .10), .065, 3)]
    return T


def schaden():
    T = geschwaerzt(heil(True), [(.55, -1.15, 2.1), (1.05, -1.2, 1.9), (-1.06, .75, 3.9), (.35, -1.3, 2.9)], .55)
    st = bruchstein()
    return T + [(quaderschutt(.55, 20, 8, .22, (.32, .2, .18)).verschoben(1.42, -1.55, 0), st), (steine((.75, -1.75), .5, 14, (.05, .13), 4, .05), st), (balkenschutt(.4, 4, 3, .09, (.5, .9), .25).verschoben(1.35, -1.6, .05), verbrannt()), flamme((.62, -1.10, 1.62), 1.3, 7), flamme((-1.30, .72, 3.55), 1.4, 8)]


def truemmer():
    st, eck = bruchstein(.16), eckstein(.12)
    T = grund(2.0, 2, 200, 40, 1.7)
    zacken = lambda s, x, z: z > .52 + .34 * np.sin(x * 2.1 + s * 2.) + .16 * np.sin(x * 9 + s)
    w, q, _ = viereck(HX, HX, 1.2, saat=11, fehlt=zacken)
    T += gemischt(verzogen(w, boeschung), saat=1, moos=.16) + [(verzogen(q, boeschung), eck)]
    for i, (n, (x, y, _)) in enumerate(TUERME.items()):
        hoch = {'vl': .95, 'vr': .40, 'hl': 1.30, 'hr': .70}[n]
        w, _ = rundturm(R_ECK, 1.5, saat=i, fehlt=lambda a, z: z > hoch * (.80 + .32 * np.sin(np.radians(a * 2 + i * 70)) + .12 * np.sin(np.radians(a * 7))))
        T += gemischt(verzogen(w.verschoben(x, y, 0), boeschung), saat=i, moos=.16) + [(steine((x, y), .34, 14, (.07, .15), i, hoch * .55), st)]
    T += [*gemischt(quaderschutt(1.25, 80, 6, .62, (.42, .27, .23)), saat=4, moos=.16), (steine((0, 0), 1.5, 90, (.05, .16), 7, .45), st), (steine((.2, -1.75), .8, 30, (.04, .13), 9, .04), st)]
    T += [(balkenschutt(1.1, 11, 5, .12, (.8, 1.7), .72), verbrannt()), (balkenschutt(1.3, 6, 8, .10, (.6, 1.2), .50), altholz())]
    lauf, seele = rohrlauf(1.5, .16, (.2, .4))
    lage = lambda n: n.gedreht('x', -14).gedreht('z', 38).verschoben(-.25, -.55, .78)
    T += [(lage(lauf), S.schwarzstahl(rost=.6)), (lage(seele), finster())]
    T += liegt(wappentuch((0, 0, 0), .85, 1.1, risse=.5, saat=5), (.45, -.30, 1.02), -16, 62)
    T += [flamme((.75, .2, .72), 1.2, 3), flamme((-.6, .55, .75), 1., 4)]
    return geschwaerzt(T, [(.7, .2, .7), (-.6, .5, .7), (.1, -.6, .6)], .5)


def besatzung():
    """Turmkanone mit Geschützmeister (Luntenstock) links hinter dem Bodenstück und Knecht mit Ansetzer rechts neben der Lafette."""
    rohr_ = geschuetz(2.45, .225, S.schwarzstahl(farbe='#5d5a55', dunkel='#24221f', rost=.45), (.12, .24, .36, .48, .60, .72), .86, 2., .28, .62)
    m, k = kanonier('meister', 1.85), kanonier('knecht', 1.80)
    gib(m, 'R', luntenstock(), 1.15)
    gib(k, 'R', ansetzer(), 1.05)
    platz = (-.55, 1.33)
    m0, m1, m2 = meister_haltungen(m, platz, (0, .82, 1.13))
    k0 = Haltung().rumpf(3, dreh=-6).kopf(3, dreh=14).dreh('huefte', 'z', -62).bein('L', vor=-6, knie=8, seit=9).bein('R', vor=8, knie=10, seit=9)
    haltung_an(k, k0, 'R', (-.16, -.36, 1.08), (.10, .05, 1)).mitgreifen('L', .30).faust('R').faust('L')
    k2 = Haltung().rumpf(14, dreh=20).kopf(20, dreh=30).dreh('huefte', 'z', -30).bein('L', vor=-16, knie=24, seit=14).bein('R', vor=18, knie=28, seit=12)
    haltung_an(k, k2, 'R', (.10, -.36, .98), (.18, .05, 1)).arm('L', vor=108, seit=20, beuge=110).faust('R').faust('L', .5)
    fig = Verbund((rohr_, None, None, None), (m, None, None, (*platz, 0)), (k, None, None, (1.30, .52, 0)))
    meister, knecht = A.folge((0, m1), (.25, m2), (.6, m2), (1, m0)), A.folge((0, k0), (.25, k2), (.6, k2), (1, k0))
    return fig, {'idle': (1, lambda t: Gruppe({}, m0, k0)), 'windup': (1, lambda t: Gruppe({}, m1, k0)), 'strike': (4, lambda t: Gruppe(ruecklauf(t), meister(t), knecht(t)))}


def bau():
    fig, anims = besatzung()
    return Bauwerk(lambda z: {'heil': heil, 'schaden': schaden, 'truemmer': truemmer}[z](), 4.3, Oben(fig, anims, (0, 0, PLATT + .25), .66),
                   feuer=[(.62, -1.10, 1.9), (-1.2, .8, 3.9), (.95, -.9, 2.5)], licht=[(-ECK, -ECK, 3.42, .9), (ECK, -ECK, 3.42, .9), (-.47, -1.5, .95, .45), (.47, -1.5, .95, .45)])
