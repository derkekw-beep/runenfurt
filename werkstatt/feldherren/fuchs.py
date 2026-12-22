"""Fuchs, Auge des Waldes: niemand kennt Namen oder Gesicht. Halbe Maske aus bemaltem Holz, tiefe Kapuze, Bogen, Licht durch das Laub."""

from figuren.teile_feldherren import *


def gesicht(b):
    k = b.kopf
    # Schmales Gesicht, das Mann oder Frau sein kann; zu sehen sind nur Mund, Kinn und die Augen in den Löchern
    k.breiter([-1.0, -0.7, -0.3, 0.1, 1.0], [0.92, 0.95, 0.97, 1.0, 1.0])
    k.zug((0.62, -0.68, -0.44), (0.26, 0.4, 0.24), (-0.06, 0.06, 0)).zug((0, -1.0, -0.86), (0.30, 0.34, 0.17), (0, -0.035, -0.02)).zug(
        (0.70, -0.72, -0.08), (0.24, 0.32, 0.14), (0.03, -0.04, 0.02)
    )
    k.lippen().lider(0.28, 0.14, aussen=-0.05)
    k.falte([(0.23, -0.24), (0.34, -0.38), (0.42, -0.52)], 0.8, 2.6, 0.5, seite=-1).falte([(0.40, -0.55), (0.47, -0.53)], 0.7, 1.6, 0.3)
    k.beulen(0.4, 7.0, 4)
    k.grundton('#a8826a', '#94503e', '#a88a68', '#54402f', '#86504a', 0.55, 0.3)
    k.malen(glattstufe(0.0, 0.5, fraktal(k.q, 6, 4, 11)) * glattstufe(-0.2, -0.7, k.q[:, 2]), '#4a3a2a', 0.40)  # Erde am Kinn
    k.malen(k.fleck((0.46, -0.85, 0.06), (0.42, 0.5, 0.30)), '#1d1512', 0.85)  # geschwärzt unter der Maske
    k.furchen_dunkeln('#3a2418', 0.4)
    k.blick('#a9843a', '#c6bba6', (14, 0), 0.25)


