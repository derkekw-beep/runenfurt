"""Goblin-Kriegsmaschine: genieteter Kessel auf zwei Eisenbeinen, Kreissäge und Greifzange als Arme, Mörser und Schlot hinten, im Kessel steht ein Goblin an den Hebeln."""
from kit import *
from figuren.teile_f import *
Z = v3(0, 0, 1)


def summe(teile):
    return sum(teile, LEER)


def gelenk(ort, r=.09, breit=.16, achse=(1, 0, 0)):
    """Bolzen mit Scheiben und Mutter."""
    n = zylinder((0, 0, -breit / 2), (0, 0, breit / 2), r, None, 18, .012) + zylinder((0, 0, -breit / 2 - .03), (0, 0, breit / 2 + .03), r * .42, None, 6, .006)
    return n.matrix(ausrichten(Z, achse), ort)


def strebe(a, b, r=.045, ab=.055):
    """Zwei parallele Eisenlaschen mit Kolbenstange dazwischen."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = norm(b - a)
    q = norm(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
    q = v3(1, 0, 0) - d * d[0] if abs(d[0]) < .9 else q
    q = norm(q)
    L = np.linalg.norm(b - a)
    M = np.stack([q, np.cross(d, q), d], 1)
    lasche = umriss([(r * x, z * L) for x, z in ((-.8, -.04), (.8, -.04), (1.15, .12), (.85, .5), (1.1, .88), (.8, 1.04), (-.8, 1.04), (-1.1, .88), (-.85, .5), (-1.15, .12))], .022, .006).gedreht('z', 90)
    n = summe([lasche.verschoben(g * ab, 0, 0) for g in (1, -1)]) + summe([kugel(.013, 7, 5, (g * (ab + .014), 0, z * L)) for g in (1, -1) for z in (.15, .32, .68, .85)])
    return n.matrix(M, a)


def kolben(a, b, r=.032):
    """Bronzener Zylinder mit blanker Stange."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = a + (b - a) * .55
    return zylinder(a, m, r, r, 14, .006) + zylinder(a + (m - a) * .9, m + (b - a) * .02, r * 1.18, None, 14, .004), zylinder(m, b, r * .5, None, 10)


def saegeblatt(r=.36, zaehne=20):
    """Kreissäge in der y-z-Ebene um den Ursprung."""
    P = []
    for i in range(zaehne):
        a = i / zaehne * TAU
        for da, k in ((0, .84), (.03, 1.), (.16, .93)):
            P.append((k * r * np.cos(a + da), k * r * np.sin(a + da)))
    return umriss(P, .018, .012).gedreht('z', 90)


KNOCHEN_ = [('kessel', None, (0, 0, 1.10), (0, 0, 2.0)), ('ob.L', 'kessel', (.42, .06, 1.18), (.60, -.26, .82)), ('un.L', 'ob.L', (.60, -.26, .82), (.60, .20, .40)), ('mf.L', 'un.L', (.60, .20, .40), (.60, .02, .10)), ('fuss.L', 'mf.L', (.60, .02, .10), (.60, -.30, .0)),
            ('sa1', 'kessel', (-.54, -.12, 1.66), (-.92, -.22, 1.52)), ('sa2', 'sa1', (-.92, -.22, 1.52), (-.88, -.84, 1.42)), ('blatt', 'sa2', (-.88, -.84, 1.42), (-1.0, -.84, 1.42)),
            ('ga1', 'kessel', (.54, -.12, 1.66), (.92, -.20, 1.50)), ('ga2', 'ga1', (.92, -.20, 1.50), (.80, -.72, 1.34)), ('za', 'ga2', (.80, -.72, 1.34), (.90, -1.05, 1.34)), ('zb', 'ga2', (.80, -.72, 1.34), (.70, -1.05, 1.34)),
            ('moerser', 'kessel', (-.24, .44, 1.80), (-.24, .20, 2.30))]


