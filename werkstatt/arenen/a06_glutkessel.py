"""Glutkessel: Vulkankessel mit Lavafluss. Basaltsäulen, verkohlte Rippen eines Ungetüms, Aschewege; das Licht kommt von unten."""
from figuren.teile_arenen1 import *

BELICHTUNG = 1.25


def basalt(): return S.fels('#3f3d3e', '#141314', 0., .9, .35)


def lavastoff(fluss=True):
    """Zähe Lava: dunkle Schollen treiben auf der Glut. fluss: in der Mitte reißt sie weiter auf und steht in der Maske R (fließt), sonst nur in B (atmet)."""
    b = S.Bau('wasser_lava' if fluss else 'lavatuempel')
    p = b.n('ShaderNodeNewGeometry').outputs['Position']
    y = b.math('ABSOLUTE', b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[1])
    gestreckt = b.n('ShaderNodeMapping', {0: p, 3: (.62, 1.25, 1)}).outputs[0]
    wirbel = b.n('ShaderNodeVectorMath', {0: gestreckt, 1: b.n('ShaderNodeTexNoise', {'Vector': gestreckt, 'Scale': 1.3, 'Detail': 4}).outputs[1]}, operation='ADD').outputs[0]
    rand, n = b.zellen(1.25, 'DISTANCE_TO_EDGE', 0, wirbel), b.rausch(1.1, 6, .62, .6, gestreckt)
    offen = b.math('ADD', b.stufe(n, .46, .70, .05, .34), b.stufe(y, .75, .15, 0, .05) if fluss else .0)      # so weit klaffen die Schollen
    k = b.stufe(b.math('SUBTRACT', offen, rand), -.02, .16)
    heiss = b.math('MULTIPLY', k, b.stufe(b.rausch(3.2, 4, .6, 0, gestreckt), .38, .72))
    return b.fertig(b.misch(b.stufe(n, .4, .6), '#1b1210', '#33201a'), .85, relief=b.stufe(rand, 0, .3), relief_staerke=.9, relief_weit=.10,
                    glut=b.math('ADD', b.math('MULTIPLY', k, 1.5), b.math('ADD', b.math('MULTIPLY', heiss, 1.6), .05)), glutfarbe=b.misch(heiss, '#e0340a', '#ff8a2c'), team='haupt' if fluss else None)


def tuempel(r, saat):
    """Unregelmäßige Fläche für einen Lavatümpel."""
    a, q = np.linspace(0, TAU, 40, endpoint=False), np.linspace(.03, 1, 6)
    R = r * (1 + .42 * fraktal(np.stack([np.cos(a), np.sin(a), a * 0 + saat], 1), 1.4, 4, saat))
    return gitter(np.stack([np.stack([np.cos(a) * R * t, np.sin(a) * R * t * .8, a * 0], 1) for t in q], 1), True)


def bruecke(sc, X, saat):
    """Damm aus Basaltsäulen, die Köpfe glattgetreten; an den Seiten Ketten zwischen Eisendornen."""
    rg = np.random.default_rng(saat)
    maske = lambda x, y: abs(x) < 1.04 and abs(y) < 1.72
    T = [basaltsaeulen(maske, lambda x, y: .045, .245, saat, (-1.3, 1.3, -1.9, 1.9), -.7, .012)]
    rand = lambda x, y: 1.04 <= abs(x) < 1.42 and abs(y) < 1.9 and rg.uniform() > .25
    T += [basaltsaeulen(rand, lambda x, y: -.08 + .30 * (abs(y) > 1.35), .245, saat, (-1.55, 1.55, -1.9, 1.9), -.7, .06)]
    E = [zylinder((g * 1.12, y, -.1), (g * 1.16, y, .80), .055, .012, 6) for g in (-1, 1) for y in (-1.65, 0, 1.65)]
    E += [rohr([(g * 1.13, a, .55), (g * 1.13, a + .82, .26), (g * 1.13, a + 1.65, .55)], .024, 6, 10) for g in (-1, 1) for a in (-1.65, 0)]
    ding(sc, [(summe(T), S.fels('#5f5955', '#2a2624', 0., 1.6, .25)), (summe(E), S.eisen('#3f3a38', '#191615', .8, .6, 1., .4))], (X, 0, 0))


