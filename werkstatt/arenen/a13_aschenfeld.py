"""Aschenfeld: das Schlachtfeld des dritten Krieges. Asche, Glutnester, Speere und Wracks, verkohlte Bäume und das Gerippe eines gefallenen Drachen."""
from figuren.teile_arenen2 import *

BELICHTUNG = 1.12
DRACHE = []         # Objekte des Gerippes; im Gemälde liegt es größer und weiter hinten


def hoehe(X, Y):
    a = np.clip(draussen(X, Y) - .5, 0, 8)
    return rauh(X, Y, .5, 7) * (.03 + .16 * np.clip(a, 0, 1.6)) + a ** 1.2 * .03 + flussbett(X, Y, .65, 13)


def zonen(X, Y):
    return np.stack([wege(X, Y, 1.35) * .95, np.maximum(ufer(X, Y, .8, 13), glattstufe(.05, .35, rauh(X, Y, .3, 51)) * glattstufe(.4, 1.6, draussen(X, Y)) * .9), plaetze(X, Y)], -1)


@S._merk
def glutnest_stoff():
    """Schwarze Brandstelle, die nach außen ausläuft, in den Rissen Glut."""
    b = S.Bau('glutnest')
    r = b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeMapping', {0: b.ort(), 3: (1, 1, 0)}).outputs[0]}, operation='LENGTH').outputs['Value']
    w = b.n('ShaderNodeNewGeometry').outputs['Position']
    n = b.rausch(2.6, 5, .65, 0, w)
    v = b.zellen(5.5, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: w, 1: b.n('ShaderNodeTexNoise', {'Vector': w, 'Scale': 5.}).outputs[1]}, operation='ADD').outputs[0])
    kern = b.stufe(b.math('ADD', r, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .9)), .62, .12)
    g = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(v, .085, .0), kern), b.stufe(b.rausch(1.9, 3, .5, 0, w), .40, .60))
    c = b.misch(b.stufe(b.rausch(9, 4, .6, 0, w), .5, .72), '#12100e', '#5a534c')
    a = b.math('MULTIPLY', b.stufe(b.math('ADD', r, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), 1.3)), .88, .40), b.stufe(r, .98, .75))
    return b.fertig(c, .95, relief=v, relief_staerke=.5, relief_weit=.03, glut=b.math('MULTIPLY', g, 7.), glutfarbe=b.misch(g, '#c42c06', '#ff9a3c'), alpha=a)


def glutnest(sc, x, y, r, z=.03):
    ding(sc, [(gitter(np.array([[(a, b, .02 * (1 - max(abs(a), abs(b)))) for b in np.linspace(-1, 1, 7)] for a in np.linspace(-1, 1, 7)])), glutnest_stoff())], (x, y, z), x * 40, (r, r, 1.))


def brandbruecke(sc, x, saat):
    """Verkohlte Brücke, notdürftig mit Wagenbrettern und Schilden geflickt."""
    rg = np.random.default_rng(saat + 5)
    kohlig, neu, y = [], [], -1.62
    while y < 1.6:
        b = rg.uniform(.17, .26)
        geflickt = rg.uniform() < .34
        k = kasten((1.9 if geflickt else 2.1) * rg.uniform(.92, 1.10), b * .92, .08, .012).gedreht('z', rg.normal() * (3.5 if geflickt else 1.4)).gedreht('y', rg.normal() * .9).verschoben(rg.normal() * .07, y + b / 2, (.05 if geflickt else .01) + rg.normal() * .008)
        (neu if geflickt else kohlig).append(k)
        y += b
    kohlig += [balken((q, -1.8, -.12), (q, 1.8, -.12), .19) for q in (-.8, 0, .8)]
    kohlig += [stamm((s * 1.13, e * yy, -.4), (s * 1.16 + rg.normal() * .06, e * yy + rg.normal() * .05, rg.uniform(.16, .60)), .075, .10, j) for j, (s, e, yy) in enumerate([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (1.62, .55)])]
    ding(sc, [(summe(kohlig), kohle('#3a332d', '#8a8178')), (summe(neu), S.holz('#7a6248', '#352618', 1., 0, .7))], (x, 0, 0))
    ding(sc, liegender_schild(['#5e3a30', '#4c5058'][saat % 2], .40, saat), (x + .45, .8 - saat * 1.3, .13), 30)