def kesselleib(w):
    """Der Kessel: verbeulte Bleche, Bänder, Niete, Ofentür mit Glut, Schilde in Teamfarbe am Rand, Schlot, Rohre."""
    eisen_, dunkel, bronze_ = S.eisen('#6a645c', '#35302b', rost=.95), S.schwarzstahl(rost=.8), S.bronze()
    profil = [(.10, .93), (.30, .97), (.46, 1.08), (.555, 1.26), (.585, 1.46), (.565, 1.66), (.525, 1.84), (.515, 1.94)]
    r_bei = lambda z: np.interp(z, [p[1] for p in profil], [p[0] for p in profil])
    leib = drehteil(profil, 44, deckel=False).genarbt(.016, 5, 3)
    w.starr('leib', leib.verdickt(.03), 'kessel', eisen_)
    w.starr('innen', drehteil([(0, 1.70), (.50, 1.72)], 30), 'kessel', S.glatt('#0c0a08', .9))
    baender = summe([ring(r_bei(z) + .008, .016, 44, 6, q).verschoben(0, 0, z) for z, q in ((1.12, 2.2), (1.46, 3.2), (1.78, 2.2))]) + ring(.53, .040, 44, 8).verschoben(0, 0, 1.95)
    niete = summe([kugel(.017, 7, 5, (np.sin(a) * (r_bei(z) + .026), -np.cos(a) * (r_bei(z) + .026), z)) for z in (1.12, 1.46, 1.78) for a in np.linspace(0, TAU, 25)[:24]])
    stoesse = summe([rohr([(np.sin(a) * (r_bei(z) + .004), -np.cos(a) * (r_bei(z) + .004), z) for z in np.linspace(z0, z1, 6)], .013, 5) for a, z0, z1 in ((.9, 1.12, 1.46), (2.2, 1.46, 1.78), (3.3, 1.12, 1.46), (4.4, 1.46, 1.78), (5.4, 1.12, 1.46))])
    w.starr('baender', baender + niete + stoesse, 'kessel', dunkel)
    flicken = LEER
    for a, z, b, h_, neig in ((1.45, 1.30, .22, .20, 9), (3.9, 1.62, .26, .18, -7), (5.0, 1.28, .20, .22, 12)):
        g = np.array([[(np.sin(a + x) * (r_bei(z + y) + .016), -np.cos(a + x) * (r_bei(z + y) + .016), z + y) for y in np.linspace(-h_ / 2, h_ / 2, 4)] for x in np.linspace(-b, b, 6)])
        flicken = flicken + gitter(g).verdickt(.016).gedreht('y', neig, g.reshape(-1, 3).mean(0))
        flicken = flicken + summe([kugel(.014, 6, 4, g[i, j] * (1.02, 1.02, 1)) for i in (0, 5) for j in (0, 3)])
    w.starr('flicken', flicken, 'kessel', S.eisen('#5a4a3c', '#2c2018', rost=1.))
    # Ofentür wie ein Rachen
    glut = kasten(.40, .10, .20, .02).verschoben(0, -.52, 1.27)
    zahn = summe([zylinder((x, -.60, z0), (x * .94, -.60, z1), .034, .008, 7) for x in np.linspace(-.16, .16, 5) for z0, z1 in ((1.40, 1.27), (1.14, 1.25))])
    rahmen = rohr([(-.23, -.56, 1.15), (-.24, -.565, 1.30), (-.20, -.57, 1.42), (0, -.60, 1.45), (.20, -.57, 1.42), (.24, -.565, 1.30), (.23, -.56, 1.15), (0, -.585, 1.11), (-.23, -.56, 1.15)], .030, 8, 40)
    w.starr('glut', glut, 'kessel', S.glut('#e03a04', '#ff8a30', 2.6))
    w.starr('rachen', zahn + rahmen, 'kessel', dunkel)
    # Schlot, Dampfrohre
    schlot = drehteil([(.095, 1.62), (.090, 2.42), (.13, 2.44), (.14, 2.52), (.10, 2.54), (.08, 2.50)], 18, deckel=False).verdickt(.012).verschoben(.22, .46, 0).gedreht('x', -5, (0, .46, 1.6))
    schlotreifen = summe([ring(.10, .012, 20, 6, 1.8).verschoben(.22, .46, z) for z in (1.95, 2.2)]).gedreht('x', -5, (0, .46, 1.6))
    w.starr('schlot', schlot + schlotreifen, 'kessel', dunkel)
    w.starr('schlotglut', stein((.075, .075, .05), 4, .3, 12).verschoben(.22, .54, 2.50), 'kessel', S.glut('#ff5a10', '#ffb050', 5.))
    rohre = rohr([(.40, .38, 1.30), (.60, .42, 1.42), (.56, .40, 1.70), (.40, .36, 1.86)], .030, 9, 20) + rohr([(-.42, -.36, 1.62), (-.60, -.40, 1.50), (-.60, -.34, 1.30), (-.46, -.30, 1.18)], .026, 9, 20)
    w.starr('rohre', rohre, 'kessel', bronze_)
    # Schildkranz am Rand
    for i, a in enumerate((-62, -22, 22, 62, 118, 180, 242)):
        breit = .185
        platte = umriss([(-breit, -.16), (0, -.23), (breit, -.16), (breit * 1.02, .14), (breit * .6, .19), (0, .16), (-breit * .6, .19), (-breit * 1.02, .14)], .026, .008, lambda x, z: 1.05 * x * x).genarbt(.006, 9, i)
        nagel = summe([kugel(.018, 7, 5, (x, -.016 + 1.05 * x * x, z)) for x, z in ((-.14, .10), (.14, .10), (-.14, -.12), (.14, -.12), (0, 0))])
        lage = lambda n: n.gedreht('y', (4, -6, 5, -4, 7, -3, 5)[i]).gedreht('x', -7).verschoben(0, -.60, 1.86 + .015 * (i % 2)).gedreht('z', a)
        w.starr(f'schild{i}', lage(platte), 'kessel', S.teammetall())
        w.starr(f'schildnagel{i}', lage(nagel), 'kessel', dunkel)
    # Hebel
    hebel = summe([rohr([(g * .21, -.30, 1.70), (g * .22, -.33, 1.95), (g * .21, -.30, 2.13)], .015, 7, 8) for g in (1, -1)])
    w.starr('hebel', hebel, 'kessel', dunkel)
    w.starr('knaeufe', summe([kugel(.032, 10, 8, (g * .21, -.30, 2.14)) for g in (1, -1)]), 'kessel', bronze_)
    # Trophäen: Schädel an der Kette
    kette = summe([ring(.022, .007, 9, 5).gedreht('x', 90 * (j % 2)).gedreht('y', 90).verschoben(.30, -.545, 1.44 - .035 * j) for j in range(5)])
    w.starr('kette', kette, 'kessel', dunkel)
    w.starr('trophaee', totenschaedel(.016).skaliert(.95).gedreht('z', 24).verschoben(.30, -.60, 1.18), 'kessel', S.knochen())


