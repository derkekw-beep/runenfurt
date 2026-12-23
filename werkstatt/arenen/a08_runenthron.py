"""Runenthron: der Thronplatz des toten Königs. Ausgetretene Platten mit gemeißelten Zeichen, geborstene Säulen, verblasste Banner, tiefes Abendlicht."""
from figuren.teile_arenen2 import *

BELICHTUNG = 1.05
THRON = []      # Objekte des Throns; im Gemälde rückt er größer nach hinten
STEIN = dict(farbe='#8a8070', dunkel='#443b30', moos=.12, skala=.9, riss=.7, moosfarbe='#5c5a30')


def hoehe(X, Y):
    aussen = np.clip(draussen(X, Y) - .6, 0, 9)
    return rauh(X, Y, .5, 3) * (.03 + .07 * np.clip(draussen(X, Y), 0, 3)) + aussen ** 1.2 * .05 + flussbett(X, Y, .7, 8)


def zonen(X, Y):
    return np.stack([wege(X, Y, 1.35) * .95, np.maximum(ufer(X, Y, .5, 8), glattstufe(.3, 1.6, draussen(X, Y) + rauh(X, Y, .5, 9) * .8) * .9), plaetze(X, Y)], -1)


def koenig(k=2.9):
    """Der Runenkönig: sitzendes Gerippe in Resten von Tuch und Rüstung, die Hände auf den Lehnen."""
    fig = Mensch('skelett', hoehe=1.75, haut=S.knochen('#b9a47c', '#5e472c'), fein=0, masse={'kopf': 1.3, 'kiefer': 1.3, 'hand': 1.45, 'oarm': (1.05, 1.5), 'uarm': (1.05, 1.6), 'oschenkel': (1., 1.5), 'uschenkel': (1., 1.6), 'brust': (1., 1.15, 1.12), 'schluessel': (1.15, 1.3)})
    m, h = kopfmass(fig)
    krone = drehteil([(1.08, .42), (1.14, .46), (1.12, .78), (1.05, .80)], 28)
    krone += summe([umriss([(-.17, 0), (.17, 0), (.10, .42), (0, .72 if i % 2 else .46), (-.10, .42)], .10).verschoben(0, -1.10, .74).gedreht('z', i * 45) for i in range(8)])
    trage(fig, 'kopf', [('krone', krone.skaliert(*h), S.gold(rauh=.5))], ort=m)
    fig.teil('rock', fig.rock(.62, .10, weite=.10, falten=9, zipfel=.16, ab=.04, nu=60, nv=20, beine=1.), S.tuch('#4c3a34', '#1f1714'))
    fig.teil('umhang', fig.umhang(.82, .05, .40, .62, .10, 7, zipfel=.16), S.tuch('#5a2e28', '#241210'))
    fig.teil('gurt', fig.guertel(.60, .07, ab=.045), S.bronze())
    schulterplatte(fig, S.eisen('#5d5a55', '#2c2a28', rost=1., rauh=.6), .12, 3)
    sitz = Haltung().rumpf(10, neig=5).kopf(20, neig=-14, dreh=8).bein('L', vor=84, knie=88, seit=12).bein('R', vor=82, knie=80, seit=16).arm('L', vor=36, seit=26, beuge=62).arm('R', vor=40, seit=24, beuge=58).faust('L', .4, .3).faust('R', .5, .4)
    teile = erstarrt(fig, sitz)
    return gestellt(teile, k=k)


