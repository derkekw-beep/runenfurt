"""Ballistenwagen: zweirädriger Karren mit drehbarer Balliste, Blenden und Plane in Teamfarbe; ein Geschützknecht mit Eisenhut schiebt ihn an zwei Holmen und richtet das Geschütz von hinten. Dieselbe Waffe wie auf dem Wrack (armbrustwagen_w)."""
from figuren.teile_i import *
from figuren.teile_geraet import Geraet, MENSCH, gezimmert, rad, knecht, speerbolzen, seil
from figuren.armbrustwagen_w import wagenballiste, LAGER

K = 1.44                                                    # Meter je Feld: die Teile des Wracks sind in Feldern gebaut
BETT, FUSS, RAD = .37, .17, .345                            # Ladefläche, Fuß der Balliste, Radhalbmesser (Felder)
ACHSE = v3(0, .02, RAD)
HOLM = v3(.23, 1.02, .640)                                  # Griffende der Schubholme
STAND = v3(0, 1.36, 0)
MITTE = v3(0, -.30, 0)                                      # rückt das Gespann über den Drehpunkt


def karren():
    """Kasten, Achse, Holme, Räder (h['roll'] in Grad, h['ab']: 0..1 das rechte Rad bricht weg)."""
    holz = [kasten(.80 / 5 * .95, 1.04, .05, .010).verschoben(-.40 + (i + .5) * .16, .02 + .015 * ((i * 3) % 4 - 1.5), BETT) for i in range(5)]
    holz += [kasten(.085, 1.18, .10, .012).verschoben(g * .30, .02, BETT - .075) for g in (1, -1)] + [kasten(.86, .10, .10, .012).verschoben(0, y, BETT - .075) for y in (-.40, .46)]
    holz += [kasten(.36, .40, .24, .014).verschoben(0, .19, BETT - .14)]                                                  # Drehbock unter dem Geschütz
    wand = [kasten(.040, 1.00, .115, .010).gedreht('x', 1.2 * j - .5).verschoben(g * .415, .02, BETT + .085 + .125 * j) for g in (1, -1) for j in range(2)]
    wand += [kasten(.050, .060, .31, .010).verschoben(g * .447, y, BETT + .10) for g in (1, -1) for y in (-.38, .02, .44)] + [kasten(.80, .040, .115, .010).verschoben(0, -.49, BETT + .085)]
    holme = summe(rohr([(g * .30, .20, BETT - .06), (g * .30, .62, BETT - .03), (g * .26, .88, .575), HOLM * (g, 1, 1)], [.040, .036, .030, .026], 9, 20) for g in (1, -1))
    achse = kasten(1.06, .075, .075, .010).verschoben(*(ACHSE + (0, 0, .0)))
    beschlag = summe([kasten(.060, .075, .040, .004).verschoben(g * .45, y, BETT + z) for g in (1, -1) for y in (-.38, .02, .44) for z in (.03, .20)] + [kasten(.13, .11, .13, .008).verschoben(g * .30, .02, RAD + .015) for g in (1, -1)]
                     + [drehteil([(.25, 0), (.25, .016), (.12, .024)], 24).verschoben(0, .19, BETT + .025)] + [ring(.032, .008, 12, 6, 1.6).gedreht('x', 62).verschoben(g * .245, .93, .60) for g in (1, -1)])
    # Köcher mit Ersatzbolzen seitlich am Kasten
    vorrat = [summe(teil.skaliert(.80).gedreht('z', 180 + 3 * i - 6).gedreht('x', -7).verschoben(-.33 + .058 * (i % 3), .34, BETT + .065 + .055 * (i // 3)) for i in range(5)) for teil in speerbolzen(.98, .018)]
    tau = seil([(.44, -.38, BETT + .26), (.48, -.18, BETT + .13), (.48, -.10, BETT + .12), (.46, .02, BETT + .25)], .013)
    # Plane in Teamfarbe über Seitenwänden und Stirnwand
    planen = []
    u = np.linspace(0, 1, 22)
    for g in (1, -1):
        P = np.array([[(g * (.405 + .035 * min(1, t * 5) + .030 * np.sin(np.pi * t) + .012 * np.sin(x * 24 + t * 3 + g)), -.47 + .98 * x, BETT + .275 - (.36 + .06 * np.sin(x * 9 + g)) * max(0, t - .12)) for t in np.linspace(0, 1, 11)] for x in u])
        planen.append(gitter(P[::g]))
    P = np.array([[(-.42 + .84 * x, -.515 - .020 * np.sin(np.pi * t) - .012 * np.sin(x * 20 + 2 * t), BETT + .17 - (.27 + .05 * np.sin(x * 11 + 1)) * t) for t in np.linspace(0, 1, 9)] for x in u])
    planen.append(gitter(P))
    plane = zerfetzt(summe(planen), BETT + .02, 3, .10).verdickt(.011)
    T = gezimmert(holz + [holme], ('#5f452d', '#22160d')) + gezimmert(wand + [achse], ('#6f5135', '#291a0f'))
    T += [(beschlag, S.eisen(rost=.9)), (tau, S.tuch('#8a7a5c', '#3f3322', dreck=.6)), (plane, S.tuch(team='haupt', dreck=.5))]
    T += list(zip(vorrat, (S.holz('#8a6c48', '#3a2616', achse=1), S.eisen(rost=.6), S.tuch('#8f3a2a', '#3a1610'))))
    stuecke = [(n, st) for n, st in T]
    for g in (1, -1):
        def lage(h, g=g):
            b = h['ab'] if g < 0 else 0.
            return rot('y', -78 * b) @ rot('x', h['roll']), ACHSE * (1, 1, 1 - .84 * b) + v3(g * (.50 + .16 * b), -.10 * b, 0) @ np.eye(3)
        for n, st in zip(rad(RAD, .085, 8, g + 2), (S.holz('#6b4c30', '#25160c'), S.eisen(rost=.9))):
            stuecke.append((n, st, lage))
    return Geraet(stuecke)


def bau():
    mann, geschuetz, wagen_ = knecht('kessel'), wagenballiste(), karren()
    k = MENSCH * K
    fig = Gespann(2.19, (wagen_, K), (geschuetz, K), (mann, k))

    def fass(h, orte, stiel, steht):
        """Hände an feste Orte (Felder)."""
        for q, p in zip('LR', orte):
            g = 1 if q == 'L' else -1
            setze(mann, h, q, (np.asarray(p) - steht) / MENSCH, np.asarray(stiel) * (g, 1, 1), pol=(1, .4, -.8))
        return h.faust('L').faust('R')

    def bild(h, art, wagen_h=None, balliste=None, kipp=(0., 0.), schub=0., steht=STAND):
        """Ein Bild: art 'holm' oder 'waffe' – woran die Hände sind."""
        w = {'roll': 0., 'ab': 0., **(wagen_h or {})}
        b = {'zug': .35, 'bolzen': 1, 'stoss': 0., **(balliste or {})}
        M = rot('y', kipp[0]) @ rot('x', kipp[1])
        M, t = geschoben(M, (0, schub, 0), ACHSE * (1, 1, 0) + (.42, 0, 0))
        if art == 'holm':
            fass(h, [M @ (HOLM * (g, 1, 1)) + t for g in (1, -1)], (0, -.94, .10), steht)
        elif art == 'waffe':
            fass(h, [M @ v3(g * .15, .70 + .06 * b['stoss'], FUSS + LAGER + .04) + t for g in (1, -1)], (.3, .2, 1), steht)
        return [(w, M, (t + MITTE) * K), (b, M, (M @ v3(0, 0, FUSS) + t + MITTE) * K), (h, np.eye(3), (steht + MITTE) * K)]
    steht_ = Haltung().rumpf(12).kopf(-4).bein('L', vor=18, seit=8, knie=22).bein('R', vor=-14, seit=10, knie=16, ein=-14)
    schiebt = Haltung().rumpf(22).kopf(-16).bein('L', vor=10, seit=7, knie=14).bein('R', vor=-10, seit=7, knie=14, ein=-10)
    zielt = Haltung().rumpf(26).kopf(-10).bein('L', vor=36, seit=9, knie=40).bein('R', vor=-20, seit=11, knie=20, ein=-16)
    NAH = v3(0, 1.12, 0)

    def ruhe(t):
        return bild(A.stehen(steht_, 1.6)(t), 'holm')
    gang_ = A.gehen(schiebt, 30, 46, vorlage=6, dreh=4, wiegen=2.5, beuge=10)

    def gang(t):
        rumpelt = np.sin(2 * TAU * t)
        return bild(gang_(t), 'holm', {'roll': 135 * t}, None, (.9 * np.sin(TAU * t + .6), 1.1 * rumpelt))

    def spannt(t):
        a = A.weg(t)
        return bild(misch(steht_, zielt, a), 'waffe', None, {'zug': .35 + .65 * a}, steht=STAND * (1 - a) + NAH * a)
    zurueck = Haltung(zielt).rumpf(-16).kopf(6)

    def schuss(t):
        r = np.interp(t, [0, .10, .38, 1], [0, 1, .45, 0])
        b = {'zug': np.interp(t, [0, .07, .5, 1], [1, 0, .1, .8]), 'bolzen': float(t < .05 or t > .85), 'stoss': r}
        return bild(misch(zielt, zurueck, r * .8), 'waffe', {'roll': 7 * r}, b, (0, -2.2 * r), .045 * r, NAH + (0, .03 * r, 0))
    stuerzt = liegt(mann, steht_, 'hinten')

    def tod(t):
        b = A.weg(np.clip(t / .7, 0, 1))
        h = stuerzt(t)
        return bild(h, None, {'roll': 20 * b, 'ab': b}, {'zug': .35 * (1 - b), 'bolzen': 1 - (t > .2), 'stoss': 0.}, (-17 * b, 5 * b), 0., STAND + v3(.0, .16, 0) * b)
    anims = {'idle': (4, ruhe), 'walk': (8, gang), 'windup': (4, spannt), 'strike': (5, schuss), 'die': (6, tod)}
    return Einheit(fig, 1.9, anims, halt='windup', schritt=.527)
