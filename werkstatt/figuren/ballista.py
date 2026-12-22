"""Schnellfeuergeschütz: kleine Repetierballiste mit Torsionsbündeln, Bolzenkasten und Kurbelrad auf einem Dreibein;
Schutzschilde in Teamfarbe, ringsum aufgeworfene Erde, Bolzenkiste und ein niedriger Verhau."""
from figuren.teile_tuerme import *

SITZ = .60
SPAN = .46             # Länge eines Wurfarms
BUEND = (.165, -.36)   # Ort der Torsionsbündel


def dreibein(hoch=SITZ, gebrochen=False):
    """Drei gespreizte Rundhölzer, Kopfstück und Ketten dazwischen."""
    w = np.radians((90, 210, 330))
    if gebrochen: w = w[:2]
    fuss = [np.array([np.cos(a) * .52, np.sin(a) * .52, 0]) for a in w]
    holz = summe([stamm(p, (p[0] * .10, p[1] * .10, hoch - .06), .050, 0, i) for i, p in enumerate(fuss)] + [zylinder((0, 0, hoch - .22), (0, 0, hoch - .03), .085, .075, 12, .015)])
    eisen = summe([ring(.092, .016, 20, 6, 1.5).verschoben(0, 0, z) for z in (hoch - .19, hoch - .06)] + [ring(.056, .012, 14, 6, 1.6).matrix(ausrichten((0, 0, 1), -p + (0, 0, hoch)), p * .92 + (0, 0, hoch * .08)) for p in fuss] + [zylinder(p * 1.0 + (0, 0, .05), p * 1.06 + (0, 0, -.06), .035, .004, 7) for p in fuss])
    return [(holz, eiche()), (eisen, S.schwarzstahl(rost=.7))]


def wall(kaputt=False):
    """Niedriger Halbkreis aus Erdsäcken und angespitzten Pfählen vor dem Geschütz."""
    rg = np.random.default_rng(5)
    T = []
    for lage, (n, r) in enumerate(((9, .74), (7, .73))):
        for i in range(n):
            if kaputt and i in (5, 6) and lage: continue
            a = np.radians(-90 + (i - (n - 1) / 2) * 21.5)
            s = kugel((.150, .092, .062), 14, 8).verformt(lambda v: v * (1, 1, 1) - (0, 0, .4) * (np.maximum(-v[:, 2:], 0))).genarbt(.012, 14., i + 9 * lage)
            T.append(s.gedreht('z', rg.normal() * 6).verschoben(0, -r, .055 + .095 * lage).gedreht('z', np.degrees(a) + 90))
    pfaehle = summe([stamm((np.sin(a) * .70, -np.cos(a) * .70, .02), (np.sin(a) * 1.02, -np.cos(a) * 1.02, .36), .030, .10, i) for i, a in enumerate(np.radians((-78, -62, 62, 78)))])
    return [(summe(T), S.tuch('#7d6f55', '#3f3628', dreck=.8)), (pfaehle, eiche())]


def bolzenkiste(ort, winkel=0):
    """Offene Kiste, aus der die Bolzen ragen."""
    x, y, z = ort
    holz = summe([kasten(.34, .025, .15, .005).verschoben(0, s * .095, .075) for s in (1, -1)] + [kasten(.025, .20, .15, .005).verschoben(s * .165, 0, .075) for s in (1, -1)] + [kasten(.34, .20, .02).verschoben(0, 0, .015)])
    rg = np.random.default_rng(2)
    b = summe([zylinder((-.13, 0, 0), (.20, 0, 0), .010, None, 6).gedreht('y', rg.uniform(-16, -4)).verschoben(0, q, .12 + .02 * rg.uniform()) for q in np.linspace(-.07, .07, 7)])
    return [(n.gedreht('z', winkel).verschoben(x, y, z), s) for n, s in ((holz, altholz(0)), (b, S.holz('#8a7050')))]


def heil(kaputt=False):
    T = grund(1.02, 13, 90, 22, .74)
    T += dreibein() + wall(kaputt) + bolzenkiste((-.62, .34, .03), 28)
    T += liegt([(n, s) for n, s in setzschild(.52)], (.70, .22, .24), 62, 24)
    return T


def schaden():
    return geschwaerzt(heil(True), [(.45, -.65, .15), (-.6, .35, .1)], .30) + [(balkenschutt(.5, 5, 3, .045, (.25, .45), .06).verschoben(.35, -.75, .02), verbrannt()), flamme((.42, -.70, .10), .8, 7)]


