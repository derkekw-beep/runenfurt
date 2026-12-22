"""Schattenmoor: fauliges Moor. Torf und welkes Moos, schwarze Tümpel, tote Bäume voller Flechten, Knüppeldamm, Holzgötzen mit Reisigkronen, Irrlichter."""
from kit.arena import _netz, _ob
from figuren.teile_arenen2 import *

BELICHTUNG = 1.48
RINDE = ('#5a5348', '#26211b')


def tuempel(X, Y):
    """0..1: Moorlöcher außerhalb des Spielfelds."""
    return glattstufe(.02, .30, rauh(X, Y, .22, 21, 3)) * glattstufe(.7, 1.9, draussen(X, Y))


def hoehe(X, Y):
    return rauh(X, Y, .5, 4) * (.04 + .10 * np.clip(draussen(X, Y), 0, 2)) + .12 * np.clip(draussen(X, Y), 0, 1.5) - 1.0 * tuempel(X, Y) + flussbett(X, Y, .7, 10)


def zonen(X, Y):
    nass = np.clip(glattstufe(-.05, .16, rauh(X, Y, .22, 21, 3)) * glattstufe(.3, 1.4, draussen(X, Y)), 0, 1)
    return np.stack([wege(X, Y, 1.35) * .95, np.maximum(ufer(X, Y, .9, 10), nass), plaetze(X, Y)], -1)


def bohle(l, r, saat):
    return stamm((-l / 2, 0, 0), (l / 2, 0, 0), r, 0, saat, 8)


def knueppeldamm(sc, x, saat):
    """Rundhölzer quer über Längsschwellen; an beiden Ufern läuft der Damm im Schlamm aus."""
    rg = np.random.default_rng(saat + 7)
    T, y = [], -3.9
    while y < 3.9:
        r = rg.uniform(.085, .125)
        land = max(0., abs(y) - 1.75)
        if land == 0 or rg.uniform() > .10 + land * .28:
            T.append(bohle(2.15 * rg.uniform(.86, 1.12), r, int(rg.integers(999))).gedreht('y', rg.normal() * 1.6).gedreht('z', rg.normal() * (2.5 + land * 3)).verschoben(rg.normal() * .08, y + r, .0 - r * .45 - land * .035 + rg.normal() * .010))
        y += 2.05 * r * (1 + land * .12)
    T += [stamm((q, -1.9, -.24), (q, 1.9, -.24), .13, 0, i) for i, q in enumerate((-.7, .7))]
    T += [stamm((s * 1.16 + rg.normal() * .04, yy, -.8), (s * 1.22 + rg.normal() * .08, yy + rg.normal() * .06, rg.uniform(.18, .62)), .075, .10, i) for i, (s, yy) in enumerate([(a, b) for a in (-1, 1) for b in (-1.7, -.6, .55, 1.7)])]
    ding(sc, [(summe(T), S.holz('#5e5442', '#221c14', 1., 0, .55))], (x, 0, 0))


def flechtenbaum(saat, hoch=4.2, dick=.24, weit=.75, tiefe=5, flechten=420):
    """Toter Baum, gekrümmt, von den Ästen hängen Bartflechten."""
    g, E = ast_baum(saat, hoch, dick, tiefe, .35, weit)
    rg = np.random.default_rng(saat)
    oben = g.v[g.v[:, 2] > hoch * .42]
    w = oben[rg.integers(len(oben), size=flechten)]
    bart = R.straehnen(w, np.tile((0., 0., -1.), (len(w), 1)), .42 * hoch / 4.2, .010 * hoch / 4.2, 5, 3, .3, .2, saat)
    return [(g.genarbt(dick * .12, 4., saat), S.holz(*RINDE, .7)), (bart, S.haar('#5c6244', '#8d9068'))]


