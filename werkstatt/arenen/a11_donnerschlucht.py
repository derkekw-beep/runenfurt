"""Donnerschlucht: nasser Schiefer unter Gewitterhimmel, ein reißender Fluss, Kettenbrücken, und überall Kupfermasten, mit denen Zwerge den Blitz fangen."""
from figuren.teile_arenen2 import *

BELICHTUNG = 1.1


def hoehe(X, Y):
    offen = glattstufe(1.5, 3.4, np.abs(Y))
    wand = glattstufe(2.0, 3.4, np.abs(X) - 9.2 + rauh(X, Y, .35, 31) * .7) * 5.0 * offen
    hinten = glattstufe(3.6, 5.2, Y - 16.5 + rauh(X, Y, .35, 32) * .7) * 4.6
    abgrund = -9. * glattstufe(3.6, 4.6, -Y - 16. + rauh(X, Y, .4, 33) * .8)
    return np.maximum(wand * glattstufe(-19., -18.2, Y), hinten) + abgrund + rauh(X, Y, .6, 5) * (.03 + .25 * np.clip(draussen(X, Y) - .8, 0, 1)) + flussbett(X, Y, .8, 11)


def zonen(X, Y):
    schutt = glattstufe(.2, 1.4, draussen(X, Y) + rauh(X, Y, .5, 9) * .7)
    return np.stack([wege(X, Y, 1.25) * .95, np.maximum(ufer(X, Y, .7, 11), schutt * .9), plaetze(X, Y)], -1)


def gischt(sc, saat=0):
    """Schaumbahnen über dem Wasser: am Ufer dicht, in der Mitte lange Zungen. Heißt wie das Wasser, damit sie mit ihm fließen."""
    b = S.Bau('wasser_gischt')
    p = b.n('ShaderNodeNewGeometry').outputs['Position']
    y = b.math('ABSOLUTE', b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[1])
    n = b.rausch(1., 6, .68, 1.1, b.n('ShaderNodeMapping', {0: p, 3: (.55, 2.6, 1)}).outputs[0])
    f = b.rausch(9, 4, .7, 0, p)
    rand = b.stufe(y, .35, .95, 0., .22)
    d = b.math('ADD', b.math('ADD', b.math('MULTIPLY', n, .8), b.math('MULTIPLY', f, .22)), rand)
    m = b.fertig('#9fb3c4', .6, alpha=b.stufe(d, .60, .74, 0., .85), team='haupt')
    ding(sc, [(gitter(np.array([[(x, yy, -.165) for yy in np.linspace(-1.5, 1.5, 9)] for x in np.linspace(-16, 16, 60)])), m)])


def kettenbruecke(sc, x, saat):
    """Eisenbeschlagene Bohlen an Ketten zwischen vier Eisenpfosten mit Kupferkappen."""
    rg = np.random.default_rng(saat + 11)
    T, y = [], -1.62
    while y < 1.6:
        b = rg.uniform(.20, .28)
        T.append(kasten(2.12 * rg.uniform(.97, 1.04), b * .93, .10, .015).gedreht('z', rg.normal() * .9).verschoben(rg.normal() * .03, y + b / 2, .01 + rg.normal() * .008))
        y += b
    T += [balken((q, -1.75, -.12), (q, 1.75, -.12), .18) for q in (-.8, 0, .8)]
    eisen = [kasten(.11, 3.3, .035, .006).verschoben(q, 0, .078) for q in (-.86, .86)] + [kugel((.035, .035, .02), 8, 6, (q, yy, .10)) for q in (-.86, .86) for yy in np.linspace(-1.5, 1.5, 11)]
    pfosten = [(s * 1.16, e * 1.72) for s in (-1, 1) for e in (-1, 1)]
    eisen += [kasten(.17, .17, 1.05, .03).verschoben(*p, .28) for p in pfosten] + [kasten(.34, .34, .16, .04).verschoben(*p, .04) for p in pfosten]
    ketten = [kettenzug((s * 1.16, -1.72, .68), (s * 1.16, 1.72, .68), .34, .15) for s in (-1, 1)]
    kappen = [drehteil([(.13, .78), (.14, .84), (.02, 1.02), (.004, 1.16)], 12).verschoben(*p, 0) for p in pfosten]
    ding(sc, [(summe(T), S.holz('#4b453f', '#1a1715', 1., 0, .35)), (summe(eisen + ketten), S.schwarzstahl(rost=.7)), (summe(kappen), kupfer())], (x, 0, 0))


