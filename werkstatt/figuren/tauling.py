"""Seelenlicht: kleiner verhüllter Geist im Leichentuch, trägt ein mildes Licht in den knochigen Händen; der Saum löst sich auf und weht."""
from kit import *
from figuren.teile_e import *


@S._merk
def leichentuch(farbe='#a9a797', dunkel='#4f4d44', z0=.10, z1=.55):
    """Altes Leinen, das nach unten hin durchsichtig wird und schwach nachleuchtet."""
    b = S.Bau('leichentuch')
    p = b.ort()
    z = b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
    n = b.rausch(4, 5, .62)
    fa = b.rausch(1., 4, .55, 1.4, b.n('ShaderNodeMapping', {0: p, 3: (11, 11, 1.8)}).outputs[0])
    c = b.misch(b.stufe(n, .36, .70), farbe, dunkel)
    c = b.misch(b.stufe(fa, .54, .34, 0, .6), c, '#23231f')
    c = b.misch(b.stufe(b.hoehlung(.08), .75, .2, 0, .8), c, '#14140f')
    hell = b.stufe(b.math('ADD', z, b.math('MULTIPLY', b.math('SUBTRACT', fa, .5), .55)), z0, z1)
    a = b.math('MAXIMUM', hell, .0)
    g = b.math('MULTIPLY', b.math('SUBTRACT', 1., hell), .55)
    m = b.fertig(c, .9, relief=b.math('ADD', b.math('MULTIPLY', fa, 6.), n), relief_staerke=.45, relief_weit=.012, glut=g, glutfarbe='#b9d8c4', alpha=a)
    return leuchtmaske(m, b.math('MULTIPLY', g, a))