def maske(b):
    """Halbe Fuchsmaske: vom Kopf abgenommen, zur Schnauze ausgezogen, geschnitzte Kanten, abgewetzte Farbe."""
    k = b.kopf
    unten = lambda x: (
        np.interp(np.abs(x), [0, 0.16, 0.34, 0.60, 0.85, 1.0], [-0.37, -0.36, -0.30, -0.37, -0.24, 0.02])
        + 0.045 * np.abs(((np.abs(x) * 7.5) % 2) - 1) * (np.abs(x) > 0.30)
    )
    loch = lambda q: ((np.abs(q[:, 0]) - 0.47) / 0.215) ** 2 + ((q[:, 2] - 0.075 - 0.30 * (np.abs(q[:, 0]) - 0.47)) / 0.105) ** 2
    bereich = lambda q: (q[:, 1] < -0.10) & (q[:, 2] > unten(q[:, 0])) & (q[:, 2] < 0.92) & (np.abs(q[:, 0]) < 1.0) & (loch(q) > 1)
    m = bereich(k.q0)
    F = k.F[m[k.F].all(1)]
    ix, neu = np.unique(F, return_inverse=True)
    n = Netz(k.v[ix], neu.reshape(-1, 4), k.w[ix])
    q = (n.v - k.m) / k.h
    # Schnauze: Nasenrücken weit nach vorn, schmal und leicht nach unten; Wangen laufen in Spitzen aus
    s = np.exp(-((q[:, 0] / 0.30) ** 2)) * glattstufe(0.42, -0.20, q[:, 2])
    a = np.abs(q[:, 0])
    nase = np.exp(-((a / 0.20) ** 2) - ((q[:, 2] + 0.20) / 0.17) ** 2)
    glatt = Netz(q + punktnormalen(k.v, k.F)[ix] * 0.055, n.f).geglaettet(26)
    g = glatt.v
    g[:, 1] += np.minimum(q[:, 1] - 0.045 - g[:, 1], 0)
    g[:, 1] -= 0.36 * s + 0.22 * nase
    g[:, 2] -= 0.02 * s + 0.03 * nase
    g[:, 0] *= 1 - 0.20 * nase
    kante = np.exp(-(((a - 0.245 - 0.10 * glattstufe(-0.2, 0.5, q[:, 2])) / 0.05) ** 2)) * glattstufe(0.62, 0.2, q[:, 2])
    g[:, 1] -= 0.030 * kante  # Grat neben dem Nasenrücken
    rand = np.exp(-(((np.sqrt(loch(q)) - 1.0) / 0.22) ** 2))
    g[:, 1] -= 0.045 * rand
    g[:, 1] -= 0.05 * np.exp(-(((q[:, 2] - 0.30 - 0.45 * (a - 0.2)) / 0.06) ** 2)) * (a > 0.12) * glattstufe(0.95, 0.7, a)  # Brauenschnitt
    # Farbe: Rost auf Holz, Kalkweiß an Schnauze und Wangen, Ruß um die Augen
    fr = fraktal(q, 7, 4, 3)
    fa = np.tile(srgb('#8a4526'), (len(q), 1))

    def auf(w, c, d):
        w = np.clip(w * d, 0, 1)[:, None]
        fa[:] = fa * (1 - w) + srgb(c) * w

    auf(glattstufe(-0.1, 0.5, fr), '#5e2c1a', 0.7)
    weiss = np.maximum(glattstufe(0.02, -0.05, q[:, 2] - np.interp(a, [0, 0.18, 0.5, 1.0], [-0.13, -0.02, -0.02, 0.26]) + 0.04 * fr), 0)
    auf(weiss, '#b9ad96', 0.92)
    auf(
        np.exp(-(((np.sqrt(loch(q)) - 1.0) / 0.42) ** 2))
        + 0.8 * np.exp(-(((q[:, 2] - 0.02 + 0.5 * (a - 0.30)) / 0.045) ** 2)) * (a > 0.10) * (a < 0.32),
        '#1c1310',
        0.9,
    )
    auf(np.exp(-((a / 0.10) ** 2) - ((q[:, 2] + 0.25) / 0.085) ** 2), '#15100e', 0.95)
    auf(np.exp(-((a / 0.045) ** 2)) * glattstufe(0.25, 0.5, q[:, 2]), '#b9ad96', 0.8)
    auf(glattstufe(0.20, 0.42, fraktal(q * (1, 1, 0.4), 16, 3, 8)), '#7d6040', 0.75)  # abgeplatzt bis aufs Holz
    auf(glattstufe(0.05, 0, np.abs(fraktal(q * (2.2, 1, 0.5), 6, 3, 14))), '#20140d', 0.6)
    n = Netz(g * k.h + k.m, n.f, n.w)
    dick = n.verdickt(0.0045)
    b.vom_koerper('maske', dick, bemalt(0.62, 0, 0.35, 45.0), farbe=np.vstack([fa, fa * 0.3]), kante=0)
    stoff = bemalt(0.7, 0, 0.35, 45.0)
    for s_ in (1, -1):  # Ohren
        u, t = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 30), indexing='ij')
        breit = 0.30 * (1 - t**1.35) + 0.004
        P = np.stack([u * breit + 0.10 * t, -0.10 * (1 - u * u) * (1 - t) * -1 - 0.06 * t, t * 0.74], -1).reshape(-1, 3)
        o = gitter(P.reshape(25, 30, 3)).gedreht('y', 14).gedreht('x', 10).gedreht('z', 12)
        o = o.skaliert(s_, 1, 1).verschoben(s_ * 0.52, -0.62, 0.74)
        w = np.abs(u).ravel()
        f = np.where((glattstufe(0.62, 0.5, w + 0.5 * t.ravel() ** 3) > 0.5)[:, None], srgb('#2a1c16'), srgb('#8a4526'))
        f = f * (1 - 0.7 * glattstufe(0.55, 0.95, t.ravel()))[:, None] * (1 + 0.25 * fraktal(P, 9, 3, 5))[:, None]
        netz = k.aufsetzen(o)
        if netz.normalen().mean(0) @ (k.R @ v3(0, -1, 0)) < 0:
            netz.f = [x[::-1] for x in netz.f]
        b.dazu(f'ohr{s_}', netz.verdickt(0.004), stoff, farbe=np.vstack([f, f * 0.5]), fein=1, kante=0)


