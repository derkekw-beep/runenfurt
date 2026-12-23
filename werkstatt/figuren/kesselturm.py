"""Pechturm: rußiges Holzgerüst auf Bruchsteinsockel, oben ein Eisenkessel voll siedendem Pech über offener Glut.
Der Knecht, der nachlegt, ist seit dem zweiten Krieg tot: ein Skelett mit Kapuze schleudert das Pech mit der langen Kelle."""
from figuren.teile_geraet import *
from figuren.teile_d import gerippe, gugel, fest

BRETT = 1.32                                                     # Höhe der Plattform
KESSEL = v3(0, -.22, .40)                                        # Mitte des Kessels über der Plattform
KNOCHENMANN = .70                                                # Felder je Meter für den Pechknecht
STAND = v3(0, .55, 0)
STIEL = .84                                                      # Meter von der Faust bis zur Kelle


@S._merk
def pech(glimmt=1.6):
    """Zähes schwarzes Pech, aus dessen Blasen es glimmt."""
    b = S.Bau('pech')
    v = b.zellen(9., 'DISTANCE_TO_EDGE')
    n = b.rausch(6, 4)
    g = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(v, .07, .0), b.stufe(n, .45, .62)), glimmt * 3)
    m = b.fertig('#0b0908', .18, relief=b.stufe(v, 0, .3), relief_staerke=.7, relief_weit=.02, glut=g, glutfarbe='#ff5a14', glanz=.6)
    return m


def kessel():
    """Bauchiger Eisenkessel auf drei Beinen über einem Glutkorb. → [(Netz, Stoff)]"""
    prof = [(.05, -.25), (.17, -.235), (.27, -.16), (.315, -.02), (.300, .10), (.262, .175), (.270, .20), (.315, .225), (.318, .25), (.270, .245), (.245, .19)]
    leib = drehteil(prof, 32, deckel=False).genarbt(.008, 6, 4)
    beine_ = summe([rohr([(.24 * np.cos(a), .24 * np.sin(a), -.14), (.36 * np.cos(a), .36 * np.sin(a), -.24), (.38 * np.cos(a), .38 * np.sin(a), -.36)], [.034, .028, .038], 8, 10) for a in np.radians((30, 150, 270))])
    ringe = summe([ring(.062, .014, 16, 7).gedreht('x', 90).gedreht('y', 0).verschoben(0, -.335, .10).gedreht('z', w) for w in (90, 270)]) + ring(.306, .014, 32, 7, 1.8).verschoben(0, 0, .05) + niete([(.318 * np.cos(a), .318 * np.sin(a), .05) for a in np.linspace(0, TAU, 13)[:12]], .014)
    korb = ring(.30, .016, 26, 6).verschoben(0, 0, -.27) + ring(.30, .016, 26, 6).verschoben(0, 0, -.35)
    kohlen = summe([stein((.06, .055, .045), i, .6, 9).verschoben(q * np.cos(a), q * np.sin(a), -.31) for i, (a, q) in enumerate(zip(np.linspace(0, 4 * TAU, 22), np.linspace(.04, .26, 22)))])
    scheite = summe([balken((.40 * np.cos(a), .40 * np.sin(a), -.33), (.10 * np.cos(a), .10 * np.sin(a), -.26), .055) for a in np.radians((70, 110, 200, 235, 320, 350))])
    tropfen = summe([rohr([(np.cos(a) * .315, np.sin(a) * .315, .235), (np.cos(a) * .325, np.sin(a) * .325, .16), (np.cos(a) * .318, np.sin(a) * .318, .235 - l)], [.030, .024, .016], 7, 10) for a, l in ((-1.9, .20), (-1.2, .13), (-.4, .17), (2.6, .16), (1.2, .20))])
    eisen = S.eisen('#5b5650', '#25211d', rost=.95, rauh=.5)
    T = [(leib + beine_, eisen), (ringe + korb, S.eisen('#5d5853', '#2a2623', rost=.95)), (kohlen, S.glut('#ff4a0c', '#ffb04a', 4.5, 12.)), (scheite, S.holz(*KOHLE, alt=.1)), (tropfen, S.glatt('#0a0807', .2))]
    spiegel = drehteil([(.262, .185), (.20, .195), (.10, .205), (0, .21)], 26, deckel=False).genarbt(.012, 9, 2)
    return [(n.skaliert(1.12).verschoben(*KESSEL), s) for n, s in T + [(spiegel, pech())]]