def blitzmast(h=5., saat=0):
    """Dreibein aus Eisen, darauf die Kupferstange mit Fangringen und Spitzenkranz, Ableitung in den Fels."""
    fuss = [(math.cos(a) * h * .16, math.sin(a) * h * .16) for a in (.5, 2.6, 4.7)]
    E = [rohr([(*p, -.2), (p[0] * .15, p[1] * .15, h * .62)], h * .013, 7) for p in fuss] + [ring(h * .13 * (1 - q), h * .007, 24, 6).verschoben(0, 0, h * q * .62) for q in (.25, .55, .85)]
    K = [zylinder((0, 0, h * .5), (0, 0, h), h * .012, h * .004, 10)] + [ring(h * r, h * .008, 28, 6, 1.2).verschoben(0, 0, h * z) for r, z in ((.060, .70), (.075, .75), (.060, .80))]
    K += [rohr([(0, 0, h * .84), (math.cos(a) * h * .05, math.sin(a) * h * .05, h * .87), (math.cos(a) * h * .075, math.sin(a) * h * .075, h * .94)], [h * .006, h * .005, .002], 6, 8) for a in np.linspace(0, TAU, 7, endpoint=False)]
    K.append(rohr([(0, 0, h * .6), (h * .05, -h * .03, h * .25), (h * .10, -h * .10, 0), (h * .22, -h * .14, -.02)], h * .009, 7, 18))
    return [(summe(E), S.schwarzstahl(rost=.7)), (summe(K), kupfer())]


def schieferstapel(n=5):
    """Abgerutschte Schieferplatten."""
    r = []
    for i in range(n):
        rg = np.random.default_rng(i + 60)
        T, z = [], 0.
        for j in range(int(rg.integers(2, 6))):
            d = rg.uniform(.10, .26)
            k = umriss([(math.cos(a) * rg.uniform(.6, 1.), math.sin(a) * rg.uniform(.45, .8)) for a in np.sort(rg.uniform(0, TAU, 7))], d, .03)
            T.append(k.gedreht('x', 90).gedreht('y', rg.normal() * 6).gedreht('z', rg.normal() * 20).verschoben(rg.normal() * .16, rg.normal() * .16, z + d / 2))
            z += d * .95
        r.append([(summe(T), schiefer())])
    return r


def kohlenpfanne(sc, ort):
    """Eiserne Glutschale auf drei Beinen."""
    schale = drehteil([(.05, .55), (.26, .62), (.34, .78), (.31, .78), (.22, .66), (.0, .62)], 18)
    beine = [rohr([(math.cos(a) * .32, math.sin(a) * .32, -.1), (math.cos(a) * .18, math.sin(a) * .18, .60)], .022, 6) for a in (0., 2.1, 4.2)]
    ding(sc, [(summe([schale] + beine), S.schwarzstahl(rost=.6)), (steine((0, 0), .22, 12, (.05, .09), 3, .05).verschoben(0, 0, .70), S.glut('#ff5a14', '#ffc060', 6.))], ort)
    lampe(sc, (ort[0], ort[1], ort[2] + 1.1), '#ff8a3a', 45., .25)


def zwergentor():
    """Portal in der Nordwand: gestaffelte Rahmen, Kupferbeschläge, dahinter Schmiedeglut."""
    T = []
    for i in range(4):
        b, h = 5.2 - i * .85, 4.6 - i * .55
        T += [kasten(.55, .9, h, .05).verschoben(s * b / 2, i * .32, h / 2) for s in (-1, 1)]
        T += [kasten(b + .55, .9, .55, .05).verschoben(0, i * .32, h - .1), umriss([(-b * .42, 0), (b * .42, 0), (b * .18, .55), (-b * .18, .55)], .8, .05).verschoben(0, i * .32 + .1, h + .1)]
    T += [kasten(6.6 - i * 1.0, 2.6 - i * .5, .24, .04).verschoben(0, -.9 + i * .28, .12 + i * .22) for i in range(3)]
    K = [zeichen(i + 1, .5, .07, .05).gedreht('x', 90).verschoben(-2.2 + i * .88, -.47, 4.52) for i in range(6)] + [kasten(.10, .06, 3.2, .01).verschoben(s * 2.6, -.47, 2.2) for s in (-1, 1)]
    return [(summe(T), schiefer('#5f6873', '#2c333c', skala=.8)), (summe(K), kupfer()), (kasten(2.1, .1, 2.8, 0).verschoben(0, 1.45, 1.6), fensterlicht('#ff7a2a', 2.5))]


