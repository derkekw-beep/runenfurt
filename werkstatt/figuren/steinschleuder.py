"""Kanone: aus Kirchenglocken gegossenes Bronzerohr auf eisenbeschlagener Holzlafette, dahinter der Kanonier mit dem Luntenstock.
Steht auf einer Bohlenbettung zwischen Schanzkörben; Kugelhaufen, Pulverfass und Fahne daneben."""
from figuren.teile_geraet import *

HOCH = .10                                                       # Oberkante der Bettung
ZAPFEN = v3(0, -.02, .60)                                        # Schildzapfen: darum kippt das Rohr
ZUENDLOCH = v3(0, .36, .72)
STAND, BLICK = v3(-.47, .56, 0), 34                              # Platz des Kanoniers


def glockenbronze(): return S.eisen('#836338', '#33301f', rost=.30, rauh=.50)


def rohr_():
    """Geschützrohr mit Glockenzier: Reifen, Schriftband, Kreuz, Delphine als Henkel. Mündung nach +z, Zapfen im Ursprung. → (Bronze, Seele)"""
    p = [(.0, -.62), (.040, -.605), (.056, -.565), (.036, -.52), (.050, -.49), (.150, -.475), (.196, -.44), (.200, -.38), (.176, -.36), (.176, -.20), (.196, -.19), (.196, -.14), (.172, -.125), (.160, .08), (.180, .095), (.180, .14), (.152, .155),
         (.128, .60), (.142, .61), (.142, .65), (.128, .66), (.138, .73), (.186, .81), (.190, .855), (.150, .875), (.100, .875), (.098, .70)]
    n = drehteil(p, 40, deckel=False)
    zier = summe([rohr([(g * .075, .150, -.10), (g * .085, .225, -.07), (g * .080, .235, .02), (g * .070, .158, .06)], [.024, .026, .026, .020], 9, 16) for g in (1, -1)])
    rg = np.random.default_rng(2)
    for i in range(26):                                          # Schriftband der alten Glocke
        for k in range(2):
            zier = zier + kasten(.008, .010, rg.uniform(.022, .052), .002).gedreht('y', rg.uniform(-50, 50) if k else 0).verschoben(0, .176, -.28).gedreht('z', i * 360 / 26)
    zier = zier + kasten(.022, .02, .20, .005).verschoben(0, .146, .36) + kasten(.11, .02, .022, .005).verschoben(0, .146, .41)
    zapfen = zylinder((-.31, 0, 0), (.31, 0, 0), .055, None, 16, .008)
    return n + zier + zapfen, zylinder((0, 0, .60), (0, 0, .874), .097, None, 24) + kasten(.05, .02, .05, .004).verschoben(0, .186, -.40)


def lafette():
    """Zwei gestufte Wangen, Achse, Riegel, Richtkeil, Beschläge. → (Hölzer, Eisen)"""
    umr = [(-.38, .40), (-.12, .27), (.34, .20), (.70, .0), (.83, .0), (.84, .13), (.52, .37), (.34, .43), (.32, .52), (.13, .55), (.10, .615), (-.30, .625), (-.40, .55)]
    wange = umriss(umr, .10, .014).gedreht('z', 90)
    holz = [wange.verschoben(g * .245, 0, 0) for g in (1, -1)]
    holz += [kasten(.74, .13, .13, .014).verschoben(0, -.02, .36), kasten(.42, .10, .14, .012).verschoben(0, -.28, .47), kasten(.42, .12, .10, .012).verschoben(0, .72, .09), kasten(.40, .30, .07, .012).verschoben(0, .36, .40)]
    holz.append(umriss([(-.16, 0), (.16, 0), (.16, .11), (-.16, .03)], .20, .008).gedreht('z', 90).verschoben(0, .38, .435))
    T = []
    for g in (1, -1):
        x = g * .245
        T += [kasten(.125, .05, .012, .003).verschoben(x, y, z) for y, z in ((-.20, .632), (-.02, .636))]
        T.append(rohr([(x, -.10, .625), (x, -.08, .672), (x, -.02, .690), (x, .04, .672), (x, .06, .625)], .024, 7, 14, 2.2, auf=(1, 0, 0)))
        T += [kasten(.012, .05, .20, .003).gedreht('x', w).verschoben(x + g * .054, y, z) for y, z, w in ((-.30, .50, 0), (.22, .37, 8), (.48, .24, 34), (.70, .08, 30))]
        T.append(niete([(x + g * .058, y, z) for y, z in ((-.30, .57), (-.30, .43), (.22, .45), (.22, .29), (.45, .30), (.52, .19), (-.10, .50), (.08, .42))], .016))
        T.append(kasten(.125, .012, .16, .003).gedreht('x', 0).verschoben(x, .838, .07))
    T += [ring(.05, .012, 16, 6).gedreht('y', 90).verschoben(0, .86, .10), kasten(.14, .16, .012, .003).verschoben(0, .44, .545).gedreht('x', 0)]
    return holz, summe(T)


