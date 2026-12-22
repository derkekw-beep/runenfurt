"""Riesenfledermaus: zottiger Leib, große Ohren, Blattnase und Fangzähne; dunkle Flughäute in Teamfarbe. Flattert hastig und taumelnd, beißt im Sturz."""

from figuren.teile_h import *


def bau():
    w = Wesen(
        [
            ('huefte', None, (0, 0.15, 0.24), (0, 0.02, 0.30)),
            ('brust', 'huefte', (0, 0.02, 0.30), (0, -0.11, 0.36)),
            ('kopf', 'brust', (0, -0.12, 0.38), (0, -0.31, 0.39)),
            ('kiefer', 'kopf', (0, -0.17, 0.345), (0, -0.28, 0.325)),
        ]
        + schwingen(
            (0.065, -0.06, 0.36),
            (0.19, 0.08, 0.42),
            (0.31, -0.08, 0.49),
            [(0.78, 0.04, 0.47), (0.76, 0.28, 0.38), (0.54, 0.38, 0.33), (0.26, 0.32, 0.25)],
        )
        + [('hl1.L', 'huefte', (0.05, 0.15, 0.22), (0.08, 0.21, 0.13)), ('hl2.L', 'hl1.L', (0.08, 0.21, 0.13), (0.08, 0.19, 0.06))]
    )
    f = w.form
    fe = S.fell('#3a2c24', '#6e5848', '#120c09', 1.6)
    haut_ = S.haut('#4a3530', '#5e3a34', '#1a100e', falten=0.9, dreck=0.6)
    f('brust', 'kugel', (0, -0.05, 0.335), (0.098, 0.115, 0.098))
    f('huefte', 'kugel', (0, 0.08, 0.275), (0.078, 0.110, 0.078))
    f('huefte', 'kugel', (0, 0.15, 0.235), (0.052, 0.060, 0.052))
    f('kopf', 'kapsel', (0, -0.08, 0.36), (0, -0.17, 0.385), 0.068, 0.058)
    f('fl1.L', 'kapsel', (0.05, -0.05, 0.355), (0.19, 0.08, 0.42), 0.040, 0.018)
    f('hl1.L', 'kapsel', (0.045, 0.14, 0.23), (0.08, 0.21, 0.13), 0.030, 0.016)
    f('hl2.L', 'kapsel', (0.08, 0.21, 0.13), (0.08, 0.19, 0.065), 0.015, 0.014)
    w.koerper('leib', fe, 0.030, 0.0115, 0.006, 14)
    leib = w.netz
    k, m = 0.150, np.array([0, -0.205, 0.390])

    def o(x, y, z):
        return tuple(m + k * v3(x, y, z))

    gesicht = [
        ('kopf', 'kugel', o(0, 0.05, 0.06), (k * 0.40, k * 0.44, k * 0.38)),
        ('kopf', 'kugel', o(0, -0.38, -0.06), (k * 0.23, k * 0.28, k * 0.19)),
        ('kopf', 'kugel', o(0, -0.60, -0.02), (k * 0.15, k * 0.11, k * 0.11)),
        ('kopf', 'kapsel', o(0.08, -0.38, 0.20), o(0.30, -0.18, 0.26), k * 0.07, k * 0.06),
        ('kopf', 'kugel', o(0.22, -0.30, -0.12), (k * 0.11, k * 0.17, k * 0.10)),
        ('kopf', 'ab', o(0.205, -0.40, 0.10), k * 0.060),
        ('kopf', 'ab', o(0.055, -0.70, 0.01), k * 0.028),
        ('kopf', 'ab', o(0, -0.44, -0.22), (k * 0.17, k * 0.26, k * 0.06)),
    ]
    haut_aus(w, 'kopf', fe, gesicht, weichheit=0.06 * k, feinheit=k / 30, rauh=0.02 * k, rauh_skala=60, glatt=1, streuung=0.05 * k)
    haut_aus(
        w,
        'kiefer',
        haut_,
        [
            ('kiefer', 'kapsel', o(0.18, -0.05, -0.24), o(0.08, -0.52, -0.28), k * 0.075, k * 0.055),
            ('kiefer', 'kugel', o(0, -0.52, -0.29), (k * 0.11, k * 0.09, k * 0.06)),
        ],
        weichheit=0.05 * k,
        feinheit=k / 28,
        glatt=1,
        streuung=0.05 * k,
    )
    w.starr(
        'nasenblatt',
        umriss([(-0.10, 0), (0.10, 0), (0.13, 0.12), (0.05, 0.20), (0, 0.42), (-0.05, 0.20), (-0.13, 0.12)], 0.05, 0.02)
        .skaliert(k)
        .gedreht('x', -22)
        .verschoben(*o(0, -0.66, 0.03)),
        'kopf',
        haut_,
    )
    zahn = S.knochen('#d2c6a8', '#8a7448')
    w.starr(
        'faenge',
        spiegel(
            zylinder(o(0.10, -0.62, -0.13), o(0.10, -0.64, -0.40), k * 0.040, k * 0.004, 7)
            + zylinder(o(0.035, -0.68, -0.13), o(0.035, -0.69, -0.22), k * 0.022, k * 0.003, 6)
            + zylinder(o(0.16, -0.46, -0.14), o(0.16, -0.46, -0.26), k * 0.026, k * 0.003, 6)
        ),
        'kopf',
        zahn,
    )
    w.starr('faenge_u', spiegel(zylinder(o(0.075, -0.57, -0.27), o(0.075, -0.60, -0.08), k * 0.030, k * 0.003, 7)), 'kiefer', zahn)
    w.starr('auge', spiegel(kugel(k * 0.052, 10, 8, o(0.200, -0.385, 0.10))), 'kopf', S.glut('#a81c0c', '#ff5a30', 2.4, 20.0))
    w.starr(
        'ohren',
        spiegel(ohrform(0.135, 0.135, 0.006).gedreht('z', -30).gedreht('y', 38).gedreht('x', -6).verschoben(*o(0.27, 0.02, 0.20))),
        'kopf',
        haut_,
    )
    # Halskrause aus langem Fell, kurzes Zottelfell am Leib
    w.fell(
        fe,
        lambda v: 0.030 + 0.036 * np.exp(-(((v[:, 1] + 0.10) / 0.05) ** 2)),
        0.0034,
        2300,
        (0, 1, -0.30),
        lambda v: (0.35 + 1.6 * np.exp(-(((v[:, 1] + 0.09) / 0.06) ** 2))) * (np.abs(v[:, 0]) < 0.13),
        quelle=leib,
        stehen=0.55,
    )
    flughaut(
        w, membran(team=True, licht=0.30, skala=1.6), haut_, (0.045, 0.17, 0.23), 0.0125, 0.30, 0.12, 0.10, 0.35, kralle_=S.glatt('#1a1310', 0.4)
    )
    w.paar(
        'fuss',
        summe([kralle((0.08 + x, 0.19, 0.065), norm(v3(x * 8, 0.1, -1)), 0.050, 0.0075, 0.5, 6, (0, -1, 0)) for x in (-0.016, 0, 0.016)]),
        'hl2',
        S.glatt('#1a1310', 0.4),
    )
    w.h = 0.60

    ruhe = Haltung().dreh('huefte', 'x', -34).dreh('kopf', 'x', 30)
    flugh = Haltung().dreh('huefte', 'x', 2).dreh('kopf', 'x', -4).dreh('hl1.L', 'x', 40).dreh('hl1.R', 'x', 40)
    # Taumeln: der Leib rollt und giert gegen den Flügelschlag
    mit = [
        ('huefte', 'y', 9, 1.2),
        ('huefte', 'z', 7, 0.3),
        ('kopf', 'y', -7, 1.2),
        ('kopf', 'x', 6, 0.4),
        ('hl1.L', 'x', 12, 0.4),
        ('hl1.R', 'x', 12, 0.9),
    ]
    ende = fliegen(ruhe, 48, 6, 42)(0.0)
    aus = schwinge(
        Haltung().dreh('huefte', 'x', -58).dreh('kopf', 'x', 34).dreh('kiefer', 'x', 30).dreh('hl1.L', 'x', -40).dreh('hl1.R', 'x', -40),
        58,
        14,
        12,
        14,
        zurueck=6,
    )
    biss = schwinge(
        Haltung().dreh('huefte', 'x', 34).dreh('kopf', 'x', -20).dreh('kiefer', 'x', 38).dreh('hl1.L', 'x', -70).dreh('hl1.R', 'x', -70),
        10,
        -14,
        -20,
        40,
        zurueck=16,
    )
    zu = Haltung(biss).dreh('kiefer', 'x', -34).dreh('kopf', 'x', 12)
    tot = (
        Haltung()
        .dreh('huefte', 'y', 158)
        .dreh('huefte', 'x', 6)
        .dreh('kopf', 'x', -30)
        .dreh('kopf', 'z', 24)
        .dreh('kiefer', 'x', 26)
        .dreh('hl1.L', 'x', -30)
        .dreh('hl1.R', 'x', 20)
    )
    schwinge(schwinge(tot, -32, 0, 0, 38, 'L'), 12, 0, 0, 8, 'R')
    return Einheit(
        w,
        0.60,
        {
            'idle': (4, fliegen(ruhe, 44, 6, 42, 0.06, mit=mit)),
            'walk': (6, fliegen(flugh, 48, 6, 46, 0.07, mit=mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (5, ablauf((0, aus), (0.32, biss), (0.55, zu), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=4.2,
    )