def bau(sc):
    tageslicht(sc, '#c4d4f4', 3.6, (-9, -7, 15), 4., ('#6c84ac', '#262c38', 1.05), ('#88a8e8', 1.2))
    gelaende_ = [
        lage('rock_ground_02', 5.5, '#8c9cb8', .66, .28, .8, .50, .9),
        lage('rocky_trail', 4.6, '#aebbd0', .74, .25, .7, .50, .9),
        lage('dark_rock', 5., '#b8c8e0', 3.2, .3, 1., .35),
        lage('slab_tiles', 4.4, '#a9bbd6', 1.75, .18, .9, .36)]
    z = gelaende(sc, hoehe, zonen, gelaende_, bruch=.6)
    wasser(sc, '#101a24', '#34485a', welle=2.6)
    gischt(sc)
    for i, x in enumerate((-5.5, 5.5)):
        kettenbruecke(sc, x, i)
    # Felswände links und rechts, der Fluss hat sie durchbrochen
    st = schiefer()
    for i, (x, y, b, h, d) in enumerate(((-10.7, 9.6, 15, 5.6, 90), (-10.9, -9.8, 15, 5.0, 90), (10.7, 10.2, 16, 5.4, -90), (11.0, -9.4, 14.6, 5.8, -90))):
        ding(sc, [(klippe(b, h, i + 2, .38, .8, 150, 60, .10, .30, .35), st)], (x, y, -.35), d)
    for i, x in enumerate((-9.4, 9.4)):
        ding(sc, [(klippe(12.5, 5.6, i + 8, .40, .8, 130, 60, .10, .3, .25), st)], (x, 19.3, -.35), -6 * (1 if x > 0 else -1))
    for i, x in enumerate((-9., 7.5)):      # vorn bricht der Boden in die Tiefe
        ding(sc, [(klippe(19, 9.4, i + 12, .42, .9, 170, 90, .16, .04, .02), st)], (x, -21.6 - i * .4, -9.7), i * 5 - 2)
    for i, x in enumerate((-13.6, 13.8)):
        ding(sc, [(klippe(7.5, 5.8, i + 15, .40, .7, 90, 60, .08, .2, .2), st)], (x, -19.2, -.5), -8 + i * 16)
    ding(sc, zwergentor(), (0, 18.9, .0))
    streue(sc, schieferstapel(), orte(110, z, lambda X, Y: (draussen(X, Y) > .55) * (np.abs(hoehe(X, Y)) < 1.2) * (np.abs(X) > np.where(Y > 16, 3.6, 0)), 2, .8), (.45, 1.15), 10)
    streue(sc, schieferstapel(), orte(80, z, lambda X, Y: hoehe(X, Y) > 3.6, 3, 1.1), (.7, 1.6), 8)
    streue(sc, felsen(5, schiefer(skala=1.4), .8, .7), orte(46, z, lambda X, Y: (np.abs(np.abs(Y) - 1.15) < .28) * (np.abs(np.abs(X) - 5.5) > 1.7), 6, .5), (.14, .36), 14)
    streue(sc, felsen(5, schiefer(skala=1.4), .8, .7), [(x, y, -.25) for x, y in ((-2.1, .2), (.6, -.3), (2.4, .35), (-8.4, -.1), (8.2, .25), (-11., .2), (11.4, -.3))], (.28, .5), 14)
    streue(sc, kiesel(6, S.fels('#5c6673', '#2a313a', 0., 2.)), orte(700, z, lambda X, Y: (.22 * innen(X, Y) + .8 * ufer(X, Y, .5)) * (np.abs(X) < 10)), (.03, .08), 20)
    streue(sc, gras(('#3c4640', '#6c786a'), hoch=.22, halme=18, weit=.16), orte(700, z, lambda X, Y: (draussen(X, Y) > .3) * (rauh(X, Y, .5, 7) > .1) + (hoehe(X, Y) > 3.8) * .5), (.7, 1.4))
    # Masten auf den Kanten, Ketten von Mast zu Mast
    maste = [(-10.9, 4.2, 5.2), (-11.0, 12.8, 6.0), (10.9, 7.2, 5.6), (11.0, 15.2, 6.0), (-10.9, -5.6, 5.4), (11.0, -6.8, 5.2), (-10.8, -14.6, 5.4), (10.9, -14.8, 5.8)]
    for i, (x, y, h) in enumerate(maste):
        ding(sc, blitzmast(h, i), (x, y, .0), i * 40)
    spitze = lambda m: (m[0], m[1], m[2] * .62)
    ding(sc, [(summe([kettenzug(spitze(maste[a]), spitze(maste[b]), 1.1, .17) for a, b in ((0, 1), (2, 3), (4, 6), (5, 7))]), S.schwarzstahl(rost=.7))])
    for ort in ((-3.4, 17.3, 0), (3.4, 17.3, 0), (-9.7, 2.4, 0), (9.7, 2.4, 0), (-9.7, -2.5, 0), (9.7, -2.5, 0)):
        kohlenpfanne(sc, ort)


