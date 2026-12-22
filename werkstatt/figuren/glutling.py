"""Flammenschädel: verkohlter Schädel, aus dem Feuer schlägt; ein versengtes Tuch ist um die Stirn geknotet. Hüpft und schnappt."""
from kit import *
from figuren.teile_e import *


@S._merk
def russknochen(z0=.42, z1=.92, glimmt=6.):
    """Knochen, der nach oben hin verkohlt und in den Rissen glüht."""
    b = S.Bau('russknochen')
    p = b.ort()
    x = b.n('ShaderNodeSeparateXYZ', {0: p})
    n = b.rausch(5, 6, .66)
    fein = b.rausch(26, 5, .65)
    c = b.misch(b.stufe(n, .38, .68), '#b39a72', '#5e4427')
    c = b.misch(b.math('MULTIPLY', b.stufe(fein, .48, .72), .6), c, '#33220f')
    hoch = b.math('ADD', x.outputs[2], b.math('MULTIPLY', x.outputs[1], .45))
    kohle = b.stufe(b.math('ADD', hoch, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .55)), z0, z1)
    c = b.misch(kohle, c, '#0f0b09')
    krumm = b.n('ShaderNodeVectorMath', {0: p, 1: b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 5}).outputs[1], 1: (.35, .35, .35)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
    riss = b.zellen(6.5, 'DISTANCE_TO_EDGE', 0, krumm)
    g = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(riss, .035, .0), b.stufe(kohle, .35, .9)), glimmt)
    c = b.misch(b.math('MULTIPLY', b.stufe(riss, .04, .0), b.math('ADD', b.math('MULTIPLY', kohle, .7), .18)), c, '#080504')
    ao = b.hoehlung(.10)
    c = b.misch(b.stufe(ao, .85, .30), c, '#120a06')
    m = b.fertig(c, .72, relief=b.math('ADD', b.math('MULTIPLY', fein, .6), b.math('MULTIPLY', b.stufe(riss, 0, .06), b.math('ADD', kohle, .25))), relief_staerke=.45, relief_weit=.02, glut=g, glutfarbe='#ff6a18')
    return leuchtmaske(m, b.math('MINIMUM', g, 1.))