def verkohlt(teile):
    """Alles Holz einer Teileliste wird zu Kohle, Eisen bleibt."""
    return [(g, kohle() if 'holz' in st.name else st) for g, st in teile]


def speerstrauss(sc, x, y, n, saat, weit=.6):
    """Im Boden steckende Spieße, einige geborsten."""
    rg = np.random.default_rng(saat)
    for i in range(n):
        t = waffe(R.speer(rg.uniform(2.1, 3.0), .30, .9, .075, eis=S.eisen(rost=.9), hz=S.holz('#4a3d31', '#1d1712'), r=.026), (0, 0, .85), rg.normal() * 13, rg.uniform(0, 360))
        ding(sc, t, (x + rg.normal() * weit, y + rg.normal() * weit, 0))


def drachenschaedel(l=3.):
    """Drachenschädel: Schnauze nach −Y, Hörner nach hinten, Kiefer offen; l: Länge ohne Hörner. → (Knochen, Zähne und Hörner)"""
    def fn(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = sdf_kugel(q, (0, .14, .10), (.25, .30, .20))
        d = weich(d, sdf_kapsel(q, (0, .0, .08), (0, -.80, -.03), .17, .095), .08)
        d = weich(d, sdf_kapsel(q, (.20, .10, .20), (.12, -.34, .15), .050, .035), .05)
        d = weich(d, sdf_kapsel(q, (.23, .16, .00), (.13, -.50, -.06), .055, .045), .05)
        d = weich(d, sdf_kapsel(q, (.16, .26, .20), (.24, .42, .28), .085, .060), .05)
        for c, r in (((.215, -.11, .09), (.085, .115, .075)), ((.135, -.42, .045), (.055, .11, .045)), ((.050, -.79, .045), (.030, .06, .035)), ((0, -.35, -.22), (.10, .50, .12))):
            d = weich_weg(d, sdf_kugel(q, c, r), .025)
        return d
    oben = sdf_netz(fn, (-.42, -.98, -.30), (.42, .60, .46), .026, 1)

    def kiefer(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        return weich(sdf_kapsel(q, (.22, .16, -.06), (.055, -.78, -.40), .055, .045), sdf_kapsel(q, (0, -.72, -.39), (0, -.80, -.42), .07, .05), .05)
    unten = sdf_netz(kiefer, (-.36, -.95, -.55), (.36, .30, .08), .026, 1)
    Z = []
    for s in (-1, 1):
        Z.append(rohr([(s * .20, .34, .24), (s * .34, .62, .42), (s * .40, .98, .46), (s * .36, 1.28, .34)], [.075, .060, .036, .004], 12, 26))
        Z.append(rohr([(s * .25, .22, .06), (s * .38, .42, .06), (s * .44, .62, .14)], [.045, .030, .003], 9, 14))
        for t in np.linspace(0, 1, 9):
            g = .085 + .05 * np.sin(t * 9) ** 2
            Z.append(zylinder((s * (.145 - .075 * t), -.28 - .54 * t, -.09), (s * (.150 - .078 * t), -.29 - .54 * t, -.09 - g), .020, .002, 7))
            Z.append(zylinder((s * (.140 - .085 * t), -.24 - .54 * t, -.21 - .17 * t), (s * (.145 - .085 * t), -.25 - .54 * t, -.13 - .17 * t + .02 * t), .017, .002, 7))
    return oben.genarbt(.008, 9.).skaliert(l) + unten.genarbt(.008, 9.).skaliert(l), summe(Z).skaliert(l)


def drachengerippe():
    """Der gefallene Drache: Rückgrat im Bogen, Brustkorb, ein ragender Flügel mit Hautfetzen, Schädel am Boden. Etwa 24 Felder lang, liegt entlang x, Kopf bei +x."""
    st = S.knochen('#a89876', '#5a452c', '#211810', .45)
    S_ = kurve([(-13.5, 2.6, .15), (-10.5, 3.6, .35), (-7., 3.3, 1.0), (-4., 2.2, 2.2), (-.6, 1.5, 3.4), (2.8, 1.1, 3.7), (5.4, .5, 3.0), (7.6, -.6, 1.7), (9.4, -2.1, 1.0), (10.6, -3.3, .85)], 400)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S_, axis=0), axis=1))]
    ort = lambda q: np.array([np.interp(q, s, S_[:, j]) for j in range(3)])
    rg = np.random.default_rng(6)
    T, q, nr = [], .25, 0
    gross = lambda x: float(np.interp(x, [-13.5, -7, -2, 3, 7, 10.6], [.10, .30, .46, .50, .36, .30]))
    while q < s[-1] - .1:
        p, t = ort(q), norm(ort(q + .1) - ort(q - .1))
        g = gross(p[0])
        w = np.degrees(np.arctan2(t[1], t[0]))
        neig = np.degrees(np.arcsin(t[2]))
        dorn = g * np.interp(p[0], [-13, -5, 3, 8, 10], [.8, 1.6, 3.2, 1.6, .7])
        wirbel = stein((g * .52, g * .55, g * .55), int(q * 10), .25, 10) + umriss([(-g * .22, 0), (g * .26, 0), (-g * .10, dorn), (-g * .34, dorn * .96)], g * .22, g * .05) + kasten(g * .34, g * 2.0, g * .20, .02).verschoben(0, 0, g * .08)
        T.append(wirbel.gedreht('y', -neig).gedreht('z', w).verschoben(*p))
        nr += 1
        if -3.8 < p[0] < 5.0 and nr % 2:       # Rippen
            u = np.clip((p[0] + 3.8) / 8.8, 0, 1)
            weit = 2.5 * np.sin(np.pi * (.18 + .72 * u)) ** .8
            seite = norm(np.cross(t, (0, 0, 1)))
            for e in (-1, 1):
                bruch = rg.uniform() < .28
                hin, f = rg.normal(size=3) * (.24, 0, 0), rg.uniform(.90, 1.10)      # jede hängt etwas anders
                P = [p + seite * e * g * .4, p + seite * e * weit * .72 * f + (0, 0, .30), p + seite * e * weit * 1.08 * f + (-.25, 0, -p[2] * .42) + hin * .6, p + seite * e * weit * .98 * f + (-.6, 0, -p[2] * .80) + hin, p + seite * e * weit * .60 + (-1.0, 0, -p[2] * 1.03) + hin * 1.6]
                K = kurve(P, 26)[: int(rg.uniform(9, 19)) if bruch else None]
                T.append(rohr(K, [.15, .20, .17, .08 if not bruch else .14], 9).genarbt(.015, 3., int(q * 7)))
        q += g * 1.02
    # Schulter, Becken, Beine
    glied = lambda P, r: rohr(P, [r * 1.7, r * 1.05, r * .9, r * 1.05, r * 1.6], 10, 18)
    T += [glied([(4.6, -.3, 2.8), (4.0, -1.7, 1.7), (3.6, -2.6, .3)], .20), glied([(3.6, -2.6, .3), (5.0, -3.4, .25), (6.1, -4.0, .15)], .15), glied([(-3.6, 1.2, 2.0), (-2.6, -.4, 1.5), (-1.9, -1.5, .35)], .22), glied([(-1.9, -1.5, .35), (-3.2, -2.4, .3), (-4.4, -2.9, .15)], .16)]
    T += [rohr([(6.1, -4.0, .15), (6.7, -4.3 + e * .4, .22), (7.3, -4.4 + e * .7, .04)], [.09, .07, .01], 7, 9) for e in (-1, 0, 1)] + [rohr([(-4.4, -2.9, .15), (-5.0, -3.1 + e * .4, .22), (-5.6, -3.2 + e * .7, .04)], [.09, .07, .01], 7, 9) for e in (-1, 0, 1)]
    # Flügel: Arm ragt auf, die Finger fallen nach hinten
    schulter, ell, hand = np.array((4.2, 1.6, 3.6)), np.array((6.2, 3.0, 6.4)), np.array((4.4, 4.2, 9.6))
    enden = [np.array(e, float) for e in ((-.6, 6.0, 9.2), (-4.4, 6.8, 6.4), (-5.4, 7.0, 2.6), (-3.0, 6.6, .1))]
    finger = [kurve([hand, (hand + e) / 2 + (0, 0, .9), e], 22) for e in enden]
    T += [glied([schulter, (schulter + ell) / 2 + (0, .2, 0), ell], .22), glied([ell, (ell + hand) / 2, hand], .17), rohr([hand, hand + (.5, -.4, .7), hand + (.3, -.9, .9)], [.10, .07, .01], 8, 10)] + [rohr(F_, [.13, .09, .07, .03], 8) for F_ in finger]
    H = []
    for a, b in zip(finger, finger[1:]):
        v = np.linspace(0, 1, 16)
        P = np.array([a[i] * (1 - v[:, None]) + b[i] * v[:, None] + (0, 0, -.5) * np.sin(np.pi * v)[:, None] * (i / 21) for i in range(22)])
        h = gitter(P)
        n = fraktal(h.v, .75, 4, 4)
        frei = np.tile(np.abs(v - .5) * 2, 22)      # nahe an den Knochen hält die Haut länger
        H.append(h.teil(n + frei * .55 - np.repeat(np.linspace(0, 1, 22), 16) * .35 > .02).verdickt(.03))
    kn, za = drachenschaedel(3.0)
    kopf = lambda g: g.gedreht('x', -10).gedreht('z', 52).verschoben(11.4, -4.1, .95)
    return [(summe(T), st), (summe(H), S.leder('#3a2e27', '#17110e', '#5e4c3e')), (kopf(kn), st), (kopf(za), S.knochen('#8a7a5e', '#3c2e1e', '#1a130c', .6))]