def truemmer():
    T = grund(1.02, 13, 80, 26, .70) + wall(True)
    T += [(n.gedreht('x', 58).gedreht('z', 30).verschoben(.10, .30, .06), s) for n, s in dreibein(gebrochen=True)]
    kipp = lambda n: n.gedreht('y', 64).gedreht('z', -28).verschoben(-.10, -.12, .17)
    T += [(kipp(n), s) for name, n, s, *g in teile() if name in ('schaft', 'rahmen', 'eisen', 'buendel')]
    arm, _ = wurfarm()
    T += [(arm.gedreht('z', a).verschoben(x, y, .06), eiche(0)) for x, y, a in ((.30, -.42, 25), (-.72, .10, -50))]
    T += [(schutzschild(1).gedreht('x', 74).gedreht('z', 40).verschoben(.42, -.10, .12), S.teammetall()), (steine((0, 0), .8, 26, (.03, .08), 4, .05), bruchstein()), (balkenschutt(.6, 9, 5, .05, (.2, .5), .14), verbrannt())]
    return geschwaerzt(T, [(0, -.1, .15)], .30)


# ------------------------------------------------------------ Drehbares Oberteil (Ursprung auf dem Dreibein, Schussrichtung -y)
def wurfarm():
    """Arm vom Bündel nach außen (+x), Spitze bei SPAN → (Holz, Beschlag)."""
    x = np.linspace(-.05, SPAN, 9)
    return rohr(np.stack([x, 0 * x, 0 * x], 1), [.030, .034, .024, .017], 8), summe([ring(r, .007, 12, 5, 1.8).gedreht('y', 90).verschoben(q, 0, 0) for q, r in ((.10, .034), (.24, .028), (SPAN - .03, .021))])


def schutzschild(g):
    """Gewölbter Blechschild, links (g = 1) oder rechts vor den Wurfarmen."""
    u, v = np.linspace(0, 1, 11), np.linspace(0, 1, 9)
    P = np.array([[(g * (.075 + .37 * a), -.50 + .16 * a ** 2.2, -.13 + (.40 - .10 * a ** 2) * b + .03 * np.sin(b * 3)) for b in v] for a in u])
    return gitter(P if g > 0 else P[::-1]).verdickt(.018)


def teile():
    """Alles, was sich mit dem Ziel dreht; Gruppen: fest, armL, armR, sehneL, sehneR, kurbel, bolzen."""
    hz, eis, blank = eiche(1), S.schwarzstahl(rost=.6), S.eisen(rost=.5)
    x0, y0 = BUEND
    schaft = summe([kasten(.10, 1.02, .085, .012).verschoben(0, .06, 0), kasten(.055, 1.00, .035, .006).verschoben(0, .04, .055), kasten(.13, .22, .07, .015).verschoben(0, .02, -.06), rohr([(-.16, .60, -.02), (0, .57, -.01), (.16, .60, -.02)], .020, 7, 10)])
    rahmen = summe([kasten(.50, .12, .045, .010).verschoben(0, y0, z) for z in (-.135, .135)] + [kasten(.045, .11, .25, .008).verschoben(g * (x0 + s * .075), y0, 0) for g in (1, -1) for s in (1, -1)])
    buendel = summe([rohr([(g * x0 + .026 * np.cos(a + t * 3.4), y0 + .026 * np.sin(a + t * 3.4), -.15 + .30 * t) for t in np.linspace(0, 1, 12)], .015, 6) for g in (1, -1) for a in np.linspace(0, TAU, 5, endpoint=False)])
    eisen = summe([zylinder((g * x0, y0, z), (g * x0, y0, z + s * .035), .058, .050, 12, .006) for g in (1, -1) for z, s in ((.155, 1), (-.155, -1))] + [kasten(.115, .035, .10, .006).verschoben(0, q, 0) for q in (-.30, .10, .44)] + [zylinder((0, 0, -.14), (0, 0, -.06), .055, .075, 14)])
    kasten_ = summe([kasten(.020, .34, .24, .005).verschoben(g * .055, .06, .20) for g in (1, -1)] + [kasten(.12, .022, .24, .005).verschoben(0, q, .20) for q in (-.11, .23)] + [kasten(.14, .38, .025, .006).gedreht('x', -7).verschoben(0, .06, .335)])
    beschlag = summe([kasten(.135, .032, .25, .005).verschoben(0, q, .20) for q in (-.04, .16)])
    kurbel = summe([ring(.115, .014, 26, 7).gedreht('y', 90)] + [zylinder((0, 0, 0), (0, 0, .115), .010, None, 6).gedreht('x', a) for a in range(0, 360, 60)] + [zylinder((-.05, 0, 0), (.02, 0, 0), .026, None, 10), zylinder((.0, 0, .115), (.09, 0, .115), .014, None, 8)])
    arm, ringe = wurfarm()
    T = [('schaft', schaft, hz), ('rahmen', rahmen, hz), ('buendel', buendel, S.tuch('#9a8a66', '#52462f')), ('eisen', eisen + beschlag, eis), ('kasten', kasten_, altholz(1)), ('kurbel', kurbel, eis, 'kurbel')]
    T += [('schild' + q, schutzschild(g), S.teammetall()) for q, g in (('L', 1), ('R', -1))]
    T.append(('wimpel', gitter(np.array([[(-.075 + .15 * a, .28 + .30 * b, .345 - .10 * b * b - .012 * np.sin(b * 9 + a * 4)) for b in np.linspace(0, 1, 9)] for a in np.linspace(0, 1, 5)])).verdickt(.010) + kasten(.15, .40, .012, .004).gedreht('x', -7).verschoben(0, .07, .355), S.tuch(team='haupt')))
    T.append(('schildband', summe([rohr([(g * .10, -.525, .02), (g * .26, -.50, .03), (g * .43, -.385, .03)], .013, 6, 10) for g in (1, -1)] + [kugel(.030, 9, 6, (g * .26, -.505, .03)) for g in (1, -1)]), blank))
    for q, g in (('L', 1), ('R', -1)): T += [('arm' + q, arm if g > 0 else arm.gespiegelt(), hz, 'arm' + q), ('armring' + q, ringe if g > 0 else ringe.gespiegelt(), eis, 'arm' + q), ('sehne' + q, rohr([(t, 0, 0) for t in np.linspace(0, 1, 5)], .009, 6), S.tuch('#b8ab8c', '#7a6c50'), 'sehne' + q)]
    spitze = klinge(.10, .060, .030, .9, 5, verjuengung=1.).gedreht('x', 90).verschoben(0, -.60, 0)
    fluegel = summe([umriss([(.0, 0), (.040, .02), (.040, .10), (.0, .13)], .006).gedreht('y', a).gedreht('x', 0) for a in ()] + [kasten(.075, .12, .006).verschoben(0, .05, 0), kasten(.006, .12, .060).verschoben(0, .05, .015)])
    return T + [('bolzen', zylinder((0, -.61, 0), (0, .10, 0), .015, None, 8), S.holz('#8a7050'), 'bolzen'), ('bolzenspitze', spitze, S.eisen(), 'bolzen'), ('bolzenfluegel', fluegel, S.leder('#6a4a30'), 'bolzen')]


