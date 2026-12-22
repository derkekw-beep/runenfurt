"""Gargoylefürst: wuchtige, aufrechte Steinbestie mit Widderhörnern; Brustpanzer, Schulterplatten und Lendenschurz in Teamfarbe, eiserne Klauenhandschuhe, Schwanzkeule."""

from figuren.teile_h import *


def bau():
    rumpf = [(0, 0.06, 0.38), (0, 0.03, 0.55), (0, -0.01, 0.80)]
    schw = [(0, 0.08, 0.40), (0, 0.30, 0.30), (0, 0.52, 0.30), (0, 0.70, 0.40)]
    w = Wesen(
        [
            ('huefte', None, *rumpf[:2]),
            ('brust', 'huefte', *rumpf[1:]),
            ('hals1', 'brust', (0, -0.01, 0.80), (0, -0.10, 0.88)),
            ('kopf', 'hals1', (0, -0.10, 0.88), (0, -0.34, 0.90)),
            ('kiefer', 'kopf', (0, -0.13, 0.83), (0, -0.32, 0.79)),
        ]
        + kette(('schwanz1', 'schwanz2', 'schwanz3'), schw, 'huefte')
        + [
            ('oa.L', 'brust', (0.24, -0.01, 0.76), (0.36, 0.05, 0.56)),
            ('ua.L', 'oa.L', (0.36, 0.05, 0.56), (0.34, -0.16, 0.41)),
            ('ha.L', 'ua.L', (0.34, -0.16, 0.41), (0.34, -0.27, 0.36)),
        ]
        + [
            ('hl1.L', 'huefte', (0.10, 0.06, 0.38), (0.18, -0.08, 0.25)),
            ('hl2.L', 'hl1.L', (0.18, -0.08, 0.25), (0.17, 0.12, 0.13)),
            ('hl3.L', 'hl2.L', (0.17, 0.12, 0.13), (0.17, 0.04, 0.02)),
        ]
        + schwingen(
            (0.12, 0.11, 0.79),
            (0.36, 0.28, 0.98),
            (0.60, 0.10, 1.10),
            [(1.18, 0.26, 1.16), (1.16, 0.52, 0.88), (0.88, 0.66, 0.62), (0.48, 0.50, 0.46)],
        )
    )
    f = w.form
    stein_ = S.fels('#5c5a58', '#262524', 0.10, 3.4, 0.6)
    tm = S.teammetall()
    ei = S.schwarzstahl(rost=0.6)
    f('brust', 'kugel', (0, 0.01, 0.70), (0.215, 0.165, 0.165))
    f('brust', 'kapsel', (0.04, 0.07, 0.81), (0.22, 0.01, 0.79), 0.070, 0.080)
    f('brust', 'kugel', (0.095, -0.115, 0.71), (0.095, 0.055, 0.075), spiegel=True)
    f('huefte', 'kugel', (0, 0.03, 0.53), (0.140, 0.115, 0.13))
    f('huefte', 'kugel', (0, 0.06, 0.40), (0.140, 0.115, 0.095))
    f('hals1', 'kapsel', (0, 0.02, 0.80), (0, -0.10, 0.88), 0.110, 0.090)
    f('oa.L', 'kugel', (0.255, -0.005, 0.765), (0.088, 0.092, 0.092))
    strang(w, ('oa.L', 'ua.L'), [(0.255, 0, 0.74), (0.36, 0.05, 0.56), (0.34, -0.16, 0.41)], [0.078, 0.060, 0.046])
    f('oa.L', 'kugel', (0.31, -0.01, 0.655), (0.060, 0.068, 0.072))
    f('ua.L', 'kugel', (0.355, 0.0, 0.515), (0.062, 0.082, 0.062))
    f('ha.L', 'kugel', (0.34, -0.195, 0.39), (0.050, 0.056, 0.040))
    strang(
        w,
        ('hl1.L', 'hl2.L', 'hl3.L'),
        [(0.105, 0.05, 0.385), (0.18, -0.08, 0.25), (0.17, 0.12, 0.13), (0.17, 0.05, 0.045)],
        [0.100, 0.062, 0.038, 0.046],
    )
    f('hl2.L', 'kugel', (0.175, 0.0, 0.205), (0.050, 0.070, 0.055))
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3'), schw, [0.062, 0.044, 0.034, 0.026])
    f('fl1.L', 'kapsel', (0.09, 0.10, 0.79), (0.36, 0.28, 0.98), 0.060, 0.034)
    f('fl2.L', 'kapsel', (0.36, 0.28, 0.98), (0.60, 0.10, 1.10), 0.034, 0.022)
    w.koerper('haut', stein_, 0.040, 0.017, 0.009, 11)
    a = Achse(w.netz, [*rumpf, (0, -0.08, 0.87)], 0.26)
    krst = S.fels('#2a2826', '#100f0e', 0.0, 5.0)
    kamm(w, a, 0.05, 0.80, 7, lambda t: 0.075, krst, dicke=0.026)
    # Panzer: Brust- und Rückenplatte, Bauchschienen, dreifache Schulterplatten, Klauenhandschuhe
    w.teil('brustplatte', geheftet(w, a.feld(0.50, 0.93, 88, 272, 0.022, 12, 25, 0.014, 3)), tm, kante=30)
    w.teil('rueckenplatte', geheftet(w, a.feld(0.52, 0.84, -74, 74, 0.024, 9, 19, 0.014, 3)), tm, kante=30)
    w.teil(
        'bauchschienen',
        geheftet(
            w, summe([a.feld(t, t + 0.105, 180 - b, 180 + b, (0.012, 0.024), 4, 19, 0.010, 1) for t, b in ((0.22, 76), (0.31, 84), (0.40, 90))])
        ),
        ei,
        kante=30,
    )
    w.teil('grat', geheftet(w, a.feld(0.52, 0.92, 175, 185, 0.040, 8, 5, 0.018, 1)), ei, kante=30)
    w.teil('gurt', geheftet(w, a.ring(0.17, 0.060, 0.014, 0.012)), S.leder('#2c1e16'))
    schalen = []
    for i, (r, dz) in enumerate(((0.155, 0.0), (0.140, -0.045), (0.124, -0.085))):
        s = kugel((r, r * 1.02, r * 0.78), 20, 12)
        s = s.teil((s.v[:, 2] > r * (0.02 - 0.06 * i)) & (s.v[:, 0] > -r * 0.62)).verdickt(-0.012)
        schalen.append(s.gedreht('y', 26 + 10 * i).verschoben(0.275 + 0.018 * i, 0.0, 0.765 + dz))
    w.paar('schulter', summe(schalen), 'oa', tm, kante=30)
    w.paar(
        'schulterdorn',
        summe([horn([(0.30, y, 0.86), (0.36, y * 1.3, 0.96), (0.43, y * 1.5, 1.00)], 0.022, 0, 8, 10) for y in (-0.05, 0.05)]),
        'oa',
        ei,
    )
    w.paar(
        'stulpe',
        rohr([(0.358, 0.02, 0.54), (0.352, -0.04, 0.50), (0.342, -0.15, 0.425)], [0.092, 0.076, 0.066], 16, 8, 1.0, False).verdickt(0.010),
        'ua',
        ei,
        kante=30,
    )
    fi, kr = finger((0.34, -0.225, 0.375), (0, -1, -0.40), 1.95, 4, 0.50)
    w.paar('finger', fi, 'ha', ei)
    w.paar('krallen', kr, 'ha', S.eisen(rost=0.4))
    ze, kz = finger((0.17, 0.04, 0.05), (0, -1, -0.6), 1.9, 3, 0.6, 0.3, 0.016)
    w.paar('zehen', ze, 'hl3', stein_)
    w.paar('fusskrallen', kz, 'hl3', krst)
    w.paar(
        'beinschiene',
        rohr([(0.186, -0.095, 0.265), (0.180, 0.0, 0.205), (0.172, 0.085, 0.150)], [0.064, 0.060, 0.048], 14, 8, 1.0, False).verdickt(0.010),
        'hl2',
        ei,
        kante=30,
    )
    st = S.tuch(team='haupt')
    w.starr('schurz', schurz((0, -0.085, 0.405), 0.20, 0.33, 1), 'huefte', st, schwung=wehen(0.03))
    w.starr('schurz_h', schurz((0, 0.185, 0.405), 0.24, 0.28, 2), 'huefte', st, schwung=wehen(0.03))
    w.starr(
        'keule',
        summe(
            [stein((0.062, 0.080, 0.060), 4, 0.8, 12).verschoben(0, 0.72, 0.415)]
            + [
                zylinder((0, 0.72, 0.415) + d * 0.03, (0, 0.72, 0.415) + d * 0.125, 0.020, 0.002, 6)
                for d in (v3(1, 0, 0.2), v3(-1, 0, 0.2), v3(0, 0.5, 1), v3(0.1, 1, 0.1), v3(0, 0.3, -1))
            ]
        ),
        'schwanz3',
        krst,
        kante=25,
    )
    k = 0.27
    o = fratze(w, (0, -0.165, 0.925), k, stein_, 1.08, 0.92, 1.5, 1.25, hauer=1.4, zahn=S.knochen('#a8987a', '#4a3c28'))
    w.starr(
        'hoerner',
        spiegel(
            horn(
                [o(0.26, 0.02, 0.36), o(0.58, 0.28, 0.62), o(0.94, 0.22, 0.30), o(0.90, -0.12, -0.04), o(0.70, -0.34, 0.06)], 0.058, 13, 12, 40, 0.10
            )
            + horn([o(0.13, -0.24, 0.42), o(0.17, -0.26, 0.72), o(0.14, -0.10, 0.98)], 0.030, 6, 9, 16)
        ),
        'kopf',
        S.knochen('#5a5044', '#221c16', '#0c0a08'),
    )
    w.starr('nasenring', ring(0.030, 0.006, 20, 7).gedreht('x', 80).verschoben(*o(0, -0.80, -0.09)), 'kopf', S.bronze())
    flughaut(
        w,
        S.fels('#4e4b48', '#1f1e1c', 0.08, 4.0, 0.8),
        stein_,
        (0.09, 0.22, 0.44),
        0.026,
        0.32,
        0.10,
        fransen=0.12,
        saat=3,
        dick=0.014,
        daumen=1.5,
        kralle_=krst,
    )
    w.h = 1.10

    ruhe = Haltung().dreh('kopf', 'x', 8)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 26)
        .dreh('hals1', 'x', -8)
        .dreh('kopf', 'x', -10)
        .dreh('hl1.L', 'x', 40)
        .dreh('hl1.R', 'x', 22)
        .dreh('hl2.L', 'x', -20)
        .dreh('schwanz1', 'x', -10)
        .dreh('oa.L', 'x', 14)
        .dreh('oa.R', 'x', 14)
    )
    mit = [
        ('schwanz1', 'x', 6, 0.8),
        ('schwanz2', 'z', 12, 0.3),
        ('schwanz3', 'z', 14, 1.2),
        ('hl1.L', 'x', 5, 0.8),
        ('hl1.R', 'x', -5, 0.8),
        ('brust', 'x', 3, 0.2),
    ]
    ende = fliegen(ruhe, 34, 0, 30)(0.0)
    # Angriff: bäumt sich auf, beide Klauen über den Kopf, dann reißt er sie im Sturz nach vorn unten
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -20)
        .dreh('brust', 'x', -16)
        .dreh('kopf', 'x', 18)
        .dreh('kiefer', 'x', 26)
        .dreh('hl1.L', 'x', -20)
        .dreh('hl1.R', 'x', -30),
        40,
        12,
        10,
        6,
    )
    hieb = schwinge(
        Haltung()
        .dreh('huefte', 'x', 30)
        .dreh('brust', 'x', 22)
        .dreh('kopf', 'x', -26)
        .dreh('kiefer', 'x', 34)
        .dreh('hl1.L', 'x', 30)
        .dreh('hl1.R', 'x', 44)
        .dreh('schwanz1', 'x', 16),
        -26,
        -14,
        -12,
        0,
        zurueck=22,
    )
    for q, g in (('L', 1), ('R', -1)):
        aus.dreh('oa.' + q, 'x', -128).dreh('oa.' + q, 'y', -g * 18).dreh('ua.' + q, 'x', -34)
        hieb.dreh('oa.' + q, 'x', -52).dreh('oa.' + q, 'z', -g * 22).dreh('ua.' + q, 'x', 30)
    mitte = misch(aus, hieb, 0.55)
    tot = (
        Haltung()
        .dreh('huefte', 'x', 84)
        .dreh('huefte', 'y', -10)
        .dreh('kopf', 'x', -28)
        .dreh('kopf', 'y', 40)
        .dreh('kiefer', 'x', 20)
        .dreh('fl1.L', 'x', -36)
        .dreh('fl1.R', 'x', -36)
    )
    schwinge(schwinge(tot, -24, 0, 0, 4, 'L', -16), -30, 0, 0, 40, 'R', -14)
    tot.dreh('oa.L', 'x', -120).dreh('oa.R', 'x', -40).dreh('oa.R', 'y', 40).dreh('schwanz1', 'x', -70).dreh('schwanz2', 'z', 30)
    tot.dreh('hl1.L', 'x', 12).dreh('hl1.R', 'x', -4).dreh('hl2.L', 'x', -16).dreh('hl3.L', 'x', 36).dreh('hl3.R', 'x', 40)
    return Einheit(
        w,
        1.10,
        {
            'idle': (6, fliegen(ruhe, 34, 0, 30, 0.06, mit=mit)),
            'walk': (8, fliegen(flugh, 38, 0, 34, 0.06, mit=mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (6, ablauf((0, aus), (0.22, mitte), (0.40, hieb), (0.6, hieb), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=2.1,
    )