def bau(sc):
    tageslicht(sc, '#ffd4b0', 4.4, (-10, -7, 13), 6., ('#86868e', '#3a2c22', 1.0), ('#a8a4b4', .7))
    z = gelaende(sc, hoehe, zonen, [
        lage('burned_ground_01', 6.5, '#a2a2a4', .74, .22, .8, .9, .8),
        lage('mud_cracked_dry_03', 5.0, '#b2aeaa', .60, .10, .5, .9, .8),
        lage('burned_ground_01', 4.2, '#7c7876', .46, .45, 1., .8),
        lage('volcanic_rock_tiles', 4.0, '#c8c4c0', 1.35, .2, .9)], bruch=.7)
    wasser(sc, '#0e0c0b', '#26211d', art='sumpf')
    wasser_matt(.4)
    for i, x in enumerate((-5.5, 5.5)):
        brandbruecke(sc, x, i)
    DRACHE[:] = neu_hinzu(sc, ding, drachengerippe(), (.6, 20.9, 0), 0, .92)
    # Angekohlter Verhau als Feldgrenze
    rg = np.random.default_rng(12)
    T = []
    for (a, b, c, d) in ((-9.6, 2., -9.6, 16.4), (9.6, 2., 9.6, 16.4), (-9.6, -16.6, -9.6, -2.), (9.6, -16.6, 9.6, -2.), (-9.6, 16.6, -3.6, 16.6), (3.6, 16.6, 9.6, 16.6), (-9.6, -16.8, 9.6, -16.8)):
        n = int(math.dist((a, b), (c, d)) / .85)
        for i in range(n):
            if rg.uniform() < .38:
                continue
            p = np.array((a, b)) + (np.array((c, d)) - (a, b)) * (i + .5) / n + rg.normal(size=2) * .10
            h, neig = rg.uniform(.45, 1.0), rg.normal(size=2) * .16
            T.append(stamm((*p, -.15), (*(p + neig), h), rg.uniform(.05, .08), .16, int(rg.integers(99)), 7))
            if rg.uniform() < .35:
                T.append(stamm((p[0] - .5, p[1] - .4, .06), (p[0] + .5, p[1] + .5, .5), .045, .12, i, 6))
    ding(sc, [(summe(T), kohle('#312a25', '#7d746b'))])
    # Wracks, Speere, Schilde, Feldzeichen
    for i, (x, y, d) in enumerate(((-11.8, 7.8, 35), (12.0, -5.2, 200), (-11.6, -12.6, 120), (11.8, 12.4, -60), (3.6, -20.0, 75))):
        ding(sc, verkohlt([(karrenwrack(i), S.holz())]) if i % 2 == 0 else [(karrenwrack(i), S.holz('#5a4a3a', '#231a13'))], auf(z, x, y, -.04), d, 1.15)
    for i, (x, y, n) in enumerate(((-10.6, 3.6, 5), (10.8, 5.2, 6), (-10.9, 13.2, 6), (10.7, -10.0, 6), (-10.8, -5.4, 5), (-4.2, -18.6, 5), (8.4, -18.8, 4), (11.2, 16.2, 5), (-8.6, 18.8, 5))):
        speerstrauss(sc, x, y, n, i)
    for i, (x, y, h, n, d) in enumerate(((-11.2, 11.0, 3.6, 9, 8), (11.4, 8.6, 3.4, -12, -10), (-10.9, -8.8, 3.2, -8, 12), (11.0, -13.2, 3.4, 14, 0))):
        ding(sc, standarte((0, 0, 0), h, .95, 1.8, ['#5a2c26', '#44464e', '#5a2c26', '#4e4636'][i], i, n), auf(z, x, y), d)
    schilde = [liegender_schild(f, .38, i) for i, f in enumerate(('#5a3a30', '#4a4e56', '#5a4a34', '#463c34'))]
    streue(sc, schilde, orte(34, z, lambda X, Y: draussen(X, Y) > .4, 5, 1.2) + (0, 0, .06), (.85, 1.2), 14)
    streue(sc, knochenreste(6), orte(120, z, lambda X, Y: (draussen(X, Y) > .3) * .8, 6, .4), (1., 1.4), 25)
    kohlebaum = [[(ast_baum(i * 3 + 1, 3.6, .20, 4, .25, .6)[0], kohle('#231e1a', '#5a524b'))] for i in range(3)]
    streue(sc, kohlebaum, orte(20, z, lambda X, Y: (draussen(X, Y) > np.where(Y < -16, 4.6, 1.8)) * (np.abs(X) > np.where(Y > 16, 9, 0)), 1, 2.6), (.7, 1.2), 7)
    # Glutnester: im Feld nur wenige kleine am Rand, draußen große
    for x, y, r in ((8.3, 5.6, .6), (-8.2, 13.9, .65), (8.2, -13.4, .6), (-8.3, -4.4, .6)):
        glutnest(sc, x, y, r)
    for x, y, r in ((-11.4, 5.6, 1.3), (11.6, 2.8, 1.2), (12.0, 10.4, 1.5), (-12.2, -9.6, 1.4), (11.4, -8.0, 1.2), (-11.8, 15.4, 1.4), (-6.6, -19.0, 1.5), (6.6, -18.4, 1.2), (-12.6, 20.6, 1.6), (12.4, 20.2, 1.5), (.6, -20.6, 1.6), (12.2, -15.6, 1.4)):
        glutnest(sc, x, y, r, auf(z, x, y, .07)[2])
        lampe(sc, (x, y, .7), '#ff6a24', 22., .3)
    streue(sc, felsen(5, S.fels('#5a534c', '#231e1a', 0., 1.)), orte(60, z, lambda X, Y: draussen(X, Y) > .6, 4, .9), (.14, .5), 14)
    streue(sc, kiesel(6, S.fels('#4a443e', '#1d1916', 0., 2.)), orte(520, z, lambda X, Y: .2 * innen(X, Y) + .7 * ufer(X, Y, .5)), (.025, .07), 20)
    streue(sc, gras(('#4c4034', '#8a7a62'), hoch=.24, halme=14, weit=.18), orte(900, z, lambda X, Y: (draussen(X, Y) > .3) * (rauh(X, Y, .5, 7) > .08)), (.6, 1.3))


