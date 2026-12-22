"""Hohe Feste: Vorwerk auf dem Grat des Hochgebirges. Fahler Almrasen, Wege und Mauern aus hellen Quadern, Schneereste im Schatten, klare kalte Luft."""
from figuren.teile_arenen2 import *

BELICHTUNG = 1.0
QUADER = dict(farbe='#aaa89f', dunkel='#6e6c68', skala=.9, riss=.35)


def hoehe(X, Y):
    seite = glattstufe(.9, 4.2, np.abs(X) - 9.9 + rauh(X, Y, .4, 61) * .8) * glattstufe(23, 20, Y) * glattstufe(1.5, 3.6, np.abs(Y))
    unten = glattstufe(1.6, 5.5, -Y - 16.5 + rauh(X, Y, .4, 62) * 1.0)
    grob = (rauh(X, Y, .35, 63) + rauh(X, Y, 1.1, 64) * .5)
    return rauh(X, Y, .5, 8) * .04 - 7.5 * np.maximum(seite, unten) + grob * 1.3 * np.maximum(seite, unten) * (1 - np.maximum(seite, unten) * .3) + flussbett(X, Y, .75, 14)


def zonen(X, Y):
    fels = glattstufe(.25, 1.1, draussen(X, Y) + rauh(X, Y, .5, 9) * .5) * (Y < 17.5)
    return np.stack([wege(X, Y, 1.2) * .96, np.maximum(ufer(X, Y, .45, 14), fels), plaetze(X, Y)], -1)


def quaderbruecke(sc, x, saat):
    """Gewölbte Quaderbrücke mit gezinnter Brüstung und Eisenlaternen."""
    rg = np.random.default_rng(saat + 2)
    st = S.fels(**QUADER)
    T = [kasten(.50, .42, .14, .02).gedreht('z', rg.normal() * .8).verschoben(-.76 + i * .51 + (j % 2) * .04, -1.54 + j * .44, -.03 + rg.normal() * .006) for i in range(4) for j in range(8)]
    T += [kasten(2.36, 3.7, .30, .03).verschoben(0, 0, -.26), kasten(2.5, .7, 1.1, .06).verschoben(0, 0, -.75)]
    for s in (-1, 1):
        T.append(mauer((s * 1.16, -1.80), (s * 1.16, 1.80), .30, .15, .40, .24, saat * 2 + s + 1))
        T.append(zinnen((s * 1.16, -1.50), (s * 1.16, 1.50), .30, .30, .20, .24))
        T += [kasten(.42, .42, .78, .05).verschoben(s * 1.18, e * 1.86, .30) for e in (-1, 1)]
    ding(sc, [(summe(T), st)], (x, 0, 0))
    L = [summe([kasten(.16, .16, .03, .01).verschoben(0, 0, z) for z in (.72, .98)] + [kasten(.02, .02, .26, 0).verschoben(a * .07, b * .07, .85) for a in (-1, 1) for b in (-1, 1)] + [drehteil([(.11, .99), (.01, 1.12)], 4)]).verschoben(s * 1.18, e * 1.86, 0) for s in (-1, 1) for e in (-1, 1)]
    F = [kugel((.04, .04, .06), 8, 6, (s * 1.18, e * 1.86, .84)) for s in (-1, 1) for e in (-1, 1)]
    ding(sc, [(summe(L), S.schwarzstahl()), (summe(F), S.glut('#ff9a3a', '#ffe0a0', 5.))], (x, 0, 0))