def thron():
    """Sitz aus gewaltigen Findlingen: fünf Zeichensteine als Lehne, Stufen, darauf der König."""
    st = S.fels(**{**STEIN, 'farbe': '#7d7466', 'skala': .55})
    T = [kasten(13.4 - i * 1.55, 6.0 - i * .80, .36, .06).genarbt(.03, 1.2, i).verschoben(0, .45 * i, .18 + i * .34) for i in range(4)]
    boden = 1.36
    for i, (x, h, b) in enumerate([(-3.3, 5.2, 1.5), (-1.75, 7.4, 1.6), (0, 9.6, 1.9), (1.75, 7.0, 1.6), (3.3, 4.6, 1.5)]):
        s = kasten(b, 1.0, h, .12)
        s.v[:, 0] *= 1 - .22 * np.clip(s.v[:, 2] / h + .5, 0, 1)
        P = umriss([(-b / 2, 0), (b / 2, 0), (b * .47, h * .55), (b * .40, h * .86), (b * .08, h), (-b * .30, h * .93), (-b * .45, h * .6)], 1.1, .14)
        T.append(P.genarbt(.05, .9, i + 3).gedreht('y', (x * -1.1)).verschoben(x, 3.0 + abs(x) * -.12, boden))
    T += [kasten(3.4, 2.4, 1.35, .10).genarbt(.03, 1., 9).verschoben(0, 1.7, boden + .67)]
    T += [kasten(.95, 2.7, 2.35, .12).genarbt(.04, 1., 11).verschoben(s * 2.1, 1.5, boden + 1.17) for s in (-1, 1)]
    T += [stein((.62, .62, .62), 5 + s, .3, 20).verschoben(s * 2.1, .35, boden + 2.6) for s in (-1, 1)]
    Z = [zeichen(i, 1.05, .13, .06).gedreht('x', 90).verschoben(x, 2.36, boden + z) for i, (x, z) in enumerate([(0, 8.2), (0, 6.6), (-1.72, 6.0), (1.72, 5.7), (-3.2, 3.9), (3.2, 3.4), (-1.72, 4.5), (1.72, 4.2)])]
    return [(summe(T), st), (summe(Z), S.fels('#2b241c', '#120e0a', 0., 1.))] + gestellt(koenig(), (0, 1.0, boden + .02))


def plattenbruecke(sc, x, saat):
    """Drei Monolithen über dem Wasser, an den Rändern abgetreten, mit Zeichensteinen an den Köpfen."""
    st = S.fels(**{**STEIN, 'farbe': '#8d8474'})
    T = [kasten(.70, 3.7, .30, .05).genarbt(.018, 2., saat * 3 + i).gedreht('z', (-1) ** i * .8).verschoben(-.71 + i * .71, (i - 1) * .06, -.12) for i in range(3)]
    T += [kasten(2.3, .5, .9, .06).verschoben(0, y, -.65) for y in (-.62, .62)]
    T += [kasten(.20, 3.3, .20, .04).genarbt(.02, 2., i + saat).verschoben(s * 1.12, 0, .06) for i, s in enumerate((-1, 1))]
    ding(sc, [(summe(T), st)], (x, 0, 0))
    for i, (s, e) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        g = stein((.30, .22, .62), saat * 5 + i, .35, 18).verschoben(0, 0, .42)
        ding(sc, [(g, st), (zeichen(saat * 3 + i, .42, .06, .05).gedreht('x', 84).verschoben(0, -.20, .50), S.fels('#2b241c', '#120e0a', 0.))], (x + s * 1.22, e * 1.95, 0), 6 * s)


