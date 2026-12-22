"""Zerbrochener Ballistenwagen: Achse gebrochen, ein Rad zersplittert, der Kasten hängt schief im Dreck – die drehbare Wagenballiste mit ihrem Schützen feuert weiter."""
from figuren.teile_geraet import *

BODEN = .44                                                      # Höhe der Ladefläche
VOR = .19                                                        # so weit liegt die Balliste vor ihrem Drehpunkt
LAGER = .60                                                      # Drehlager der Balliste über der Ladefläche
SPANN = .62                                                      # halbe Bogenweite entspannt


def bogenlinie(zug):
    """Mittellinie des Stahlbogens: x quer, Enden biegen sich beim Spannen nach hinten."""
    u = np.linspace(-1, 1, 21)
    return np.stack([u * (SPANN - .05 * zug), -.42 + (.09 + .16 * zug) * np.abs(u) ** 1.8, 0 * u + LAGER + .02], 1)


def nuss(zug):
    e = bogenlinie(zug)[-1]
    return e[1] + np.sqrt(max(0, (SPANN + .008) ** 2 - e[0] ** 2))


def wagenballiste():
    """Geraet mit h = {zug: 0..1, bolzen: 0/1, stoss: Rückschlag 0..1}; Drehachse im Ursprung, Fuß bei z = 0, Schuss nach -y."""
    eisen = S.eisen('#6d6862', '#332f2b', rost=.85)
    r_bogen = np.interp(np.abs(np.linspace(-1, 1, 21)), [0, 1], [.040, .020])
    ruck = lambda h: (np.eye(3), (0, .06 * h['stoss'], 0))
    schieb = lambda h: np.array([0, .06 * h['stoss'], 0])
    bogen_netz = lambda h: rohr(bogenlinie(h['zug']) + schieb(h), r_bogen, 8, None, 1.0, auf=(0, 0, 1)).v
    def sehne(h):
        P = bogenlinie(h['zug'])
        y, z = nuss(h['zug']), LAGER + .075
        return rohr(np.array([P[0], (-.03, y, z), (.03, y, z), P[-1]]) + schieb(h), .012, 6).v
    schaft = [kasten(.13, 1.12, .12, .014).verschoben(0, .02, LAGER), kasten(.075, .86, .04, .006).verschoben(0, -.10, LAGER + .065), kasten(.10, .30, .16, .02).gedreht('x', -14).verschoben(0, .52, LAGER - .05)]
    beschlag = [kasten(.15, .06, .14, .005).verschoben(0, y, LAGER) for y in (-.48, -.36, .30)] + [zylinder((-.11, 0, 0), (.11, 0, 0), .035, None, 12, .005).verschoben(0, .10, LAGER - .10)]
    beschlag += [kasten(.022, .20, .20, .004).verschoben(g * .078, .10, LAGER - .10) for g in (1, -1)] + [zylinder((0, 0, 0), (0, 0, LAGER - .10), .060, .048, 14).verschoben(0, VOR, 0), drehteil([(.20, 0), (.20, .03), (.07, .07)], 18).verschoben(0, VOR, 0), kasten(.10, .36, .06, .01).verschoben(0, .12, LAGER - .12)]
    beschlag += [rohr([(0, .60, LAGER - .04), (g * .10, .66, LAGER - .02), (g * .15, .70, LAGER + .04)], .018, 7, 10) for g in (1, -1)] + [wicklung((-.10, -.40, LAGER + .02), (.10, -.40, LAGER + .02), .058, 7, .012)]
    b = speerbolzen(.98, .020)
    lade = lambda h: (np.eye(3), (0, nuss(h['zug']), LAGER + .105) + schieb(h)) if h['bolzen'] else WEG
    st = [(n, s, ruck) for n, s in gezimmert(schaft, ('#6e5033', '#28190e'))] + [(summe(beschlag), eisen, None)]
    n0 = {'zug': 0., 'stoss': 0.}
    st += [(Netz(bogen_netz(n0), rohr(bogenlinie(0), r_bogen, 8, None, 1.0, auf=(0, 0, 1)).f), S.eisen('#83868a', '#3f4043', rost=.5), bogen_netz), (Netz(sehne(n0), rohr(np.zeros((4, 3)) + np.arange(4)[:, None], .012, 6).f), S.tuch('#c0ab82', '#6b5638'), sehne)]
    st += [(n, s, lade) for n, s in zip(b, (S.holz('#8a6c48', '#3a2616', achse=1), S.eisen('#8d8f92', '#45413d', rost=.4), S.tuch('#8f3a2a', '#3a1610')))]
    for g in (1, -1):                                            # zwei Schutzschilde beiderseits des Schafts
        tafel = [(n.gedreht('x', -12).gedreht('z', g * 14).verschoben(g * .235, -.545, LAGER - .10), s, ruck) for _, n, s in R.turmschild(.31, .56)]
        st += tafel
    return Geraet(st)


