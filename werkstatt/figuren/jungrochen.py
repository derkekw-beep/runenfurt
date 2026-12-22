"""Knochendrache: Gerippe eines Drachen – einzelne Wirbel, offener Brustkorb, hohler Schädel, zerfressene Flughäute in Teamfarbe."""

from figuren.teile_h import *


def knochen_(a, b, r, n=9):
    """Röhrenknochen mit dicken Gelenkenden."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return rohr(
        [a + (b - a) * t for t in np.linspace(0, 1, 12)],
        r * np.interp(np.linspace(0, 1, 12), [0, 0.08, 0.22, 0.5, 0.78, 0.92, 1], [0.8, 1.55, 0.85, 0.72, 0.85, 1.5, 0.8]),
        n,
    )


def wirbel(k, dorn=1.0, quer=1.0):
    """Wirbel: Körper entlang y, Dornfortsatz nach oben hinten, Querfortsätze."""
    return (
        zylinder((0, -0.030 * k, 0), (0, 0.030 * k, 0), 0.022 * k, 0.026 * k, 9, 0.005 * k)
        + zacke(0.075 * k * dorn, 0.040 * k, 0.011 * k, 0.8).verschoben(0, 0, 0.018 * k)
        + spiegel(zylinder((0.010 * k, 0, 0.006 * k), ((0.030 + 0.034 * quer) * k, 0.018 * k, 0.020 * k), 0.010 * k, 0.005 * k, 6))
    )


def bau():
    hals = [(0, -0.24, 0.50), (0, -0.40, 0.58), (0, -0.52, 0.72), (0, -0.60, 0.86)]
    schw = [(0, 0.26, 0.40), (0, 0.52, 0.37), (0, 0.80, 0.31), (0, 1.08, 0.28), (0, 1.38, 0.33)]
    ruecken = [(0, 0.26, 0.40), (0, 0.02, 0.46), (0, -0.24, 0.50)]
    w = Wesen(
        [('huefte', None, *ruecken[:2]), ('brust', 'huefte', *ruecken[1:])]
        + kette(('hals1', 'hals2', 'hals3'), hals, 'brust')
        + [('kopf', 'hals3', (0, -0.60, 0.86), (0, -1.0, 0.80)), ('kiefer', 'kopf', (0, -0.64, 0.81), (0, -0.94, 0.74))]
        + kette(('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, 'huefte')
        + schwingen(
            (0.10, -0.16, 0.54),
            (0.40, 0.10, 0.64),
            (0.66, -0.22, 0.72),
            [(1.34, -0.02, 0.66), (1.26, 0.46, 0.60), (0.96, 0.70, 0.55), (0.58, 0.66, 0.50)],
        )
        + [
            ('vl1.L', 'brust', (0.10, -0.20, 0.40), (0.17, -0.06, 0.28)),
            ('vl2.L', 'vl1.L', (0.17, -0.06, 0.28), (0.16, -0.22, 0.17)),
            ('hl1.L', 'huefte', (0.09, 0.22, 0.36), (0.18, 0.10, 0.22)),
            ('hl2.L', 'hl1.L', (0.18, 0.10, 0.22), (0.17, 0.32, 0.13)),
            ('hl3.L', 'hl2.L', (0.17, 0.32, 0.13), (0.18, 0.26, 0.02)),
        ]
    )
    kn = S.knochen('#b3a585', '#5c4a30', '#1d150d')
    wi = []

    def reihe(punkte, namen, n, k0, k1, dorn, quer=1.0):
        """Wirbel entlang einer Kette; an den Gelenken teilen sich zwei Knochen das Gewicht."""
        K = kurve(punkte, 200)
        T = norm(np.gradient(K, axis=0))
        m = len(namen)
        for i in range(n):
            t = (i + 0.5) / n
            j = int(t * 199)
            k = k0 + (k1 - k0) * t
            b = wirbel(k, dorn, quer).matrix(
                np.stack([v3(1, 0, 0), T[j] * np.sign(T[j][1]), np.cross(v3(1, 0, 0), T[j] * np.sign(T[j][1]))], 1), K[j]
            )
            x = t * m
            a = int(min(x, m - 1))
            f = x - a - 0.5
            c = int(np.clip(a + np.sign(f), 0, m - 1))
            b.w = w.w_starr(len(b.v), {namen[a]: 1.0} if a == c else {namen[a]: 1 - abs(f), namen[c]: abs(f)})
            wi.append(b)

    reihe(hals, ('hals1', 'hals2', 'hals3'), 9, 1.25, 0.95, 1.0, 0.7)
    reihe(ruecken, ('huefte', 'brust'), 9, 1.35, 1.45, 1.35)
    reihe(schw, ('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), 17, 1.2, 0.35, 0.9, 0.8)
    N = Netz(np.vstack([b.v for b in wi]), [], np.vstack([b.w for b in wi]))
    k = 0
    for b in wi:
        N.f += [tuple(i + k for i in f) for f in b.f]
        k += len(b.v)
    w.teil('wirbel', N, kn, kante=35)
    # Brustkorb, Brustbein, Becken, Schulterblätter
    rip = {'brust': [], 'huefte': []}
    K = kurve(ruecken, 100)
    for i in range(9):
        t = 0.30 + 0.64 * i / 8
        p = K[int(t * 99)]
        g = np.sin(np.pi * (0.18 + 0.72 * i / 8))
        tief = 0.27 * g + 0.04
        breit = 0.150 * g + 0.035
        vor = -0.05
        r = 0.0125
        n = rohr(
            [
                p + (0.012, 0, 0.008),
                p + (breit * 0.75, 0.025, -0.012),
                p + (breit, 0.020 + vor * 0.3, -tief * 0.45),
                p + (breit * 0.62, vor, -tief * 0.88),
                p + (0.020 if i > 3 else breit * 0.40, vor * 1.8, -tief),
            ],
            [r, r * 1.1, r, r * 0.85, r * 0.55],
            7,
            16,
        )
        rip['brust' if t > 0.5 else 'huefte'].append(spiegel(n))
    for q, l in rip.items():
        w.starr('rippen_' + q, summe(l), q, kn)
    w.starr('brustbein', rohr([(0, -0.30, 0.27), (0, -0.20, 0.19), (0, -0.06, 0.19)], [0.020, 0.024, 0.010], 8, 12, 1.7), 'brust', kn)
    w.starr(
        'becken',
        spiegel(rohr([(0.015, 0.10, 0.46), (0.075, 0.20, 0.43), (0.095, 0.28, 0.34), (0.030, 0.33, 0.27)], [0.018, 0.034, 0.026, 0.010], 8, 14, 0.5)),
        'huefte',
        kn,
    )
    w.paar(
        'schulterblatt',
        umriss([(-0.045, -0.06), (0.035, -0.05), (0.055, 0.05), (-0.02, 0.075)], 0.014, 0.005, lambda x, z: 4 * x * x)
        .gedreht('z', 74)
        .gedreht('y', 24)
        .verschoben(0.105, -0.13, 0.50),
        'fl1',
        kn,
    )
    for n, a, b, r in (('vl1', (0.10, -0.20, 0.40), (0.17, -0.06, 0.28), 0.020), ('hl1', (0.09, 0.22, 0.36), (0.18, 0.10, 0.22), 0.026)):
        w.paar(n, knochen_(a, b, r), n, kn)
    for n, a, b, r in (('vl2', (0.17, -0.06, 0.28), (0.16, -0.22, 0.17), 0.013), ('hl2', (0.18, 0.10, 0.22), (0.17, 0.32, 0.13), 0.016)):
        w.paar(n, knochen_(a, b, r) + knochen_(np.asarray(a) + (0.022, 0, 0), np.asarray(b) + (0.018, 0, 0.01), r * 0.6), n, kn)
    w.paar(
        'hand',
        summe(
            [
                rohr(
                    [(0.16, -0.22, 0.17), (0.16 + x * 0.7, -0.28, 0.15), (0.16 + x * 1.3, -0.33, 0.10), (0.16 + x * 1.4, -0.34, 0.05)],
                    [0.011, 0.009, 0.008, 0.001],
                    6,
                    9,
                )
                for x in (-0.035, 0, 0.035)
            ]
        ),
        'vl2',
        kn,
    )
    w.paar(
        'fuss',
        summe(
            [
                rohr(
                    [(0.17, 0.32, 0.13), (0.18 + x * 0.7, 0.27, 0.07), (0.18 + x * 1.4, 0.20, 0.035), (0.18 + x * 1.5, 0.15, -0.005)],
                    [0.014, 0.010, 0.010, 0.001],
                    6,
                    9,
                )
                for x in (-0.040, 0, 0.040)
            ]
        ),
        'hl3',
        kn,
    )
    for a, b, r, n in ((w.G['fl1.L'][0], w.G['fl1.L'][1], 0.022, 'fl1'), (w.G['fl2.L'][0], w.G['fl2.L'][1], 0.016, 'fl2')):
        w.paar('arm_' + n, knochen_(a, b, r), n, kn)
    o = drachenkopf(
        w,
        (0, -0.60, 0.862),
        0.44,
        kn,
        0.96,
        1.02,
        1.05,
        0.9,
        zunge=False,
        auge=0,
        zaehne=12,
        zahn=S.knochen('#cdbd97', '#6d5534'),
        loecher=[
            (0.152, -0.375, 0.085, 0.072),
            (0.165, -0.15, 0.035, 0.062),
            (0.100, -0.62, 0.035, 0.045),
            (0, -0.20, -0.14, 0.11),
            (0.155, -0.17, -0.13, 0.055),
            (0.030, -0.97, 0.045, 0.030),
        ],
    )
    glimm = S.glut('#c8380c', '#ff9040', 3.2, 20.0)
    w.starr('glimmen', spiegel(kugel(0.013, 8, 6, o(0.120, -0.375, 0.080))), 'kopf', glimm)
    rachenfeuer(w, o, 0.44, lang=1.0, r=0.13)
    w.starr(
        'hoerner',
        spiegel(
            horn([o(0.12, -0.10, 0.15), o(0.21, 0.10, 0.21), o(0.22, 0.34, 0.16), o(0.17, 0.52, 0.19)], 0.030, 10)
            + horn([o(0.17, -0.06, -0.02), o(0.25, 0.08, -0.04), o(0.26, 0.20, 0.0)], 0.016, 5)
        ),
        'kopf',
        S.knochen('#7a6a4c', '#3a2c1c'),
    )
    flughaut(w, membran(team=True, loch=0.62, licht=0.42), kn, (0.05, 0.34, 0.42), 0.019, 0.36, 0.10, fransen=0.45, vorn=0.55, saat=4, kralle_=kn)
    # Hautfetzen am Brustkorb, Riemen einer alten Halsfessel
    w.starr(
        'fetzen',
        spiegel(
            gitter(
                np.array(
                    [
                        [
                            (0.150 - 0.02 * v, -0.12 + 0.10 * u + 0.01 * np.sin(v * 9), 0.40 - 0.24 * v * (1 - 0.5 * abs(u)))
                            for v in np.linspace(0, 1, 7)
                        ]
                        for u in np.linspace(-1, 1, 7)
                    ]
                )
            ).verdickt(0.004)
        ),
        'brust',
        membran('#4a3a2a', '#1c140e', loch=0.5),
    )
    w.starr(
        'fessel',
        ring(0.050, 0.010, 26, 8, 2.4).matrix(ausrichten((0, 0, 1), (0, -0.14, 0.10)), (0, -0.44, 0.615))
        + summe([ring(0.014, 0.004, 12, 6, 1.0).gedreht('x', 90 * (i % 2)).verschoben(0, -0.455 - 0.004 * i, 0.555 - 0.022 * i) for i in range(5)]),
        'hals2',
        S.eisen(rost=1.0),
    )
    w.h = 0.80
    ruhe = Haltung().dreh('huefte', 'x', -20).dreh('hals1', 'x', 4).dreh('hals3', 'x', 10).dreh('kopf', 'x', 10).dreh('kiefer', 'x', 9)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 4)
        .dreh('hals1', 'x', 14)
        .dreh('hals2', 'x', 22)
        .dreh('hals3', 'x', 16)
        .dreh('kopf', 'x', -40)
        .dreh('kiefer', 'x', 12)
        .dreh('hl1.L', 'x', 34)
        .dreh('hl1.R', 'x', 34)
        .dreh('vl1.L', 'x', 22)
        .dreh('vl1.R', 'x', 22)
    )
    mit = [
        ('schwanz1', 'z', 7, 0.2),
        ('schwanz2', 'z', 10, 1.0),
        ('schwanz3', 'z', 13, 1.8),
        ('schwanz4', 'z', 15, 2.6),
        ('hals2', 'x', 5, 0.3),
        ('kopf', 'x', -6, 0.6),
        ('kiefer', 'x', 5, 0.2),
    ]
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -34)
        .dreh('hals1', 'x', -20)
        .dreh('hals1', 'z', 26)
        .dreh('hals2', 'x', -26)
        .dreh('hals2', 'z', 24)
        .dreh('hals3', 'x', 4)
        .dreh('hals3', 'z', -20)
        .dreh('kopf', 'x', 42)
        .dreh('kopf', 'z', -30)
        .dreh('kiefer', 'x', 30)
        .dreh('schwanz2', 'z', -24)
        .dreh('schwanz3', 'z', -24),
        34,
        20,
        14,
        14,
        zurueck=-14,
    )
    aus.extra['feuer'] = 0.0
    stoss = schwinge(
        Haltung()
        .dreh('huefte', 'x', 14)
        .dreh('hals1', 'x', 26)
        .dreh('hals1', 'z', -6)
        .dreh('hals2', 'x', 40)
        .dreh('hals2', 'z', -8)
        .dreh('hals3', 'x', 14)
        .dreh('hals3', 'z', 6)
        .dreh('kopf', 'x', -52)
        .dreh('kopf', 'z', 6)
        .dreh('kiefer', 'x', 46)
        .dreh('schwanz2', 'z', 14)
        .dreh('schwanz3', 'z', 20),
        -6,
        -8,
        -10,
        20,
        zurueck=30,
    )
    stoss.extra['feuer'] = 1.0
    nach = Haltung(stoss)
    nach.extra['feuer'] = 0.3
    ende = fliegen(ruhe, 30, 4, 34)(0.0)
    tot = drache_liegt(26, (26, 36, 34), (-26, -30, -24), -10, -26, 4, ('hl', 'vl')).dreh('kiefer', 'x', 20)
    return Einheit(
        w,
        0.80,
        {
            'idle': (6, fliegen(ruhe, 30, 4, 34, 0.07, 1.0, mit)),
            'walk': (8, fliegen(flugh, 36, 4, 40, 0.07, 1.0, mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (6, ablauf((0, aus), (0.28, stoss), (0.42, stoss), (0.6, nach), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=1.8,
    )