def bau(sc):
    tageslicht(sc, '#ffc98a', 5.4, (-10, -7, 13), 5., ('#8d8ea6', '#4a3a2a', 1.0), ('#9aa4d0', .7))
    z = gelaende(sc, hoehe, zonen, [
        lage('monastery_stone_floor', 7.5, '#c9bca6', 1.25, .35, .8, .8, .85),
        lage('cobblestone_floor_08', 3.6, '#d6b684', .80, .5, .7, .7, .85),
        lage('withered_grass', 4., '#a8966c', .50, .62),
        lage('monastery_stone_floor', 4.2, '#a89a86', 1.05, .25, .9, .7)], bruch=.45)
    wasser(sc, '#141a1c', '#3a3a30', welle=2.2)
    for i, x in enumerate((-5.5, 5.5)):
        plattenbruecke(sc, x, i)
    st = S.fels(**STEIN)
    kerbe = S.fels('#4c4233', '#2c241a', 0., 1.)
    # Gemeißelte Kreise im Feld: Turmplätze und die Mitte beider Hälften
    for x, y, r, n, g in [(-5.5, 9.5, 2.02, 12, .5), (5.5, 9.5, 2.02, 12, .5), (-5.5, -9.5, 2.02, 12, .5), (5.5, -9.5, 2.02, 12, .5), (0, 13, 2.75, 16, .55), (0, -13, 2.75, 16, .55), (0, 6., 2.0, 9, .8), (0, -6., 2.0, 9, .8)]:
        ding(sc, [(zeichenkreis(r, n, g, int(abs(x * 3 + y)), .065), kerbe)], (x, y, .035), 15)
    # Säulenreihen am Rand; links, wo die Sonne steht, sind es Stümpfe, damit das Feld hell bleibt
    for s in (-1, 1):
        for i, y in enumerate(np.arange(-15.2, 24, 3.9)):
            i_ = i + (s > 0) * 20
            h = ([1.2, 3.0, .9, 2.2, 3.4, 1.0, 2.6, 1.4, 6.4, 3.2, 6.6] if s < 0 else [6.4, 1.1, 6.6, 3.2, 1.6, 6.5, 6.5, 2.8, .9, 6.6, 6.4])[i]
            ding(sc, [(saeule(.56, h, i_, bruch=h < 6), st)], (s * 10.9, y, -.05))
            if h < 4:
                ding(sc, [(gefallene_trommeln(.5, 3, i_), st)], (s * 12.4, y + .8, .05), 40 * s + i * 25)
            elif i % 2:
                ding(sc, tuchbahn((0, 0, 0), .95, 2.7, 0, ['#5e3230', '#4a4c56', '#5f5138'][i % 3], i_), (s * 10.6, y - .62, 5.2), -14 * s)
    # Flache Stufe rund um das Feld, stellenweise ausgebrochen
    for i, (p, q) in enumerate([((-9.5, 16.5), (9.5, 16.5)), ((-9.5, -16.5), (9.5, -16.5)), ((-9.5, 1.9), (-9.5, 16.5)), ((9.5, 1.9), (9.5, 16.5)), ((-9.5, -16.5), (-9.5, -1.9)), ((9.5, -16.5), (9.5, -1.9))]):
        luecke = lambda t, q, i=i: rauh(np.array([t * 6.]), np.array([i * 3.]), 1., i)[0] > .33
        ding(sc, [(mauer(p, q, .20, .20, .95, .42, i, fehlt=luecke), st)])
    # Königsstein, Thron und was davor zerfallen ist
    THRON[:] = neu_hinzu(sc, ding, thron(), (0, 19.2, 0))
    ding(sc, [(quaderschutt(1.6, 16, 4, .25, (.6, .4, .34)), st)], (-7.4, 20.2, 0))
    ding(sc, [(quaderschutt(1.8, 18, 5, .3, (.6, .4, .34)), st)], (7.8, 18.9, 0))
    # Gestürzter Zeichenstein und zerbrochene Säulen vor dem Platz
    ding(sc, [(kasten(1.3, 5.2, .9, .14).genarbt(.06, .9, 4).gedreht('y', 7), st)] + [(zeichen(i + 2, .95, .12, .07).gedreht('y', 7).verschoben(.05, 1.6 - i * 1.15, .46), S.fels('#2b241c', '#120e0a', 0.)) for i in range(4)], (-4.2, -19.4, .25), 66)
    ding(sc, [(gefallene_trommeln(.56, 5, 41, 1.5), st)], (3.2, -18.6, .1), -14)
    ding(sc, [(gefallene_trommeln(.56, 4, 43, 1.5), st)], (-10.6, -19.3, .1), 30)
    ding(sc, [(quaderschutt(1.5, 20, 6, .25, (.6, .4, .34)), st)], (8.9, -20.2, .1))
    # Bewuchs: dürres Gras in den Fugen, Geröll
    aussen = lambda X, Y: (draussen(X, Y) > .6) * (rauh(X, Y, .5, 5) > -.15) * (np.abs(Y) > 1.3)
    streue(sc, gras(('#8a7844', '#c2aa6c'), hoch=.34, halme=26, weit=.22), orte(3400, z, aussen), (.7, 1.5))
    streue(sc, gras(('#6a5c36', '#9c8a58'), hoch=.12, halme=12, weit=.12), orte(300, z, lambda X, Y: innen(X, Y, .1) * (rauh(X, Y, .6, 6) > .25) * (1 - wege(X, Y)) * (1 - plaetze(X, Y, 2.4, 3.1)) * (np.abs(Y) > 1.5)), (.6, 1.1))
    streue(sc, busch(('#5c5030', '#8c7a48', '#2a2414'), .45, 4, 300, .055), orte(60, z, lambda X, Y: (draussen(X, Y) > 1.) * (np.hypot(X, Y - 20) > 6.5), 3, .8), (.4, 1.), 10)
    streue(sc, felsen(stoff=st), orte(60, z, lambda X, Y: draussen(X, Y) > .9, 4, 1.), (.15, .5), 14)
    streue(sc, felsen(stoff=st), orte(26, z, lambda X, Y: (np.abs(np.abs(Y) - 1.12) < .2) * (np.abs(np.abs(X) - 5.5) > 1.7), 6, .6), (.12, .28), 12)
    streue(sc, kiesel(), orte(420, z, lambda X, Y: .12 * innen(X, Y) + .8 * ufer(X, Y, .3)), (.025, .07), 20)


