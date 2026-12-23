"""Frostschädel: Schädel aus trübem Eis, Kristalle brechen aus dem Scheitel, ein steif gefrorenes Nackentuch unter rostigem Reif. Schlittert wie auf Eis."""
from kit import *
from figuren.teile_e import *


@S._merk
def eisknochen():
    """Bein im Eis: trübblau, in den Höhlen tief dunkel, auf den Flächen, die nach oben zeigen, verschneit."""
    b = S.Bau('eisknochen')
    p = b.ort()
    n = b.rausch(4, 6, .62, .6)
    fein = b.rausch(30, 5, .65)
    sprung = b.zellen(5.5, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: p, 1: b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 4}).outputs[1], 1: (.3, .3, .3)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0])
    c = b.misch(b.stufe(n, .34, .68), '#8fb0bf', '#3b6076')
    c = b.misch(b.stufe(sprung, .03, .0, 0, .75), c, '#dbeef5')
    ao = b.hoehlung(.10)
    c = b.misch(b.stufe(ao, .85, .30), c, '#0d1e2a')
    oben_ = b.n('ShaderNodeSeparateXYZ', {0: b.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    reif = b.stufe(b.math('ADD', oben_, b.math('MULTIPLY', b.math('SUBTRACT', fein, .5), 1.3)), .55, .95)
    c = b.misch(reif, c, '#dfe8ec')
    rauh = b.math('ADD', .20, b.math('MULTIPLY', reif, .6))
    return b.fertig(c, rauh, haut=.22, glanz=.4, relief=b.math('ADD', b.math('ADD', n, b.math('MULTIPLY', fein, .5)), b.math('MULTIPLY', b.stufe(sprung, 0, .06), .5)), relief_staerke=.5, relief_weit=.02)


def bau():
    eis = eisknochen()
    klar = gletschereis()
    w, oben, unten, ort = schaedelwesen(eis, gross=.80, mitte=.50, hoehe=1.35, wuchs=(1.04, 1., 1.))
    w.starr('augen', sum((kugel((.015, .012, .012), 9, 7, ort((g * .132, -.245, -.002))) for g in (1, -1)), LEER), 'kopf', S.glut('#9fdcf6', '#f0fcff', 6.))
    w.starr('augenschein', sum((kugel((.068, .050, .058), 14, 10, ort((g * .137, -.262, .0))) for g in (1, -1)), LEER), 'kopf', schein('#4fb0dc', 1.5, .7))
    # Kristallkamm: vom Stirnbein nach hinten, die großen Zacken stehen schräg nach hinten oben
    kamm = LEER
    for i, (x, y, z, l, r, vor, seit) in enumerate(((0, -.20, .43, .34, .062, 6, 0), (.13, -.06, .44, .46, .075, 20, 20), (-.12, -.04, .45, .52, .080, 24, -18), (.02, .13, .45, .62, .092, 38, 4), (.22, .14, .36, .38, .066, 40, 44), (-.23, .16, .34, .42, .068, 44, -46), (.08, .32, .33, .46, .076, 62, 12), (-.12, .34, .28, .36, .062, 72, -16), (.26, -.10, .30, .24, .046, 8, 58), (-.27, -.08, .30, .22, .044, 6, -60))):
        kamm = kamm + kristall(l, r, i + 3).verschoben(0, 0, -.06).gedreht('x', -vor).gedreht('y', seit).verschoben(*ort((x, y, z)))
    w.starr('kamm', kamm, 'kopf', klar, glatt=False)
    # Zapfen an Jochbein und Kinn
    unten_p = [ort((np.sin(a) * .20, -.02 - np.cos(a) * .30, -.44)) for a in np.radians((-70, -48, -26, -4, 20, 42, 66))]
    w.starr('bart', zapfen(unten_p, .20, .030, 5), 'kiefer', klar)
    w.starr('zapfen', zapfen([ort((g * .30, y, -.10)) for g in (1, -1) for y in (-.16, -.06, .04)], .15, .022, 8), 'kopf', klar)
    # rostiger Reif mit gefrorenem Nackentuch
    P = haube_um(oben, ort((0, .06, .0)), lambda a: 27 - 7 * np.cos(a), ab=.010, nu=64, nv=20)
    zr = ort((0, 0, .20))[2]
    reif = gitter(P[:, :3], True)
    reif.f = [f[::-1] for f in reif.f]
    w.starr('reif', reif.verdickt(-.022), 'kopf', S.eisen(farbe='#6f6a64', dunkel='#3a3430', rost=1., kante=.4))
    bogen = np.radians(np.linspace(62, 298, 44))
    ro = umfang(oben, bogen, zr - .02) + .016
    P = np.zeros((44, 12, 3))
    rg = np.random.default_rng(2)
    zack = rg.uniform(.0, .16, 44)
    for j, t in enumerate(np.linspace(0, 1, 12)):
        falte = .035 * np.sin(np.linspace(0, 34, 44)) * t
        weit = ro + .10 * t ** 1.4 + falte
        P[:, j] = np.stack([np.sin(bogen) * weit, -np.cos(bogen) * weit + .10 * t * t, zr - .02 - .03 - t * (.52 - zack * t ** 4)], 1)
    tuch = gitter(P)
    tuch.f = [f[::-1] for f in tuch.f]
    w.starr('nackentuch', tuch.verdickt(.014), 'kopf', S.tuch(team='haupt', faden=4000.))
    saum = [P[i, 9] * (1, 1, 1) for i in range(2, 43, 4)]
    w.starr('saumeis', zapfen(saum, .16, .022, 11), 'kopf', klar)

    ruhe = Haltung().dreh('kopf', 'x', -18).dreh('kopf', 'y', -4).dreh('kiefer', 'x', 5)

    def stehen(t):
        h = Haltung(ruhe).wurzel(0, 0, .12 + .025 * np.sin(TAU * t))
        return h.dreh('kopf', 'z', 5 * np.sin(TAU * t)).dreh('kiefer', 'x', 3 * np.sin(TAU * t + 1.5))

    def schlittern(t):
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        h = Haltung(ruhe).wurzel(.10 * s, 0, .09 + .045 * abs(c))
        return h.dreh('kopf', 'x', 13).dreh('kopf', 'y', 15 * c).dreh('kopf', 'z', -15 * c).dreh('kiefer', 'x', 4 + 4 * s)

    heben = Haltung(ruhe).dreh('kopf', 'x', -20).dreh('kiefer', 'x', 22).wurzel(0, .12, .26)
    stoss = Haltung(ruhe).dreh('kopf', 'x', 78).dreh('kiefer', 'x', -4).wurzel(0, -.50, .10)

    def zerbrechen(t):
        b = np.clip((t - .15) / .85, 0, 1)
        b = b * b * (3 - 2 * b)
        h = Haltung(ruhe).wurzel(-.06 * b, .05 * b)
        h.dreh('kopf', 'x', -30 * b).dreh('kopf', 'y', -72 * b).dreh('kiefer', 'x', 38 * b)
        h.extra.update(fall=b)
        return absetzen(w, h, .10 * np.sin(np.pi * min(1, t * 1.6)) * (1 - b))

    return Einheit(w, 1.35, {'idle': (4, stehen), 'walk': (8, schlittern), 'windup': (4, A.folge((0, ruhe), (1, heben))), 'strike': (5, A.folge((0, heben), (.35, stoss), (.6, stoss), (1, misch(stoss, ruhe, .8)))), 'die': (6, zerbrechen)}, schritt=1.1)