def bau():
    kn = russknochen()
    w, oben, unten, ort = schaedelwesen(kn, gross=.80, mitte=.50, hoehe=1.35)
    # Glut in Augen, Nase und Rachen: kleiner heißer Kern in weichem Schein, tief in den Höhlen
    kern = S.glut('#ff7a1c', '#ffc060', 5., 14.)
    hof = schein('#f0480c', 2.0, .5)
    w.starr('augen', sum((kugel((.020, .015, .015), 10, 7, ort((g * .132, -.245, -.002))) for g in (1, -1)), LEER), 'kopf', kern)
    w.starr('augenschein', sum((kugel((.070, .050, .060), 14, 10, ort((g * .137, -.265, .003))) for g in (1, -1)), LEER) + kugel((.035, .030, .055), 10, 8, ort((0, -.33, -.15))), 'kopf', hof)
    w.starr('rachen', kugel((.12, .13, .10), 16, 10, ort((0, -.06, -.27))), 'kopf', schein('#e8480c', 2.4, .55))
    # Flammen: auf Scheitel und Hinterkopf, dazu Zungen aus den Augenhöhlen
    rg = np.random.default_rng(3)
    a = oben.normalen()
    moeglich = np.where((a[:, 2] > .15) & (oben.v[:, 2] > ort((0, 0, .12))[2]) & (oben.v[:, 1] > -.20))[0]
    zungen, orte = [], []
    while len(orte) < 17:
        i = rg.choice(moeglich)
        if all(np.linalg.norm(oben.v[i] - q) > .125 for q in orte):
            orte.append(oben.v[i])
            hinten = glattstufe(-.25, .30, oben.v[i][1])
            zungen.append(('kopf', oben.v[i] - a[i] * .03, .34 + .30 * hinten * rg.uniform(.7, 1.2), .10 + .03 * hinten, a[i] + (0, .3, 0)))
    zungen += [('kopf', ort((g * .15, -.32, .02)), .24, .045, (g * .4, -.7, .3)) for g in (1, -1)]
    feuer(w, zungen, saat=2)
    funken(w, 'kopf', ort((0, .1, .40)), 12, .26, .75, .012)
    # versengtes Stirntuch in Teamfarbe, hinten geknotet
    tuch = S.tuch(team='haupt', faden=4000.)
    w.starr('band', stirnband(oben, ort((0, 0, .235))[2], .175, neig=.045, ab=.018, saat=4), 'kopf', tuch)
    knoten = np.array([.05, umfang(oben, np.radians([174.]), ort((0, 0, .19))[2])[0] + .02, ort((0, 0, .19))[2]])
    w.starr('knoten', kugel((.065, .05, .055), 12, 9, knoten).genarbt(.02, 14), 'kopf', tuch)
    for i, (d, l) in enumerate((((.45, 1, -.25), .50), ((-.15, 1, -.55), .42))):
        w.starr(f'ende{i}', zipfelband(knoten, d, l, .15, saat=i + 3), 'kopf', tuch, schwung=flatterband(.06, 1.8))

    ruhe = Haltung().dreh('kopf', 'x', -20).dreh('kopf', 'y', 5)
    ruhe.dreh('kiefer', 'x', 10)

    def stehen(t):
        h = Haltung(ruhe)
        h.wurzel(0, 0, .05 + .035 * np.sin(TAU * t))
        return h.dreh('kopf', 'x', 3 * np.sin(TAU * t + 1)).dreh('kiefer', 'x', 5 * np.sin(TAU * t + 2))

    def huepfen(t):
        h = Haltung(ruhe)
        hub = np.sin(np.pi * t)
        h.wurzel(0, -.03 * np.sin(TAU * t), -.02 + .34 * hub)
        h.dreh('kopf', 'x', 12 - 22 * np.cos(np.pi * t)).dreh('kopf', 'y', 7 * np.sin(TAU * t)).dreh('kiefer', 'x', 24 * hub ** 1.5 - 8)
        h.extra.update(wind=.13, feuer=1.05)
        return h

    ducken = Haltung(ruhe).dreh('kopf', 'x', -16).dreh('kiefer', 'x', 26).wurzel(0, .16, .02)
    ducken.extra.update(feuer=1.45)
    sprung = Haltung(ruhe).dreh('kopf', 'x', 14).dreh('kiefer', 'x', 34).wurzel(0, -.42, .34)
    sprung.extra.update(feuer=1.75, wind=.12)
    biss = Haltung(ruhe).dreh('kopf', 'x', 34).dreh('kiefer', 'x', -8).wurzel(0, -.55, .06)
    biss.extra.update(feuer=1.6, wind=.05)

    def sterben(t):
        h = Haltung(ruhe)
        a, b = min(1, t / .45), np.clip((t - .3) / .7, 0, 1)
        b = b * b * (3 - 2 * b)
        h.dreh('kopf', 'x', 18 * a * (1 - b) + 8 * b).dreh('kopf', 'y', 84 * b).dreh('kiefer', 'x', 30 * b)
        h.extra.update(fall=max(t * .55, b))
        h.wurzel(.05 * b, -.10 * a)
        return absetzen(w, h, .14 * np.sin(np.pi * a) * (1 - b))

    ruhe_ende = misch(biss, ruhe, .8)
    return Einheit(w, 1.35, {'idle': (4, stehen), 'walk': (8, huepfen), 'windup': (4, A.folge((0, ruhe), (1, ducken))), 'strike': (5, A.folge((0, ducken), (.3, sprung), (.5, biss), (1, ruhe_ende))), 'die': (6, sterben)}, schritt=.95)