def kelle():
    """Lange Schöpfkelle, Griff im Ursprung, Kelle quer am oberen Ende (öffnet nach +x), voll Pech."""
    napf = drehteil([(0, -.075), (.060, -.055), (.086, .0), (.090, .045), (.078, .045), (.070, .0), (0, -.045)], 18, deckel=False).gedreht('y', 90)
    inhalt = drehteil([(.078, .03), (.04, .045), (0, .05)], 16, deckel=False).gedreht('y', 90)
    arm = rohr([(0, 0, .36), (0, 0, STIEL - .20), (-.03, 0, STIEL - .12), (-.03, 0, STIEL - .06)], .013, 7, 14)
    ort = (.0, 0, STIEL)
    return [('stiel', R.stiel(-.62, .42, .018, .010, 10), S.holz('#6b4e32', '#28190e')), ('arm', arm + napf.verschoben(*ort), S.eisen(rost=.8)), ('pech', inhalt.verschoben(*ort), S.glut('#ff5a10', '#ffb850', 3.2, 14.))]


def pechknecht():
    """Totes Gerippe in Kapuze und Lederschürze. → (Figur, warten, schöpfen, schleudern, auslauf)"""
    fig = gerippe(1.70, S.knochen('#c4b28c', '#5f4a30'), weg=())
    m, h = kopfmass(fig)
    trage(fig, 'kopf', [('augen', summe([kugel(.013, 8, 6, (g * .045, 0, 0)) for g in (1, -1)]), S.glut('#ff5a14', '#ffb050', 5.))], ort=m + (0, -h[1] * .60, -h[2] * .02))
    gugel(fig, S.tuch(team='haupt'), 1.16, offen=(.88, 1.26, -.06), ueber=.10, schulter=2.0, bis=-2.1, spitze=.10, zipfel=.32, saat=3)
    fig.teil('schuerze', fig.rock(.72, .30, weite=.06, falten=5, tiefe=.012, bogen=(-78, 78), nu=36, ab=.045, zipfel=.08), S.leder('#3d2a1c', '#140c07', boden=.5), schwung=wehen(.02))
    fig.teil('schurz', fig.rock(.60, .34, weite=.05, falten=7, zipfel=.12, bogen=(100, 260), nu=36, ab=.035), S.tuch(team='haupt'), schwung=wehen(.03))
    fig.teil('gurt', fig.guertel(.60, .045, ab=.048), S.leder())
    gib(fig, 'R', kelle(), 1.0, dreh=0)
    grund = Haltung().rumpf(14, dreh=-8).kopf(-28, dreh=8).bein('L', vor=16, seit=10, knie=20).bein('R', vor=-12, seit=10, knie=16, ein=-14)
    spiegel_ = (KESSEL + (0, 0, .24) - STAND) / KNOCHENMANN      # Pechspiegel im Kessel, vom Knecht aus gesehen
    def halten(h, tip, richtung, d=-.34):
        r = norm(np.asarray(richtung, float))
        setze(fig, h, 'R', np.asarray(tip, float) - r * STIEL, r, pol=(1, .4, -.4))
        h.mitgreifen('L', d)
        return fest(h, 'L', 'R')
    warten = halten(Haltung(grund), spiegel_ + (.03, -.02, .16), (.16, -.90, -.36))
    schoepfen = halten(Haltung(grund).rumpf(26, dreh=-4).kopf(-34), spiegel_ + (0, 0, .02), (.12, -.84, -.52))
    hoch = halten(Haltung(grund).rumpf(-8, dreh=-22).kopf(-10, dreh=20), (-.36, .10, 2.15), (.05, .55, .85))
    wurf = halten(Haltung(grund).rumpf(24, dreh=14).kopf(-34).bein('L', vor=30, seit=10, knie=36), (.10, -1.52, 1.86), (.04, -1., .34))
    return fig, warten, schoepfen, hoch, wurf


