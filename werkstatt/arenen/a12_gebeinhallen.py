"""Gebeinhallen: unterirdisches Beinhaus des ersten Krieges. Knochenstaub auf alten Platten, Mauern aus Gebein, Pfeiler, Kerzen, schwarzes Grundwasser."""
from figuren.teile_arenen2 import *

BELICHTUNG = 1.3
STEIN = dict(farbe='#877a66', dunkel='#3c342a', skala=1., riss=.7)
PFEILER = []        # die niedrigen Pfeiler des Bodenbilds; im Gemälde treten hohe an ihre Stelle


def hoehe(X, Y):
    a = np.clip(draussen(X, Y) - .9, 0, 6)
    return rauh(X, Y, .6, 6) * .03 + (rauh(X, Y, .35, 41) + .8) * .22 * np.clip(a, 0, 1.5) + flussbett(X, Y, .8, 12)


def zonen(X, Y):
    return np.stack([wege(X, Y, 1.3) * .95, np.maximum(ufer(X, Y, .6, 12), glattstufe(.4, 1.6, draussen(X, Y) + rauh(X, Y, .5, 9) * .6)), plaetze(X, Y)], -1)


def langknochen(l=.44, r=.030):
    """Oberschenkelknochen entlang y."""
    return rohr([(0, -l / 2, 0), (.004, -l * .40, 0), (-.004, 0, .006), (.004, l * .40, 0), (0, l / 2, 0)], [r * 1.75, r * 1.15, r * .80, r * 1.15, r * 1.75], 8, 11)


def knochenstapel(n=4):
    """Ein Feld breite, sauber geschichtete Lage Langknochen, die Köpfe nach außen. → Varianten für reihe"""
    r = []
    for i in range(n):
        rg = np.random.default_rng(i + 4)
        T = [langknochen(.46 * rg.uniform(.92, 1.06), .040 * rg.uniform(.85, 1.12)).verschoben(-.47 + j * .104 + (z % 2) * .05 + rg.normal() * .008, rg.normal() * .02, .05 + z * .088) for z in range(6) for j in range(10) if rg.uniform() > .03]
        r.append([(summe(T), S.knochen(['#b5a27a', '#a8946c', '#bcab86', '#a08c64'][i % 4], '#64492a'))])
    return r


def gebeinmauer(sc, p, q, saat=0, luecke=.18):
    """Niedrige Mauer: geschichtete Langknochen, darauf eine Reihe Schädel."""
    rg = np.random.default_rng(saat)
    p, q = np.array(p, float), np.array(q, float)
    L = np.linalg.norm(q - p)
    d = (q - p) / L
    w = math.degrees(math.atan2(d[1], d[0]))
    n = int(L)
    steht = [rg.uniform() > luecke for _ in range(n)]
    P = [(*(p + d * (i + .5) * L / n), 0) for i in range(n) if steht[i]]
    reihe(sc, knochenstapel(), P, w, 1., saat)
    blick = w if abs(d[0]) > .5 else w + (180 if p[0] < 0 else 0)
    K = [(*(p + d * (i + t) * L / n), .70) for i in range(n) if steht[i] for t in (.17, .5, .83) if rg.uniform() > .08]
    reihe(sc, totenkoepfe(1.15), K, blick, 1., saat + 1)