def goetze(saat=0, h=1.9):
    """Roh behauener Pfahlgötze mit Reisigkrone, wie man sie dem Wasser aufstellt."""
    P = [(0, 0, -.3), (.02, 0, h * .4), (-.02, 0, h * .75), (0, .03, h)]
    k = rohr(P, [.24, .21, .23, .19], 26, 44)

    def schnitz(v):
        r = v.copy()
        vorn = np.clip(-v[:, 1] / .2, 0, 1)
        z = v[:, 2] / h
        for sx in (-1, 1):      # Augenhöhlen
            r[:, 1] += .16 * np.exp(-((v[:, 0] - sx * .085) / .042) ** 2 - ((z - .815) / .024) ** 2) * vorn
        r[:, 1] += .13 * np.exp(-(v[:, 0] / .10) ** 2 - ((z - .665) / .028) ** 2) * vorn         # Mund
        r[:, 1] -= .10 * np.exp(-(v[:, 0] / .035) ** 2 - ((z - .755) / .045) ** 2) * vorn        # Nase
        r[:, 1] -= .05 * np.exp(-((z - .87) / .022) ** 2) * vorn                                 # Brauen
        r[:, :2] *= (1 - .22 * np.exp(-((z - .56) / .03) ** 2))[:, None]                         # Hals
        return r
    k = k.verformt(schnitz).genarbt(.012, 7., saat)
    rg = np.random.default_rng(saat)
    n = 60
    a = rg.uniform(0, TAU, n)
    krone = summe([rohr([(math.cos(t) * .22, math.sin(t) * .22, h * .93 + dz), (math.cos(t + .7) * .25, math.sin(t + .7) * .25, h * .95 + dz), (math.cos(t + 1.3) * (.30 + q), math.sin(t + 1.3) * (.30 + q), h * .98 + dz + q)], [.014, .010, .004], 5, 7) for t, dz, q in zip(a, rg.uniform(0, .07, n), rg.uniform(0, .16, n))])
    return [(k, S.holz('#6a6152', '#241d16', .8, 2, .7)), (krone, S.holz('#4a3a2a', '#1a130d'))]


def irrlicht(sc, ort, k=1., watt=26.):
    """Blasses Irrlicht: kleiner Kern mit Schein auf Wasser und Moos."""
    ding(sc, [(kugel(.07 * k, 12, 8), S.glut('#8fdc9a', '#e6ffd8', 7.))], ort)
    lampe(sc, ort, '#a6e8a0', watt, .25)


def schilf():
    return gras(('#5b5a34', '#a39a62'), hoch=.95, halme=20, weit=.20, breit=.014, biegung=.45)


