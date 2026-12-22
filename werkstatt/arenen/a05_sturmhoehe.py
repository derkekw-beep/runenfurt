"""Sturmhöhe: windgepeitschte Klippenheide über der See. Nasses Gras liegt im Wind, Steinreihen aus alter Zeit, Schiefer, Regen und kaltes Licht."""
from figuren.teile_arenen1 import *
from kit.bauwerk import stamm

BELICHTUNG = 1.28
KANTE = 19.6        # hier bricht das Land zur See hin ab


def schiefer(moos=.25): return S.fels('#868c8e', '#34393d', moos, 1.1, .7, '#5f6847')


def meer(sc, tiefe=-5.2, weit=(-60, 60, 16, 60), schritt=(160, 90)):
    """Aufgewühlte See: Dünung als Höhe, Schaumkronen im Werkstoff; bewegt sich im Spiel wie das Wasser (Maske R)."""
    X, Y = np.meshgrid(np.linspace(*weit[:2], schritt[0]), np.linspace(*weit[2:], schritt[1]), indexing='ij')
    p = np.stack([X * .55, Y, X * 0], -1).reshape(-1, 3)
    welle = (1 - np.abs(fraktal(p, .28, 4, 2))).reshape(X.shape) ** 3 * 1.1
    g = gitter(np.stack([X, Y, tiefe + welle], -1))
    b = S.Bau('wasser_meer')
    o = b.n('ShaderNodeNewGeometry').outputs['Position']
    z = b.n('ShaderNodeSeparateXYZ', {0: o}).outputs[2]
    kraus = b.rausch(1., 7, .68, .8, b.n('ShaderNodeMapping', {0: o, 3: (.7, 1.6, 1)}).outputs[0])
    hoch = b.math('ADD', b.math('MULTIPLY', b.math('SUBTRACT', z, tiefe), .34), b.math('MULTIPLY', kraus, 1.12))
    c = b.misch(b.stufe(hoch, .45, .85), '#0a1316', '#2a3d40')
    c = b.misch(b.stufe(hoch, .86, 1.04, 0, .85), c, '#aab6b6')
    ding(sc, [(g, b.fertig(c, .45, relief=kraus, relief_staerke=.5, relief_weit=.25, team='haupt'))])


def bruecke(sc, X, saat):
    """Treibholzstämme längs über den Bach gelegt, mit Tau verschnürt; Taue an Steinpfosten."""
    rg = np.random.default_rng(saat)
    H = []
    for i, x in enumerate(np.linspace(-.90, .90, 7)):
        s = stamm((x, -1.85 + rg.normal() * .08, -.10), (x + rg.normal() * .03, 1.85 + rg.normal() * .08, -.10), .15 * rg.uniform(.92, 1.06), 0, saat * 9 + i, 12)
        s.v[:, 2] = np.minimum(s.v[:, 2], .02 + .012 * rg.normal())      # oben flach behauen
        H.append(s)
    H += [stamm((-1.15, y, -.22), (1.15, y, -.22), .13, 0, 40 + int(y * 3)) for y in (-1.35, 0, 1.35)]
    taue = [rohr([(-1.12, y + o, -.05), (-1.02, y + o, .05), (0, y + o + .02, .06), (1.02, y + o, .05), (1.12, y + o, -.05)], .030, 6, 20) for y in (-1.35, 1.35) for o in (-.045, .03)]
    taue += [rohr([(g * 1.20, -1.8, .60), (g * 1.18, 0, .34), (g * 1.20, 1.8, .60)], .030, 6, 18) for g in (-1, 1)]
    P = summe([menhir(.95, .19, saat * 5 + i, .9).verschoben(x, y, -.1) for i, (x, y) in enumerate([(a, b) for a in (-1.2, 1.2) for b in (-1.85, 1.85)])])
    ding(sc, [(summe(H), S.holz('#7a7265', '#2f2a24', 1., 1, .8)), (summe(taue), S.tuch('#6b6252', '#322c22')), (P, schiefer(.2))], (X, 0, 0))