def pfeiler(sc, x, y, h=6.4, saat=0):
    """Vierkantpfeiler mit Schädelbändern; unter drei Feldern Höhe ist er abgebrochen."""
    st = S.fels(**STEIN)
    schaft = kasten(1.45, 1.45, h, .10).genarbt(.02, 1.4, saat).verschoben(0, 0, h / 2)
    T = [kasten(2.0, 2.0, .5, .06).verschoben(0, 0, .25)]
    if h < 3:
        T += [mauer((-.72, q), (.72, q), h, .36, .7, .5, saat + i, 0, lambda t, z, q=q: z > h * (.55 + .4 * math.sin(t * 5 + q * 4))) for i, q in enumerate((-.48, 0, .48))]
    else:
        T += [schaft, kasten(1.9, 1.9, .3, .06).verschoben(0, 0, h - .55), kasten(2.3, 2.3, .45, .08).verschoben(0, 0, h - .2)]
    ding(sc, [(summe(T), st)], (x, y, 0))
    P, W = [], []
    for z in (1.3, 1.62, 3.6, 3.92) if h > 3 else ():
        for w in range(4):
            for t in (-.54, -.18, .18, .54):
                a = math.radians(w * 90)
                P.append((x + t * math.cos(a) + .76 * math.sin(a), y + t * math.sin(a) - .76 * math.cos(a), z))
                W.append(w * 90)
    reihe(sc, totenkoepfe(1.1), P, W, 1., saat)


def grablege(sc, ort, dreh=0., saat=0):
    """Steinsarg mit verschobenem Deckel, darauf ein Gerippe mit Schwert."""
    st = S.fels(**{**STEIN, 'farbe': '#7d715f'})
    T = [kasten(1.15, 2.5, .62, .05).genarbt(.012, 2., saat).verschoben(0, 0, .31), kasten(1.35, 2.7, .16, .04).genarbt(.012, 2., saat + 1).gedreht('z', 5).verschoben(.08, .02, .71)]
    fig = Mensch('skelett', hoehe=1.75, haut=S.knochen(), fein=0, masse={'kopf': 1.15, 'kiefer': 1.15, 'uarm': (1., 1.3), 'oarm': (1., 1.3), 'oschenkel': (1., 1.3), 'uschenkel': (1., 1.3)})
    h = Haltung().arm('L', vor=22, seit=6, ein=34, beuge=62).arm('R', vor=22, seit=6, ein=34, beuge=66)
    liegt = gestellt(erstarrt(fig, h), (0, .95, .92), 1.1, 0, -90)
    klinge_ = waffe(R.schwert(1.15, .08, .30, .2, eis=S.eisen(rost=1.2), zier=S.bronze()), (0, -.05, 1.12), 90, 0, 1.)
    ding(sc, [(summe(T), st)] + liegt + klinge_, ort, dreh)


def kerzen(sc, ort, n=8, k=1.6, saat=0, watt=14., r=.35):
    ding(sc, gestellt(kerzengruppe(n, r, saat), k=k), ort)
    if watt:
        lampe(sc, (ort[0], ort[1], ort[2] + .7 * k), '#ffa04a', watt, .15)