def bau(sc):
    tageslicht(sc, '#e2e6c4', 3.4, (-9, -7, 15), 9., ('#8d9c90', '#3c3d2c', 1.1), ('#a8c4b0', .7))
    z = gelaende(sc, hoehe, zonen, [
        lage('aerial_grass_rock', 8., '#9a9470', .86, .45, .8, .9),
        lage('brown_mud_03', 4., '#aa9c86', 1.30, .42, 1., .5),
        lage('mud_forest', 3.6, '#9c9478', 1.5, .5, 1., .45),
        lage('mossy_rock', 4., '#a5a48e', .95, .35, .9)], bruch=.75, bruchskala=1.5)
    wasser(sc, '#090c09', '#1b2014', art='sumpf', halb=26., hoehe=-.24)
    wasser_matt(.28)
    for i, x in enumerate((-5.5, 5.5)):
        knueppeldamm(sc, x, i)
        for s in (-1, 1):
            for e in (-1, 1):
                ding(sc, goetze(i * 4 + s + e + 2, 1.45), (x + s * 1.75, e * 1.85, -.05), 12 * s + i * 6)
    # Bohlenreste auf den Wegen
    rg = np.random.default_rng(3)
    T = [bohle(1.9 * rg.uniform(.6, 1.05), .09, i).gedreht('z', rg.normal() * 9).verschoben(sx * 5.5 + rg.normal() * .25, sy * yy, -.055) for i, (sx, sy, yy) in enumerate([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (4.6, 4.9, 5.2, 6.4, 6.65)])]
    ding(sc, [(summe(T), S.holz('#574c3b', '#221c14', 1., 0, .5))])
    # Pfähle mit Totenschädeln und ein Seil als Feldgrenze
    st = S.holz('#564c3d', '#221c15')
    schaedel = [[(knochenreste(3)[1][0][0].skaliert(1.35), S.knochen('#a99b76', '#5c5434', '#26200f'))]]
    for i, (p, q) in enumerate([((-9.5, 1.9), (-9.5, 16.4)), ((9.5, 1.9), (9.5, 16.4)), ((-9.5, -16.4), (-9.5, -1.9)), ((9.5, -16.4), (9.5, -1.9))]):
        p, q = np.array(p), np.array(q)
        P = [p + (q - p) * t + rg.normal(size=2) * .10 for t in np.linspace(0, 1, 7)]
        H = [rg.uniform(.65, 1.15) for _ in P]
        T = [stamm((*a, -.3), (a[0] + rg.normal() * .10, a[1] + rg.normal() * .08, h), .07, .14, j) for j, (a, h) in enumerate(zip(P, H))]
        T += [rohr([(*a, h * .75), (*((a + b) / 2), .12), (*b, g * .75)], .022, 6, 10) for a, b, h, g in zip(P, P[1:], H, H[1:]) if rg.uniform() > .25]
        ding(sc, [(summe(T), st)])
        streue(sc, schaedel, [(*a, h + .02) for a, h in zip(P, H) if rg.uniform() > .45], (.9, 1.1), 14, i)
    # Moorbäume, dahinter die Galgeneiche
    baeume = [flechtenbaum(i * 3 + 2) for i in range(4)]
    streue(sc, baeume, orte(30, z, lambda X, Y: (draussen(X, Y) > np.where(Y < -16, 4.8, 1.5)) * (np.abs(Y) > 2.2) * (np.hypot(X, Y - 19) > 4), 1, 2.3), (.75, 1.25), 7)
    ding(sc, flechtenbaum(11, 6., .55, .66, 6, 1300), (0, 18.9, -.1), 40)
    for i, (x, y, h) in enumerate(((-2.3, 18.3, 2.0), (2.5, 18.5, 1.7))):
        ding(sc, kaefig(i), (x, y, h), 20 * i)
        ding(sc, [(zylinder((x, y, h + 1.0), (x * .85, y + .2, h + 2.4), .018, None, 6), S.schwarzstahl(rost=.9))])
    # Bewuchs
    am_wasser = lambda X, Y: np.abs(hoehe(X, Y) + .20) < .16
    streue(sc, schilf(), orte(900, z, lambda X, Y: am_wasser(X, Y) * (draussen(X, Y) > .6)), (.7, 1.35), 6)
    streue(sc, schilf(), orte(150, z, lambda X, Y: (np.abs(np.abs(Y) - 1.30) < .2) * (np.abs(np.abs(X) - 5.5) > 2.1), 2), (.35, .7), 6)
    streue(sc, gras(('#55562c', '#8f8a52'), hoch=.26, halme=26, weit=.22), orte(3200, z, lambda X, Y: (draussen(X, Y) > .25) * (hoehe(X, Y) > -.12) * .9), (.7, 1.6))
    streue(sc, gras(('#565630', '#8a8450'), hoch=.12, halme=16, weit=.18), orte(1500, z, lambda X, Y: innen(X, Y, .1) * (rauh(X, Y, .45, 7) > .16 - .5 * glattstufe(3., .0, np.minimum(9 - np.abs(X), 16 - np.abs(Y)))) * (1 - wege(X, Y, 1.7)) * (1 - plaetze(X, Y, 2.1, 2.9)) * (np.abs(Y) > 1.4)), (.6, 1.2))
    streue(sc, busch(('#3e3f26', '#6c6a42', '#17170d'), .5, 4, 260, .06), orte(60, z, lambda X, Y: (draussen(X, Y) > 1.) * (hoehe(X, Y) > -.1), 3, .7), (.5, 1.1))
    streue(sc, [[(ast_baum(i + 40, 1.6, .09, 4, .9, .8)[0], S.holz(*RINDE))] for i in range(3)], orte(26, z, lambda X, Y: draussen(X, Y) > .8, 8, 1.6), (.6, 1.1), 40)
    streue(sc, knochenreste(5), orte(40, z, lambda X, Y: (draussen(X, Y) > .5) * (hoehe(X, Y) > -.18), 6, .5), (.9, 1.3), 25)
    streue(sc, felsen(4, S.fels('#5e5c50', '#2a2820', .55, .9)), orte(34, z, lambda X, Y: draussen(X, Y) > .7, 4, 1.), (.15, .5), 14)
    for i, (x, y) in enumerate(((-11.6, 4.4), (11.8, -3.6), (-11.2, -11.5), (12.0, 12.2), (-3.6, 19.2), (11.4, 6.5))):
        irrlicht(sc, (x, y, .55), 1.)


def kaefig(saat=0, r=.42, h=1.0):
    """Eiserner Hängekäfig mit einem zusammengesunkenen Gerippe."""
    T = [ring(r * q, .022, 24, 6).verschoben(0, 0, z) for q, z in ((.8, 0), (1., .35), (1., .7), (.55, .95))]
    T += [rohr([(math.cos(a) * r * .8, math.sin(a) * r * .8, 0), (math.cos(a) * r, math.sin(a) * r, .35), (math.cos(a) * r, math.sin(a) * r, .7), (math.cos(a) * r * .55, math.sin(a) * r * .55, .95), (0, 0, 1.08)], .016, 6, 14) for a in np.linspace(0, TAU, 10, endpoint=False)]
    fig = Mensch('skelett', hoehe=1.5, haut=S.knochen('#a99b76', '#5c5434'), fein=0)
    h_ = Haltung().rumpf(26, neig=14).kopf(36, neig=20).bein('L', vor=96, knie=130, seit=14).bein('R', vor=90, knie=126, seit=10).arm('L', vor=20, seit=10, beuge=40).arm('R', vor=-6, seit=20, beuge=20)
    return [(summe(T), S.schwarzstahl(rost=.9))] + gestellt(erstarrt(fig, h_), (0, 0, .03), .62, 30 * saat)