def felsnadel(r, h, saat=0, schicht=1.2):
    """Freistehender Felsturm aus Schieferbänken."""
    a, v = np.linspace(0, TAU, 96, endpoint=False), np.linspace(0, 1, 110)
    U, V = np.meshgrid(a, v, indexing='ij')
    p = np.stack([np.cos(U) * r, np.sin(U) * r, V * h], -1).reshape(-1, 3)
    bank = np.floor(V * h / schicht + fraktal(p, .2, 2, saat).reshape(U.shape))
    ecke = np.floor(U / TAU * 14 + bank * .6)
    s = np.sin(bank * 127.1 + ecke * 311.7 + saat * 19.2) * 43758.5
    R_ = r * (1.25 - .62 * V ** .7) * (1 + .22 * fraktal(p, .22, 4, saat).reshape(U.shape)) + (s - np.floor(s) - .5) * schicht * .6
    return gitter(np.stack([np.cos(U) * R_, np.sin(U) * R_, V * h], -1), True, False, True)


SPITZE = (4.2, 43., 23.2)       # Hier schlägt der Blitz ein


def gewitter(r, x, y):
    ziel = bildort(GEMAELDE, SPITZE)
    r = tonung(himmelskante(r), '#0a1430', '#a4c0f0', .50)
    r = blitz(r, x, y, (.33, -.02), ziel, 5, .0014, aeste=7, hof=.045)
    return blitz(r, x, y, (.80, -.02), (.87, .16), 8, .0006, aeste=3, hof=.03, kraft=.5)


GEMAELDE = dict(
    auge=(-1.6, -15., 7.8), blick=(.5, 6., .6), brenn=21,
    himmel=('#0e121c', '#4a5a74'), wolken=('#121722', '#6c809c', .88),
    berge=(('#3a475a', .10),), dunst=('#55677f', 20., 62., .80),
    sonne=(.60, .10, .16, '#8aa4d8', .40), belichtung=1.12, nachher=gewitter)


def buehne(sc):
    fernland(sc, lambda X, Y: rauh(X, Y, .1, 5) * 1.2 - 1.5 + np.clip(np.abs(X) - 14, 0, 30) * .35 * (Y > 6), zonen, [lage('rock_ground_02', 14., '#8c9cb8', .6, .28, .8, .5)] * 4)
    st = schiefer(skala=.32)
    for i, (x, y, b, h, d) in enumerate(((-15., 20, 34, 27, 78), (-17, 48, 34, 36, 66), (15.5, 17, 30, 24, -80), (19, 46, 36, 34, -64), (-7, 72, 34, 22, 8), (18, 76, 40, 27, -10))):
        ding(sc, [(klippe(b, h, i + 20, 1.25, 3.4, 170, 120, .16, .34, .25), st)], (x, y, -2.), d)
    # Der große Fangturm auf seiner Felsnadel, mit Ketten an die Schluchtwände gebunden
    x, y, spitz = SPITZE
    ding(sc, [(felsnadel(6.0, 9., 4), st)], (x, y, -2.5))
    ding(sc, feste([('rund', 0, 0, 2.5, 6.4, 0), ('rund', -2.7, -1.2, 1.1, 7.6, 2.6), ('eck', 2.5, -.8, 2.2, 2.4, 4.6, 1.6)], schiefer('#5a6470', '#2a3038', skala=.7), kupfer(), 4, fensterlicht('#ff9a4a', 3.5), .40), (x, y, 6.2))
    ding(sc, blitzmast(11.4, 3), (x, y, spitz - 11.4))
    anker = [(-14., 26., 17.), (15.5, 24., 15.), (-16, 50., 24.), (19., 52., 24.)]
    ding(sc, [(summe([kettenzug((x, y, 15.), a, 5., .95, .26) for a in anker]), S.schwarzstahl(rost=.6))])
    lampe(sc, (x - 1.5, y - 3, spitz + 1.5), '#b8ccff', 15000., 1.)
    B.sonne(sc, (6, 14, 16), 2.4, '#9ab4ee', 6.)