def bau():
    w = Wesen([('huefte', None, (0, .06, .55), (0, .04, .80)), ('brust', 'huefte', (0, .04, .80), (0, .0, 1.02)), ('kopf', 'brust', (0, .0, 1.02), (0, -.06, 1.32)), ('schweif', 'huefte', (0, .06, .55), (0, .16, .12)),
               ('oarm.L', 'brust', (.17, .0, .93), (.25, -.05, .74)), ('uarm.L', 'oarm.L', (.25, -.05, .74), (.09, -.27, .70)), ('hand.L', 'uarm.L', (.09, -.27, .70), (.03, -.36, .72))])
    w.h = 1.35
    leinen = leichentuch()
    team = S.tuch(team='haupt', faden=4000.)
    bein = S.knochen('#b5aa90', '#6b5a3c')

    def huelle(ringe, falten, tiefe, saat, nu=72, zack=0., offen=None):
        """Schlauch aus Tuch: ringe = [(Höhe, Radius x, Radius y, Mitte y)] von oben nach unten; offen = Winkel, ab dem er vorn klafft."""
        rg = np.random.default_rng(saat)
        R_ = np.array(ringe, float)
        T = np.linspace(0, 1, len(R_))
        F = np.linspace(0, 1, 24)
        K = np.stack([np.interp(F, T, R_[:, i]) for i in range(4)], 1)
        K = np.array([np.convolve(np.r_[k[0], k, k[-1]], [.25, .5, .25], 'valid') for k in K.T]).T
        W = np.linspace(0, TAU, nu, endpoint=False) if offen is None else np.linspace(offen, TAU - offen, nu)
        ph = rg.uniform(0, TAU, 4)
        P = np.zeros((nu, 24, 3))
        rand = zack * (rg.uniform(-1, 1, nu) * .5 + .5 * np.sin(W * 11 + ph[3]))
        for j, t in enumerate(F):
            f = tiefe * glattstufe(.05, .8, t) * (np.sin(W * falten + ph[0] + np.sin(W * 2 + ph[1])) * .6 + np.sin(W * falten * 1.7 + ph[2]) * .4)
            z, rx, ry, my = K[j]
            P[:, j] = np.stack([np.sin(W) * (rx + f), my - np.cos(W) * (ry + f), z + rand * t ** 5], 1)
        n = gitter(P, offen is None)
        n.f = [q[::-1] for q in n.f]
        return n

    def gewichte(n):
        """Hülle an Kopf, Brust, Hüfte und Schweif verteilen."""
        z = n.v[:, 2]
        n.w = np.zeros((len(z), len(w.namen)), np.float32)
        k, b, s = glattstufe(.98, 1.10, z), glattstufe(.70, .92, z), glattstufe(.50, .14, z)
        n.w[:, w.ix['kopf']] = k
        n.w[:, w.ix['brust']] = (1 - k) * b
        n.w[:, w.ix['schweif']] = (1 - k) * (1 - b) * s
        n.w[:, w.ix['huefte']] = (1 - k) * (1 - b) * (1 - s)
        return n

    def wallen(ruhe, v, h, phase):
        """Der Saum treibt wie unter Wasser und bleibt hinter der Bewegung zurück."""
        t = np.clip((.85 - ruhe[:, 2]) / .75, 0, 1) ** 1.6
        a = np.arctan2(ruhe[:, 0], -ruhe[:, 1])
        k = 1 - h.extra.get('fall', 0.)
        weg = np.stack([t * .050 * np.sin(TAU * phase + a * 2 - t * 3), t * (.045 * np.sin(TAU * phase - t * 4 + a) + h.extra.get('wind', 0.) * 1.6), t * .020 * np.sin(TAU * phase + a * 3)], 1) * k
        weg[:, 2] -= .62 * (1 - k) ** 2 * glattstufe(1.02, .72, ruhe[:, 2]) * np.maximum(v[:, 2] - .10, 0)        # das leere Tuch fällt in sich zusammen und liegt auf
        weg[:, 2] = np.maximum(weg[:, 2], .012 - v[:, 2] + .02 * t)
        return weg

    # inneres Gewand: löst sich nach unten auf
    kleid = gewichte(huelle([(1.02, .11, .10, .0), (.92, .19, .14, .02), (.72, .22, .18, .04), (.45, .25, .24, .08), (.22, .29, .30, .12), (.02, .33, .36, .18)], 8, .035, 3, zack=.10))
    w.teil('kleid', kleid.verdickt(.008), leinen, schwung=wallen)
    # Umhang mit Kapuze in Teamfarbe: vorn offen, tief ins Gesicht gezogen, zerschlissener Saum
    mantel = gewichte(huelle([(1.06, .13, .12, .03), (.95, .235, .185, .03), (.74, .275, .235, .06), (.52, .30, .30, .10), (.30, .33, .36, .15)], 9, .040, 7, zack=.13, offen=.62))
    w.teil('mantel', mantel.verdickt(.012), team, schwung=wallen)
    nu, nv = 40, 18
    P = np.zeros((nu, nv, 3))
    for i, a in enumerate(np.linspace(-1, 1, nu)):          # von der linken Wange über den Scheitel zur rechten
        for j, t in enumerate(np.linspace(0, 1, nv)):       # von der Kante vorn nach hinten in den Nacken, dort geschlossen
            w_ = a * np.radians(118 + 60 * glattstufe(.35, .85, t))
            r = .205 * (1 - .10 * t) * (1 - glattstufe(.72, 1.0, t) * .92)
            vorn = -.215 - .035 * np.cos(w_ * 1.5) + .06 * abs(a) ** 3
            P[i, j] = (np.sin(w_) * r * .90, vorn + t * .47 + .02 * np.sin(a * 9 + t * 4), 1.155 + np.cos(w_) * r * 1.12 + .035 * np.exp(-((t - .30) / .25) ** 2) * np.cos(w_) - .10 * t ** 2)
    kapuze_ = gitter(P)
    if (kapuze_.normalen()[(nu // 2) * nv + 5][2]) < 0: kapuze_.f = [q[::-1] for q in kapuze_.f]
    kapuze_ = kapuze_.genarbt(.008, 9, 2)

    def einsinken(ruhe, v, h, phase):
        """Kopf und Kapuze sinken am Ende gemeinsam zusammen."""
        weg = np.zeros_like(v)
        weg[:, 2] = -.30 * h.extra.get('fall', 0.) ** 2 * np.maximum(v[:, 2] - .22, 0)
        return weg
    w.starr('kapuze', kapuze_.verdickt(.014), 'kopf', team, schwung=einsinken)
    # im Dunkel der Kapuze: ein schmales, eingefallenes Totengesicht, von unten beschienen
    oben, unten = schaedel()
    k = np.array([.265, .27, .30])
    for n, name in ((oben, 'gesicht'), (unten, 'kinn')): w.starr(name, n.skaliert(*k).gedreht('x', 10).verschoben(0, -.045, 1.165), 'kopf', bein, schwung=einsinken)
    w.starr('augen', sum((kugel(.0055, 8, 6, (g * .036, -.130, 1.165)) for g in (1, -1)), LEER), 'kopf', S.glut('#7fb898', '#a8d8b8', 1.3), schwung=einsinken)
    # Arme, Hände, Licht
    for g, q in ((1, '.L'), (-1, '.R')):
        a, b, c = (w.G[n + q][0] for n in ('oarm', 'uarm', 'hand'))
        aermel = rohr([a, (a + b) / 2 + v3(g * .02, 0, 0), b, b * .45 + c * .55], [.075, .085, .095, .115], 16, 14, deckel=False).genarbt(.008, 11)
        aermel.w = np.zeros((len(aermel.v), len(w.namen)), np.float32)
        t = glattstufe(-.02, -.12, aermel.v[:, 1])
        aermel.w[:, w.ix['uarm' + q]], aermel.w[:, w.ix['oarm' + q]] = t, 1 - t
        w.teil('aermel' + q, aermel.verdickt(.008), S.tuch('#8f8c7c', '#3f3d35', dreck=.5, faden=4000.))
        hand = kapsel(b, c, .020, .016, 8) + kugel((.030, .034, .016), 10, 7, c + v3(-g * .012, -.020, .0))
        for i in range(4):
            f0 = c + v3(-g * (-.018 + .013 * i), -.045, .002)
            hand = hand + rohr([f0, f0 + v3(-g * .012, -.040, .012), f0 + v3(-g * .020, -.060, .045)], [.0085, .0075, .004], 6, 7)
        hand = hand + rohr([c + v3(g * .018, -.02, .0), c + v3(g * .026, -.045, .025), c + v3(g * .012, -.058, .055)], [.009, .008, .004], 6, 7)
        w.starr('hand' + q, hand, 'uarm' + q, bein)
    licht = (0, -.375, .775)
    schwebend(w, 'lichtkern', stein((.030, .030, .042), 4, .2, 10), S.glut('#e8f4d8', '#ffffff', 7.), 'brust', licht, 'licht', 1.)
    schwebend(w, 'lichtschein', kugel(.13, 18, 12), schein('#a8d8b8', 1.5, .55), 'brust', licht, 'licht', 1.)
    seele = flamme('#f0fae0', '#9cc8ac', '#3c6a5c', 2.2, .7)
    feuer(w, [('brust', np.array(licht) + (x, 0, -.02), hh, .045, (x, 0, 1)) for x, hh in ((-.012, .17), (.016, .13), (0, .21))], seele, 'seele', 'licht', 1., 4, lehnen=3.)
    funken(w, 'huefte', (0, .10, .10), 9, .28, .85, .0075, S.glut('#a8d0b4', '#eefae8', 4.), 'irrlichter', 'licht', 1., 6)

    ruhe = Haltung().dreh('brust', 'x', 7).dreh('kopf', 'x', -4)

    def schweben(t):
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        h = Haltung(ruhe).wurzel(0, 0, .10 + .030 * s)
        h.dreh('brust', 'x', 2.5 * c).dreh('kopf', 'x', -3 * c).dreh('kopf', 'y', 4 * s)
        h.extra.update(licht=1 + .10 * s)
        return h

    def gleiten(t):
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        h = Haltung(ruhe).wurzel(.05 * s, 0, .12 + .05 * np.sin(TAU * t + 1))
        h.dreh('huefte', 'x', 15).dreh('huefte', 'y', 7 * c).dreh('brust', 'z', 6 * s).dreh('kopf', 'x', -13).dreh('schweif', 'x', 24 + 7 * c).dreh('schweif', 'y', -9 * s)
        h.extra.update(licht=1., wind=.09)
        return h

    bergen = Haltung(ruhe).dreh('brust', 'x', 24).dreh('kopf', 'x', 16).dreh('huefte', 'x', 8).wurzel(0, .10, .04)
    for q, g in (('.L', 1), ('.R', -1)): bergen.dreh('oarm' + q, 'z', -g * 14).dreh('uarm' + q, 'x', 12)
    bergen.extra.update(licht=.55)
    geben = Haltung(ruhe).dreh('brust', 'x', -22).dreh('kopf', 'x', -14).dreh('schweif', 'x', 26).wurzel(0, -.34, .30)
    for q, g in (('.L', 1), ('.R', -1)): geben.dreh('oarm' + q, 'z', g * 38).dreh('oarm' + q, 'x', -52).dreh('uarm' + q, 'z', g * 52)
    geben.extra.update(licht=2.4, wind=.05)

    def vergehen(t):
        """Das Licht erlischt, das leere Tuch sinkt zusammen."""
        b = np.clip((t - .10) / .90, 0, 1)
        b = b * b * (3 - 2 * b)
        h = Haltung(ruhe)
        h.dreh('huefte', 'x', 80 * b).dreh('schweif', 'x', -10 * b).dreh('brust', 'x', 12 * b).dreh('kopf', 'x', -20 * b).dreh('kopf', 'y', 24 * b)
        for q, g in (('.L', 1), ('.R', -1)): h.dreh('oarm' + q, 'z', g * 30 * b).dreh('oarm' + q, 'x', -74 * b)
        h.extra.update(fall=b, licht=1 - t)
        liegt = absetzen(w, Haltung(h), .03).ort
        return h.wurzel(*(np.array([0, 0, .10]) * (1 - b) + liegt * b))

    return Einheit(w, 1.35, {'idle': (4, schweben), 'walk': (8, gleiten), 'windup': (4, A.folge((0, ruhe), (1, bergen))), 'strike': (5, A.folge((0, bergen), (.38, geben), (.62, geben), (1, misch(geben, ruhe, .8)))), 'die': (6, vergehen)}, schritt=1.0)

