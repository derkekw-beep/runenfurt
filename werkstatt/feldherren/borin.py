"""Wallmeister Borin: Zwerg und Baumeister. Geflochtener Bart voller Steinstaub, Schürze über dem Kettenhemd, Fäustel auf der Schulter, Zirkel in der Hand."""

from figuren.teile_feldherren import *


def gesicht(b):
    k = b.kopf
    # Breiter, kurzer Schädel: Knollennase, Wulstbrauen, tief liegende Augen, Pausbacken über dem Bart
    k.breiter([-1.0, -0.6, 0, 0.5, 1.0], [1.10, 1.12, 1.06, 1.0, 0.98])
    k.zug((0, -1.20, -0.25), (0.30, 0.40, 0.20), (0, -0.11, -0.05)).zug((0.19, -1.02, -0.27), (0.17, 0.28, 0.15), (0.085, -0.02, 0)).zug(
        (0, -1.04, 0.0), (0.17, 0.3, 0.18), (0, -0.05, 0)
    )
    k.zug((0.38, -0.97, 0.26), (0.42, 0.30, 0.14), (0, -0.125, -0.055)).zug((0, -1.0, 0.24), (0.20, 0.3, 0.12), (0, -0.06, -0.02))
    k.zug((0.60, -0.80, -0.17), (0.30, 0.36, 0.20), (0.05, -0.085, 0.03)).zug((0.85, -0.15, -0.55), (0.35, 0.5, 0.3), (0.09, 0, -0.02))
    k.zug((0.46, -0.90, -0.13), (0.24, 0.25, 0.08), (0, -0.04, -0.02)).zug((0.58, -0.93, 0.17), (0.26, 0.25, 0.11), (0, -0.045, -0.05))
    k.zug((0, -0.60, 0.95), (0.8, 0.8, 0.5), (0, -0.03, -0.03))
    k.lider(0.22, 0.16, aussen=0.10)
    k.falte([(0.09, 0.40), (0.07, 0.29), (0.11, 0.15)], 1.8, 2.6, 0.6).falte([(0, 0.36), (0.015, 0.28), (0, 0.18)], 0.9, 1.8, 0.4, False)
    for z, x, x1, t in ((0.44, -0.62, 0.60, 1.0), (0.55, -0.48, 0.66, 0.9), (0.67, -0.56, 0.30, 0.7)):
        m = (x + x1) / 2
        k.falte([(x, z - 0.06), (m - 0.3, z + 0.035), (m, z - 0.01), (m + 0.28, z + 0.03), (x1, z - 0.05)], t, 2.8, 0.4, False)
    k.falte([(0.25, -0.20), (0.36, -0.31), (0.46, -0.46)], 1.8, 3.4, 0.8, seite=-1)
    k.falte([(0.26, -0.05), (0.42, -0.14), (0.62, -0.09)], 1.1, 2.0, 0.7, seite=-1).falte(
        [(0.32, -0.13), (0.48, -0.23), (0.68, -0.17)], 0.7, 2.4, 0.3
    )
    for a, l in ((0.18, 0.12), (0.09, 0.17), (0.0, 0.16), (-0.08, 0.11)):
        k.falte([(0.72, 0.05 + a * 0.35), (0.72 + l * 0.5, 0.04 + a * 0.8), (0.72 + l, 0.02 + a * 1.2)], 1.0, 1.6, 0.3)
    k.falte([(0.24, 0.17), (0.45, 0.19), (0.66, 0.10)], 1.3, 1.8, 0.4)
    k.beulen(0.9, 6.0, 4).runzeln(lambda q: glattstufe(0.3, 0.1, q[:, 1]) * glattstufe(-0.7, -0.4, q[:, 2]), 0.35)
    # Haut: gerötet von Wind und Bier, geädert, dann Steinstaub, wo der Schweiß ihn hält
    k.grundton('#a9785c', '#9a4a38', '#a8825e', '#4e342a', '#7d4238', 0.95, 0.40)
    k.malen(
        glattstufe(0.1, 0.0, np.abs(fraktal(k.q, 15, 3, 9)))
        * np.maximum(k.fleck((0, -1.2, -0.25), (0.3, 0.4, 0.2)), k.fleck((0.6, -0.8, -0.18), (0.25, 0.4, 0.2))),
        '#7a2c24',
        0.45,
    )
    k.furchen_dunkeln('#38201a', 0.55)
    staub = glattstufe(-0.05, 0.45, fraktal(k.q, 4.2, 4, 21)) * (
        0.35 + 0.65 * glattstufe(0.3, 0.8, k.q[:, 2]) + 0.4 * k.fleck((0.7, -0.75, -0.05), (0.25, 0.4, 0.15))
    )
    k.malen(staub, '#b3a893', 0.55)
    k.blick('#6d5a34', '#c2b4a2', (7, 0), 0.5)