def schuetze():
    """Schütze an den Griffen der Balliste. → (Figur, Stand, zielen, zurückgestoßen)"""
    fig = knecht('kessel')
    stand = v3(0, .91, 0)
    def an(h, dy):
        for q, g in (('L', 1), ('R', -1)):
            setze(fig, h, q, (v3(g * .15, .70 + dy, LAGER + .04) - stand) / MENSCH, (g * .3, .2, 1), pol=(1, .3, -.7))
        return h.faust('L').faust('R')
    zielen = an(Haltung().rumpf(14, dreh=0).kopf(8).bein('L', vor=30, seit=8, knie=30).bein('R', vor=-14, seit=10, knie=16, ein=-14), 0)
    stoss = an(Haltung(zielen).rumpf(4, dreh=6).kopf(2), .06)
    return fig, stand, zielen, stoss


def zerbrochenes_rad(r=.36, b=.09):
    """Rad, dem ein Drittel des Kranzes und drei Speichen fehlen. → (Holz, Eisen)"""
    holz, eisen = rad(r, b, 10, 3)
    weg_ = lambda n: n.teil(~((np.arctan2(n.v[:, 2], n.v[:, 1]) > .35) & (np.arctan2(n.v[:, 2], n.v[:, 1]) < 2.3) & (np.hypot(n.v[:, 1], n.v[:, 2]) > r * (.42 + .22 * np.sin(np.arctan2(n.v[:, 2], n.v[:, 1]) * 9)))))
    return weg_(holz), weg_(eisen)


def wagen(z):
    """Der Kasten hängt nach links vorn; rechts steht das heile Rad."""
    kaputt = z == 'schaden'
    schief = lambda n: n.gedreht('y', -9).gedreht('x', 3).verschoben(0, 0, BODEN)
    boden_ = [kasten(1.44 / 8 * .94, 1.62, .06, .012).verschoben(-.72 + (i + .5) * .18, .02 * ((i * 7) % 3 - 1), -.03) for i in range(8) if not (kaputt and i in (0, 5, 6))]
    rahmen = [kasten(.11, 2.0, .13, .014).verschoben(g * .52, -.06, -.12) for g in (1, -1)] + [kasten(1.50, .12, .13, .014).verschoben(0, y, -.12) for y in (-.66, .66)]
    wand = []
    for g in (1, -1):
        for j in range(2):
            if not (kaputt and g < 0 and j == 1):
                wand.append(kasten(.045, 1.50, .13, .010).gedreht('x', 1.5 * j).verschoben(g * .74, .03, .10 + .145 * j))
        wand += [kasten(.06, .07, .46, .010).verschoben(g * .78, y, .10) for y in (-.62, 0, .66)]
    wand += [kasten(1.40, .045, .13, .010).verschoben(0, -.80, .10), kasten(.55, .045, .13, .010).gedreht('y', 9).verschoben(-.40, .80, .08)]
    T = [(schief(n), s) for n, s in gezimmert(boden_ + rahmen, ('#5a412b', '#20140b'))] + [(schief(n), s) for n, s in gezimmert(wand, ('#6b4d31', '#27180d'))]
    beschlag = [kasten(.075, .09, .05, .004).verschoben(g * .78, y, z_) for g in (1, -1) for y in (-.62, .0, .66) for z_ in (.02, .27)] + [kasten(.13, .07, .15, .005).verschoben(g * .52, y, -.12) for g in (1, -1) for y in (-.92, .80)]
    beschlag.append(drehteil([(.25, 0), (.25, .015), (.12, .02)], 22))
    T.append((schief(summe(beschlag)), S.eisen(rost=.95)))
    # Plane in Teamfarbe über der rechten und vorderen Bordwand; im Schadenszustand halb verbrannt
    u = np.linspace(0, 1, 26)
    plane = np.array([[(.73 + .07 * np.sin(np.pi * min(1, t * 1.4)) + .015 * np.sin(x * 22 + t * 3), -.70 + 1.30 * x, .33 - (.52 + .10 * np.sin(x * 9)) * max(0, t - .22)) if t > .22 else (.73 - .16 * (.22 - t) / .22, -.70 + 1.30 * x, .33 - .20 * (.22 - t)) for t in np.linspace(0, 1, 12)] for x in u])
    vorn_ = np.array([[(-.62 + 1.16 * x, -.82 - .035 - .018 * np.sin(x * 20 + t * 3), .18 - (.40 + .10 * np.sin(x * 11 + 1)) * t) for t in np.linspace(0, 1, 10)] for x in u])
    if kaputt:
        plane, vorn_ = plane[11:], vorn_[:14]
        plane[0] += np.random.default_rng(2).normal(size=(12, 3)) * (.01, .05, .01)
        vorn_[-1] += np.random.default_rng(3).normal(size=(10, 3)) * (.05, .01, .01)
    T.append((schief(gitter(plane).verdickt(.012)), S.tuch(team='haupt')))
    T.append((schief(gitter(vorn_).verdickt(.012)), S.tuch(team='haupt')))
    # gebrochene Achse, stehendes und zersplittertes Rad, geknickte Deichsel
    T.append((balken((.95, .05, .36), (-.10, .05, .30), .11), S.holz('#4a3524', '#1b110a', achse=0)))
    T.append((balken((-.18, .04, .22), (-.84, .06, .06), .11), S.holz('#4a3524', '#1b110a', achse=0)))
    h, e = rad(.37, .095, 10)
    T += [(n.gedreht('y', -5).verschoben(.96, .05, .36), s) for n, s in ((h, S.holz('#6b4c30', '#25160c')), (e, S.eisen(rost=.9)))]
    h, e = zerbrochenes_rad()
    T += [(n.gedreht('y', 66).gedreht('z', 24).verschoben(-1.02, -.18, .17), s) for n, s in ((h, S.holz('#6b4c30', '#25160c')), (e, S.eisen(rost=.9)))]
    T.append((summe([stamm((g * .30, -.86, .28), (g * .24, -1.34, .06), .040, 0, g + 2, 8) for g in (1, -1)]) + stamm((.24, -1.30, .05), (.02, -1.62, .05), .038, .10, 4, 8), S.holz('#6b4e32', '#28190e', achse=1)))
    return T