def bau(sc):
    licht(sc, '#dfe8f0', 3.4, ('#9fb0bf', '#3c4238', 1.35), winkel=9.)
    kante = lambda X: KANTE + .9 * rauh(X, X * 0, .30, 4) + .35 * rauh(X, X * 0, 1.4, 6) + .012 * X ** 2 * .6
    land = lambda X, Y: glattstufe(.25, -.35, Y - kante(X))
    hoehe = lambda X, Y: rauh(X, Y, .4, 1) * (.04 + .14 * np.clip(draussen(X, Y), 0, 3)) + np.clip(np.abs(X) - 10, 0, 9) * .10 + flussbett(X, Y) - 7. * (1 - land(X, Y))
    zonen = lambda X, Y: np.stack([wege(X, Y, 1.25) * .95, np.maximum(ufer(X, Y, .7), glattstufe(-.9, -.1, Y - kante(X) + .5 * rauh(X, Y, 1.2, 9)) + .85 * glattstufe(.6, 2., draussen(X, Y)) * glattstufe(.12, .3, rauh(X, Y, .5, 8))), plaetze(X, Y)], -1)
    z = gelaende(sc, hoehe, zonen, [
        lage('rocky_terrain_02', 5., '#c6c2ae', 1.05, .55, .8, rauheit=.6),
        lage('brown_mud_03', 4., '#b4aea6', .92, .35, .8, rauheit=.32),
        lage('aerial_rocks_02', 4.5, '#a2a8aa', .66, .28, 1.1, rauheit=.5),
        lage('stone_pathway', 4., '#aab4b8', .56, .12, 1.1, rauheit=.55)])
    wasser(sc, '#0c1417', '#36474a', welle=1.5)
    meer(sc)
    for i, x in enumerate((-5.5, 5.5)):
        bruecke(sc, x, i + 1)
    # Steinreihen als Feldrand, dazu ein Steinkreis oben und einzelne Riesen an den Seiten
    rg = np.random.default_rng(4)
    st = schiefer()
    reihe = [form(menhir(h, .30, i + 20), st) for i, h in enumerate((.75, 1.0, .6, .88, 1.15))]
    stellen = [(x, g * 16.6) for g in (-1, 1) for x in np.arange(-9.4, 9.6, 1.12)] + [(g * 9.6, s * y) for g in (-1, 1) for s in (-1, 1) for y in np.arange(2.2, 16., 1.12)]
    for x, y in stellen:
        if rg.uniform() > .20:
            zeige(sc, reihe[int(rg.integers(5))], (x + rg.normal() * .08, y + rg.normal() * .08, -.05), rg.uniform(0, 360), rg.uniform(.75, 1.1), (rg.normal() * 6, rg.normal() * 6))
    gross = [form(menhir(h, .56, i + 40), st) for i, h in enumerate((2.3, 2.9, 1.9, 2.6))]
    kreis = [(-5.9 + 2.3 * np.cos(a), 18.25 + .95 * np.sin(a)) for a in np.linspace(0, TAU, 8)[:-1]]
    for i, (x, y) in enumerate(kreis + [(4.4, 18.5), (5.7, 18.2), (12.2, 13.8), (11.6, 7.6), (12.4, 4.4), (-12., 11.4), (-12.6, 5.8), (-12.2, -6.8), (12.2, -5.2), (11.7, -11.8), (-12.4, -13.2), (-6.4, -20.2), (3.8, -20.8), (8.6, -19.4)]):
        zeige(sc, gross[i % 4], (x, y, float(z([x], [y])[0]) - .1), rg.uniform(-25, 25), rg.uniform(.75, 1.05), (rg.normal() * 5, rg.normal() * 7))
    oben = lambda X, Y: Y < kante(X) - .35
    rand = lambda ab: (lambda X, Y: (draussen(X, Y) > ab) * (np.abs(Y) > 1.9) * oben(X, Y))
    streue_im_wind(sc, windgras(('#56603f', '#a09c70'), .46, 30, .013, .24), orte(4600, z, lambda X, Y: rand(.15)(X, Y) * .95 * (rauh(X, Y, .5, 13) > -.25), 5), (.6, 1.4))
    streue_im_wind(sc, windgras(('#4c5a3a', '#7f8a5a'), .17, 20, .011, .22), orte(2300, z, lambda X, Y: ruhig(X, Y) * innen(X, Y, .1) * (rauh(X, Y, .5, 5) > -.05), 6), (.7, 1.3))
    streue_im_wind(sc, windgras(('#59603f', '#a39d74'), .62, 26, .013, .14), orte(380, z, abseits(1.6, .22), 7), (.6, 1.2))
    streue(sc, busch(('#4d3f44', '#7d6068', '#231c1e'), .30, blaetter=520, blatt=.045), orte(260, z, lambda X, Y: rand(.3)(X, Y) * (rauh(X, Y, .45, 21) > -.02), 8, .45), (.6, 1.3))
    streue(sc, felsen(5, st), orte(90, z, rand(.4), 9, .8), (.14, .6), 12)
    streue(sc, felsen(5, schiefer(.1)), orte(60, z, lambda X, Y: np.abs(Y - kante(X) + .5) < .45, 12, .4), (.2, .6), 14)
    streue(sc, felsen(5, schiefer(.1)), orte(50, z, abseits(1.6, .3), 10, .5), (.12, .34), 12)
    streue(sc, kiesel(6, S.fels('#7c8286', '#383d41', .1, 2.)), orte(500, z, lambda X, Y: .08 * ruhig(X, Y) + .9 * ufer(X, Y, .5), 11), (.03, .09), 20)