def beinwerk(w):
    """Zwei Eisenbeine mit nach vorn geknickten Knien, Kolben und dreizehigen Klauenfüßen."""
    eisen_, dunkel, bronze_ = S.eisen('#6a645c', '#35302b', rost=.95), S.schwarzstahl(rost=.8), S.bronze()
    G = w.G
    w.paar('huefte', gelenk(G['ob.L'][0], .155, .28), 'ob', dunkel)
    for k, r, ab in (('ob', .098, .088), ('un', .086, .076), ('mf', .074, .064)):
        a, b = G[k + '.L']
        w.paar('strebe_' + k, strebe(a, b, r, ab), k, eisen_)
        w.paar('gelenk_' + k, gelenk(b, (.120, .105, .090)[('ob', 'un', 'mf').index(k)], .25), k, dunkel)
    a, b = G['un.L']
    zyl, stange = kolben(a + (b - a) * .12 + (0, .10, .07), b + (0, -.02, .09), .046)
    w.paar('zylinder', zyl, 'un', bronze_)
    w.paar('stange', stange, 'un', S.eisen(rost=.1))
    # Knieplatten in Teamfarbe
    knie = umriss([(-.10, -.13), (0, -.19), (.10, -.13), (.115, .08), (0, .15), (-.115, .08)], .03, .010, lambda x, z: 2. * x * x + .6 * z * z).gedreht('x', -18).verschoben(*(G['un.L'][0] + (0, -.125, .02)))
    w.paar('knieplatte', knie, 'ob', S.teammetall())
    f = G['fuss.L'][0]
    sohle = kasten(.26, .34, .08, .025).verschoben(f[0], f[1] - .04, .045)
    klauen = summe([rohr([(f[0] + dx * .4, f[1] - .12, .07), (f[0] + dx, f[1] - .30, .09), (f[0] + dx * 1.25, f[1] - .44, .005)], [.058, .052, .006], 9, 12) for dx in (-.13, 0, .13)]) + rohr([(f[0], f[1] + .08, .07), (f[0], f[1] + .20, .08), (f[0], f[1] + .28, .005)], [.045, .036, .006], 9, 10)
    w.paar('fuss', sohle + klauen, 'fuss', dunkel)