def bewegung(g, h):
    """h: spann 0..1 (Sehne), kurbel (Grad), bolzen 0/1, ruck (Felder zurück)."""
    spann, ruck = h['spann'], np.array([0, h.get('ruck', 0.), 0])
    x0, y0 = BUEND
    w = 30 + (-52) * (1 - spann)                      # Winkel der Arme: gespannt nach hinten, entspannt nach vorn
    tip = np.array([x0 + SPAN * .96 * np.cos(np.radians(w)), y0 + SPAN * .96 * np.sin(np.radians(w)), 0])
    nuss = np.array([0, y0 + .10 + .36 * spann, .075])
    s = 1 if g.endswith('L') else -1
    if g in ('armL', 'armR'): return rot('z', s * w), np.array([s * x0, y0, 0]) + ruck
    if g in ('sehneL', 'sehneR'):
        a = tip * (s, 1, 1)
        d = nuss - a
        return ausrichten((1, 0, 0), d) @ np.diag([np.linalg.norm(d), 1, 1]), a + ruck
    if g == 'kurbel': return rot('x', h['kurbel']), np.array([.11, .36, -.01]) + ruck
    if g == 'bolzen': return np.eye(3) * max(1e-4, h['bolzen']), np.array([0, .02, .088]) + ruck
    return np.eye(3), ruck


def bau():
    # Feste Teile laufen im Rückstoß mit, deshalb bekommen sie eine eigene Gruppe
    ding = Ding([(n, z, s, *(g or ['wiege'])) for n, z, s, *g in teile()], bewegung)
    ruhe = dict(spann=1., kurbel=0., bolzen=1., ruck=0.)

    def schuss(t):
        if t < .30: return dict(spann=0., kurbel=30., bolzen=0., ruck=.055)
        if t < .55: return dict(spann=.30, kurbel=130., bolzen=0., ruck=.03)
        if t < .80: return dict(spann=.75, kurbel=240., bolzen=0., ruck=.01)
        return dict(spann=1., kurbel=330., bolzen=1., ruck=0.)
    return Bauwerk(lambda z: {'heil': heil, 'schaden': schaden, 'truemmer': truemmer}[z](), 1.25, Oben(ding, {'idle': (1, lambda t: ruhe), 'strike': (4, schuss)}, (0, 0, SITZ + .10), 1.), feuer=[(.42, -.70, .35)])