def buehne(sc):
    """Fürs Gemälde: ein Riese von einem Runenstein vorn, Steinkreis und Klippen dahinter, die See unter aufreißenden Wolken."""
    licht_neu(sc, (-17, 7, 12), '#e6ede6', 4.2, ('#8c9ca8', '#3a4034', 1.1), 5., ((9, -9, 8), '#9db2c4', .7))
    st = schiefer(.30)
    # der große Stein mit eingehauenen Zeichen
    ding(sc, [(menhir(8.0, 1.10, 63, .55), st)], (4.0, 5.2, -.7), -16)
    for i, (x, y, h, d, s) in enumerate([(-9.4, 10.2, 4.6, 10, 41), (-11.4, 13.6, 5.2, -15, 42), (-12.6, 17.6, 4.8, 25, 43), (6.6, 17.8, 5.0, -8, 45), (7.9, 3.2, 3.4, 20, 47)]):
        ding(sc, [(menhir(h, .95, s, .6), st)], (x, y, -.4), d)
    ding(sc, [(kasten(3.9, 1.2, .75, .12).genarbt(.09, 1.3, 4), st)], (-10.4, 11.9, 4.35), 122)
    vorn = lambda X, Y: 1. * (np.abs(X - 7.2 + .5 * (Y + 9)) > 1.4) * (rauh(X, Y, .6, 3) > -.1)
    streue_im_wind(sc, windgras(('#59633f', '#b0aa7c'), .95, 30, .009, .20, wind=(.8, .3), schwer=.55), orte(420, lambda x, y: x * 0, vorn, 3, 0, (-3, 8.5, -8.5, -2.2)), (.6, 1.3))
    wand = schichtfels('#565c5e', '#1e2224', '#7f8686', .55, .6)
    ding(sc, [(felswand([(-60, 70), (-42, 60), (-31, 50), (-25.5, 40), (-29, 31), (-44, 24)][::-1], 12., 5, .42, 2.6, .20, 14.).verschoben(0, 0, -5.4), wand)])
    ding(sc, [(felswand([(-30, 120), (-10, 112), (6, 118), (20, 108), (44, 120)], 15., 8, .9, 4., .22, 20.).verschoben(0, 0, -6.), wand)])
    for i, (x, y, r, h) in enumerate([(-15.5, 46, 2.2, 11.), (-19., 58, 3.0, 15.), (-9., 74, 1.7, 7.), (5., 60, 2.0, 9.)]):
        ding(sc, [(felszahn(r, h, i + 3, 40), wand)], (x, y, -5.4))
    meer(sc, -5.2, (-150, 150, 40, 330), (260, 220))


def sturm(r, x, y):
    r = ohne_naht(r)
    # ein Riss in den Wolken: Lichtbahnen fallen auf die See
    for x0, b, k in ((.27, .020, .20), (.32, .014, .15), (.39, .026, .17)):
        m = x0 + (y - .10) * -.22
        strahl = np.exp(-((x - m) / (b * (1 + 2.2 * np.clip(y - .08, 0, 1)))) ** 2) * glattstufe(.06, .16, y) * glattstufe(.40, .30, y) * k
        r = r + strahl[..., None] * np.array([.86, .90, .86])
    r = nebelband(r, x, y, .075, .040, '#28333b', 1., 11)      # eine dunkle Wolkenbank zieht herein
    r = nebelband(r, x, y, .365, .022, '#a9b6b8', .50, 3)
    r = regen(r, x, y, .11, .26, 5)
    return kraeftiger(tonung(r, '#16222b', '#c9d6cc', .30), 1.5, 1.08)


GEMAELDE = dict(auge=(7.6, -12.6, 3.9), blick=(-.5, 12., -1.9), brenn=28, belichtung=1.35,
                himmel=('#27333d', '#b3c1bd'), wolken=('#161e25', '#aab8b6', .86), berge=(),
                dunst=('#8b9a9e', 14., 190., .92), sonne=(.33, .13, .085, '#dfe9e0', .6), nachher=sturm)