def armwerk(w):
    """Rechts die Kreissäge mit Schutzblech und Riemen, links die Greifzange."""
    eisen_, dunkel, bronze_ = S.eisen('#6a645c', '#35302b', rost=.95), S.schwarzstahl(rost=.8), S.bronze()
    G = w.G
    for a, b in (('sa1', 'sa2'), ('ga1', 'ga2')):
        w.starr('schulter' + a, kugel(.12, 16, 10, G[a][0]) + gelenk(G[a][0], .10, .26, G[a][1] - G[a][0]), a, dunkel)
        w.starr('arm' + a, strebe(*G[a], .070, .055), a, eisen_)
        w.starr('ellbogen' + a, gelenk(G[b][0], .095, .20, (0, .2, 1)), a, dunkel)
        w.starr('arm' + b, strebe(*G[b], .060, .048), b, eisen_)
        zyl, stange = kolben(G[b][0] + (0, -.06, .10), G[b][1] + (0, .12, .09), .030)
        w.starr('zyl' + b, zyl, b, bronze_)
        w.starr('stange' + b, stange, b, S.eisen(rost=.1))
    c = G['blatt'][0]
    w.starr('achse', gelenk(c, .075, .22), 'sa2', dunkel)
    w.starr('blatt', saegeblatt().verschoben(*(c - (.02, 0, 0))) + ring(.13, .012, 20, 6).gedreht('y', 90).verschoben(*(c - (.035, 0, 0))), 'blatt', S.eisen('#8d8f92', '#4a4644', rost=.45))
    a = np.radians(np.linspace(20, 170, 14))
    blech = gitter(np.array([[(c[0] - .02 + x, c[1] + np.cos(t) * r, c[2] + np.sin(t) * r) for x, r in ((-.055, .30), (-.055, .40), (.055, .40), (.055, .30))] for t in a])).verdickt(.012)
    w.starr('schutzblech', blech, 'sa2', S.teammetall())
    for k, g in (('za', 1), ('zb', -1)):
        p = G[k][0]
        zange = rohr([p, p + (g * .13, -.12, 0), p + (g * .15, -.30, 0), p + (g * .01, -.46, 0)], [.052, .050, .040, .008], 9, 18, quer=1.5)
        zange = zange + summe([zylinder(p + (g * x, y, 0), p + (g * (x - .07), y - .01, 0), .018, .002, 6) for x, y in ((.125, -.20), (.135, -.28), (.10, -.36))])
        w.starr('zange' + k, zange, k, dunkel)
    w.starr('zangennabe', gelenk(G['za'][0], .085, .16, Z), 'ga2', bronze_)
    p, q = G['moerser']
    rohr_ = drehteil([(0, -.10), (.10, -.08), (.15, .0), (.15, .16), (.125, .20), (.125, .50), (.165, .54), (.165, .62), (.105, .62), (.10, .30)], 22, deckel=False)
    w.starr('moerser', rohr_.matrix(ausrichten(Z, q - p), p), 'moerser', S.bronze(rost=.4))
    w.starr('moerserseele', drehteil([(0, .34), (.10, .34)], 16).matrix(ausrichten(Z, q - p), p), 'moerser', S.glatt('#060504', .95))
    w.starr('moerserbock', strebe((-.24, .40, 1.62), p + (0, .02, .06), .06, .17), 'kessel', dunkel)


