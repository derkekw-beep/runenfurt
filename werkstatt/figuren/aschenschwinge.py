"""Lavadrache: riesiger Drache aus erkaltetem Lavagestein – Felsplatten über glühenden Rissen, zerklüftete Krustenschwingen, Eisenjoch mit Bannertüchern in Teamfarbe."""

from figuren.teile_h import *


def bau():
    rumpf = [(0, 0.46, 0.56), (0, 0.04, 0.64), (0, -0.40, 0.74)]
    hals = [(0, -0.40, 0.74), (0, -0.62, 0.88), (0, -0.80, 1.02)]
    schw = [(0, 0.46, 0.56), (0, 0.86, 0.46), (0, 1.24, 0.38), (0, 1.60, 0.36), (0, 1.94, 0.44)]
    w = Wesen(
        [('huefte', None, *rumpf[:2]), ('brust', 'huefte', *rumpf[1:])]
        + kette(('hals1', 'hals2'), hals, 'brust')
        + [('kopf', 'hals2', (0, -0.80, 1.02), (0, -1.46, 0.96)), ('kiefer', 'kopf', (0, -0.90, 0.94), (0, -1.36, 0.86))]
        + kette(('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, 'huefte')
        + schwingen(
            (0.22, -0.24, 0.90),
            (0.66, 0.10, 1.06),
            (1.14, -0.32, 1.16),
            [(2.26, 0.12, 1.04), (2.10, 0.72, 0.96), (1.62, 1.06, 0.88), (0.98, 1.08, 0.78)],
        )
        + [
            ('vl1.L', 'brust', (0.25, -0.30, 0.62), (0.42, -0.18, 0.38)),
            ('vl2.L', 'vl1.L', (0.42, -0.18, 0.38), (0.40, -0.42, 0.18)),
            ('vl3.L', 'vl2.L', (0.40, -0.42, 0.18), (0.42, -0.62, 0.10)),
            ('hl1.L', 'huefte', (0.20, 0.40, 0.54), (0.40, 0.20, 0.30)),
            ('hl2.L', 'hl1.L', (0.40, 0.20, 0.30), (0.36, 0.54, 0.14)),
            ('hl3.L', 'hl2.L', (0.36, 0.54, 0.14), (0.38, 0.36, 0.0)),
        ]
    )
    f = w.form
    kern = glutriss('#2a201c', '#51443d', 3.2, 0.05, 0.75, 2.8, 1.4)
    fels = S.fels('#3f3835', '#191513', 0.0, 2.4, 0.4)
    hell = S.fels('#5a514b', '#241f1c', 0.0, 2.4, 0.4)
    f('brust', 'kugel', (0, -0.18, 0.69), (0.32, 0.36, 0.31))
    f('huefte', 'kugel', (0, 0.20, 0.60), (0.27, 0.36, 0.27))
    f('huefte', 'kugel', (0, 0.46, 0.56), (0.20, 0.24, 0.20))
    f('brust', 'kugel', (0.17, -0.30, 0.66), (0.17, 0.20, 0.20), spiegel=True)
    strang(w, ('brust', 'hals1', 'hals2'), [(0, -0.24, 0.72), *hals], [0.27, 0.23, 0.18, 0.155])
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, [0.19, 0.14, 0.10, 0.065, 0.04])
    f('fl1.L', 'kapsel', (0.14, -0.18, 0.84), (0.42, -0.06, 0.98), 0.135, 0.090)
    f('fl1.L', 'kapsel', (0.42, -0.06, 0.98), (0.66, 0.10, 1.06), 0.090, 0.062)
    f('fl2.L', 'kapsel', (0.66, 0.10, 1.06), (1.14, -0.32, 1.16), 0.064, 0.040)
    f('vl1.L', 'kapsel', (0.23, -0.28, 0.62), (0.42, -0.18, 0.38), 0.145, 0.10)
    f('vl2.L', 'kapsel', (0.42, -0.18, 0.38), (0.40, -0.42, 0.18), 0.098, 0.070)
    f('vl3.L', 'kapsel', (0.40, -0.42, 0.18), (0.42, -0.54, 0.12), 0.078, 0.090)
    f('hl1.L', 'kapsel', (0.18, 0.38, 0.54), (0.40, 0.20, 0.30), 0.18, 0.11)
    f('hl2.L', 'kapsel', (0.40, 0.20, 0.30), (0.36, 0.54, 0.14), 0.100, 0.062)
    f('hl3.L', 'kapsel', (0.36, 0.54, 0.14), (0.38, 0.40, 0.03), 0.066, 0.082)
    w.koerper('kern', kern, 0.07, 0.028, 0.022, 5.5)
    a = Achse(w.netz, [*rumpf, *hals[1:]], 0.5)
    s_ = Achse(w.netz, schw, 0.3)
    rg = np.random.default_rng(3)

    # Kruste: kantige Felsplatten auf Rücken, Flanken, Hals, Schwanz und Gliedern; dazwischen bleibt die Glut sichtbar
    def brocken(o, n, g, flach=0.42):
        m = (
            stein((g, g * rg.uniform(0.75, 1.15), g * flach), int(rg.integers(999)), 0.8, 9)
            .gedreht('z', rg.uniform(0, 360))
            .gedreht('x', rg.uniform(-14, 14))
        )
        return m.matrix(ausrichten((0, 0, 1), n), np.asarray(o) + np.asarray(n) * g * 0.02), o

    p1, p2 = [], []
    v, no = w.netz.v, w.netz.normalen()
    gl = [
        (w.netz.w[:, w.ix[k]] > 0.55, g, n)
        for k, g, n in (
            ('fl1.L', 0.070, 9),
            ('fl1.R', 0.070, 9),
            ('vl1.L', 0.080, 8),
            ('vl1.R', 0.080, 8),
            ('vl2.L', 0.056, 6),
            ('vl2.R', 0.056, 6),
            ('hl1.L', 0.092, 9),
            ('hl1.R', 0.092, 9),
            ('hl2.L', 0.058, 6),
            ('hl2.R', 0.058, 6),
            ('fl2.L', 0.040, 7),
            ('fl2.R', 0.040, 7),
        )
    ]
    for t in np.linspace(0.02, 0.97, 13):
        for wi in np.linspace(-150, 150, 9):
            o = a.punkte(np.array([t + rg.uniform(-0.02, 0.02)]), np.array([wi + rg.uniform(-9, 9)]), 0.0)[0]
            j = np.argmin(((v - o) ** 2).sum(1))
            (p2 if rg.uniform() < 0.3 else p1).append(brocken(o, no[j], (0.112 if abs(wi) < 100 else 0.085) * (1.05 - 0.28 * t)))
    for t in np.linspace(0.04, 0.96, 12):
        for wi in np.linspace(-140, 180, 6):
            o = s_.punkte(np.array([t]), np.array([wi + rg.uniform(-12, 12)]), 0.0)[0]
            j = np.argmin(((v - o) ** 2).sum(1))
            (p2 if rg.uniform() < 0.3 else p1).append(brocken(o, no[j], 0.088 * (1 - 0.62 * t)))
    for m, g, n in gl:
        i = np.nonzero(m)[0]
        q = [i[int(rg.integers(len(i)))]]
        for _ in range(n - 1):
            q.append(i[np.argmax(((v[i][:, None] - v[q][None]) ** 2).sum(-1).min(1))])
        p1 += [brocken(v[j], no[j], g) for j in q]
    aufsetzen(w, 'kruste', p1, fels, kante=25)
    aufsetzen(w, 'kruste_hell', p2, hell, kante=25)
    kamm(w, a, 0.03, 0.96, 11, lambda t: 0.15 + 0.10 * np.sin(np.pi * t), fels, dicke=0.05, neig=0.5)
    kamm(w, s_, 0.06, 0.90, 10, lambda t: 0.15 - 0.09 * t, fels, dicke=0.04, neig=0.5, name='schwanzkamm')
    w.starr(
        'schwanzkeule',
        summe(
            [
                stein((0.075, 0.10, 0.07), 7, 0.9, 12).verschoben(0, 1.92, 0.44),
                zylinder((0.05, 1.90, 0.45), (0.20, 1.98, 0.50), 0.035, 0.004, 6),
                zylinder((-0.05, 1.92, 0.45), (-0.19, 2.02, 0.48), 0.035, 0.004, 6),
                zylinder((0, 1.96, 0.46), (0.02, 2.16, 0.56), 0.038, 0.004, 6),
            ]
        ),
        'schwanz4',
        fels,
        kante=25,
    )
    kr = S.glatt('#0f0c0a', 0.35)
    for n, o, l in (('vl3', (0.42, -0.58, 0.11), 0.14), ('hl3', (0.38, 0.34, 0.02), 0.14)):
        w.paar('kralle_' + n, summe([kralle(v3(*o) + (x, abs(x) * 0.3, 0), norm(v3(x * 3, -1, -0.4)), l, 0.032) for x in (-0.065, 0, 0.065)]), n, kr)
    # Kopf: breiter Felsschädel, glühendes Maul, gebrochene Basalthörner
    gl_ = S.glut('#c83004', '#ff8a28', 2.6, 7.0)
    o = drachenkopf(
        w,
        (0, -0.80, 1.02),
        0.72,
        glutriss('#2c2320', '#5a4c44', 6.5, 0.035, 0.55, 2.6, 3.0),
        1.22,
        1.10,
        0.84,
        1.7,
        augen=S.glut('#ff8a20', '#ffd080', 3.0, 20.0),
        maul=gl_,
        rauh=0.016,
        zaehne=9,
        zahn=S.fels('#6a5f56', '#2a2421', 0.0, 6.0),
        fein=60,
    )
    kf = [
        (o(x, y, z), g)
        for x, y, z, g in (
            (0, -0.10, 0.19, 0.10),
            (0.10, -0.20, 0.19, 0.075),
            (-0.10, -0.20, 0.19, 0.075),
            (0, -0.34, 0.175, 0.070),
            (0.12, -0.42, 0.13, 0.052),
            (-0.12, -0.42, 0.13, 0.052),
            (0, -0.54, 0.13, 0.058),
            (0.0, -0.72, 0.085, 0.050),
            (0.16, -0.12, 0.02, 0.080),
            (-0.16, -0.12, 0.02, 0.080),
            (0.14, -0.26, -0.08, 0.050),
            (-0.14, -0.26, -0.08, 0.050),
        )
    ]
    w.starr(
        'stirnplatten',
        summe(
            [
                brocken(q, norm(np.asarray(q) - np.asarray(o(0, y_, 0))), g)[0]
                for (q, g), y_ in zip(kf, (-0.10, -0.20, -0.20, -0.34, -0.42, -0.42, -0.54, -0.72, -0.12, -0.12, -0.26, -0.26))
            ]
        ),
        'kopf',
        fels,
        kante=25,
    )
    w.starr(
        'hoerner',
        spiegel(
            horn([o(0.13, -0.10, 0.15), o(0.30, 0.06, 0.26), o(0.40, 0.30, 0.24), o(0.38, 0.52, 0.40)], 0.070, 0, 6, 9, 0.3)
            + horn([o(0.18, -0.14, 0.0), o(0.33, 0.0, -0.02), o(0.38, 0.18, 0.06)], 0.045, 0, 6, 7, 0.2)
            + horn([o(0.08, -0.20, 0.19), o(0.11, -0.06, 0.34), o(0.12, 0.08, 0.40)], 0.032, 0, 6, 6)
        ),
        'kopf',
        hell,
        kante=20,
    )
    w.starr(
        'kinnzacken',
        summe(
            [
                zylinder(o(x, y, -0.15), o(x * 1.4, y + 0.05, -0.28 - 0.04 * (x == 0)), 0.024, 0.003, 6)
                for x, y in ((0, -0.80), (0.05, -0.62), (-0.05, -0.62), (0.09, -0.40), (-0.09, -0.40))
            ]
        ),
        'kiefer',
        fels,
        kante=25,
    )
    rachenfeuer(w, o, 0.72, lang=0.9, r=0.13)
    flughaut(
        w,
        glutriss('#241b18', '#43362f', 2.6, 0.022, 0.50, 2.4, 1.6, 0.30),
        fels,
        (0.16, 0.60, 0.62),
        0.044,
        0.30,
        0.10,
        fransen=0.40,
        saat=2,
        dick=0.012,
        kralle_=kr,
    )
    # Eisenjoch: Halsring mit Kettenstücken, Schulterschienen in Teamfarbe, versengte Bannertücher über Rücken und Flanken
    ei = S.eisen(rost=1.0)
    tm = S.teammetall()
    w.teil('joch', geheftet(w, a.ring(0.63, 0.10, 0.035, 0.060) + a.ring(0.30, 0.07, 0.030, 0.070)), ei, kante=30)
    w.teil(
        'schienen',
        geheftet(w, summe([a.feld(t, t + 0.11, -b, b, (0.115, 0.085), 5, 19, 0.022) for t, b in zip((0.33, 0.42, 0.51), (62, 66, 58))])),
        tm,
        kante=30,
    )
    w.teil('banner', geheftet(w, a.feld(0.04, 0.29, -116, 116, 0.095, 12, 33, 0.012, 2, 0.035, 4, 16)), S.tuch(team='haupt'), schwung=wehen(0.03))
    w.teil('halstuch', geheftet(w, a.feld(0.68, 0.80, -100, 100, 0.075, 6, 27, 0.012, 2, 0.02, 3, 10)), S.tuch(team='haupt'))
    w.starr(
        'kette',
        summe(
            [
                ring(0.034, 0.010, 14, 6, 1.0)
                .skaliert(1, 1.35, 1)
                .gedreht('y', 90 * (i % 2))
                .gedreht('x', 90)
                .verschoben(0.24, -0.50 - 0.01 * i, 0.60 - 0.055 * i)
                for i in range(6)
            ]
        )
        + summe(
            [
                ring(0.034, 0.010, 14, 6, 1.0)
                .skaliert(1, 1.35, 1)
                .gedreht('y', 90 * (i % 2))
                .gedreht('x', 90)
                .verschoben(-0.23, -0.52, 0.58 - 0.055 * i)
                for i in range(4)
            ]
        ),
        'brust',
        ei,
    )
    w.h = 1.35
    ruhe = Haltung().dreh('huefte', 'x', -12).dreh('hals1', 'x', 6).dreh('kopf', 'x', 12).dreh('kiefer', 'x', 10)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 3)
        .dreh('hals1', 'x', 10)
        .dreh('hals2', 'x', 8)
        .dreh('kopf', 'x', -8)
        .dreh('kiefer', 'x', 8)
        .dreh('hl1.L', 'x', 22)
        .dreh('hl1.R', 'x', 22)
        .dreh('vl1.L', 'x', 16)
        .dreh('vl1.R', 'x', 16)
    )
    mit = [
        ('schwanz1', 'x', 4, 0.8),
        ('schwanz2', 'x', 5, 1.5),
        ('schwanz3', 'z', 9, 0.4),
        ('schwanz4', 'z', 12, 1.2),
        ('hals1', 'x', -3, 0.3),
        ('kopf', 'x', 3, 0.5),
    ]
    ende = fliegen(ruhe, 26, 8, 24)(0.0)
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -34)
        .dreh('hals1', 'x', -18)
        .dreh('hals2', 'x', -14)
        .dreh('kopf', 'x', 34)
        .dreh('kiefer', 'x', 26)
        .dreh('vl1.L', 'x', -34)
        .dreh('vl1.R', 'x', -34)
        .dreh('vl2.L', 'x', -18)
        .dreh('vl2.R', 'x', -18)
        .dreh('schwanz1', 'x', 18),
        40,
        12,
        8,
        4,
    )
    aus.extra['feuer'] = 0.0
    stoss = schwinge(
        Haltung()
        .dreh('huefte', 'x', 13)
        .dreh('hals1', 'x', 24)
        .dreh('hals2', 'x', 16)
        .dreh('kopf', 'x', -16)
        .dreh('kiefer', 'x', 40)
        .dreh('vl1.L', 'x', 24)
        .dreh('vl1.R', 'x', 24)
        .dreh('schwanz1', 'x', -10),
        -14,
        -8,
        -10,
        0,
        zurueck=-8,
    )
    stoss.extra['feuer'] = 1.0
    nach = Haltung(stoss)
    nach.extra['feuer'] = 0.3
    return Einheit(
        w,
        1.35,
        {
            'idle': (6, fliegen(ruhe, 26, 8, 24, 0.06, mit=mit)),
            'walk': (8, fliegen(flugh, 30, 8, 28, 0.06, mit=mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (6, ablauf((0, aus), (0.30, stoss), (0.45, stoss), (0.65, nach), (1, ende))),
            'die': (6, sturz(w, ruhe, drache_liegt(12, (30, 24), (26, 22), -8, 18))),
        },
        flug=1.05,
        ppu=48,
    )