def haar(b):
    k = b.kopf
    bart, hell = haarstoff('#6e4a30', '#a98a66', '#2e1a10'), haarstoff('#8a7760', '#c6b89c', '#4a382a')  # rotbraun, vom Staub gebleicht
    wand = b.hindernis(('geflecht_grund', 'schuerze'))
    kopfhaar(
        b,
        'haar',
        bart,
        7000,
        lambda q: haupthaar(q, 1.02, 0.0) * (q[:, 2] < 0.72 - 0.25 * (q[:, 1] < 0)),
        lambda q: 0.045 + 0.05 * glattstufe(-0.2, 0.8, q[:, 1]),
        lambda q: np.stack([q[:, 0] * 0.45, 0.55 + 0 * q[:, 0], -0.75 + 0 * q[:, 0]], 1),
        stehen=0.55,
        hindernis=wand,
        schritte=9,
        schwer=0.5,
        krause=0.30,
        bueschel=450,
        zu=0.6,
    )
    unten = lambda q: np.stack([q[:, 0] * 0.30, -0.45 * glattstufe(-0.1, -0.9, q[:, 1]) - 0.05, -1 + 0 * q[:, 0]], 1)
    kopfhaar(
        b,
        'bart',
        bart,
        12000,
        lambda q: bartwuchs(q, 0.03),
        lambda q: 0.034 + 0.030 * glattstufe(0.0, -0.95, q[:, 1]),
        unten,
        stehen=0.55,
        saat=2,
        hindernis=wand,
        schritte=12,
        schwer=0.6,
        krause=0.24,
        wellen=1.4,
        bueschel=420,
        zu=0.7,
    )
    kopfhaar(
        b,
        'staubhaar',
        hell,
        2500,
        lambda q: bartwuchs(q, 0.03),
        lambda q: 0.03 + 0.028 * glattstufe(0.0, -0.95, q[:, 1]),
        unten,
        stehen=0.62,
        saat=12,
        hindernis=wand,
        schritte=12,
        schwer=0.6,
        krause=0.34,
        wellen=1.4,
    )
    kopfhaar(
        b,
        'schnauz',
        bart,
        3000,
        schnauzbart,
        lambda q: 0.045 + 0.05 * np.abs(q[:, 0]),
        lambda q: np.stack([q[:, 0] * 2.4 + 0.35 * np.sign(q[:, 0]), 0 * q[:, 0] - 0.35, -0.55 + 0 * q[:, 0]], 1),
        stehen=0.5,
        saat=3,
        hindernis=wand,
        schritte=10,
        schwer=0.75,
        krause=0.12,
        bueschel=130,
        zu=0.7,
    )
    brauen(b, haarstoff('#80654c', '#c2b294', '#38261a'), 1300, 0.019, 0.22, wild=0.45, dick=0.00034)
    # Drei Zöpfe mit Bronzeringen
    brust = np.vstack([d.v for d in b.dinge if d.name in ('geflecht_grund', 'schuerze')])
    vorn = cKDTree(brust[:, [0, 2]])
    bronze = S.bronze(farbe='#8a7450', dunkel='#40321e', rost=0.3)
    for i, (x, x1, z1, r) in enumerate(((0, 0.010, 1.135, 0.030), (0.44, 0.115, 1.225, 0.021), (-0.44, -0.105, 1.215, 0.021))):
        a = k.ort(x, -1.04 if x == 0 else -0.90, -0.86 if x == 0 else -0.78)
        e = b.lage(v3(x1, -0.25, z1)[None] * b.f, b.fig.w_starr(1, 'brust'))[0]
        P = kurve([a, a * 0.62 + e * 0.38 + v3(x * 0.05, -0.034, 0), a * 0.25 + e * 0.75 + v3(x * 0.03, -0.022, 0), e], 24)
        # Der Zopf liegt vor allem, was auf der Brust getragen wird
        _, nah = vorn.query(P[:, [0, 2]], 24)
        davor = np.minimum(P[:, 1], brust[nah, 1].min(1) - r * b.f * 1.05)
        P[2:-2, 1] = np.convolve(davor, np.ones(5) / 5, 'valid')
        P[-2:, 1] = P[-3, 1]
        zopf = flechtzopf(
            b,
            f'zopf{i}',
            P,
            haarstoff('#7a5436', '#b8986e', '#35200f'),
            r,
            4 if x == 0 else 3.5,
            4200 if x == 0 else 2600,
            spitz=0.66,
            saat=i,
            quaste=0.05,
            lose=0.07,
        )
        # Bronzering über der Quaste, das Haar darin eingeschnürt
        m, d = kurve(P, 60)[49], norm(P[20] - P[19])
        H = zopf.v.reshape(-1, 60, 3)
        eng = 0.45 * np.exp(-(((np.arange(60) - 49) / 3.0) ** 2))[None, :, None]
        zopf.v = (H + (kurve(P, 60)[None] - H) * eng).reshape(-1, 3)
        reif = drehteil([(1.0, -0.6), (1.12, -0.5), (1.05, -0.2), (1.05, 0.2), (1.12, 0.5), (1.0, 0.6)], 26, deckel=False)
        reif = reif.verdickt(0.14).skaliert(r * b.f * 0.80)
        b.dazu(f'reif{i}', reif.matrix(ausrichten((0, 0, 1), d), m), bronze)


