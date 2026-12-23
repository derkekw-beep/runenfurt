"""Sturmdrache: lang und schlank wie eine Schlange, blauschwarz, schmale Sichelschwingen in Teamfarbe, Stachelkrone; Blitze springen den Rücken entlang."""

from figuren.teile_h import *


def blitz(p, q, saat, r=0.006, zack=0.045, n=9, ast=1):
    """Gezackter Funke von p nach q mit kleinen Ästen."""
    rg = np.random.default_rng(saat)
    p, q = np.asarray(p, float), np.asarray(q, float)
    t = np.linspace(0, 1, n)
    P = p + np.outer(t, q - p) + rg.normal(size=(n, 3)) * zack * np.sin(np.pi * t)[:, None]
    N = rohr(P, r * (1.15 - 0.5 * t), 5)
    for _ in range(ast):
        i = int(rg.integers(2, n - 2))
        d = rg.normal(size=3)
        d[2] = abs(d[2]) + 0.4
        N = N + blitz(P[i], P[i] + norm(d) * zack * rg.uniform(1.6, 3.0), int(rg.integers(9999)), r * 0.55, zack * 0.35, 5, 0)
    return N


def bau():
    hals = [(0, -0.20, 0.50), (0, -0.36, 0.56), (0, -0.50, 0.68), (0, -0.62, 0.82)]
    schw = [(0, 0.28, 0.44), (0, 0.56, 0.46), (0, 0.86, 0.42), (0, 1.16, 0.34), (0, 1.48, 0.34)]
    rumpf = [(0, 0.28, 0.44), (0, 0.04, 0.47), (0, -0.20, 0.50)]
    w = Wesen(
        [('huefte', None, *rumpf[:2]), ('brust', 'huefte', *rumpf[1:])]
        + kette(('hals1', 'hals2', 'hals3'), hals, 'brust')
        + [('kopf', 'hals3', (0, -0.62, 0.82), (0, -1.04, 0.78)), ('kiefer', 'kopf', (0, -0.67, 0.775), (0, -0.98, 0.72))]
        + kette(('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, 'huefte')
        + schwingen((0.10, -0.14, 0.55), (0.42, -0.02, 0.64), (0.82, -0.30, 0.70), [(1.72, 0.26, 0.60), (1.30, 0.44, 0.56), (0.76, 0.50, 0.52)])
        + [
            ('vl1.L', 'brust', (0.10, -0.12, 0.43), (0.15, 0.02, 0.35)),
            ('vl2.L', 'vl1.L', (0.15, 0.02, 0.35), (0.14, -0.10, 0.27)),
            ('hl1.L', 'huefte', (0.08, 0.26, 0.40), (0.14, 0.16, 0.30)),
            ('hl2.L', 'hl1.L', (0.14, 0.16, 0.30), (0.13, 0.34, 0.24)),
        ]
    )
    f = w.form
    sh = drachenhaut('#1c222c', '#3a4656', '#07090d', 58.0, 0.42)
    f('brust', 'kugel', (0, -0.08, 0.49), (0.125, 0.20, 0.135))
    f('huefte', 'kugel', (0, 0.12, 0.455), (0.100, 0.22, 0.110))
    f('huefte', 'kugel', (0, 0.28, 0.44), (0.085, 0.15, 0.092))
    strang(w, ('hals1', 'hals2', 'hals3'), hals, [0.112, 0.080, 0.066, 0.062])
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, [0.076, 0.056, 0.043, 0.031, 0.018])
    f('fl1.L', 'kapsel', (0.07, -0.12, 0.53), (0.42, -0.02, 0.64), 0.066, 0.030)
    f('fl2.L', 'kapsel', (0.42, -0.02, 0.64), (0.82, -0.30, 0.70), 0.030, 0.018)
    f('vl1.L', 'kapsel', (0.09, -0.12, 0.43), (0.15, 0.02, 0.35), 0.050, 0.030)
    f('vl2.L', 'kapsel', (0.15, 0.02, 0.35), (0.14, -0.10, 0.27), 0.028, 0.024)
    f('hl1.L', 'kapsel', (0.07, 0.26, 0.40), (0.14, 0.16, 0.30), 0.062, 0.036)
    f('hl2.L', 'kapsel', (0.14, 0.16, 0.30), (0.13, 0.34, 0.24), 0.032, 0.022)
    w.koerper('haut', sh, 0.035, 0.0145, 0.003, 16)
    a = Achse(w.netz, [*rumpf, *hals[1:]], 0.22)
    s_ = Achse(w.netz, schw, 0.14)
    hn = S.knochen('#5a6068', '#22262c', '#0a0b0e')
    kr = S.glatt('#0e1014', 0.35)
    w.paar('kralle_v', summe([kralle((0.14 + x, -0.10, 0.265), norm(v3(x * 5, -1, -0.4)), 0.06, 0.010) for x in (-0.02, 0, 0.02)]), 'vl2', kr)
    w.paar('kralle_h', summe([kralle((0.13 + x, 0.34, 0.235), norm(v3(x * 5, 0.5, -1)), 0.07, 0.011, 0.3) for x in (-0.02, 0, 0.02)]), 'hl2', kr)
    o = drachenkopf(
        w,
        (0, -0.62, 0.822),
        0.44,
        sh,
        0.84,
        0.86,
        1.22,
        1.1,
        augen=S.glut('#7ab0e8', '#d8ecff', 2.0, 20.0),
        zaehne=13,
        zahn=S.knochen('#b9c0c4', '#5a626a'),
    )
    w.starr(
        'krone',
        spiegel(
            summe(
                [
                    horn(
                        [o(x, -0.12 + 0.05 * i, z), o(x * 1.9, 0.14 + 0.10 * i, z * 1.5 + 0.02), o(x * 2.0, 0.14 + l, z * 1.35)],
                        0.020 - 0.002 * i,
                        0,
                        8,
                        16,
                    )
                    for i, (x, z, l) in enumerate(((0.09, 0.17, 0.50), (0.14, 0.10, 0.42), (0.17, 0.0, 0.32), (0.16, -0.09, 0.22)))
                ]
            )
        ),
        'kopf',
        hn,
    )
    kamm(w, a, 0.02, 0.95, 17, lambda t: 0.060 + 0.055 * np.sin(np.pi * t), hn, dicke=0.011, neig=0.9)
    kamm(w, s_, 0.04, 0.93, 17, lambda t: 0.075 - 0.045 * t, hn, dicke=0.010, neig=0.9, name='schwanzkamm')
    w.starr(
        'schwanzfluegel',
        spiegel(umriss([(0, 0), (0.10, 0.05), (0.15, 0.16), (0.05, 0.13), (0, 0.22)], 0.008, 0.003)).gedreht('x', -88).verschoben(0, 1.40, 0.345),
        'schwanz4',
        membran(team=True),
    )
    w.teil(
        'bauch',
        geheftet(w, summe([a.feld(t, t + 0.055, 180 - 46, 180 + 46, (0.001, 0.010), 4, 9, 0.006) for t in np.linspace(0.03, 0.93, 18)])),
        drachenhaut('#5a6670', '#8a949c', '#1c2228', 30.0),
        kante=30,
    )
    flughaut(w, membran(team=True, licht=0.38), sh, (0.06, 0.44, 0.46), 0.019, 0.26, 0.07, 0.11, 0.40, kralle_=kr)
    # Blitze: drei Sätze, je nach Bild einer sichtbar; im Schlag alle und einer aus dem Maul
    lb = S.glut('#4a86f0', '#a8ccff', 4.5, 4.0)
    grat = [a.punkte(np.array([t]), np.array([0.0]), 0.075)[0] for t in np.linspace(0.06, 0.92, 9)]
    g2 = [s_.punkte(np.array([t]), np.array([0.0]), 0.055)[0] for t in np.linspace(0.06, 0.92, 7)]

    def flackern(i):
        def fn(ruhe, v, h, phase):
            an = h.extra.get('aus', 0.0) < 0.3 and (h.extra.get('sturm', 0.0) > 0.5 or int(phase * 6 + 0.5) % 3 == i)
            return v * 0 if an else (v[:1] - v)

        return fn

    def hin(l, i, saat, r):
        n = blitz(l[i], l[i + 1], saat, r, 0.030)
        return geheftet(w, n)

    for i in range(3):
        n = summe([])
        W = []
        for j in range(8):
            if j % 3 == i or (j + 1) % 3 == i:
                b = hin(grat, j, 10 * i + j, 0.0048)
                W.append(b.w)
                n = n + Netz(b.v, b.f)
        for j in range(6):
            if (j + i) % 3 == 0:
                b = hin(g2, j, 50 + 10 * i + j, 0.0042)
                W.append(b.w)
                n = n + Netz(b.v, b.f)
        n.w = np.vstack(W)
        w.teil(f'blitz{i}', n, lb, kante=0, schwung=flackern(i))
    s = np.asarray(o(0, -0.70, -0.09))
    w.starr(
        'maulblitz',
        summe([blitz(s, s + v3(0.05 * i, -0.42 + 0.05 * abs(i), -0.07 + 0.03 * i), 80 + i, 0.007, 0.05) for i in (-1, 0, 1)])
        + kugel(0.022, 10, 8, s),
        'kopf',
        lb,
        kante=0,
        schwung=zeigbar('feuer', s),
    )
    w.h = 0.95
    ruhe = Haltung().dreh('huefte', 'x', -10).dreh('hals2', 'x', 6).dreh('kopf', 'x', 6).dreh('kiefer', 'x', 5)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 3)
        .dreh('hals1', 'x', 8)
        .dreh('hals2', 'x', 16)
        .dreh('hals3', 'x', 18)
        .dreh('kopf', 'x', -34)
        .dreh('schwanz1', 'x', -4)
    )
    wellen = [
        ('hals1', 'z', -7, 0.0),
        ('hals2', 'z', -9, 0.7),
        ('hals3', 'z', 8, 1.2),
        ('kopf', 'z', 8, 1.0),
        ('schwanz1', 'z', 10, 0.0),
        ('schwanz2', 'z', 13, 0.9),
        ('schwanz3', 'z', 17, 1.8),
        ('schwanz4', 'z', 20, 2.7),
        ('schwanz1', 'x', 4, 0.8),
    ]
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -16)
        .dreh('hals1', 'x', -30)
        .dreh('hals1', 'z', -14)
        .dreh('hals2', 'x', -46)
        .dreh('hals2', 'z', -14)
        .dreh('hals3', 'x', 30)
        .dreh('hals3', 'z', 14)
        .dreh('kopf', 'x', 48)
        .dreh('kopf', 'z', 12)
        .dreh('kiefer', 'x', 12)
        .dreh('schwanz1', 'x', 26)
        .dreh('schwanz2', 'x', 34)
        .dreh('schwanz3', 'x', 40)
        .dreh('schwanz4', 'x', 30),
        30,
        16,
        12,
        46,
        zurueck=10,
    )
    aus.extra.update(sturm=1.0, feuer=0.0)
    stoss = schwinge(
        Haltung()
        .dreh('huefte', 'x', 8)
        .dreh('hals1', 'x', 26)
        .dreh('hals1', 'z', 4)
        .dreh('hals2', 'x', 30)
        .dreh('hals2', 'z', 4)
        .dreh('hals3', 'x', 26)
        .dreh('hals3', 'z', -4)
        .dreh('kopf', 'x', -54)
        .dreh('kopf', 'z', -4)
        .dreh('kiefer', 'x', 38)
        .dreh('schwanz1', 'x', 10)
        .dreh('schwanz2', 'x', 8)
        .dreh('schwanz3', 'x', 0)
        .dreh('schwanz4', 'x', -8),
        2,
        -6,
        -10,
        0,
        zurueck=-16,
    )
    stoss.extra.update(sturm=1.0, feuer=1.0)
    nach = Haltung(stoss)
    nach.extra['feuer'] = 0.4
    ende = fliegen(ruhe, 28, 4, 26)(0.0)
    ende.extra['sturm'] = 0.0
    tot = drache_liegt(20, (30, 24, 28), (30, 34, 30), -8, 38, 4, ('vl', 'hl'))
    tot.extra['aus'] = 1.0
    return Einheit(
        w,
        0.95,
        {
            'idle': (6, fliegen(ruhe, 26, 4, 26, 0.05, mit=wellen, nf=3)),
            'walk': (8, fliegen(flugh, 32, 4, 30, 0.05, mit=wellen, nf=3)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (6, ablauf((0, aus), (0.28, stoss), (0.45, stoss), (0.65, nach), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=1.6,
    )