def brandluft(r, x, y):
    r = himmelskante(r)
    krater = bildort(GEMAELDE, (-30., 116., 21.))
    r = schein(r, x, y, krater, '#ff6a2a', .040, .9)
    r = rauchsaeule(r, x, y, krater, .30, (.022, .17), '#241d1c', '#8a5236', 3, .9, -.06)
    for (px, py, pz), w, b, i in (((14., 60., 8.), .12, .05, 5), ((-13., 50., 8.5), .10, .04, 7), ((27., 80., 9.), .08, .04, 9)):
        r = rauchsaeule(r, x, y, bildort(GEMAELDE, (px, py, pz)), w, (.006, b), '#2a2220', '#75503c', i, .75, .03)
    return tonung(r, '#15141a', '#e6b084', .34)


GEMAELDE = dict(
    auge=(1.2, -15., 7.6), blick=(-.4, 6., .4), brenn=21,
    himmel=('#2b2224', '#b8552e'), wolken=('#201a1b', '#c8743f', .80),
    berge=(('#5a4038', .030),), dunst=('#8a6350', 20., 80., .82),
    sonne=(.72, .245, .075, '#ff8a4a', .85), belichtung=1.12, nachher=brandluft)


def buehne(sc):
    fernland(sc, hoehe, zonen, [lage('burned_ground_01', 14., '#a2a2a4', .74, .22)] * 4)
    ohne_sonne(sc)
    B.sonne(sc, (14, 26, 12), 4.8, '#ff9a5c', 4.)
    B.sonne(sc, (-9, -10, 11), 2.0, '#d8c4bc', 14.)
    # Der Drache liegt groß hinter der feindlichen Burg, der Schädel nach vorn
    for o in DRACHE:
        o.scale, o.location, o.rotation_euler = (2.,) * 3, (-6.5, 38, -.2), (0, 0, math.radians(-20))
    # Der aufgebrochene Berg
    b = np.linspace(0, 1, 60)
    a = np.linspace(0, TAU, 160, endpoint=False)
    A_, B_ = np.meshgrid(a, b, indexing='ij')
    p = np.stack([np.cos(A_) * 3, np.sin(A_) * 3, B_ * 2], -1).reshape(-1, 3)
    rinne = np.abs(fraktal(p, 1.6, 4, 3).reshape(A_.shape))
    R_ = 48 * (1 - B_) ** 1.7 + 7 + rinne * 7 * (1 - B_) + fraktal(p, .6, 3, 5).reshape(A_.shape) * 3
    kegel = gitter(np.stack([np.cos(A_) * R_, np.sin(A_) * R_, B_ * 25 + (B_ > .98) * fraktal(p, 2.4, 4, 8).reshape(A_.shape) * 5], -1), True)
    ding(sc, [(kegel, S.fels('#4a403c', '#1e1917', 0., .10, .2))], (-32, 118, -3))
    nebelbank(sc, (0, 27, -.2), 60, 4.5, '#8a7060', .35, 3)
    rg = np.random.default_rng(9)
    for i in range(16):
        speerstrauss(sc, rg.uniform(-30, 30), rg.uniform(24, 40), 4, i + 40, 1.)
    for i, (x, y, h, n) in enumerate(((-12.5, 23, 7, 10), (15.4, 25, 7.5, -13), (-8.6, 27, 6, -16))):
        ding(sc, standarte((0, 0, 0), h, 1.8, 3.4, ['#5a2c26', '#44464e', '#4e4636'][i], i, n), (x, y, 0), 8 * (i - 1))
    for x, y in ((-3.0, -3.6), (3.4, 4.6)):
        speerstrauss(sc, x, y, 4, int(y * y), .35)