def zirkel(laenge=0.34):
    """Steinmetzzirkel, die Spitzen nach oben: zwei geschmiedete Schenkel, Niet, Stellbogen, gedrehter Griff. Griffpunkt im Ursprung."""
    n, z0 = LEER, 0.085
    for g in (1, -1):
        P = kurve(
            [
                (0, g * 0.003, z0),
                (g * 0.014, g * 0.003, z0 + 0.035),
                (g * 0.034, g * 0.003, z0 + 0.11),
                (g * 0.070, 0, z0 + laenge * 0.72),
                (g * 0.080, 0, z0 + laenge),
            ],
            24,
        )
        n = n + rohr(P, [0.0100, 0.0095, 0.0085, 0.0070, 0.0014], 8, None, 1.3)
    n = n + zylinder((0, -0.015, z0), (0, 0.015, z0), 0.024, 0.024, 24, 0.003) + zylinder((0, -0.020, z0), (0, 0.020, z0), 0.010, 0.010, 14, 0.002)
    w = np.radians(np.linspace(-17, 17, 20))
    n = n + rohr(np.stack([np.sin(w) * 0.17, 0 * w - 0.010, z0 + np.cos(w) * 0.17], 1), 0.0045, 7)
    return n + drehteil(
        [
            (0, -0.085),
            (0.014, -0.080),
            (0.017, -0.066),
            (0.010, -0.052),
            (0.0125, -0.02),
            (0.0125, 0.03),
            (0.010, 0.052),
            (0.018, 0.062),
            (0.012, 0.072),
        ],
        18,
    )


