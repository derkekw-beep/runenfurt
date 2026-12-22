"""Höllendrache: aufrecht schwebender, zweibeiniger Drache in Teamfarben-Blech, Widderhörner, glühender Schlund, Schwanzklinge; steht im Feuerstrahl fast still in der Luft."""

from figuren.teile_h import *


def bau():
    rumpf = [(0, 0.12, 0.26), (0, 0.10, 0.44), (0, 0.0, 0.64)]
    hals = [(0, 0.0, 0.64), (0, -0.08, 0.80), (0, -0.20, 0.92)]
    schw = [(0, 0.12, 0.26), (0, 0.26, 0.10), (0, 0.46, 0.02), (0, 0.72, 0.02), (0, 0.96, 0.12)]
    w = Wesen(
        [('huefte', None, *rumpf[:2]), ('brust', 'huefte', *rumpf[1:])]
        + kette(('hals1', 'hals2'), hals, 'brust')
        + [('kopf', 'hals2', (0, -0.20, 0.92), (0, -0.62, 0.88)), ('kiefer', 'kopf', (0, -0.26, 0.87), (0, -0.56, 0.80))]
        + kette(('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, 'huefte')
        + schwingen(
            (0.13, 0.06, 0.68),
            (0.40, 0.24, 0.90),
            (0.66, 0.06, 1.02),
            [(1.22, 0.22, 1.16), (1.24, 0.40, 0.84), (0.98, 0.52, 0.58), (0.60, 0.46, 0.40)],
        )
        + [
            ('hl1.L', 'huefte', (0.10, 0.10, 0.26), (0.20, -0.06, 0.16)),
            ('hl2.L', 'hl1.L', (0.20, -0.06, 0.16), (0.18, 0.12, 0.02)),
            ('hl3.L', 'hl2.L', (0.18, 0.12, 0.02), (0.19, 0.02, -0.10)),
        ]
    )
    f = w.form
    sh = drachenhaut('#2c2624', '#4c3a32', '#0c0908', 50.0)
    gl = S.glut('#cc2c04', '#ff8424', 2.7, 9.0)
    tm = S.teammetall()
    ei = S.schwarzstahl(rost=0.5)
    f('brust', 'kugel', (0, -0.01, 0.60), (0.175, 0.165, 0.17))
    f('huefte', 'kugel', (0, 0.08, 0.42), (0.140, 0.135, 0.16))
    f('huefte', 'kugel', (0, 0.11, 0.28), (0.125, 0.125, 0.12))
    f('brust', 'kugel', (0.09, -0.05, 0.62), (0.10, 0.11, 0.12), spiegel=True)
    strang(w, ('hals1', 'hals2'), hals, [0.135, 0.100, 0.088])
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, [0.105, 0.072, 0.046, 0.028, 0.010])
    f('fl1.L', 'kapsel', (0.09, 0.05, 0.64), (0.26, 0.15, 0.78), 0.080, 0.054)
    f('fl1.L', 'kapsel', (0.26, 0.15, 0.78), (0.40, 0.24, 0.90), 0.054, 0.034)
    f('fl2.L', 'kapsel', (0.40, 0.24, 0.90), (0.66, 0.06, 1.02), 0.036, 0.022)
    f('hl1.L', 'kapsel', (0.09, 0.10, 0.27), (0.20, -0.06, 0.16), 0.100, 0.058)
    f('hl2.L', 'kapsel', (0.20, -0.06, 0.16), (0.18, 0.12, 0.02), 0.050, 0.028)
    f('hl3.L', 'kapsel', (0.18, 0.12, 0.02), (0.19, 0.04, -0.07), 0.030, 0.036)
    w.koerper('haut', sh, 0.045, 0.0165, 0.005, 14)
    a = Achse(w.netz, [*rumpf, *hals[1:]], 0.3)
    s_ = Achse(w.netz, schw, 0.16)
    w.paar(
        'kralle',
        summe([kralle((0.19 + x, 0.02, -0.08), norm(v3(x * 5, -1, -0.9)), 0.10, 0.017, 0.6) for x in (-0.032, 0, 0.032)])
        + kralle((0.19, 0.09, -0.05), (0, 0.8, -0.6), 0.07, 0.014, 0.5),
        'hl3',
        S.glatt('#120e0c', 0.35),
    )
    o = drachenkopf(w, (0, -0.205, 0.922), 0.44, sh, 1.18, 1.10, 0.86, 1.5, augen=S.glut('#ff8a20', '#ffd080', 2.8, 20.0), maul=gl, zaehne=10)
    # Schlund und Bauch glühen zwischen eisernen Bauchschienen
    w.starr('glut_rachen', kugel((0.050, 0.16, 0.036), 12, 8, o(0, -0.44, -0.085)), 'kopf', gl)
    w.teil('bauchglut', geheftet(w, a.feld(0.12, 0.93, 128, 232, 0.0, 26, 11, 0.006)), glutriss('#1a1210', '#3a2822', 9.0, 0.11, 1.1, 2.8, 5.0))
    w.teil(
        'bauchschienen',
        geheftet(
            w,
            summe(
                [
                    a.feld(t, t + 0.060, 180 - b, 180 + b, (0.004, 0.022), 4, 13, 0.009)
                    for t, b in zip(np.linspace(0.10, 0.88, 11), np.linspace(40, 50, 11))
                ]
            ),
        ),
        ei,
        kante=30,
    )
    # Blech in Teamfarbe: Rückenschienen, Halsschienen, Stirnplatte, Oberschenkel
    w.teil(
        'rueckenblech',
        geheftet(
            w,
            summe([a.feld(t, t + 0.105, -b, b, (0.034, 0.014), 5, 17, 0.012) for t, b in zip(np.linspace(0.04, 0.50, 6), (62, 70, 78, 84, 80, 66))]),
        ),
        tm,
        kante=30,
    )
    w.teil(
        'halsblech',
        geheftet(w, summe([a.feld(t, t + 0.085, -84, 84, (0.030, 0.012), 4, 15, 0.010) for t in np.linspace(0.62, 0.90, 5)])),
        tm,
        kante=30,
    )
    w.starr(
        'stirnblech',
        gitter(
            np.array(
                [
                    [o(x * (0.135 - 0.085 * t), -0.10 - 0.74 * t, 0.235 - 0.150 * t - 0.055 * x * x * (1 - 0.3 * t)) for t in np.linspace(0, 1, 9)]
                    for x in np.linspace(1, -1, 9)
                ]
            )
        ).verdickt(-0.012),
        'kopf',
        tm,
    )
    w.starr('stirndorn', zylinder(o(0, -0.42, 0.15), o(0, -0.62, 0.42), 0.020, 0.002, 8), 'kopf', ei)
    w.teil(
        'bolzen',
        geheftet(
            w,
            summe([kugel(0.013, 8, 6, a.punkte(np.array([t]), np.array([g * 58.0]), 0.032)[0]) for t in np.linspace(0.09, 0.52, 6) for g in (1, -1)]),
        ),
        S.bronze(),
    )
    w.paar(
        'schenkelblech',
        kugel((0.092, 0.105, 0.088), 16, 9, (0.165, 0.0, 0.215))
        .teil(kugel((0.092, 0.105, 0.088), 16, 9, (0.165, 0.0, 0.215)).v[:, 0] > 0.150)
        .verdickt(-0.010),
        'hl1',
        tm,
    )
    hn = S.knochen('#3c342c', '#15100c', '#080605')
    w.starr(
        'hoerner',
        spiegel(
            horn([o(0.13, -0.14, 0.17), o(0.30, 0.10, 0.30), o(0.46, 0.22, 0.06), o(0.44, 0.02, -0.20), o(0.36, -0.20, -0.16)], 0.044, 12, 11, 34)
            + horn([o(0.10, -0.08, 0.20), o(0.15, 0.16, 0.36), o(0.14, 0.40, 0.40)], 0.026, 8)
        ),
        'kopf',
        hn,
    )
    kamm(w, s_, 0.06, 0.80, 9, lambda t: 0.070 - 0.035 * t, hn, name='schwanzkamm')
    w.starr(
        'schwanzklinge',
        umriss([(0, -0.02), (0.075, 0.07), (0.030, 0.10), (0.0, 0.27), (-0.030, 0.10), (-0.075, 0.07)], 0.014, 0.006).matrix(
            ausrichten((0, 0, 1), (0, 0.92, 0.40)), (0, 0.95, 0.115)
        ),
        'schwanz4',
        S.eisen(rost=0.6),
    )
    flughaut(w, membran('#4a2a20', '#140c0a', licht=0.45), sh, (0.07, 0.22, 0.30), 0.024, 0.34, 0.10, kralle_=hn)
    rachenfeuer(w, o, 0.44, lang=0.9, r=0.12)
    w.h = 1.0
    ruhe = Haltung().dreh('kopf', 'x', 8).dreh('kiefer', 'x', 16)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 30)
        .dreh('hals1', 'x', -4)
        .dreh('hals2', 'x', -6)
        .dreh('kopf', 'x', -10)
        .dreh('kiefer', 'x', 14)
        .dreh('schwanz1', 'x', -6)
        .dreh('schwanz2', 'x', -12)
        .dreh('schwanz3', 'x', -10)
        .dreh('hl1.L', 'x', 24)
        .dreh('hl1.R', 'x', 24)
    )
    mit = [
        ('schwanz1', 'x', 5, 0.8),
        ('schwanz2', 'x', 6, 1.5),
        ('schwanz3', 'z', 14, 0.4),
        ('schwanz4', 'z', 16, 1.2),
        ('hl1.L', 'x', 5, 0.8),
        ('hl1.R', 'x', 5, 0.8),
    ]
    # Strahl: Schwingen gespreizt, Hals vorgestreckt, Maul weit offen; strike beginnt und endet in dieser Haltung, damit der Dauerstrahl ruhig steht
    strahl = schwinge(
        Haltung()
        .dreh('huefte', 'x', 12)
        .dreh('hals1', 'x', 22)
        .dreh('hals2', 'x', 30)
        .dreh('kopf', 'x', -34)
        .dreh('kiefer', 'x', 42)
        .dreh('schwanz1', 'x', -14)
        .dreh('schwanz2', 'x', -10),
        4,
        -6,
        -4,
        0,
        zurueck=-12,
    )
    strahl.extra['feuer'] = 0.55
    druck = schwinge(
        Haltung()
        .dreh('huefte', 'x', 7)
        .dreh('hals1', 'x', 17)
        .dreh('hals2', 'x', 26)
        .dreh('kopf', 'x', -26)
        .dreh('kiefer', 'x', 48)
        .dreh('schwanz1', 'x', -8)
        .dreh('schwanz2', 'x', -4),
        14,
        0,
        2,
        4,
        zurueck=-8,
    )
    druck.extra['feuer'] = 1.0
    hol = schwinge(
        Haltung().dreh('huefte', 'x', -12).dreh('hals1', 'x', -18).dreh('hals2', 'x', -16).dreh('kopf', 'x', 26).dreh('kiefer', 'x', 20), 26, 10, 8, 6
    )
    tot = schwinge(
        schwinge(
            Haltung()
            .dreh('huefte', 'x', 82)
            .dreh('huefte', 'y', 14)
            .dreh('hals1', 'z', 24)
            .dreh('hals1', 'x', 8)
            .dreh('hals2', 'z', 28)
            .dreh('kopf', 'z', 20)
            .dreh('kopf', 'y', 30)
            .dreh('kopf', 'x', 6)
            .dreh('kiefer', 'x', 20)
            .dreh('schwanz1', 'x', -40)
            .dreh('schwanz2', 'x', 20)
            .dreh('schwanz2', 'z', 20)
            .dreh('schwanz3', 'z', 30)
            .dreh('schwanz4', 'z', 30)
            .dreh('hl1.L', 'z', -30)
            .dreh('hl1.R', 'z', 30),
            -40,
            4,
            4,
            6,
            'L',
            -26,
        ),
        -30,
        0,
        4,
        46,
        'R',
        -26,
    )
    return Einheit(
        w,
        1.0,
        {
            'idle': (6, fliegen(ruhe, 26, 2, 30, 0.05, mit=mit)),
            'walk': (8, fliegen(flugh, 32, 4, 34, 0.05, mit=mit)),
            'windup': (4, ablauf((0, ruhe), (0.5, hol), (1, strahl))),
            'strike': (6, ablauf((0, strahl), (0.4, druck), (1, strahl))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        halt='windup',
        flug=1.7,
    )