def ferne_wasserflaeche(sc):
    """Die Tümpel setzen sich im Gemälde bis zum Waldrand fort."""
    g = gitter(np.array([[(x, y, -.24) for y in np.linspace(24, 90, 12)] for x in np.linspace(-50, 50, 12)]))
    sc.collection.objects.link(_ob(_netz(g, bpy.data.materials['wasser']), (0, 0, 0)))


IRRLICHTER = [(-1.4, 3.4, .9), (2.6, 4.6, 1.2), (-3.4, 16.8, 1.4), (4., 18., 1.8), (.9, -3., .8), (9., 20., 1.4)]       # nur im Gemälde


def moordunst(r, x, y):
    r = tonung(himmelskante(r), '#121a12', '#cdd098', .34)
    for i, ort in enumerate(IRRLICHTER):
        r = schein(r, x, y, bildort(GEMAELDE, ort), '#a8f0b0', .022 + .004 * (i % 3), .55)
    return r


GEMAELDE = dict(
    auge=(-2.2, -15., 7.2), blick=(.4, 6., .0), brenn=21,
    himmel=('#1f271f', '#99a070'), wolken=('#232a22', '#a3a878', .66),
    berge=(('#59634a', .040),), dunst=('#87926a', 15., 60., .84),
    sonne=(.70, .22, .10, '#e4e8b0', .75), belichtung=1.3, nachher=moordunst)


def buehne(sc):
    fernland(sc, hoehe, zonen, [lage('aerial_grass_rock', 12., '#8f8a66', .6, .45), lage('brown_mud_03', 8., '#a08c74', .95, .7), lage('mud_forest', 7., '#9c9478', 1.4, .5), lage('aerial_grass_rock', 12., '#8f8a66', .6, .45)])
    ferne_wasserflaeche(sc)
    rg = np.random.default_rng(5)
    baeume = [flechtenbaum(i * 5 + 3, 8., .36, .62, 5, 260) for i in range(4)]
    P = [(x, y, -.1) for x, y in zip(rg.uniform(-26, 26, 46), rg.uniform(27, 74, 46)) if abs(x - 1) > 3.5 + (y - 27) * .10]
    streue(sc, baeume, P, (.8, 1.7), 6, 4)
    # Die große Eiche mit den Käfigen, riesig, hinter dem Bergfried
    eiche = gestellt(flechtenbaum(23, 20., 1.5, .85, 6, 900), (2.2, 31, -.2), 1., 70)
    ding(sc, eiche)
    v = eiche[0][0].v
    for i, (x, tief) in enumerate(((-2.8, 3.2), (5.8, 2.6), (3.6, 4.4))):
        nah = v[(np.abs(v[:, 0] - x) < .5) & (v[:, 2] > 8) & (v[:, 1] < 33)]
        a = nah[np.argmin(nah[:, 2])] if len(nah) else np.array([x, 31, 12.])
        ding(sc, gestellt(kaefig(i), (0, 0, 0), 1.7), (a[0], a[1], a[2] - tief - 1.8))
        ding(sc, [(zylinder((a[0], a[1], a[2] - tief), tuple(a), .035, None, 6), S.schwarzstahl(rost=.9))])
    # Pfahlhütte der Moorhexe
    ding(sc, huette(), (-9.4, 25., .2), 24, 1.5)
    lampe(sc, (-8.4, 22.6, 3.4), '#ffa850', 160., .3)
    for ort in IRRLICHTER:
        irrlicht(sc, ort, .7, 40.)


def huette():
    """Schiefe Hütte auf Pfählen, Reisigdach, Licht im Fenster."""
    T = [stamm((x, y, -1.2), (x * .86, y * .86, 2.0), .10, 0, i) for i, (x, y) in enumerate([(a, b) for a in (-1.3, 0, 1.3) for b in (-1., 1.)])]
    T += [bretter(3.2, 2.6, 2.0, .22, .08, 3), balken((-1.3, -1.0, .3), (0, -.9, 1.8), .09), balken((1.3, -1.0, .2), (0, -.9, 1.7), .09)]
    T += [kasten(.20, .08, 1.7, .01).gedreht('y', np.sin(i * 7) * 2).verschoben(-1.25 + i * .208, -1.05, 2.85) for i in range(13) if i not in (8, 9)]
    T += [kasten(.08, .20, 1.7, .01).verschoben(s * 1.3, -1. + i * .21, 2.85) for s in (-1, 1) for i in range(10)]
    dach = strohdach(2.5, 3.5, 2.3, 5, 2600)
    return [(summe(T), S.holz('#4e4537', '#1d1812')), (kasten(.42, .06, .55, .01).verschoben(.54, -1.0, 2.95), fensterlicht('#ffae4a', 5.)), (dach[0], S.holz('#2c271d', '#14110c')), (dach[1], S.haar('#4c4630', '#7a7050'))]