def stellung(z):
    """Das Wagenwrack mit verstreuten Bolzen und Splittern."""
    T = [(dreck(1.36, 14, .05), ERDE())]
    b = speerbolzen(.98, .020)
    bolzen_stoff = (S.holz('#8a6c48', '#3a2616', achse=1), S.eisen(rost=.6), S.tuch('#8f3a2a', '#3a1610'))
    if z == 'truemmer':
        T += bruchholz(.85, 24, 17, .24, (.35, 1.2), (.07, .11), .5)
        for f, y, w, o in ((rad(.37, .095, 10), 80, 20, (.62, .30, .20)), (zerbrochenes_rad(), 76, 140, (-.66, -.40, .17))):
            T += [(n.gedreht('y', y).gedreht('z', w).verschoben(*o), s) for n, s in zip(f, (S.holz('#6b4c30', '#25160c'), S.eisen(rost=.9)))]
        P = bogenlinie(.3) - (0, 0, LAGER)
        T.append((rohr(P, .034, 8).gedreht('x', 20).gedreht('z', 35).verschoben(.15, -.30, .36), S.eisen('#83868a', '#3f4043', rost=.7)))
        for x, y, w in ((-.30, .72, 80), (.75, -.55, 20)):
            T += [(n.gedreht('x', 6).gedreht('z', w).verschoben(x, y, .12), s) for n, s in zip(b, bolzen_stoff)]
        return T + lappen((-.12, .10, .36), .75, .62, 30, 11, .18)
    T += wagen(z)
    T.append((summe([kasten(.05 * k, .30 * k, .03, .006).gedreht('x', 6).gedreht('z', w).verschoben(x, y, .07) for x, y, w, k in ((-.62, -.98, 30, 1.2), (-1.12, .34, 75, 1.0), (-.80, .62, 110, 1.3), (.62, -1.10, 60, .9), (-1.22, -.60, 15, .8))]), S.holz('#6b4d31', '#27180d', achse=1)))
    for i, (x, y, w) in enumerate(((-.52, -1.14, 62), (-.95, .82, 120), (-.70, -1.02, 84))):
        T += [(n.gedreht('x', 4).gedreht('z', w).verschoben(x, y, .09 + .02 * i), s) for n, s in zip(b, bolzen_stoff)]
    if z == 'schaden':
        T += [brandfleck((-.48, -.74), .42, 8)] + versetzt(bruchholz(.45, 9, 14, .07, (.25, .6), (.05, .09)), (-.55, -.85, 0))
        verkohlt = [kasten(.165, .30 + .16 * (i % 3), .068, .012).gedreht('y', -9).verschoben(-.45 + .18 * i, -.62 + .03 * i, BODEN - .067 + .028 * i) for i in (0, 1, 2, 3, 6)]
        verkohlt += [kasten(.13, .60, .05, .01).gedreht('y', 24).gedreht('z', 18).verschoben(.30, .28, BODEN - .05), kasten(1.02, .055, .15, .012).verschoben(.24, -.81, BODEN + .10)]
        T.append((summe(verkohlt), S.holz(*KOHLE, achse=1, alt=.1)))
    return T


def bau():
    fig, stand, zielen, stoss = schuetze()
    k = wagenballiste()

    def schuss(t):
        r = np.interp(t, [0, .12, .4, 1], [.4, 1, .5, 0])
        return [None, {'zug': np.interp(t, [0, .08, .5, 1], [.4, 0, .1, .6]), 'bolzen': 0, 'stoss': r}, misch(zielen, stoss, r)]

    voll = {'zug': 1., 'bolzen': 1, 'stoss': 0.}
    top = Mannschaft((Geraet([schatten(.50, .62, (0, .0), .02)]), 1, 0, (0, 0, 0)), (k, 1, 0, (0, -VOR, 0)), (fig, MENSCH, 0, stand - (0, VOR, 0)))
    anims = {'idle': (1, lambda t: [None, voll, zielen]), 'windup': (1, lambda t: [None, {**voll, 'zug': .75}, zielen]), 'strike': (4, schuss)}
    return Bauwerk(stellung, 1.7, Oben(top, anims, (0, 0, BODEN), 1.), feuer=[(-.6, -.6, .3), (.3, .4, .5)])