def geruest(z):
    """Vier Stiele mit Andreaskreuzen, Plattform, Brüstung mit Häuten, Leiter."""
    kaputt = z == 'schaden'
    H, dunkel = [], []
    r0, r1 = .74, .66
    ecke = lambda sx, sy, q: v3(sx * (r0 + (r1 - r0) * q), sy * (r0 + (r1 - r0) * q), BRETT * q - .06)
    for sx in (1, -1):
        for sy in (1, -1):
            (dunkel if kaputt and (sx, sy) == (1, -1) else H).append(stamm(ecke(sx, sy, -.03), ecke(sx, sy, 1.02), .072, 0, sx + 2 * sy + 5, 10))
    seiten = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    for i, (a, b) in enumerate(seiten):
        k1, k2 = (ecke(*a, .12), ecke(*b, .84)), (ecke(*b, .12), ecke(*a, .84))
        H.append(balken(*k1, .075))
        if not (kaputt and i in (0, 1)):
            H.append(balken(*k2, .070))
        H += [balken(ecke(*a, .90), ecke(*b, .90), .10)] + ([balken(ecke(*a, .46), ecke(*b, .46), .075)] if i in (1, 3) else [])
    H += [kasten(1.62, .11, .11, .014).verschoben(0, y, BRETT - .12) for y in (-.60, 0, .60)]
    T = gezimmert(H, ('#523a26', '#1c1109')) + ([(summe(dunkel), S.holz(*KOHLE, alt=.15))] if dunkel else [])
    T.append((bretter(1.62, 1.56, BRETT - .03, .18, .06, 5, (1, 7) if kaputt else ()), S.holz('#4a3524', '#170e08', achse=1, alt=.3)))
    # Bruestung: Pfosten, Bohlen und davor gespannte Haeute und Tuecher
    pfosten, bohlen = [], []
    for i, w in enumerate((0, 90, 180, 270)):
        dreh = lambda n: n.gedreht('z', w)
        pfosten += [dreh(stamm((x, -.77, BRETT - .1), (x, -.80, BRETT + .40), .045, .07, i, 8)) for x in (-.76, 0)]
        for j, q in enumerate((.09, .23)):
            if not (kaputt and (i, j) in ((1, 1), (0, 1))):
                bohlen.append(dreh(kasten(1.56, .045, .125, .010).gedreht('y', (-1.5, 1.2, .8, -1)[i] * (1 - 2 * j)).verschoben(0, -.79, BRETT + q)))
    T += gezimmert(pfosten + bohlen, ('#5d422b', '#21140b'))
    haut_ = lambda b, l, saat: gitter(np.array([[(x * b * (1 - .10 * np.sin(np.pi * t) + .05 * np.sin(t * 9 + saat)), -.835 - .02 * np.sin(x * 9 + t * 4 + saat) - .05 * np.sin(np.pi * t), BRETT + .33 - l * t * (1 + .10 * np.sin(x * 13 + saat))) for t in np.linspace(0, 1, 12)] for x in np.linspace(-.5, .5, 20)])).verdickt(.014)
    tuch = [haut_(.86, .60 if not kaputt else .36, 1), haut_(.60, .50, 2).gedreht('z', 90).verschoben(0, .10, 0), haut_(.60, .50, 3).gedreht('z', 270).verschoben(0, -.05, 0), haut_(.70, .50, 6).gedreht('z', 180)]
    T.append((summe(tuch), S.tuch(team='haupt')))
    T.append((summe([haut_(.42, .46, 4).gedreht('z', 90).verschoben(0, -.46, 0), haut_(.40, .44, 5).gedreht('z', 270).verschoben(0, .48, 0)]), S.leder('#6a4e36', '#2a1a10', '#947050')))
    # Pech, das am Holz herunterlaeuft
    lauf = [rohr([(x, y, BRETT + .02), (x * 1.02, y * 1.02, BRETT - .10), (x * 1.02, y * 1.02, BRETT - l)], [.045, .034, .014], 8, 10, 1.6, auf=(0, 1, 0)) for x, y, l in ((.30, -.815, .55), (.46, -.815, .34), (-.52, -.815, .42), (.82, -.30, .48), (-.82, .25, .40))]
    T.append((summe(lauf), S.glatt('#090706', .22)))
    leiter = summe([zylinder((g * .13, 0, 0), (g * .13, .22, BRETT + .30), .026, .022, 8) for g in (1, -1)] + [zylinder((-.14, .22 * q, (BRETT + .30) * q), (.14, .22 * q, (BRETT + .30) * q), .018, None, 7) for q in np.linspace(.12, .90, 7)])
    T.append((leiter.gedreht('z', 62).verschoben(1.12, -.34, 0) if not kaputt else leiter.gedreht('x', -78).gedreht('z', 40).verschoben(1.10, -.2, .08), S.holz('#6b4e32', '#28190e')))
    return T


