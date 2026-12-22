"""Jungdrache: schwerer junger Drache, dicker Hals, stumpfe Schnauze, kurze Hörner; Kampfdecke und Halsberge in Teamfarbe, speit Feuer."""

from figuren.teile_h import *


def bau():
    hals = [(0, -0.26, 0.54), (0, -0.43, 0.66), (0, -0.56, 0.765)]
    schw = [(0, 0.30, 0.42), (0, 0.58, 0.35), (0, 0.86, 0.31), (0, 1.12, 0.33), (0, 1.36, 0.42)]
    w = Wesen(
        [('huefte', None, (0, 0.30, 0.42), (0, 0.02, 0.47)), ('brust', 'huefte', (0, 0.02, 0.47), (0, -0.26, 0.54))]
        + kette(('hals1', 'hals2'), hals, 'brust')
        + [('kopf', 'hals2', (0, -0.56, 0.765), (0, -1.02, 0.74)), ('kiefer', 'kopf', (0, -0.63, 0.71), (0, -0.95, 0.67))]
        + kette(('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, 'huefte')
        + schwingen(
            (0.14, -0.15, 0.64),
            (0.44, 0.06, 0.74),
            (0.74, -0.22, 0.80),
            [(1.50, 0.06, 0.74), (1.38, 0.52, 0.68), (1.04, 0.74, 0.63), (0.62, 0.74, 0.57)],
        )
        + [
            ('vl1.L', 'brust', (0.15, -0.20, 0.46), (0.25, -0.10, 0.30)),
            ('vl2.L', 'vl1.L', (0.25, -0.10, 0.30), (0.24, -0.27, 0.17)),
            ('vl3.L', 'vl2.L', (0.24, -0.27, 0.17), (0.25, -0.40, 0.12)),
            ('hl1.L', 'huefte', (0.12, 0.26, 0.40), (0.25, 0.12, 0.24)),
            ('hl2.L', 'hl1.L', (0.25, 0.12, 0.24), (0.23, 0.36, 0.12)),
            ('hl3.L', 'hl2.L', (0.23, 0.36, 0.12), (0.24, 0.24, 0.01)),
        ]
    )
    f = w.form
    sh = drachenhaut('#5a4a32', '#8a7850', '#1b140d', 50.0)
    f('brust', 'kugel', (0, -0.10, 0.50), (0.205, 0.25, 0.215))
    f('huefte', 'kugel', (0, 0.14, 0.44), (0.175, 0.24, 0.185))
    f('huefte', 'kugel', (0, 0.30, 0.42), (0.135, 0.17, 0.145))
    f('brust', 'kugel', (0.10, -0.20, 0.47), (0.11, 0.13, 0.13), spiegel=True)
    strang(w, ('brust', 'hals1', 'hals2'), [(0, -0.16, 0.53), *hals], [0.18, 0.150, 0.115, 0.100])
    strang(w, ('schwanz1', 'schwanz2', 'schwanz3', 'schwanz4'), schw, [0.125, 0.085, 0.055, 0.034, 0.012])
    f('fl1.L', 'kapsel', (0.10, -0.12, 0.60), (0.27, -0.05, 0.69), 0.085, 0.055)
    f('fl1.L', 'kapsel', (0.27, -0.05, 0.69), (0.44, 0.06, 0.74), 0.055, 0.036)
    f('fl2.L', 'kapsel', (0.44, 0.06, 0.74), (0.74, -0.22, 0.80), 0.036, 0.024)
    f('vl1.L', 'kapsel', (0.14, -0.19, 0.46), (0.25, -0.10, 0.30), 0.088, 0.056)
    f('vl2.L', 'kapsel', (0.25, -0.10, 0.30), (0.24, -0.27, 0.17), 0.054, 0.036)
    f('vl3.L', 'kapsel', (0.24, -0.27, 0.17), (0.25, -0.35, 0.13), 0.040, 0.046)
    f('hl1.L', 'kapsel', (0.11, 0.26, 0.40), (0.25, 0.12, 0.24), 0.115, 0.066)
    f('hl2.L', 'kapsel', (0.25, 0.12, 0.24), (0.23, 0.36, 0.12), 0.058, 0.034)
    f('hl3.L', 'kapsel', (0.23, 0.36, 0.12), (0.24, 0.26, 0.03), 0.036, 0.044)
    w.koerper('haut', sh, 0.05, 0.018, 0.006, 14)
    a = Achse(w.netz, [(0, 0.34, 0.42), (0, 0.02, 0.47), (0, -0.20, 0.52), *hals[1:]], 0.30)
    s_ = Achse(w.netz, schw, 0.2)
    kr = S.glatt('#1a1410', 0.4)
    kn = S.knochen('#8d7a5a', '#4a3a26')
    for n, o, d in (('vl3', (0.25, -0.38, 0.125), (0, -1, -0.35)), ('hl3', (0.24, 0.225, 0.02), (0, -1, -0.35))):
        w.paar(
            'kralle_' + n, summe([kralle(v3(*o) + (x, abs(x) * 0.3, 0), norm(v3(x * 4, *d[1:])), 0.085, 0.017) for x in (-0.034, 0, 0.034)]), n, kr
        )
    o = drachenkopf(w, (0, -0.565, 0.765), 0.46, sh, 1.12, 1.12, 0.92, 1.2)
    for g in (1, -1):
        w.starr(
            f'horn{g}',
            horn([o(g * 0.12, -0.16, 0.15), o(g * 0.19, 0.04, 0.27), o(g * 0.20, 0.22, 0.29)], 0.036, 7)
            + horn([o(g * 0.19, -0.10, 0.0), o(g * 0.28, 0.04, 0.02), o(g * 0.31, 0.16, 0.08)], 0.022, 5),
            'kopf',
            kn,
        )
    rachenfeuer(w, o, 0.46)
    kamm(w, a, 0.44, 0.60, 3, lambda t: 0.07, kn)
    kamm(w, s_, 0.10, 0.92, 10, lambda t: 0.075 - 0.045 * t, kn, name='schwanzkamm')
    w.teil(
        'bauch',
        geheftet(
            w,
            summe(
                [
                    a.feld(t, t + 0.075, 180 - b, 180 + b, (0.002, 0.014), 4, 11, 0.008)
                    for t, b in zip(np.linspace(0.06, 0.92, 15), np.linspace(50, 62, 15))
                ]
            ),
        ),
        drachenhaut('#a08a62', '#bca882', '#4a3a24', 24.0, 0.55, 0.5),
        kante=30,
    )
    w.teil('decke', geheftet(w, a.feld(-0.0, 0.56, -84, 84, 0.016, 18, 27, 0.010, 2, 0.014, 5, 12)), S.tuch(team='haupt'))
    w.teil('halsberge', geheftet(w, a.feld(0.66, 0.93, -88, 88, 0.014, 10, 21, 0.010, 2, 0.006, 4, 8)), S.tuch(team='haupt'))
    w.teil(
        'riemen',
        geheftet(w, a.ring(0.48, 0.035, 0.012, 0.024) + a.ring(0.16, 0.035, 0.012, 0.024) + a.ring(0.68, 0.03, 0.012, 0.022)),
        S.leder('#33221a'),
    )
    flughaut(w, membran('#8a7452', '#3a2c1e', bemalt=(0.50, 0.98)), sh, (0.10, 0.40, 0.45), 0.026, 0.30, 0.12, kralle_=kr)
    w.h = 0.95
    ruhe = Haltung().dreh('huefte', 'x', -14).dreh('hals1', 'x', 8).dreh('kopf', 'x', 14).dreh('kiefer', 'x', 5)
    flugh = (
        Haltung()
        .dreh('huefte', 'x', 6)
        .dreh('hals1', 'x', 16)
        .dreh('hals2', 'x', 10)
        .dreh('kopf', 'x', -10)
        .dreh('hl1.L', 'x', 26)
        .dreh('hl1.R', 'x', 26)
        .dreh('vl1.L', 'x', 20)
        .dreh('vl1.R', 'x', 20)
    )
    mit = [('schwanz1', 'x', 5, 0.6), ('schwanz2', 'x', 7, 1.2), ('schwanz3', 'x', 9, 1.8), ('schwanz3', 'z', 6, 0.5), ('hals1', 'x', -3, 0.4)]
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -26)
        .dreh('hals1', 'x', -26)
        .dreh('hals2', 'x', -22)
        .dreh('kopf', 'x', 46)
        .dreh('kiefer', 'x', 8)
        .dreh('schwanz1', 'x', 14),
        46,
        14,
        10,
        0,
        zurueck=8,
    )
    stoss = schwinge(
        Haltung()
        .dreh('huefte', 'x', 10)
        .dreh('hals1', 'x', 30)
        .dreh('hals2', 'x', 22)
        .dreh('kopf', 'x', -26)
        .dreh('kiefer', 'x', 34)
        .dreh('schwanz1', 'x', -12),
        -22,
        -10,
        -14,
        0,
        zurueck=-10,
    )
    stoss.extra['feuer'] = 1.0
    nach = Haltung(stoss)
    nach.extra['feuer'] = 0.35
    aus.extra['feuer'] = 0.0
    ende = fliegen(ruhe, 27, 6)(0.0)
    tot = drache_liegt()
    return Einheit(
        w,
        0.95,
        {
            'idle': (6, fliegen(ruhe, 27, 6, 30, 0.05, mit=mit)),
            'walk': (8, fliegen(flugh, 32, 6, 34, 0.05, mit=mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (6, ablauf((0, aus), (0.30, stoss), (0.42, stoss), (0.6, nach), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=1.6,
    )