def abendglut(r, x, y):
    return tonung(himmelskante(r), '#28182a', '#f4bd7e', .40)


GEMAELDE = dict(
    auge=(-1.9, -15., 8.), blick=(.3, 6., .8), brenn=21,
    himmel=('#2a2a3c', '#cc7638'), wolken=('#2a2432', '#e69a58', .84),
    berge=(('#6a5548', .075), ('#4a3c36', .035)), dunst=('#a8805a', 18., 60., .74),
    sonne=(.52, .25, .13, '#ffb878', .85), belichtung=1.05, nachher=abendglut)


def buehne(sc):
    fernland(sc, hoehe, zonen, [lage('withered_grass', 9., '#a8966c', .5, .7)] * 4)
    ohne_sonne(sc)
    wasser_matt(.45)
    B.sonne(sc, (4, 30, 21), 6.0, '#ffb26a', 3.)      # hinter dem Thron, so hoch, dass sie sich nicht im Fluss spiegelt
    B.sonne(sc, (-12, -9, 9), 2.3, '#dcb8a4', 12.)
    st = S.fels(**{**STEIN, 'skala': .4})
    for o in THRON:
        o.scale, o.location = (1.95,) * 3, (0, 29, 1.6)
    ding(sc, [(kasten(30 - i * 3, 15 - i * 1.4, .6, .08).genarbt(.05, .6, i).verschoben(0, .4 * i, .25 + i * .55), st) for i in range(3)], (0, 30, 0))
    # Ruinen der Königshalle zu beiden Seiten
    for i, (x, y, h) in enumerate([(-15, 27, 15), (-15.5, 36, 17), (15.5, 27, 6), (15.6, 36, 17), (-24, 32, 17), (24, 34, 17), (-15, 46, 18), (15.5, 46, 17), (-25, 45, 9), (25, 46, 18)]):
        ding(sc, [(saeule(1.25, h, i + 60, 1.7, 16, h < 16), st)], (x, y, 0))
    ding(sc, [(kasten(2.8, 12, 2.0, .12).genarbt(.08, .6, 3).verschoben(15.6, 41, 18), st), (kasten(11.5, 2.8, 2.0, .12).genarbt(.08, .6, 5).verschoben(20, 35.4, 18), st)])
    for x, y, h in ((-15, 25.6, 13.2), (15.6, 34.5, 14.6)):
        ding(sc, gestellt(tuchbahn((0, 0, 0), 1.5, 5.6, 0, '#5e3230', int(y)), k=1.), (x, y, h))