def schaedelhuegel(sc, ort, r, h, saat=0, k=1.3, dicht=1.):
    """Kegel aus Schädeln und Knochen."""
    rg = np.random.default_rng(saat)
    n = int(dicht * math.pi * r * math.hypot(r, h) / (.30 * k) ** 2 * 1.5)
    a, q = rg.uniform(0, TAU, n), np.sqrt(rg.uniform(0, 1, n))
    form = lambda q, a: h * (1 - q ** 1.3) * (1 + .12 * np.sin(a * 3 + saat) * q) + .08
    P = np.stack([ort[0] + np.cos(a) * q * r, ort[1] + np.sin(a) * q * r, ort[2] + form(q, a) + rg.normal(size=n) * .05 * k], 1)
    kern = drehteil([(r, -.2), (r * .97, 0)] + [(r * t, form(t, 0.) * .96 - .1) for t in np.linspace(.9, 0, 12)], 40)
    ding(sc, [(kern.genarbt(.2 * k, 1.2 / k, saat), S.knochen('#4a3d2a', '#241b10'))], ort)
    reihe(sc, totenkoepfe(k), P[: n * 3 // 4], np.degrees(a[: n * 3 // 4]) + 90 + rg.normal(size=n * 3 // 4) * 30, 1., saat)
    streue(sc, [[(langknochen(.46 * k, .042 * k), S.knochen('#a8946c', '#64492a'))]], P[n * 3 // 4:], (.8, 1.2), 25, saat)


def beinbruecke(sc, x, saat):
    """Plattenbrücke, Brüstung aus Langknochen mit Schädeln auf den Eckblöcken."""
    rg = np.random.default_rng(saat)
    T = [kasten(.68, .86, .26, .035).genarbt(.012, 2., i * 4 + j).verschoben(-.70 + i * .70, -1.32 + j * .88, -.10 + rg.normal() * .008) for i in range(3) for j in range(4)]
    T += [kasten(2.2, .5, .9, .05).verschoben(0, y, -.62) for y in (-.6, .6)]
    T += [kasten(.44, .44, .62, .05).verschoben(s * 1.18, e * 1.72, .22) for s in (-1, 1) for e in (-1, 1)]
    ding(sc, [(summe(T), S.fels(**{**STEIN, 'farbe': '#8f826c'}))], (x, 0, 0))
    K = [langknochen(.46, .040).gedreht('z', 90).verschoben(s * 1.18, -1.42 + j * .104, .07 + z * .085) for s in (-1, 1) for z in range(3) for j in range(28) if rg.uniform() > .04]
    ding(sc, [(summe(K), S.knochen('#b5a27a', '#64492a'))], (x, 0, 0))
    reihe(sc, totenkoepfe(1.35), [(x + s * 1.18, e * 1.72, .72) for s in (-1, 1) for e in (-1, 1)], 0, 1., saat)


def bau(sc):
    tageslicht(sc, '#f0dcb8', 3.0, (-8, -7, 17), 9., ('#7c7468', '#3a3024', 1.0), ('#8c9cb8', .6))
    z = gelaende(sc, hoehe, zonen, [
        lage('coast_sand_01', 6., '#b0a48c', .98, .40, .8, .9),
        lage('monastery_stone_floor', 4.4, '#d6c29e', 1.25, .32, .8, .8, .9),
        lage('ganges_river_pebbles', 4.5, '#b09a74', .62, .30, .9),
        lage('cobblestone_floor_08', 2.7, '#b39c78', .58, .30, .9, .8)], bruch=.5)
    wasser(sc, '#070908', '#1c1c14')
    for i, x in enumerate((-5.5, 5.5)):
        beinbruecke(sc, x, i)
    st = S.fels(**STEIN)
    # Grabplatten im Boden, bündig und kaum dunkler als der Staub
    platten = [(-2.3, 6.4, 8), (2.4, 8.6, -5), (-2.4, -8.2, -6), (2.3, -5.6, 9), (-8., 4.4, 2), (8., -4.8, -3)]
    for i, (x, y, d) in enumerate(platten):
        ding(sc, [(kasten(.92, 1.9, .10, .03).genarbt(.010, 2., i), S.fels('#857962', '#554a39', 0., 1.2)), (zeichen(i, .55, .06, .02).verschoben(0, .25, .052), S.fels('#4a402f', '#2e271b', 0.))], (x, y, -.026), d)
    # Mauern aus Gebein
    for i, (p, q) in enumerate([((-9.75, 16.5), (-3.4, 16.5)), ((3.4, 16.5), (9.75, 16.5)), ((-9.75, -16.7), (9.75, -16.7)), ((-9.75, 2.), (-9.75, 16.5)), ((9.75, 2.), (9.75, 16.5)), ((-9.75, -16.7), (-9.75, -2.)), ((9.75, -16.7), (9.75, -2.))]):
        gebeinmauer(sc, p, q, i)
    for i, (x, y, h) in enumerate(((-11.9, -14.4, 6.4), (-12., -7.4, 2.2), (-11.8, 5., 5.6), (-11.9, 12.4, 6.6), (-12., 19.6, 6.2), (11.9, -14.8, 5.4), (11.8, -7.2, 6.6), (12., 5.4, 6.2), (11.9, 12.2, 2.6), (11.9, 19.4, 6.6))):
        PFEILER.extend(neu_hinzu(sc, pfeiler, x, y, h, i))
        if h < 3:
            ding(sc, [(quaderschutt(1.5, 16, i, .35, (.7, .5, .4)), st)], (x + (.4 if x < 0 else -.4), y - 1.8, .1))
    for i, (x, y, d) in enumerate(((-11.7, 8.7, 6), (11.8, 8.7, -8), (-11.6, -10.9, -5), (11.8, -10.9, 7), (-11.6, -4., 12), (11.7, 2.6, -6))):
        grablege(sc, (x, y, .05), d, i)
    # Schädelberg mit der Krone
    schaedelhuegel(sc, (0, 21.0, 0), 4.2, 2.6, 3)
    ding(sc, [(kasten(1.2, 1.2, 1.5, .06).verschoben(0, 0, .75), st), (kasten(1.5, 1.5, .22, .05).verschoben(0, 0, 1.55), st), (drehteil([(.30, 0), (.32, .05), (.31, .22), (.28, .22)], 24) + summe([umriss([(-.07, 0), (.07, 0), (0, .24)], .03).verschoben(0, -.30, .2).gedreht('z', i * 45) for i in range(8)]), S.gold(rauh=.45))], (0, 19.6, 1.3))
    schaedelhuegel(sc, (-9.6, 20.4, 0), 2.2, 1.3, 5, 1.2)
    schaedelhuegel(sc, (9.4, 20.8, 0), 2.5, 1.5, 6, 1.2)
    schaedelhuegel(sc, (-6.6, -20.6, 0), 2.4, .8, 7, 1.2)
    schaedelhuegel(sc, (7.4, -20.2, 0), 2.0, .7, 8, 1.2)
    # Knochenschutt am Rand und am Ufer
    schutt = [[(langknochen(.46, .042), S.knochen('#a8946c', '#64492a'))], [(langknochen(.34, .032), S.knochen('#b5a27a', '#64492a'))]] + totenkoepfe(1.05, None, 2)
    streue(sc, schutt, orte(1500, z, lambda X, Y: (draussen(X, Y) > .9) * (.35 + .65 * (rauh(X, Y, .5, 3) > .05)), 3), (.8, 1.2), 30)
    streue(sc, schutt, orte(120, z, lambda X, Y: (np.abs(np.abs(Y) - 1.25) < .25) * (np.abs(np.abs(X) - 5.5) > 1.7), 5), (.6, .9), 30)
    streue(sc, felsen(stoff=st), orte(50, z, lambda X, Y: draussen(X, Y) > .9, 4, 1.), (.15, .45), 14)
    # Kerzen
    for i, (x, y, n, w) in enumerate(((-9.1, 2.3, 9, 20), (9.1, 2.3, 9, 20), (-9.1, -2.4, 9, 20), (9.1, -2.4, 9, 20), (-2.6, 17.2, 10, 24), (2.6, 17.2, 10, 24), (-10.6, 10.3, 7, 16), (10.6, 7.0, 7, 16), (-10.6, -9.0, 7, 16), (10.6, -9.2, 7, 16), (-3.0, -17.6, 8, 16), (4.4, -17.7, 8, 16))):
        kerzen(sc, (x, y, .02), n, 1.6, i, w)


def lichtschacht(r, x, y):
    """Fahler Strahl aus dem eingebrochenen Gewölbe auf den Schädelberg."""
    ox, oy = bildort(GEMAELDE, (3., 50., 36.))
    ux, uy = bildort(GEMAELDE, (0., 44., 7.))
    t = np.clip((y - oy) / (uy - oy), 0, 1.25)
    mitte, halb = ox + (ux - ox) * t, .050 + .085 * t
    d = np.exp(-(np.abs(x - mitte) / halb) ** 2.6) * glattstufe(1.25, .85, t) * (.75 + .25 * np.sin(x * 90 + y * 14) * np.sin(x * 47))
    r = tonung(r, '#150e08', '#e8cf9c', .32)
    return r + d[..., None] * np.array([.34, .30, .22]) * (1 - .35 * t[..., None])


GEMAELDE = dict(
    auge=(-1.6, -15., 7.4), blick=(.3, 6., .2), brenn=21,
    himmel=('#0b0908', '#1c1610'), wolken=('#0b0908', '#1c1610', .1), berge=(),
    dunst=('#4c3e2c', 28., 90., .72), belichtung=1.45, nachher=lichtschacht)


def gewoelbe(sc):
    """Mittelschiff aus Spitzbögen; über dem Schädelberg ist die Decke eingebrochen."""
    st, dunkel = S.fels(**{**STEIN, 'skala': .45}), S.fels('#5c5142', '#282118', 0., .4)
    joche = np.arange(-4., 92., 11.)
    bogen = lambda t, w=11.4, z0=15., s=10.5: np.array([w * (1 - 2 * t), z0 + s * (1 - np.abs(1 - 2 * t) ** 1.7)])
    t = np.linspace(0, 1, 41)
    for i, y in enumerate(joche):
        P = [(bogen(u)[0], y, bogen(u)[1]) for u in t]
        ding(sc, [(rohr(P, .55, 6), st)])
        if i + 1 < len(joche):
            y2 = joche[i + 1]
            for a, b in ((y, y2), (y2, y)):
                K = [(bogen(u)[0], a + (b - a) * u, bogen(u)[1] + .1) for u in t]
                loch = i == 4
                ding(sc, [(rohr(K[: 14 if loch else None], .28, 6), st)] + ([(rohr(K[-13:], .28, 6), st)] if loch else []))
            decke = gitter(np.array([[(bogen(u)[0], v, bogen(u)[1] + .5) for v in np.linspace(y, y2, 12)] for u in t]))
            if i == 4:
                n = fraktal(decke.v, .5, 4, 3) * 2.2
                decke = decke.teil(np.hypot(decke.v[:, 0] - 1.5, (decke.v[:, 1] - (y + y2) / 2) * 1.1) + n > 5.0)
            ding(sc, [(decke, dunkel)])
        for s in (-1, 1):
            T = [kasten(3.4, 3.4, 1.2, .1).verschoben(0, 0, .6), kasten(2.3, 2.3, 15., .28).genarbt(.05, .8, i).verschoben(0, 0, 7.5), kasten(3.0, 3.0, .5, .1).verschoben(0, 0, 13.6), kasten(3.5, 3.5, .7, .1).verschoben(0, 0, 14.7)]
            T += [rohr([(q * 1.1, -1.15, 1.), (q * 1.1, -1.15, 13.4)], .22, 10) for q in (-1, 0, 1)]
            ding(sc, [(summe(T), st)], (s * 12.2, y, 0))
            # Schädelbänder und die Beinhauswand des Seitenschiffs
            K = [(s * 12.2 + q * .42, y - 1.28, z) for z in (2.6, 3.05, 7.6, 8.05) for q in (-2.4, -1.2, 0, 1.2, 2.4)] + [(s * (12.2 - 1.30), y + q * .42, z) for z in (2.6, 3.05, 7.6, 8.05) for q in (-2.4, -1.2, 0, 1.2, 2.4)]
            reihe(sc, totenkoepfe(1.5), K, [0] * 20 + [-s * 90] * 20, 1., i)
            wand = [(s * 17.4, y + q * .62, .4 + z * .56) for q in range(18) for z in range(15)]
            reihe(sc, totenkoepfe(1.7, None, 2), wand, -s * 90, 1., i + 30)
            ding(sc, [(kasten(1., 11., 16, 0).verschoben(s * 18.3, y + 5, 8), dunkel)])
    ding(sc, [(mauer((-20, 92), (20, 92), 27, .9, 1.8, .8, 5), dunkel)])


def riesenschaedel():
    """Haupt eines erschlagenen Riesen (Höhe etwa 10): schief eingesunken, die Schläfe eingeschlagen, innen schwarz."""
    k = 35 * 1.35
    kopf = totenkoepfe(35.)[0][0][0].genarbt(.16, .8, 4)
    hieb = kopf.v[np.argmax(kopf.v @ np.array([.50, -.36, 1.]))]
    kopf = kopf.teil(np.linalg.norm(kopf.v - hieb, axis=1) + fraktal(kopf.v, .9, 4, 3) * .9 > 1.3)
    t = np.linspace(-1, 1, 21)
    kern = drehteil(np.stack([.058 * k * np.sqrt(1 - t ** 2) + .001, .055 * k * t], 1), 32).verschoben(0, .030 * k, .055 * k)
    return [(g.gedreht('x', 10).gedreht('y', 15), st) for g, st in ((kopf, S.knochen('#ab9a74', '#3c2c18')), (kern, S.fels('#0d0906', '#060403', 0., .4)))]


def buehne(sc):
    for o in PFEILER:
        o.hide_render = True
    ohne_sonne(sc)
    B.himmel(sc, '#6a6458', '#2c2218', .6)
    for ort, farbe, st in (((-9, -12, 10), '#d8b484', 1.5), ((10, -4, 5), '#b87a44', .8), ((2, 14, 9), '#a8b0c0', .7)):      # das Gewölbe hält den Himmel ab: Aufhellung ohne Schatten
        B.sonne(sc, ort, st, farbe, 30., False)
    fernland(sc, lambda X, Y: rauh(X, Y, .3, 5) * .25, lambda X, Y: np.stack([X * 0, X * 0 + 1, X * 0], -1), [lage('coast_sand_01', 6., '#b0a48c', .98, .40), lage('coast_sand_01', 6., '#b0a48c', .98, .40), lage('ganges_river_pebbles', 6., '#b09a74', .62, .30), lage('coast_sand_01', 6., '#b0a48c', .98, .40)], x=22., y=(-26., 92.))
    gewoelbe(sc)
    ding(sc, [(kasten(16, 14, .2, 0), fensterlicht('#dcd8c8', 2.6))], (1.5, 45.5, 31.))       # Tageslicht über dem Loch
    # Schädelberg mit dem Haupt eines Riesen, dahinter die Feldzeichen der Fähnlein
    schaedelhuegel(sc, (0, 44, 0), 11.5, 5.2, 11, 2.6)
    ding(sc, riesenschaedel(), (.3, 42.6, 5.6), 10)
    for i, (x, y, z, h, n) in enumerate(((-1.8, 45, 5., 12.5, -4), (-6.2, 42, 2.6, 9.0, -9), (6.4, 42, 2.6, 9.4, 12), (-9.4, 40, .8, 7.2, -14), (9.6, 40.5, .8, 7.4, 9))):
        ding(sc, standarte((0, 0, 0), h, 2.2, 3.8, ['#4c1c18', '#2c2e38', '#40331c', '#3c2218', '#26302a'][i], i, n), (x, y, z), 6 * (i - 2))
    spot = bpy.data.lights.new('schacht', 'SPOT')
    spot.energy, spot.color, spot.spot_size, spot.spot_blend, spot.shadow_soft_size = 110000., S.hexf('#f0dfbc')[:3], math.radians(42), .7, 1.2
    o = bpy.data.objects.new('schacht', spot)
    o.location, o.rotation_euler = (3.2, 41., 33.), (math.radians(-6), math.radians(5), 0)
    sc.collection.objects.link(o)
    for i, (x, y, z, w) in enumerate(((-4.6, 16.5, 0, 120), (4.6, 16.9, 0, 120), (-9.4, 24, 0, 160), (9.4, 24, 0, 160), (-9.8, 35, 0, 220), (9.8, 35, 0, 220), (-5.5, 33.8, .4, 200), (5.5, 34., .4, 200), (-3.0, 3.0, 0, 60), (2.8, 2.6, 0, 60))):
        kerzen(sc, (x, y, z), 14, 2.6 if y > 10 else 2., i + 20, w * 7, .6)
