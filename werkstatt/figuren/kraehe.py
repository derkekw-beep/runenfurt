"""Gargoyle: hagere, geduckte Steinbestie mit Fledermausohren und zu langen Armen; ein geraubtes Banner in Teamfarbe um Schultern und Hüfte; speit Feuer."""

from figuren.teile_h import *


def bau():
    rumpf = [(0, 0.07, 0.25), (0, 0.05, 0.37), (0, -0.05, 0.53)]
    schw = [(0, 0.08, 0.26), (0, 0.24, 0.22), (0, 0.38, 0.28), (0, 0.46, 0.40)]
    w = Wesen(
        [
            ('huefte', None, *rumpf[:2]),
            ('brust', 'huefte', *rumpf[1:]),
            ('hals1', 'brust', (0, -0.05, 0.53), (0, -0.15, 0.58)),
            ('kopf', 'hals1', (0, -0.15, 0.58), (0, -0.34, 0.60)),
            ('kiefer', 'kopf', (0, -0.17, 0.55), (0, -0.32, 0.52)),
        ]
        + kette(('schwanz1', 'schwanz2', 'schwanz3'), schw, 'huefte')
        + [
            ('oa.L', 'brust', (0.13, -0.05, 0.50), (0.21, 0.03, 0.37)),
            ('ua.L', 'oa.L', (0.21, 0.03, 0.37), (0.19, -0.14, 0.26)),
            ('ha.L', 'ua.L', (0.19, -0.14, 0.26), (0.19, -0.22, 0.22)),
        ]
        + [
            ('hl1.L', 'huefte', (0.06, 0.07, 0.26), (0.12, -0.05, 0.17)),
            ('hl2.L', 'hl1.L', (0.12, -0.05, 0.17), (0.11, 0.12, 0.09)),
            ('hl3.L', 'hl2.L', (0.11, 0.12, 0.09), (0.11, 0.07, 0.02)),
        ]
        + schwingen(
            (0.07, 0.05, 0.52),
            (0.20, 0.19, 0.63),
            (0.33, 0.06, 0.73),
            [(0.80, 0.16, 0.74), (0.76, 0.36, 0.58), (0.56, 0.44, 0.44), (0.28, 0.36, 0.34)],
        )
    )
    f = w.form
    stein_ = S.fels('#7a766e', '#35332f', 0.18, 4.5, 0.5)
    f('brust', 'kugel', (0, -0.02, 0.47), (0.125, 0.105, 0.105))
    f('brust', 'kapsel', (0.03, 0.03, 0.53), (0.12, -0.03, 0.52), 0.042, 0.050)
    f('brust', 'kugel', (0.055, -0.095, 0.47), (0.060, 0.036, 0.046), spiegel=True)
    f('huefte', 'kugel', (0, 0.035, 0.37), (0.080, 0.072, 0.085))
    f('huefte', 'kugel', (0, 0.065, 0.27), (0.088, 0.078, 0.066))
    f('hals1', 'kapsel', (0, -0.03, 0.53), (0, -0.15, 0.58), 0.062, 0.055)
    f('oa.L', 'kugel', (0.140, -0.045, 0.505), (0.052, 0.056, 0.056))
    strang(w, ('oa.L', 'ua.L'), [(0.14, -0.04, 0.49), (0.21, 0.03, 0.37), (0.19, -0.14, 0.26)], [0.044, 0.034, 0.024])
    f('ua.L', 'kugel', (0.205, -0.01, 0.345), (0.034, 0.046, 0.036))
    f('ha.L', 'kugel', (0.19, -0.165, 0.245), (0.030, 0.034, 0.024))
    strang(
        w,
        ('hl1.L', 'hl2.L', 'hl3.L'),
        [(0.065, 0.06, 0.26), (0.12, -0.05, 0.17), (0.11, 0.12, 0.09), (0.11, 0.075, 0.035)],
        [0.060, 0.036, 0.022, 0.026],
    )
    f('hl2.L', 'kugel', (0.115, 0.015, 0.145), (0.030, 0.044, 0.034))
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3'), schw, [0.036, 0.022, 0.016, 0.010])
    f('fl1.L', 'kapsel', (0.05, 0.05, 0.52), (0.20, 0.19, 0.63), 0.034, 0.018)
    w.koerper('haut', stein_, 0.028, 0.0115, 0.006, 16)
    a = Achse(w.netz, [*rumpf, (0, -0.15, 0.58)], 0.17)
    # Wirbel, Rippenkanten und Schwanzspitze sind aus dem Stein gehauen
    kamm(w, a, 0.10, 0.92, 9, lambda t: 0.040 + 0.012 * np.sin(t * 9), stein_, dicke=0.016)
    for i in range(4):
        z = 0.43 - 0.028 * i
        w.starr(
            'rippe',
            spiegel(
                rohr(
                    [(0.030, -0.105 + 0.012 * i, z - 0.012), (0.085, -0.075 + 0.012 * i, z), (0.105, -0.010 + 0.010 * i, z + 0.014)],
                    [0.004, 0.009, 0.005],
                    6,
                    9,
                )
            ),
            'brust',
            stein_,
        )
    w.starr(
        'schwanzspitze',
        umriss([(0, -0.01), (0.038, 0.045), (0.014, 0.055), (0, 0.13), (-0.014, 0.055), (-0.038, 0.045)], 0.018, 0.007).matrix(
            ausrichten((0, 0, 1), (0, 0.10, 0.13)), (0, 0.455, 0.39)
        ),
        'schwanz3',
        stein_,
    )
    fi, kr = finger((0.19, -0.185, 0.235), (0, -1, -0.45), 1.15, 4, 0.55)
    krst = S.fels('#3a3733', '#171513', 0.0, 6.0)
    w.paar('finger', fi, 'ha', stein_)
    w.paar('krallen', kr, 'ha', krst)
    ze, kz = finger((0.11, 0.065, 0.035), (0, -1, -0.7), 1.2, 3, 0.6, 0.3, 0.015)
    w.paar('zehen', ze, 'hl3', stein_)
    w.paar('fusskrallen', kz, 'hl3', krst)
    k = 0.185
    o = fratze(w, (0, -0.205, 0.610), k, stein_, 0.98, 1.0, 1.15, 0.95)
    w.starr(
        'ohren', spiegel(ohrform(0.20, 0.105).gedreht('z', -26).gedreht('y', 34).gedreht('x', -14).verschoben(*o(0.34, 0.06, 0.22))), 'kopf', stein_
    )
    w.starr('hoerner', spiegel(horn([o(0.15, -0.12, 0.44), o(0.20, -0.08, 0.74), o(0.18, 0.10, 0.92)], 0.022, 5, 8, 12)), 'kopf', krst)
    rachenfeuer(w, o, k * 1.35, r=0.17, lang=1.35)
    flughaut(
        w, S.fels('#6b675f', '#2e2c28', 0.12, 5.0, 0.7), stein_, (0.05, 0.16, 0.30), 0.014, 0.30, 0.10, fransen=0.25, saat=6, dick=0.009, kralle_=krst
    )
    # Geraubtes Banner: über den Rücken geschlagen, vor der Brust geknotet; Lappen an der Hüfte
    tm = S.tuch(team='haupt')
    w.teil('banner', geheftet(w, a.feld(0.30, 0.86, -104, 104, 0.015, 13, 25, 0.007, 2, 0.012, 4, 12)), tm)
    w.teil('schaerpe', geheftet(w, a.ring(0.62, 0.050, 0.009, 0.016)), tm)
    w.teil('gurt', geheftet(w, a.ring(0.13, 0.038, 0.008, 0.008)), S.leder('#33221a'))
    w.starr('schurz', schurz((0, -0.030, 0.275), 0.13, 0.20, 1), 'huefte', tm, schwung=wehen(0.03))
    w.starr('schurz_h', schurz((0, 0.150, 0.275), 0.15, 0.17, 2), 'huefte', tm, schwung=wehen(0.03))
    w.starr(
        'fessel',
        ring(0.032, 0.008, 18, 7, 1.6).matrix(ausrichten((0, 0, 1), (-0.02, -0.17, -0.11)), (0.193, -0.10, 0.285))
        + summe(
            [ring(0.013, 0.004, 10, 5).gedreht('y', 90 * (i % 2)).gedreht('x', 90).verschoben(0.200, -0.10, 0.250 - 0.019 * i) for i in range(4)]
        ),
        'ua.L',
        S.eisen(rost=1.0),
    )
    w.h = 0.75

    ruhe = Haltung().dreh('kopf', 'x', 6).dreh('kiefer', 'x', 6)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 38)
        .dreh('hals1', 'x', -14)
        .dreh('kopf', 'x', -20)
        .dreh('oa.L', 'x', 26)
        .dreh('oa.R', 'x', 26)
        .dreh('hl1.L', 'x', 50)
        .dreh('hl1.R', 'x', 42)
        .dreh('hl2.L', 'x', -26)
        .dreh('hl2.R', 'x', -20)
        .dreh('schwanz1', 'x', -18)
    )
    mit = [
        ('schwanz1', 'x', 8, 0.6),
        ('schwanz2', 'z', 14, 0.3),
        ('schwanz3', 'z', 16, 1.2),
        ('hl1.L', 'x', 7, 0.7),
        ('hl1.R', 'x', -7, 0.7),
        ('oa.L', 'x', 6, 0.4),
        ('oa.R', 'x', -6, 0.4),
    ]
    ende = fliegen(ruhe, 38, 2, 32)(0.0)
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -24)
        .dreh('hals1', 'x', -26)
        .dreh('kopf', 'x', -8)
        .dreh('kiefer', 'x', 4)
        .dreh('hl1.L', 'x', -22)
        .dreh('hl1.R', 'x', -30),
        50,
        12,
        10,
        8,
    )
    stoss = schwinge(
        Haltung()
        .dreh('huefte', 'x', 30)
        .dreh('hals1', 'x', 16)
        .dreh('kopf', 'x', -24)
        .dreh('kiefer', 'x', 38)
        .dreh('hl1.L', 'x', 34)
        .dreh('hl1.R', 'x', 42),
        -18,
        -12,
        -14,
        0,
        zurueck=24,
    )
    for q, g in (('L', 1), ('R', -1)):
        aus.dreh('oa.' + q, 'y', -g * 46).dreh('oa.' + q, 'x', 20).dreh('ua.' + q, 'x', -50)
        stoss.dreh('oa.' + q, 'x', 62).dreh('ua.' + q, 'x', 30)
    aus.extra['feuer'] = 0.0
    stoss.extra['feuer'] = 1.0
    nach = Haltung(stoss)
    nach.extra['feuer'] = 0.3
    tot = (
        Haltung()
        .dreh('huefte', 'x', -86)
        .dreh('huefte', 'y', 10)
        .dreh('kopf', 'z', 40)
        .dreh('hals1', 'x', -24)
        .dreh('hl1.L', 'x', 54)
        .dreh('hl1.R', 'x', 20)
        .dreh('hl2.L', 'x', -30)
        .dreh('schwanz1', 'x', 60)
        .dreh('schwanz2', 'z', 30)
    )
    tot.dreh('oa.L', 'z', 74).dreh('oa.R', 'z', -50).dreh('ua.R', 'x', -40).dreh('fl1.L', 'x', -38).dreh('fl1.R', 'x', -38)
    schwinge(schwinge(tot, -22, 0, 0, 6, 'L', -18), -34, 0, 0, 34, 'R', -22)
    return Einheit(
        w,
        0.75,
        {
            'idle': (6, fliegen(ruhe, 38, 2, 32, 0.05, mit=mit)),
            'walk': (6, fliegen(flugh, 42, 2, 36, 0.05, mit=mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (5, ablauf((0, aus), (0.3, stoss), (0.5, stoss), (0.7, nach), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=2.8,
    )