def szene():
    h = Haltung().rumpf(4, dreh=-14).kopf(5, dreh=-6, neig=4)
    h.greif('L', (0.04, -0.66, -0.36), (0.10, 0.06, 1), pol=(1, 0.2, -0.8)).greif(
        'R', (-0.28, -0.52, -0.42), (0.30, -0.10, 0.95), pol=(1, 0.3, -0.8)
    ).faust('L').faust('R', 0.9, 0.9)
    b = Bueste(
        'frau',
        h,
        masse={
            'kopf': (1.10, 1.06, 1.06),
            'hals': (0.95, 1.1),
            'schluessel': (1.12, 1.15),
            'oarm': (1.0, 1.08),
            'uarm': (1.0, 1.08),
            'hand': (1.14, 1.05),
        },
    )
    gesicht(b)
    b.posieren(hautstoff())
    fig, k = b.fig, b.kopf
    leder, moos = altleder('#4e3a28', '#1f140c', '#86684a'), S.tuch('#434a34', '#20241a', dreck=0.6)
    hemd(fig, S.tuch('#5c5140', '#2b241b', dreck=0.6), 0.016, 1.9, 0.45, 0.006)
    v = fig.koerper.v
    rumpf = fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R', 'huefte') > 0.5
    fig.teil('wams', fig.huelle(rumpf & (v[:, 2] < fig.G['hals'][0][2] - 0.03) & (v[:, 2] > fig.z(0.5)), 0.026, 0.006, 14), leder, fein=1)
    schienen(fig, leder, ('uarm',), 0.020, 0.16, 0.88)
    handschuh(fig, altleder('#3a2a1c', '#160e08'), 0.06, 0.006)
    riemen(
        fig,
        'koecherriemen',
        [(-0.15, -0.09, 1.45), (-0.05, -0.2, 1.35), (0.08, -0.2, 1.22), (0.17, -0.13, 1.08)],
        altleder('#33241a', '#120b07'),
        0.040,
        0.044,
    )
    b.von_figur()
    for d in b.dinge:
        if d.name.startswith('handschuh'):
            d.fein = 1
    maske(b)
    # Kapuze: Rand locker um die Maske, unter dem Kinn übereinandergeschlagen
    rand = kurve(
        [
            k.ort(-1.05, -1.25, -1.75),
            k.ort(-1.22, -0.95, -1.10),
            k.ort(-1.34, -0.52, -0.45),
            k.ort(-1.32, -0.42, 0.25),
            k.ort(-1.02, -0.44, 0.90),
            k.ort(-0.50, -0.52, 1.27),
            k.ort(0, -0.60, 1.42),
            k.ort(0.50, -0.52, 1.27),
            k.ort(1.02, -0.44, 0.90),
            k.ort(1.32, -0.42, 0.25),
            k.ort(1.34, -0.52, -0.45),
            k.ort(1.22, -0.95, -1.10),
            k.ort(0.95, -1.32, -1.70),
        ],
        90,
    )
    t = np.linspace(0, 1, 46)
    x = rand[:, None] + t[None, :, None] * np.array([0, 0.66, 0]) + t[None, :, None] * (rand - rand.mean(0))[:, None] * np.array([0.50, 0, 0.06])
    x[..., 2] += 0.07 * np.sin(np.pi * np.clip(t * 1.8, 0, 1))[None]
    fest = np.zeros(x.shape[:2], bool)
    fest[:, 0] = True
    x = tuchfall(x, fest, b.hindernis(('hemd', 'wams')), schritte=130, abstand=0.010)
    b.dazu('kapuze', bahn(x, 0.004, 1, 0.0042), moos, kante=0)
    # Umhang und Halstuch
    p = pelerine(b, 0.105, 0.62, -168, 168, 170, 60, 0.42, 1.515, eng=1.02)
    fest = np.zeros(p.shape[:2], bool)
    fest[:, 0] = True
    p = tuchfall(p, fest, b.hindernis(('hemd', 'wams', 'koecherriemen')), schritte=130, abstand=0.013)
    b.dazu('umhang', bahn(p, 0.004, 1, 0.003), moos, kante=0)
    w = np.linspace(0, TAU, 60)
    schal = np.stack([0.112 * np.sin(w), -0.010 - 0.108 * np.cos(w), 1.512 - 0.034 * np.cos(w) + 0.006 * np.sin(3 * w)], 1)
    kragenrohr(b, 'halstuch', schal, (0.036, 0.021), S.tuch('#5a3d2a', '#2a1a10', dreck=0.6), 150, 26, 0.012, 3, zu=True, drall=2)
    kopfhaar(
        b,
        'straehne',
        haarstoff('#4a3222', '#7d5a3c', '#1c110a'),
        420,
        lambda q: np.exp(-(((np.abs(q[:, 0]) - 1.0) / 0.10) ** 2) - ((q[:, 2] - 0.15) / 0.3) ** 2) * (np.abs(q[:, 1] + 0.25) < 0.2),
        0.15,
        lambda q: np.stack([np.sign(q[:, 0]) * 0.1, -0.75 + 0 * q[:, 0], -0.9 + 0 * q[:, 0]], 1),
        stehen=0.4,
        hindernis=b.hindernis(('maske', 'halstuch')),
        schritte=14,
        schwer=0.9,
        krause=0.18,
        bueschel=14,
        zu=0.7,
    )
    # Bogen in der Linken, ein Pfeil in der Rechten
    n0 = len(fig.teile)
    gib(fig, 'L', R.bogen(1.42, 0.20, S.holz('#6b4a2c', '#2a1a0e')), 1.0, dreh=62)
    pf = [(n, z.gedreht('x', 180).verschoben(0, 0, 0.30), st) for n, z, st in R.pfeil(0.74)]
    gib(fig, 'R', [(n, z.skaliert(1.5, 1.5, 1) if n != 'schaft' else z.skaliert(1.25, 1.25, 1), st) for n, z, st in pf], 1.0)
    b.von_figur(n0)
    # Köcher über der rechten Schulter
    rg = np.random.default_rng(2)
    c = b.lage(v3(-0.155, 0.10, 1.56)[None], fig.w_starr(1, 'brust'))[0]
    for i in range(7):
        a = v3(rg.uniform(-0.035, 0.035), rg.uniform(-0.03, 0.03), rg.uniform(-0.02, 0.035))
        d = norm(v3(-0.20 + rg.normal() * 0.05, 0.10, 1))
        federn = summe(
            umriss([(0.004, 0.0), (0.026, 0.012), (0.026, 0.075), (0.004, 0.095)], 0.0016).gedreht('z', w + i * 31) for w in (0, 120, 240)
        ).matrix(ausrichten((0, 0, 1), d), c + a)
        b.dazu(f'feder{i}', federn, S.tuch(('#a89c84', '#6a5238', '#8a3a22')[i % 3], '#3a2e22'))
        b.dazu(f'schaft{i}', zylinder(c + a - d * 0.2, c + a + d * 0.105, 0.0042, 0.0042, 8), S.holz('#8a7050'))
    # Wald
    wand = [
        (
            staemme([(-0.62, 1.5, 0.17), (0.70, 2.1, 0.20), (-1.25, 3.0, 0.26), (1.55, 3.6, 0.30), (0.12, 4.4, 0.24), (-0.45, 5.2, 0.22)], 4),
            S.holz('#4a4030', '#1a150e', 0.7),
        )
    ]
    laub = np.stack([rg.uniform(-1.3, 1.3, 1500), rg.uniform(1.3, 3.6, 1500), 0 * rg.uniform(size=1500)], 1)
    laub[:, 2] = rg.uniform(0.6, 2.9, 1500)
    dicht = fraktal(laub, 1.7, 3, 8) + 0.35 * np.abs(laub[:, 0]) + 0.5 * np.clip(laub[:, 2] - 1.75, -1, 1) > 0.30
    wand.append((blaetter(laub[dicht], 0.085, 5), S.tuch('#5d6b34', '#2a3318', dreck=0.2)))
    # Blätter zwischen Sonne und Figur werfen Lichtflecken; das Gesicht bleibt frei
    lampe, ziel = np.array([-1.25, -1.5, 2.65]), k.ort(0, -0.9, -0.1)
    A = np.stack([rg.uniform(-0.45, 0.45, 300), rg.uniform(-0.2, 0.1, 300), rg.uniform(1.0, 1.85, 300)], 1)
    A = A[(np.linalg.norm((A - ziel) * (1, 0, 1), axis=1) > 0.135) & (fraktal(A * (1, 0, 1), 5, 2, 3) > 0.18)]
    wand.append((blaetter(lampe + (A - lampe) * 0.42, 0.055, 9), S.tuch('#3a4424')))
    return dict(
        gruppe=[b],
        stimmung='wald',
        hoehe=0.83,
        mitte=1.468,
        seite=0.0,
        brenn=95,
        kulisse=False,
        extra=wand,
        schein=(0.66, 0.24, 0.75),
        dunst=1.5,
        umgebung=0.20,
        licht=[
            (tuple(lampe), tuple(ziel), 0.16, 125, '#ffe8b4'),
            ((1.5, 1.3, 2.5), (0, 0, 1.5), 0.5, 62, '#c4d88a'),
            ((0.8, -2.4, 1.3), (0, 0, 1.5), 1.2, 22, '#c8c49a'),
            ((0.6, 2.2, 3.4), (0.1, 3.2, 1.6), 0.8, 60, '#d8e49a'),
        ],
    )
