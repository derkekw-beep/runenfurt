"""Lavabrut: kleiner, plumper Lavadrache auf zwei Beinen, zu großer Kopf, Stummelhörner, glühender Bauch; Eisenring und bemalte Stummelschwingen in Teamfarbe."""

from figuren.teile_h import *


def bau():
    rumpf = [(0, 0.14, 0.22), (0, 0.02, 0.28), (0, -0.10, 0.34)]
    schw = [(0, 0.14, 0.22), (0, 0.32, 0.17), (0, 0.50, 0.20), (0, 0.64, 0.30)]
    w = Wesen(
        [
            ('huefte', None, *rumpf[:2]),
            ('brust', 'huefte', *rumpf[1:]),
            ('hals1', 'brust', (0, -0.10, 0.34), (0, -0.18, 0.41)),
            ('kopf', 'hals1', (0, -0.18, 0.41), (0, -0.56, 0.38)),
            ('kiefer', 'kopf', (0, -0.25, 0.355), (0, -0.50, 0.31)),
        ]
        + kette(('schwanz1', 'schwanz2', 'schwanz3'), schw, 'huefte')
        + schwingen((0.09, -0.04, 0.38), (0.24, 0.08, 0.46), (0.36, -0.08, 0.52), [(0.68, 0.04, 0.52), (0.62, 0.26, 0.46), (0.36, 0.34, 0.40)])
        + [('hl1.L', 'huefte', (0.08, 0.10, 0.20), (0.14, -0.01, 0.12)), ('hl2.L', 'hl1.L', (0.14, -0.01, 0.12), (0.13, 0.10, 0.02))]
    )
    f = w.form
    f('brust', 'kugel', (0, -0.03, 0.31), (0.125, 0.13, 0.125))
    f('huefte', 'kugel', (0, 0.08, 0.25), (0.120, 0.14, 0.125))
    strang(w, ('brust', 'hals1'), [(0, -0.04, 0.33), (0, -0.10, 0.36), (0, -0.20, 0.42)], [0.11, 0.098, 0.085])
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3'), schw, [0.090, 0.058, 0.034, 0.010])
    f('fl1.L', 'kapsel', (0.06, -0.02, 0.36), (0.24, 0.08, 0.46), 0.050, 0.026)
    f('fl2.L', 'kapsel', (0.24, 0.08, 0.46), (0.36, -0.08, 0.52), 0.026, 0.016)
    f('hl1.L', 'kapsel', (0.07, 0.10, 0.20), (0.14, -0.01, 0.12), 0.068, 0.042)
    f('hl2.L', 'kapsel', (0.14, -0.01, 0.12), (0.13, 0.08, 0.04), 0.036, 0.030)
    kern = glutriss('#2e231f', '#584a42', 7.0, 0.05, 0.50, 2.6, 4.0)
    w.koerper('kern', kern, 0.035, 0.0135, 0.010, 12)
    a = Achse(w.netz, [*rumpf, (0, -0.20, 0.42)], 0.2)
    s_ = Achse(w.netz, schw, 0.12)
    fels = S.fels('#463d38', '#1a1613', 0.0, 5.0, 0.4)
    rg = np.random.default_rng(8)
    v, no = w.netz.v, w.netz.normalen()
    st = []
    for t in np.linspace(0.04, 0.94, 7):
        for wi in np.linspace(-118, 118, 6):
            o = a.punkte(np.array([t]), np.array([wi + rg.uniform(-10, 10)]), 0.0)[0]
            j = np.argmin(((v - o) ** 2).sum(1))
            g = rg.uniform(0.034, 0.048)
            st.append((stein((g, g, g * 0.42), int(rg.integers(99)), 0.8, 8).matrix(ausrichten((0, 0, 1), no[j]), o), o))
    for t in np.linspace(0.08, 0.9, 6):
        for wi in (-70, 0, 70):
            o = s_.punkte(np.array([t]), np.array([float(wi)]), 0.0)[0]
            j = np.argmin(((v - o) ** 2).sum(1))
            g = 0.036 * (1 - 0.6 * t)
            st.append((stein((g, g, g * 0.5), int(rg.integers(99)), 0.8, 8).matrix(ausrichten((0, 0, 1), no[j]), o), o))
    aufsetzen(w, 'kruste', st, fels, kante=25)
    kamm(w, a, 0.05, 0.80, 5, lambda t: 0.060, fels, dicke=0.018)
    kr = S.glatt('#0f0c0a', 0.35)
    w.paar('kralle', summe([kralle((0.13 + x, 0.06, 0.025), norm(v3(x * 7, -1, -0.8)), 0.055, 0.012) for x in (-0.02, 0, 0.02)]), 'hl2', kr)
    gl = S.glut('#d03404', '#ff9430', 2.8, 9.0)
    o = drachenkopf(
        w,
        (0, -0.17, 0.41),
        0.40,
        glutriss('#30261f', '#5e4e45', 13.0, 0.040, 0.48, 2.5, 7.0),
        1.22,
        1.16,
        0.84,
        1.7,
        augen=S.glut('#ff8a20', '#ffd080', 2.6, 20.0),
        maul=gl,
        rauh=0.012,
        zaehne=7,
        auge=0.034,
        fein=48,
        zahn=S.knochen('#b8a888', '#5a4a34'),
    )
    w.starr(
        'hoerner',
        spiegel(
            horn([o(0.12, -0.08, 0.15), o(0.19, 0.10, 0.27), o(0.18, 0.24, 0.30)], 0.028, 0, 6, 8, 0.2)
            + horn([o(0.17, -0.05, 0.0), o(0.27, 0.06, 0.02), o(0.29, 0.16, 0.06)], 0.018, 0, 6, 7, 0.2)
        ),
        'kopf',
        fels,
        kante=20,
    )
    rachenfeuer(w, o, 0.42, lang=0.8, r=0.14)
    flughaut(
        w,
        membran('#5a3424', '#1c0f0a', licht=0.45, bemalt=(0.16, 0.52), skala=1.6),
        fels,
        (0.06, 0.16, 0.28),
        0.016,
        0.30,
        0.10,
        fransen=0.35,
        saat=5,
        kralle_=kr,
    )
    w.teil('halsring', geheftet(w, a.ring(0.70, 0.055, 0.020, 0.016)), S.teammetall(), kante=30)
    w.teil('gurt', geheftet(w, a.feld(0.14, 0.50, -78, 78, 0.034, 7, 17, 0.010, 1, 0.006, 3, 8)), S.tuch(team='haupt'))
    w.starr(
        'kettenrest',
        summe(
            [
                ring(0.018, 0.005, 12, 6).gedreht('y', 90 * (i % 2)).gedreht('x', 90).verschoben(0.03, -0.225 - 0.002 * i, 0.315 - 0.028 * i)
                for i in range(4)
            ]
        ),
        'hals1',
        S.eisen(rost=1.0),
    )
    w.h = 0.55
    ruhe = Haltung().dreh('huefte', 'x', -20).dreh('kopf', 'x', 16).dreh('kiefer', 'x', 12)
    flugh = Haltung().dreh('huefte', 'x', 2).dreh('kopf', 'x', 2).dreh('kiefer', 'x', 14).dreh('hl1.L', 'x', 40).dreh('hl1.R', 'x', 40)
    mit = [
        ('schwanz1', 'x', 9, 0.8),
        ('schwanz2', 'z', 16, 0.4),
        ('schwanz3', 'z', 20, 1.4),
        ('huefte', 'y', 7, 0.0),
        ('kopf', 'y', -7, 0.2),
        ('hl1.L', 'x', 12, 0.5),
        ('hl1.R', 'x', -12, 0.5),
    ]
    ende = fliegen(ruhe, 44, 4, 26)(0.0)
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -46)
        .dreh('hals1', 'x', -8)
        .dreh('kopf', 'x', 26)
        .dreh('kiefer', 'x', 6)
        .dreh('hl1.L', 'x', -34)
        .dreh('hl1.R', 'x', -34)
        .dreh('schwanz1', 'x', 40)
        .dreh('schwanz2', 'x', 30),
        56,
        10,
        10,
        10,
    )
    aus.extra['feuer'] = 0.0
    stoss = schwinge(
        Haltung()
        .dreh('huefte', 'x', 30)
        .dreh('hals1', 'x', 10)
        .dreh('kopf', 'x', -20)
        .dreh('kiefer', 'x', 44)
        .dreh('hl1.L', 'x', 46)
        .dreh('hl1.R', 'x', 46)
        .dreh('schwanz1', 'x', -20),
        -30,
        -14,
        -14,
        0,
        zurueck=26,
    )
    stoss.extra['feuer'] = 1.0
    nach = Haltung(stoss)
    nach.extra['feuer'] = 0.3
    tot = schwinge(
        schwinge(
            Haltung()
            .dreh('huefte', 'y', 152)
            .dreh('kopf', 'y', -34)
            .dreh('kopf', 'x', 14)
            .dreh('kiefer', 'x', 22)
            .dreh('schwanz1', 'x', 20)
            .dreh('schwanz2', 'z', 34)
            .dreh('hl1.L', 'x', -20)
            .dreh('hl1.R', 'x', 26),
            -40,
            0,
            0,
            44,
            'L',
        ),
        16,
        0,
        0,
        8,
        'R',
    )  # liegt auf dem Rücken
    return Einheit(
        w,
        0.55,
        {
            'idle': (4, fliegen(ruhe, 42, 4, 26, 0.04, mit=mit, nf=3)),
            'walk': (6, fliegen(flugh, 46, 4, 30, 0.05, mit=mit, nf=3)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (5, ablauf((0, aus), (0.3, stoss), (0.5, stoss), (0.7, nach), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=3.4,
    )