def luntenstock():
    """Gegabelter Stock mit umgewickelter, glimmender Lunte. Griff im Ursprung, Lunte bei z = .62."""
    gabel = summe([rohr([(0, 0, .50), (g * .035, 0, .56), (g * .030, 0, .64)], [.012, .010, .005], 6, 8) for g in (1, -1)])
    lunte = seil([(.03, 0, .62), (-.03, .01, .59), (.02, .015, .50), (-.02, -.015, .38), (.02, -.01, .24)], .013, 30)
    return [('stock', R.stiel(-.66, .52, .017, .012, 9), S.holz('#5d4229', '#2a1a0e')), ('gabel', gabel, S.eisen(rost=.6)), ('lunte', lunte, S.tuch('#8a7a58', '#40341f')), ('glut', stein((.020, .020, .036), 1, 0, 9).verschoben(.03, 0, .645), S.glut('#ff5a14', '#ffc060', 5.))]


def kanonier():
    """→ (Figur, Haltungen: warten, zünden, abwenden)"""
    fig = knecht('kessel')
    gib(fig, 'R', luntenstock())
    loch = rot('z', -BLICK) @ ((ZUENDLOCH - STAND) / MENSCH)
    grund = Haltung().rumpf(5, dreh=-6).kopf(6, dreh=6).bein('L', vor=14, seit=9, knie=14).bein('R', vor=-10, seit=9, knie=10, ein=-16).arm('L', vor=16, seit=20, beuge=42).faust('R').faust('L', .5, .4)
    warten = Haltung(grund)
    setze(fig, warten, 'R', (-.40, -.34, 1.06), (.05, -.16, 1), pol=(1, .5, -.6))
    zuenden = Haltung(grund).rumpf(16, dreh=26).kopf(8, dreh=-8).bein('L', vor=26, seit=9, knie=28)
    d = norm(v3(.62, -.42, -.10))
    setze(fig, zuenden, 'R', loch + (0, 0, .06) - d * .64, d, pol=(.9, .4, -.7))
    weg = Haltung(zuenden).rumpf(4, dreh=-14).kopf(16, neig=12, dreh=-36).arm('L', vor=120, seit=40, beuge=118)
    setze(fig, weg, 'R', loch + (-.16, .10, .22) - d * .64, d, pol=(.9, .4, -.7))
    return fig, warten, zuenden, weg


def kanone():
    """Das Geschütz als Geraet: h = {stoss: Rücklauf 0..1, ruck: Aufbäumen des Rohrs 0..1}."""
    zurueck = lambda h: .17 * h['stoss']
    lauf = lambda h: (np.eye(3), (0, zurueck(h), .012 * h['ruck']))
    rohr_lage = lambda h: nach(um(ZAPFEN, 'x', 4 * h['ruck']), lauf(h))
    achse = v3(0, -.02, .36)
    rollt = lambda h: nach(um(achse, 'x', -zurueck(h) / .36 * 57.3), lauf(h))
    legen = lambda n: n.gedreht('x', 81).verschoben(*ZAPFEN)
    bronze, seele = rohr_()
    holz, eisen = lafette()
    r_holz, r_eisen = rad(.36, .095, 10)
    raeder = lambda n: summe([n.verschoben(g * .435, -.02, .36) for g in (1, -1)])
    st = [(legen(bronze), glockenbronze(), rohr_lage), (legen(seele), S.glatt('#060505', .95), rohr_lage), (eisen, S.eisen('#6d6862', '#332f2b', rost=.9), lauf)]
    st += [(n, s, lauf) for n, s in gezimmert(holz)]
    st += [(raeder(r_holz), S.holz('#6b4c30', '#25160c'), rollt), (raeder(r_eisen), S.eisen('#6d6862', '#332f2b', rost=.9), rollt)]
    return Geraet(st)