def stellung(z):
    """Gerüst samt Glutbecken, Vorräten und Banner."""
    st = S.fels('#6f6a61', '#322e28', .25, 2.)
    T = [(dreck(1.30, 21, .06), ERDE()), (dreck(.78, 4, .03).verschoben(.1, -.15, .045), S.fels('#15110e', '#080605', 0., 3., .3))]
    sockel = [quaderschutt(.16, 5, i, .10, (.22, .18, .14)).verschoben(x, y, 0) for i, (x, y) in enumerate(((.74, .74), (-.74, .74), (.74, -.74), (-.74, -.74)))]
    faesser = lambda orte: [(n.gedreht('x', kipp).gedreht('z', w).verschoben(x, y, q), s) for x, y, q, kipp, w, k in orte for n, s in ((n.skaliert(k), s) for _, n, s in R.fass(.58, .21, S.holz('#3d2c1e', '#120a06')))]
    if z == 'truemmer':
        T += [(summe(sockel), st)] + bruchholz(.85, 28, 31, .28, (.45, 1.25), (.07, .13), .62)
        liegt = lambda n: n.verschoben(*(-KESSEL)).gedreht('x', 62).gedreht('z', 35).verschoben(.05, -.22, .42)
        T += [(liegt(n), s) for n, s in kessel() if s not in (pech(),)]
        T.append((dreck(.55, 8, .05).verschoben(.05, -.72, .05), pech(2.2)))
        T += faesser([(-.82, -.30, .18, 88, 40, .62)])
        return T + lappen((-.42, .30, .42), .75, .55, -25, 9, .18) + lappen((.62, -.55, .22), .4, .4, 20, 4, .12)
    T += [(summe(sockel), st)] + geruest(z)
    T += faesser([(-1.02, -.42, .19, 0, 0, .66), (-1.00, .0, .19, 0, 30, .66), (-.28, -.98, .15, 90, 70, .62)])
    scheite = summe([stamm((.0, -.24 + .02 * (i % 3), 0), (.0, .24, 0), .045, 0, i, 8).verschoben((i % 4) * .095 + (i // 4) * .047, 0, .05 + (i // 4) * .08) for i in range(10)])
    T += [(n.verschoben(-.60, .62, BRETT + .20), s) for n, s in ((n.skaliert(.56), s) for _, n, s in R.fass(.62, .21, S.holz('#3d2c1e', '#120a06')))]
    T.append((summe([ring(.115 + .012 * (i % 3), .018, 22, 6).verschoben(.62, -.60, BRETT + .015 + .030 * i) for i in range(4)]), S.tuch('#8a7650', '#3c2f1d')))
    T.append((scheite.gedreht('z', 25).verschoben(.66, -1.02, .02), S.holz('#6b4e32', '#28190e', achse=1)))
    if z == 'schaden':
        T += versetzt(bruchholz(.45, 9, 24, .07, (.25, .6), (.05, .09), .8), (.62, -.86, 0))
    return T


def bau():
    fig, warten, schoepfen, hoch, wurf = pechknecht()
    schuss = A.folge((0, hoch), (.30, wurf), (.55, wurf), (1, warten))
    top = Mannschaft((Geraet([schatten(.42, .52, (0, .05))] + kessel()), 1, 0, (0, 0, 0)), (fig, KNOCHENMANN, 0, STAND))
    anims = {'idle': (1, lambda t: [None, warten]), 'windup': (3, lambda t: [None, A.folge((0, warten), (.45, schoepfen), (1, hoch))(t)]), 'strike': (4, lambda t: [None, schuss(t)])}
    return Bauwerk(stellung, 2.5, Oben(top, anims, (0, 0, BRETT), 1.), feuer=[(.6, -.7, .9), (-.4, -.5, 1.5)], licht=[(0, -.6, BRETT + .12, .5)])