def lenker():
    """Der Goblin im Kessel: Blechkappe, Lederwams, Hände an den Hebeln."""
    grimm = Gesicht(goblingesicht()).ohren(1.05, .30, .60).braue(.6, .8)
    fig = goblin(1.34, wichthaut('#5c5e36', '#867e50', '#272b18', '#7a4630', russ=.5), grimm, {'kopf': (1.45, 1.52, 1.6), 'oarm': (1.08, 1.0), 'uarm': (1.14, 1.08)}, auge=('#d89a18', '#b09858', 1.), saat=71, zaehne=5, hauer=.10)
    fig.t_haut.netz = fig.koerper.teil(fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R') < .7)
    hemd(fig, S.leder('#50392a', '#20130b'), .016, .60, .52)
    halstuch(fig, ab=.026)
    kappe(fig, S.eisen('#7a746a', '#3a342e', rost=1.), S.bronze(), 1.10, -14)
    lederriemen(fig, 'L', breite=.05, ab=.030)
    for q in 'LR':
        schienen(fig, S.leder('#33221a'), ('uarm',), .014, .25, .95, q)
    return fig


def bau():
    w = Wesen(KNOCHEN_)
    w.fuss = ['fuss.L', 'fuss.R']
    kesselleib(w)
    beinwerk(w)
    armwerk(w)
    w.h = 2.75
    fig = lenker()
    versatz = np.array([0, .10, 1.24])

    def steuern(vor, dreh=0., kopf=0.):
        h = Haltung().rumpf(vor, dreh=dreh).kopf(-vor * .8, dreh=kopf)
        h.boden = False
        for q, g in (('L', 1), ('R', -1)):
            lege(fig, h, q, np.array([g * .21, -.30, 2.11]) - versatz, (0, 0, 1), pol=(1, .5, -.4)).faust(q)
        return h
    hocke = lambda k, v=0.: {'ob': -v - k, 'un': 1.75 * k, 'mf': -.75 * k + v}

    def beine(h, links, rechts):
        for q, (k, v) in (('.L', links), ('.R', rechts)):
            for n, a in hocke(k, v).items():
                h.dreh(n + q, 'x', a)
        return h

    def geruest(k=4., kipp=0., dreh=0., saege=(0, 0), zange=(0, 0), auf=0., spin=0., moerser=0., schritt=(0, 0)):
        """Haltung der Maschine: k Kniebeuge, saege/zange: Winkel von Ober- und Unterarm (hoch negativ), auf: Zange offen."""
        h = Haltung().dreh('kessel', 'z', dreh).dreh('kessel', 'x', kipp)
        beine(h, (k, schritt[0]), (k, schritt[1]))
        for q in ('.L', '.R'):
            h.dreh('ob' + q, 'x', -kipp).dreh('ob' + q, 'z', -dreh)
        h.dreh('sa1', 'x', saege[0]).dreh('sa2', 'x', saege[1]).dreh('ga1', 'x', zange[0]).dreh('ga2', 'x', zange[1])
        return h.dreh('za', 'z', auf).dreh('zb', 'z', -auf).dreh('blatt', 'x', spin).dreh('moerser', 'x', moerser)

    def drehen(fn, runden):
        """Lässt das Sägeblatt laufen: runden Zahnteilungen je Durchgang."""
        return lambda t: fn(t).dreh('blatt', 'x', 18 * runden * t)

    def ruhen(t):
        s = np.sin(TAU * t)
        return geruest(5 + 1.2 * s, .8 * s, 0, (-6 + 2 * s, 4), (-4 - 2 * s, 6), 8 + 5 * s)

    def stapfen(t):
        """Schwerer Wechselschritt: der Kessel schwankt über das Standbein."""
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        h = Haltung().dreh('kessel', 'y', 5 * c).dreh('kessel', 'z', -5 * s).dreh('kessel', 'x', 3 + 1.5 * np.cos(2 * TAU * t))
        for q, p in (('.L', 0), ('.R', .5)):
            f = TAU * (t + p)
            v, k = 24 * np.sin(f), 5 + 26 * max(0, np.cos(f - .2)) ** 1.3
            for n, a in hocke(k, v).items():
                h.dreh(n + q, 'x', a)
            h.dreh('ob' + q, 'y', -5 * c).dreh('fuss' + q, 'x', -.25 * v)
        h.dreh('sa1', 'x', -8 + 6 * s).dreh('sa2', 'x', -4 * c).dreh('ga1', 'x', -8 - 6 * s).dreh('ga2', 'x', 4 * c).dreh('za', 'z', 8).dreh('zb', 'z', -8)
        return h
    los = ruhen(0)
    hoch = geruest(14, -9, -34, (-70, -42), (18, -14), 26)
    mitte = geruest(6, 4, 4, (-34, -10), (-6, 0), 26, 120)
    tief = geruest(20, 15, 34, (14, 16), (-30, -10), 2, 250, -12)
    ende = geruest(8, 3, 8, (0, 6), (-8, 4), 6, 360)

    def sterben(t):
        """Die Beine knicken ein, der Kessel schlägt auf und rollt zur Seite."""
        a, b = A.weg(min(1, t / .5)), A.weg(np.clip((t - .3) / .7, 0, 1))
        h = geruest(5 + 45 * a, 10 * a, 12 * a, (30 * a, 25 * a), (35 * a, 10 * a), 30 * a, 60 * a)
        h.dreh('kessel', 'y', 72 * b).dreh('ob.L', 'y', 24 * b).dreh('ob.R', 'y', -46 * b).dreh('un.R', 'x', 25 * b).dreh('ga1', 'y', 40 * b)
        h.boden = False
        lage = {T.name: v for T, v in zip(w.teile, w.punkte(h))}
        unten = min(lage[n][:, 2].min() for n in ('leib', 'fuss.L', 'fuss.R', 'strebe_mf.L', 'strebe_mf.R', 'gelenk_un.L', 'gelenk_un.R'))
        h.ort = np.array([0, 0, -unten])
        return h

    def schlaff(t):
        b = A.weg(min(1, t * 1.3))
        h = Haltung().rumpf(8 + 62 * b, neig=20 * b).kopf(-10 + 40 * b, dreh=20 * b).arm('L', vor=60 + 30 * b, seit=20 + 20 * b, beuge=30).arm('R', vor=60 + 20 * b, seit=20 + 30 * b, beuge=20)
        h.boden = False
        h.ort = np.array([0, -.10 * b, .22 * b])
        return h
    ruhig, zieh, druck = steuern(8), steuern(-14, -10, 8), steuern(34, 8, -6)
    anims = {'idle': (4, zusammen(drehen(ruhen, 2), lambda t: Haltung(ruhig).dreh('kopf', 'z', 12 * np.sin(TAU * t)))),
             'walk': (8, zusammen(drehen(stapfen, 6), lambda t: Haltung(ruhig).dreh('bauch', 'y', -5 * np.cos(TAU * t)))),
             'windup': (5, zusammen(drehen(A.folge((0, los), (1, hoch)), 9), A.folge((0, ruhig), (1, zieh)))),
             'strike': (6, zusammen(A.folge((0, hoch), (.20, mitte), (.42, tief), (.62, tief), (1, ende)), A.folge((0, zieh), (.4, druck), (.6, druck), (1, ruhig)))),
             'die': (6, zusammen(sterben, schlaff))}
    verbund = Verbund((w, None, None, None), (fig, w, 'kessel', versatz))
    return Einheit(verbund, 2.90, anims, schritt=.50)