def rippen(laenge=6., weite=1.5, n=8, saat=0):
    """Halb versunkenes Gerippe eines Ungetüms: Wirbel und Rippenbögen, entlang x."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(n):
        x = (i / (n - 1) - .5) * laenge
        w = weite * np.sin(np.pi * (.18 + .72 * i / (n - 1)))
        for g in (-1, 1):
            if rg.uniform() < .12:
                continue
            ende = rg.uniform(.7, 1.)
            a = np.linspace(.12, np.pi * .78 * ende, 9)
            P = [(x + .25 * np.sin(q) + rg.normal() * .02, g * w * np.sin(q), .15 + w * 1.05 * (1 + np.cos(q)) * .72 - .25) for q in a]
            T.append(rohr(P, [.10, .085, .07, .02], 7, 18, 1.4))
        T.append(stein((.17, .16, .20), i, .5, 10).verschoben(x, 0, w * 1.5 - .02))
        T.append(zylinder((x, 0, w * 1.5), (x - .06, 0, w * 1.5 + .42), .07, .02, 6))
    return summe(T)


def schlot(r=.8, h=.9, saat=0):
    """Kleiner Schlackenkegel mit glühendem Schlund."""
    a = np.linspace(0, TAU, 40, endpoint=False)
    f = 1 + .18 * fraktal(np.stack([np.cos(a), np.sin(a), a * 0], 1), 1.6, 3, saat)
    profil = [(1., 0), (.80, .28), (.60, .62), (.44, .93), (.36, 1.), (.28, .92), (.22, .66)]
    g = gitter(np.stack([np.stack([np.cos(a) * r * f * q, np.sin(a) * r * f * q, a * 0 + h * v], 1) for q, v in profil], 1), True)
    return [(g.genarbt(.05, 3., saat), S.fels('#3d3532', '#171312', 0., 1.8, .5)), (kugel((r * .24, r * .24, .05), 16, 8, (0, 0, h * .72)), S.glut('#e8400a', '#ff9a34', 2.6))]


def bau(sc):
    licht(sc, '#ffdfc6', 4.2, ('#92908f', '#5a3020', 1.1), winkel=4., gegen=('#ff9a5a', .5))
    wall = lambda X, Y: glattstufe(1.4, 3.6, np.maximum(np.abs(X) - 9, 0)) * 1.1
    hoehe = lambda X, Y: rauh(X, Y, .45, 1) * (.03 + .16 * np.clip(draussen(X, Y), 0, 3)) + wall(X, Y) * (np.abs(Y) > 1.8) + flussbett(X, Y)
    rinde = lambda X, Y: np.maximum(ufer(X, Y, 1.), .95 * glattstufe(.2, 1.6, draussen(X, Y)) * glattstufe(-.25, .1, rauh(X, Y, .4, 8)))
    zonen = lambda X, Y: np.stack([wege(X, Y, 1.3) * .95, rinde(X, Y), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [
        lage('coast_sand_01', 5., '#a59c97', .74, .20, .6),
        lage('volcanic_rock_tiles', 4.6, '#bdb4ae', 1.5, .20, .7),
        lage('burned_ground_01', 4., '#8a807c', .50, .25, 1.),
        lage('slab_tiles', 3.4, '#cfc0b4', 1.55, .75, .8)])
    ding(sc, [(gitter(np.array([[(x, y, -.20) for y in np.linspace(-1.7, 1.7, 9)] for x in np.linspace(-16, 16, 60)])), lavastoff())])
    for i, x in enumerate((-5.5, 5.5)):
        bruecke(sc, x, i + 1)
    # Basaltsäulen: an den Seiten Stufen zum Kesselrand hinauf, oben ein geborstener Kranz
    st = basalt()
    n1 = lambda x, y, s: float(rauh(np.array([x]), np.array([y]), .35, s)[0])
    seite = lambda x, y: abs(x) > 10.3 + 1.1 * n1(0, y, 3) and abs(y) > 2.0 and abs(y) < 25 and n1(x, y, 6) > -.30
    treppe = lambda x, y: .42 * np.floor(max(0, (abs(x) - 9.9) * (.75 if x < 0 else 1.4) + 2.6 * n1(x, y, 9) * min(1., abs(x) - 9.6))) + .18
    ding(sc, [(basaltsaeulen(seite, treppe, .30, 1, (-14.6, 14.6, -25, 25)), st)])
    kranz = lambda x, y: (y > 19.8 + 1.6 * n1(x, 0, 12) and n1(x, y, 15) > -.12 and np.hypot(x - .8, (y - 20.5) * 1.4) > 3.4) or (y < -19.2 + 1.2 * n1(x, 0, 14) and n1(x, y, 17) > .02)
    ding(sc, [(basaltsaeulen(kranz, lambda x, y: .4 * np.floor(max(0., abs(y) - 18.6) * 1.2) + .3, .30, 2, (-10.3, 10.3, -25, 25)), st)])
    ding(sc, [(rippen(6.4, 1.35, 9, 3), S.knochen('#a3978a', '#5a4c3e', '#1c120a', .5))], (.8, 19.9, -.35), 8, 1.15)
    # Lavatümpel mit Krustenrand und Schlote am Rand
    lava_ = lavastoff(False)
    for i, (x, y, r) in enumerate([(-7.4, 18.3, 1.0), (6.9, 18.2, .9), (-10.2, 13.2, .8), (10.2, 9.8, .8), (-10.3, -6.2, .8), (10.3, -11.4, .9), (-5.2, -18.4, 1.1), (3.8, -18.8, 1.0), (10.4, -4.4, .7), (-10.4, 5.2, .7)]):
        ding(sc, [(tuempel(r * 1.05, i), lava_)], (x, y, float(z([x], [y])[0]) + .10))
        rg = np.random.default_rng(i)
        a = np.arange(0, TAU, .42 / r) + rg.uniform(0, .3)
        ding(sc, [(summe([stein((.20, .15, .13), int(rg.integers(99)), .5, 9).gedreht('z', np.degrees(q)).verschoben(np.cos(q) * r * rg.uniform(1., 1.2), np.sin(q) * r * .85 * rg.uniform(1., 1.2), .06) for q in a]), st)], (x, y, float(z([x], [y])[0])))
    for i, (x, y, r, h) in enumerate([(-9.2, 20.8, 1.2, 1.4), (8.6, 21.2, 1.1, 1.2), (-8.4, -21.0, 1.1, 1.), (8.2, -20.6, 1.2, 1.1)]):
        ding(sc, schlot(r, h, i), (x, y, 0))
    # Feldrand: gebrochene Säulenstücke
    rg = np.random.default_rng(6)
    stuecke = [form(zylinder((-l / 2, 0, .16), (l / 2, 0, .16), .19, .18, 6, .02), st) for l in (.5, .8, 1.1)] + [form(basaltsaeulen(lambda x, y: np.hypot(x, y) < .45, lambda x, y: .32, .20, i, (-.6, .6, -.6, .6), -.1, .12), st) for i in range(3)]
    rahmen = [(x, g * 16.5, 0) for g in (-1, 1) for x in np.arange(-9., 9.4, .92)] + [(g * 9.5, s * y, 90) for g in (-1, 1) for s in (-1, 1) for y in np.arange(2.2, 16.3, .92)]
    for x, y, d in rahmen:
        if rg.uniform() > .22:
            zeige(sc, stuecke[int(rg.integers(6))], (x, y + rg.normal() * .06, 0), d + rg.normal() * 14, rg.uniform(.8, 1.05), (rg.normal() * 4, rg.normal() * 4))
    rand = lambda ab: (lambda X, Y: (draussen(X, Y) > ab) * (np.abs(Y) > 2.1))
    streue(sc, felsen(5, st), orte(150, z, rand(.3), 4, .6), (.10, .42), 16)
    streue(sc, felsen(5, st), orte(70, z, abseits(1.75, .3), 6, .4), (.10, .30), 14)
    streue(sc, kiesel(6, S.fels('#5e5753', '#2a2523', 0., 2.)), orte(800, z, lambda X, Y: .16 * ruhig(X, Y) + .9 * ufer(X, Y, .7) + .4 * rand(.1)(X, Y), 7), (.03, .10), 20)
    streue(sc, toter_baum(3, ('#241d1a', '#0b0807'), hoch=2.6, dick=.16, tiefe=3), orte(12, z, lambda X, Y: rand(.9)(X, Y) * (np.abs(X) < 9.8), 8, 3.), (.6, 1.))
    streue(sc, knochenreste(), orte(20, z, rand(.3), 10, 1.), (.7, 1.1), 20)


def feuerberg():
    """Der Berg hinter dem Kessel: gezackter Kegel, Lavabäche in den Rinnen. → [(Netz, Stoff)]"""
    a, v = np.linspace(0, TAU, 200, endpoint=False), np.linspace(0, 1, 60)
    A_, V_ = np.meshgrid(a, v, indexing='ij')
    grat = np.abs(fraktal(np.stack([np.cos(A_) * 3, np.sin(A_) * 3, V_ * .8], -1).reshape(-1, 3), 1.1, 5, 4)).reshape(A_.shape)
    R = 46 * (1 - V_) ** 1.45 + 6.5 - 5. * grat * (1 - V_)
    Z = 34 * V_ - 3.2 * grat * np.sin(np.pi * V_) - 3.4 * glattstufe(.93, 1., V_) * (1 + .6 * np.cos(A_ * 3))
    g = gitter(np.stack([np.cos(A_) * R, np.sin(A_) * R, Z], -1), True, False, True)
    stroeme = []
    for w, bis, d in ((-97, .34, .62), (-88, .08, .50), (-109, .50, .42), (-74, .55, .40), (-118, .70, .34), (-92, .62, .45), (-80, .74, .36)):
        i = (np.radians(w) % TAU) / TAU * 200
        P = []
        for t in np.linspace(.985, bis, 26):
            j, k = int(i + 5 * np.sin(t * 9 + w) + 3 * np.sin(t * 23 + w * 3)) % 200, int(t * 59)
            P.append((np.cos(a[j]) * (R[j, k] + .1), np.sin(a[j]) * (R[j, k] + .1), Z[j, k] + .1))
        stroeme.append(rohr(P, [d * 1.1, d, d * .75, d * .3], 6, 60))
    return [(g, S.fels('#3a3230', '#151110', 0., .12, .3)), (summe(stroeme), S.glut('#f03a08', '#ff8a30', 3.2, .5))]


def lavafall():
    """Drei zähe Stränge stürzen über die Säulen; dunkle Kruste reißt sie in Schlieren. Grundlinie y = 0, 7,6 hoch."""
    b = S.Bau('lavafall')
    lauf = b.rausch(1., 6, .66, .5, b.n('ShaderNodeMapping', {0: b.ort(), 3: (3.6, 3.6, .42)}).outputs[0])
    k = b.stufe(lauf, .43, .62)
    st = b.fertig('#17100e', .85, relief=lauf, relief_staerke=.8, relief_weit=.15, glut=b.math('ADD', b.math('MULTIPLY', k, 2.3), .12), glutfarbe=b.misch(k, '#d42c08', '#ff8e34'))
    t = np.linspace(0, 1, 60)
    T = []
    for x0, breit, oben, s in ((0., .62, 1., 1), (-1.25, .30, .97, 2), (1.05, .34, .90, 3)):
        w = breit * (1 + .45 * fraktal(np.stack([t * 6, t * 0 + s, t * 0], 1), 1., 4, s)) * (1 + .8 * (1 - t) ** 3)
        mitte = x0 * (.75 + .25 * t) + .22 * fraktal(np.stack([t * 3, t * 0, t * 0 + s], 1), 1., 3, s + 9)
        T.append(gitter(np.array([[(m + u * q, -1.7 * (1 - z) ** 2 - .22 * (1 - u * u), -.3 + 7.9 * oben * z) for z, q, m in zip(t, w, mitte)] for u in np.linspace(-1, 1, 12)])))
    return [(summe(T), st)]


def buehne(sc):
    """Fürs Gemälde: der Feuerberg über dem Kessel, Lavafälle, das Gerippe am anderen Ufer."""
    licht_neu(sc, (5, 28, 12), '#ff9a58', 3.4, ('#76727c', '#4a2214', 1.15), 6., ((-8, -10, 8), '#a09cab', 1.6))
    ding(sc, feuerberg(), (52., 112., -3.), 0, 1.3)
    ding(sc, [(kasten(260, 150, .2), S.fels('#3a322f', '#171312', 0., .2))], (0, 99, -.4))
    st = basalt()
    n1 = lambda x, y, s: float(rauh(np.array([x]), np.array([y]), .16, s)[0])
    links = lambda x, y: x < -7.4 - .8 * n1(0, y, 3) + max(0, y - 14) * .16 and n1(x, y, 6) > -.55
    rechts = lambda x, y: x > 12.6 + 1.4 * n1(0, y, 7) + max(0, y - 14) * .30 and n1(x, y, 8) > -.55
    ding(sc, [(basaltsaeulen(links, lambda x, y: 1.6 + 1.05 * np.floor(max(0, -7.0 - x) * 1.5) + 2.6 * n1(x, y, 9), .46, 3, (-14, -3, 13, 40), -.4, .28), st)])
    ding(sc, [(basaltsaeulen(rechts, lambda x, y: 1.4 + 1.1 * np.floor(max(0, x - 12.6) * 1.1) + 2.4 * n1(x, y, 12), .46, 4, (11, 24, 3, 44), -.4, .28), st)])
    ding(sc, [(basaltsaeulen(lambda x, y: np.hypot(x + 8.3, (y + 4.8) * .8) < 1.05, lambda x, y: 2.2 + 1.5 * n1(x * 3, y * 3, 2) + 1.2 * (-7.4 - x), .28, 5, (-10, -6.6, -8, -3), -.4, .12), st)])
    # Lavafall zwischen den Säulen rechts
    ding(sc, lavafall(), (12.2, 19.4, 0), 22)
    ding(sc, [(rippen(8.5, 2.5, 9, 3), S.knochen('#9a8c7a', '#4a3c2c', '#1c120a', .3))], (6.2, 5.4, -.9), 24)
    lampe(sc, (11.4, 16.0, 2.), '#ff5a1c', 800, .8)
    for x_ in (-12, -2, 1, 9):
        lampe(sc, (x_, 0, .5), '#ff5a18', 160, .6)


def asche(r, x, y):
    r = ohne_naht(r)
    r = rauchsaeule(r, x, y, (.700, .092), '#4a3c39', .16, .040, -.42, .95, 3, '#e8501a')
    r = nebelband(r, x, y, .345, .030, '#a4532c', .45, 2)
    return kraeftiger(tonung(r, '#15151c', '#eab08a', .30), 1.15, 1.12)


GEMAELDE = dict(auge=(-7.3, -12., 3.0), blick=(.6, 12., -2.5), brenn=28, belichtung=1.55,
                himmel=('#231d22', '#b04e28'), wolken=('#18141a', '#a8603c', .62), berge=(('#4c332c', .05),),
                dunst=('#7c4630', 16., 170., .90), sonne=(.66, .10, .13, '#ff7a34', .9), nachher=asche)