def szene():
    h = Haltung().rumpf(0, dreh=-12).kopf(-2, dreh=4, neig=-2)
    h.greif('R', (-0.13, -0.60, -0.44), (0.10, 0.10, 1), pol=(1, 0.3, -0.6)).greif(
        'L', (0.05, -0.64, -0.46), (0.09, 0.06, 1), pol=(1, 0.3, -0.6)
    ).faust('R').faust('L', 0.9, 0.95)
    b = Bueste(
        'mann',
        h,
        masse={
            'kopf': (1.14, 1.22, 1.18),
            'hals': (0.42, 1.45),
            'schluessel': (1.05, 1.35),
            'brust': (0.90, 1.34, 1.36),
            'bauch': (0.85, 1.35, 1.5),
            'oarm': (0.82, 1.5),
            'uarm': (0.80, 1.45),
            'hand': 1.24,
        },
    )
    gesicht(b)
    b.posieren(hautstoff(), hautstoff(rauh=0.6), gebraucht('#a07860', '#8a4a3a', '#4a3426', 2, '#b3a893'))
    fig, eisen_, leder = b.fig, S.eisen(rost=0.8, farbe='#7e7c76', dunkel='#403e3a', rauh=0.46), altleder()
    # Gambeson, darauf das Kettenhemd aus Ringen
    hemd(fig, S.tuch('#5a4c3a', '#2a2018'), 0.016, 1.86, 0.45, 0.004)
    v = fig.koerper.v
    kurz = np.max([fig.laengs('oarm.' + q) * (fig.g('oarm.' + q) > 0.4) for q in 'LR'], 0) < 0.80
    rumpf = fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'huefte') > 0.5
    fig.teil(
        'geflecht_grund',
        fig.huelle(rumpf & kurz & (v[:, 2] < fig.G['hals'][0][2] - 0.004) & (v[:, 2] > fig.z(0.5)), 0.030, 0.004, 7),
        S.glatt('#17130f', 0.9),
    )
    schienen(fig, leder, ('uarm',), 0.026, 0.22, 0.86)
    fig.teil('schuerze', aufgelegt(b, (0.105, 0.125, 0.175, 0.21, 0.22), 1.375, 0.92, 0.016, ('geflecht_grund',)), leder, fein=1)
    for g in (1, -1):
        riemen(
            fig,
            f'traeger{g}',
            [(g * 0.092, -0.20, 1.36), (g * 0.110, -0.14, 1.46), (g * 0.105, -0.02, 1.53), (g * 0.06, 0.10, 1.48)],
            altleder('#3f2a1a', '#170d06'),
            0.036,
            0.046,
        )
    b.von_figur()
    g = next(d for d in b.dinge if d.name == 'geflecht_grund')
    n = len(g.v) // 2
    b.dazu(
        'geflecht',
        geflecht(g.v[:n], [t for t in g.f if max(t) < n], lambda p: p[:, 2] > 1.02, 0.0105, 0.0014, saat=1),
        S.eisen(farbe='#74736e', dunkel='#3c3a36', rost=0.7, rauh=0.48),
        kante=0,
    )
    # Schürze: Naht am Rand, Nieten an den Trägern
    s = next(d for d in b.dinge if d.name == 'schuerze')
    G = s.v[: 40 * 60].reshape(40, 60, 3)
    b.dazu(
        'naht',
        summe(
            kapsel(p, q, 0.0016, None, 6, 3)
            for K in (G[2, 2:], G[-3, 2:], G[2:-2, 2])
            for p, q in zip(*(lambda k: (k[::3], k[1::3]))(kurve(K + v3(0, -0.002, 0), 150)))
        ),
        S.tuch('#a08a64', '#5a4a30'),
        kante=0,
    )
    b.dazu('nieten', nieten([G[i, j] + v3(0, -0.003, 0) for i in (3, 6, -7, -4) for j in (3,)], 0.0065), eisen_)
    haar(b)
    # Fäustel und Zirkel
    fb = [(n_, z.kopie(), st) for n_, z, st in R.hammer(0.57, (0.185, 0.105, 0.105), 0.24, eisen_, S.holz('#6d4c30'), 0.017)]
    gib(fig, 'R', fb, 1.0, dreh=70)
    gib(fig, 'L', [('zirkel', zirkel(), S.eisen(farbe='#a39a88', dunkel='#4e463a', rost=0.45))], 1.0, dreh=80)
    b.von_figur()
    wand = [
        (mauer(1.35, (-1.0, 1.0), (0.7, 2.3), 0.20, 4), S.fels('#8a8070', '#5a5244', 0.0, 1.2, 0.2)),
        (
            stange((-0.62, 1.02, 0.5), (-0.60, 1.02, 2.6), 0.030)
            + stange((0.66, 1.02, 0.5), (0.70, 1.02, 2.6), 0.030)
            + kasten(2.2, 0.24, 0.035, 0.006).verschoben(0, 1.02, 1.80)
            + stange((-0.75, 0.98, 1.77), (0.85, 0.98, 1.77), 0.022),
            S.holz('#5c452e'),
        ),
    ]
    return dict(
        gruppe=[b],
        stimmung='sonne',
        hoehe=0.80,
        mitte=1.44,
        seite=0,
        brenn=95,
        kulisse=False,
        extra=wand,
        dunst=2.4,
        licht=[
            ((-1.35, -1.6, 2.5), (0, 0, 1.5), 0.55, 78, '#ffdcae'),
            ((1.6, 1.0, 2.2), (0, 0, 1.5), 0.5, 30, '#a8bcd0'),
            ((0.8, -2.4, 1.3), (0, 0, 1.5), 1.2, 14, '#ffd0a0'),
            ((-1.4, 0.2, 2.7), (0.2, 1.3, 1.5), 0.6, 26, '#ffd8a0'),
        ],
    )