def stellung(z):
    """Bettung, Schanzkörbe, Kugeln, Fass, Fahne."""
    T = [(dreck(1.32, 5, .07), ERDE())]
    koerbe = [(208, 1), (242, 2), (298, 3), (332, 4), (28, 5)]
    if z == 'truemmer':
        T += [(rundbohlen(.80, HOCH, saat=2, fehlt=(1, 4, 5, 8)), S.holz(*KOHLE, achse=1, alt=.2))] + bruchholz(.75, 13, 4, .16, (.3, .8), verkohlt=.3)
        for w, i in koerbe[::2]:
            T += versetzt(schanzkorb(saat=i, bruch=.8, h=.36), (.98 * np.cos(np.radians(w)), .98 * np.sin(np.radians(w)), 0), w)
        bronze, seele = rohr_()
        liegt = lambda n: n.gedreht('x', 88).gedreht('y', 24).gedreht('z', 118).verschoben(-.10, -.05, .30)
        h, e = rad(.36, .095, 10)
        flach = lambda n: n.gedreht('y', 78).gedreht('z', 40).verschoben(.52, -.38, .20)
        T += [(liegt(bronze), glockenbronze()), (liegt(seele), S.glatt('#060505', .95)), (flach(h), S.holz('#6b4c30', '#25160c')), (flach(e), S.eisen(rost=.9))]
        T.append((summe([kugel(.075, 12, 8, (x, y, .08)) for x, y in ((-.95, .30), (-.72, .62), (.35, -.86), (.02, .92), (-1.05, -.10))]), S.schwarzstahl(rost=.6)))
        return T + lappen((-.45, -.62, .16), .55, .60, 25, 3, .16)
    kaputt = z == 'schaden'
    bohlen = rundbohlen(.80, HOCH, saat=2, fehlt=(0, 7) if kaputt else ())
    T += [(bohlen, S.holz('#4a3726', '#1a110a', achse=1, alt=.35)), (drehteil([(.84, 0), (.86, .05), (.84, .085), (.80, .085)], 40, deckel=False).genarbt(.012, 6), S.holz('#4a3726', '#1a110a', achse=0))]
    for w, i in koerbe:
        if kaputt and i == 3:                                    # von einer Kugel zerfetzt, die Füllung liegt davor
            T += versetzt(schanzkorb(saat=i, bruch=.9, h=.22), (.47, -.88, 0), w) + [(steine((.42, -1.02), .34, 12, (.04, .11), 6, .10), S.fels('#5c5345', '#2c271f', .2, 2.))]
            continue
        T += versetzt(schanzkorb(saat=i, bruch=.75 if kaputt and i == 5 else 0), (1.0 * np.cos(np.radians(w)), 1.0 * np.sin(np.radians(w)), 0), w)
    T.append((kugelhaufen(.080, 3, 1).verschoben(-.98, .22, .03), S.schwarzstahl(rost=.6)))
    T += versetzt([(n, s) for _, n, s in R.fass(.62, .23)], (.98, -.02, .22), 20, .66)
    T += wimpel((-.62, .86, 0), 1.62, .70, .46, 12, 2, .34 if kaputt else .08)
    # Setzschild vorn in der Lücke zwischen den Körben
    tafel = [(n, s) for _, n, s in R.turmschild(.50, .62)]
    T += versetzt([(n.gedreht('x', -14), s) for n, s in tafel], (.0, -1.06, .24), 0, .78) if not kaputt else versetzt([(n.gedreht('x', -76), s) for n, s in tafel], (-.10, -1.02, .13), 24, .78)
    if kaputt:
        T += [brandfleck((.55, -.60), .46, 3)] + versetzt(bruchholz(.40, 9, 3, .07, (.25, .6), (.06, .09), .7), (.62, -.70, .04))
    return T


def bau():
    fig, warten, zuenden, weg = kanonier()
    k = kanone()
    ruhig = {'stoss': 0., 'ruck': 0.}

    def schuss(t):
        rohr_h = {'stoss': np.interp(t, [0, .14, .4, 1], [.3, 1., .85, .05]), 'ruck': np.interp(t, [0, .14, .45, 1], [.6, 1, .1, 0])}
        mann = misch(zuenden, weg, min(1, t / .25)) if t < .6 else misch(weg, warten, (t - .6) / .4)
        return [None, rohr_h, mann]

    top = Mannschaft((Geraet([schatten(.62, .80, (0, .10))]), 1, 0, (0, 0, 0)), (k, 1, 0, (0, 0, 0)), (fig, MENSCH, BLICK, STAND))
    anims = {'idle': (1, lambda t: [None, ruhig, warten]), 'windup': (2, lambda t: [None, ruhig, misch(warten, zuenden, A.weg(min(1, t * 1.35)))]), 'strike': (4, schuss)}
    return Bauwerk(stellung, 1.7, Oben(top, anims, (0, 0, HOCH), 1.), feuer=[(.6, -.6, .3), (-.3, .3, .3)])