@S._merk
def altschnee(hell='#a3afbb', tief='#7a8794'):
    """Angetauter Schnee: zum Rand hin löchrig und dünn."""
    b = S.Bau('altschnee')
    r = b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeMapping', {0: b.ort(), 3: (1, 1, 0)}).outputs[0]}, operation='LENGTH').outputs['Value']
    w = b.n('ShaderNodeNewGeometry').outputs['Position']
    n, f = b.rausch(1.1, 6, .62, .3, w), b.rausch(7, 4, .6, 0, w)
    d = b.math('ADD', r, b.math('MULTIPLY', b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', n, .8), b.math('MULTIPLY', f, .2)), .5), 2.1))
    c = b.misch(b.stufe(d, .2, .8), hell, tief)
    return b.fertig(b.misch(b.stufe(f, .45, .7, 0, .4), c, tief), .75, relief=b.math('ADD', n, b.math('MULTIPLY', f, .3)), relief_staerke=.5, relief_weit=.05, alpha=b.stufe(d, .86, .50))


def schneeflecken(*farben):
    """Flach aufliegende Schneereste für streue."""
    return [[(fladen(.05, i), altschnee(*farben))] for i in range(5)]


def viadukt(l=40., h=14., n=6, t=2.6, pfeiler=.26):
    """Lange Bogenbrücke entlang x, Oberkante bei z = 0."""
    x = np.linspace(0, l, n * 40 + 1)
    u = (x / (l / n)) % 1
    bogen = np.clip((u - pfeiler / 2) / (1 - pfeiler), 0, 1)
    halb = l / n * (1 - pfeiler) / 2
    z = np.where((u < pfeiler / 2) | (u > 1 - pfeiler / 2), -h, -1.6 - halb + halb * np.sqrt(np.clip(1 - (2 * bogen - 1) ** 2, 0, 1)))
    P = np.stack([np.stack([x, x * 0 + yy, zz], 1) for yy, zz in ((-t / 2, z), (-t / 2, x * 0), (t / 2, x * 0), (t / 2, z))], 1)
    T = [gitter(P, False, True)] + [zinnen((0, s * t / 2), (l, s * t / 2), 0, .7, .7, .4) for s in (-1, 1)] + [kasten(l, t + .5, .35, .04).verschoben(l / 2, 0, -.3)]
    return summe(T)


def bau(sc):
    tageslicht(sc, '#fff2e0', 4.6, (-9, -7, 15), 1.6, ('#8fb0d8', '#5a5850', .95), ('#a8c8f4', .8))
    z = gelaende(sc, hoehe, zonen, [
        lage('withered_grass', 5.5, '#b2bcb0', .73, .38, .8),
        lage('cobblestone_floor_08', 3.4, '#c0beb8', .76, .30, .8, .85, .85),
        lage('gray_rocks', 5.0, '#b0b4ba', .78, .35, 1.),
        lage('cobblestone_floor_08', 2.5, '#aeb0b4', .62, .22, .9)], bruch=.6)
    wasser(sc, '#10242a', '#33494b')
    wasser_matt(.55)
    for i, x in enumerate((-5.5, 5.5)):
        quaderbruecke(sc, x, i)
    st = S.fels(**QUADER)
    # Brustwehr rings um das Feld, an den Ecken und in der Mitte halbrunde Erker
    for i, (p, q) in enumerate([((-9.9, 16.8), (-4.2, 16.8)), ((4.2, 16.8), (9.9, 16.8)), ((-9.9, -17.2), (9.9, -17.2)), ((-9.9, 2.), (-9.9, 16.8)), ((9.9, 2.), (9.9, 16.8)), ((-9.9, -17.2), (-9.9, -2.)), ((9.9, -17.2), (9.9, -2.))]):
        n = max(1, int(round(math.dist(p, q) / .84)))
        fehlt = {k for k in range(n) if rauh(np.array([k * .5]), np.array([i * 5.]), .9, 6)[0] > .42}
        ding(sc, [(mauer(p, q, .48, .24, .52, .44, i), st), (zinnen(p, q, .48, .48, .40, .40, i, fehlt), st)])
    erker = [(s * 10.0, y) for s in (-1, 1) for y in (2.0, 9.4, 16.8, -2.0, -9.6, -17.2)]
    for i, (x, y) in enumerate(erker):
        ding(sc, [(rundmauer(.86, .72, .24, .42, .32, i), st), (boden_rund(.80, .60, .2, 24), S.fels('#8a8982', '#55534e', 0., 1.)), (zinnen_rund(.86, .72, 8, .34, .34, .30, i), st)], (x, y, 0))
    # Torbau im Norden mit Freitreppe
    dach = S.fels('#4a5866', '#28323c', 0., 1.6, .3)
    tor = feste([('rund', -3.4, 19.2, 1.45, 4.6, 0), ('rund', 3.4, 19.2, 1.45, 4.6, 0), ('tor', 0, 18.9, 4.6, 3.9), ('mauer', -13, 20.4, -4.6, 20.4, 3.0), ('mauer', 4.6, 20.4, 13, 20.4, 3.0)], st, dach, 5, None, .30)
    ding(sc, tor)
    ding(sc, [(summe([kasten(4.4 - i * .3, 1.6 - i * .4, .14, .03).verschoben(0, 17.6 + i * .2, .07 + i * .13) for i in range(3)]), st)])
    for i, x in enumerate((-3.4, 3.4)):
        ding(sc, tuchbahn((0, 0, 0), .8, 2.3, 0, '#46566e', i, True, .3), (x, 17.62, 4.1))
    # Schneereste im Schatten der Mauern und auf den Felsen
    flecken = schneeflecken()
    streue(sc, schneeflecken('#828c94', '#69737c'), [(x, y, .03) for x, y in ((-8.7, 14.6), (-8.9, 5.0), (-8.9, -6.4), (-8.4, -14.6), (8.8, 12.4), (8.8, -13.8), (-3.4, 15.9), (4.6, -16.2))], (.7, 1.4), 0, 1)      # im Feld grau und klein, damit es ruhig bleibt
    streue(sc, flecken, orte(90, z, lambda X, Y: (draussen(X, Y) > 1.) * (hoehe(X, Y) < -.3), 4, 1.2) + (0, 0, .10), (1.6, 3.6), 10, 2)
    block = felsen(5, S.fels('#83868b', '#44474c', 0., .8), .8, .8)
    streue(sc, [mit_schnee(v, .08, .62) for v in block[:3]] + block, orte(150, z, lambda X, Y: (draussen(X, Y) > 1.2) * (Y < 18) * ((np.abs(X) > 6) | (Y < 0)), 5, .8), (.25, 1.1), 14)
    streue(sc, block, orte(26, z, lambda X, Y: (np.abs(np.abs(Y) - 1.15) < .2) * (np.abs(np.abs(X) - 5.5) > 1.8) * (np.abs(X) < 9.5), 6, .6), (.12, .28), 12)
    streue(sc, tanne(4, 2.0, .85, ('#26342c', '#4a5c46', '#0e1610')), orte(36, z, lambda X, Y: (draussen(X, Y) > 1.3) * (hoehe(X, Y) < -.8), 7, 1.3), (.6, 1.25), 10)
    streue(sc, gras(('#6a6c46', '#a8a678'), hoch=.13, halme=18, weit=.2), orte(1500, z, lambda X, Y: innen(X, Y, .1) * (rauh(X, Y, .45, 7) > .0) * (1 - wege(X, Y, 1.5)) * (1 - plaetze(X, Y, 2., 2.7)) * (np.abs(Y) > 1.4)), (.6, 1.2))
    streue(sc, gras(('#6a6c46', '#b0ac7c'), hoch=.26, halme=22, weit=.2), orte(1300, z, lambda X, Y: (draussen(X, Y) > .2) * (hoehe(X, Y) > -2.5) * (Y < 17) * .8), (.7, 1.4))
    streue(sc, kiesel(6, S.fels('#8f9094', '#55565a', 0., 2.)), orte(420, z, lambda X, Y: .14 * innen(X, Y) + .7 * ufer(X, Y, .4)), (.025, .07), 20)


def kaltluft(r, x, y):
    r = himmelskante(r) * (1 - .34 * glattstufe(.43, .54, y))[..., None]      # Wolkenschatten auf dem Vorwerk, die Feste steht im Licht
    return tonung(r, '#14233c', '#ece6d6', .34)


GEMAELDE = dict(
    auge=(-2.0, -15., 8.), blick=(.5, 6., .8), brenn=21,
    himmel=('#23406c', '#a8bed2'), wolken=('#4e617c', '#ece4d4', .60),
    berge=(), dunst=('#9db6d0', 24., 170., .80),
    sonne=(.10, .10, .16, '#fff0d0', .45), belichtung=1.05, nachher=kaltluft)


def buehne(sc):
    tal = lambda X, Y: hoehe(X, np.minimum(Y, 22)) - 13 * glattstufe(21, 30, Y) + rauh(X, Y, .06, 4) * 5 * glattstufe(24, 40, Y)
    fernland(sc, tal, zonen, [lage('gray_rocks', 14., '#b0b4ba', .7, .3)] * 4)
    fels_ = bergstoff('#6c7078', '#383d45', '#cfd9e4', '#7f98b6', .62, -9., .35)
    schnee_ = bergstoff('#566172', '#2a323e', '#d9e2ea', '#86a0c0', .56, 6., .20)
    # Der Burgfels
    ding(sc, [(felssockel(17, 9.5, 18.6, 6), fels_)], (1.6, 50, -13.6))
    kante = lambda x: 50 - 9.5 * (1 - abs((x - 1.6) / 17) ** 2.6) ** (1 / 2.6)
    streue(sc, felsen(5, fels_, .9, .8), [(x, kante(x) + 1.6 + (i % 3) * .5, 4.6) for i, x in enumerate(np.linspace(-12, 15, 24))], (.7, 1.5), 20, 3)
    # Schildmauer mit Batterietürmen, dahinter Palas und der ungeheure Bergfried; nur zwei Türme tragen Helme
    plan = [('mauer', -17, 45, 18, 45, 8.5), ('rund', -16.4, 45.6, 3.2, 11.5, 0), ('rund', -5.4, 44.8, 2.4, 11, 0), ('tor', -1.2, 43.6, 5, 10), ('rund', 3.0, 44.8, 2.4, 11, 0), ('rund', 17.0, 46, 3.6, 13, 0),
            ('eck', -9.6, 53, 9, 7, 15.5, 4.5), ('rund', -14.4, 53.5, 2.0, 18, 5.5), ('eck', 4.6, 55, 11, 9, 25, 0), ('eck', 0.2, 51.2, 2.8, 2.8, 27.5, 0), ('eck', 9.0, 51.2, 2.8, 2.8, 27.5, 0), ('eck', 7.4, 56, 4.4, 4.4, 30.5, 4), ('eck', 14.6, 54.6, 7, 6.5, 17, 4.5)]
    ding(sc, gestellt(feste(plan, S.fels('#b3b0a6', '#8a877f', 0., .12, .0), S.fels('#44566a', '#2c3a4a', 0., .2, .0), 7, fensterlicht('#ffc27a', 1.6), .5), (.4, 9.6, 4.7), .8))
    ding(sc, [(viadukt(46, 22, 6, 2.2), S.fels('#a8a59b', '#7c7973', 0., .15, .0))], (13.0, 46.5, 5.4), -12)
    # Die hohen Gipfel
    for x, y, b, t, h, i, d in ((-44, 112, 120, 70, 48, 2, 14), (58, 128, 150, 80, 60, 9, -12), (4, 170, 190, 80, 62, 12, 0)):
        ding(sc, [(bergmassiv(b, t, h, i, (300, 170), .8, 1.), schnee_)], (x, y, -14), d)
    nebelbank(sc, (0, 38, -12), 90, 13, '#b8c8d8', .55, 2)
    nebelbank(sc, (0, 78, -12), 150, 20, '#b8c8d8', .75, 5)
