"""Phönix: mächtiger Greifvogel aus verkohlten Federn, deren Spitzen glühen; Hakenschnabel, Flammenschopf, lange Schwanzfedern. Deckfedern und Brustgeschirr in Teamfarbe. Schlägt mit den Fängen."""

from figuren.teile_h import *


def bau():
    rumpf = [(0, 0.20, 0.40), (0, 0.02, 0.46), (0, -0.17, 0.56)]
    schw = [(0, 0.20, 0.40), (0, 0.36, 0.36), (0, 0.74, 0.28), (0, 1.12, 0.24)]
    S0, E, H = np.array([0.10, -0.10, 0.58]), np.array([0.36, 0.06, 0.68]), np.array([0.64, -0.16, 0.74])
    w = Wesen(
        [
            ('huefte', None, *rumpf[:2]),
            ('brust', 'huefte', *rumpf[1:]),
            ('hals1', 'brust', (0, -0.17, 0.56), (0, -0.27, 0.68)),
            ('kopf', 'hals1', (0, -0.27, 0.68), (0, -0.46, 0.71)),
            ('kiefer', 'kopf', (0, -0.32, 0.665), (0, -0.44, 0.645)),
        ]
        + kette(('schwanz1', 'schwanz2', 'schwanz3'), schw, 'huefte')
        + schwingen(tuple(S0), tuple(E), tuple(H), [(1.42, 0.06, 0.74), (1.20, 0.42, 0.70), (0.86, 0.54, 0.66), (0.60, 0.42, 0.60)])
        + [('hl1.L', 'huefte', (0.07, 0.08, 0.37), (0.10, -0.02, 0.24)), ('hl2.L', 'hl1.L', (0.10, -0.02, 0.24), (0.10, 0.07, 0.12))]
    )
    f = w.form
    glut_ = glutriss('#2a1712', '#4a2c20', 14.0, 0.09, 0.9, 2.6, 7.0)
    f('brust', 'kugel', (0, -0.06, 0.50), (0.135, 0.18, 0.140))
    f('huefte', 'kugel', (0, 0.12, 0.43), (0.100, 0.16, 0.098))
    f('schwanz1', 'kapsel', (0, 0.20, 0.40), (0, 0.36, 0.36), 0.066, 0.036)
    strang(w, ('brust', 'hals1'), [(0, -0.12, 0.54), (0, -0.17, 0.57), (0, -0.27, 0.68)], [0.108, 0.092, 0.068])
    f('kopf', 'kugel', (0, -0.315, 0.705), (0.068, 0.084, 0.066))
    f('fl1.L', 'kapsel', (0.07, -0.08, 0.57), tuple(E), 0.060, 0.032)
    f('fl2.L', 'kapsel', tuple(E), tuple(H), 0.032, 0.018)
    f('hl1.L', 'kapsel', (0.065, 0.07, 0.37), (0.10, -0.02, 0.24), 0.062, 0.034)
    f('hl2.L', 'kapsel', (0.10, -0.02, 0.24), (0.10, 0.07, 0.12), 0.022, 0.015)
    w.koerper('leib', glut_, 0.035, 0.0155, 0.003, 14)
    q = w.netz
    a = Achse(q, [*rumpf, (0, -0.27, 0.68)], 0.24)
    asche, dunkel = glutfeder(von=None), glutfeder(von=None, farbe='#4a2c20', dunkel='#1a100c')
    tfeder = glutfeder(von=None, farbe='#b0b0b0', dunkel='#6c6c6c', team=True)
    rg = np.random.default_rng(4)

    def kleid(name, t0, t1, reihen, w0, w1, je, l, br, stoff, ab=0.004):
        """Schindelförmig liegendes Kleingefieder auf dem Leib."""
        st = []
        for i, t in enumerate(np.linspace(t1, t0, reihen)):
            j = int(t * (a.n - 1))
            for wi in np.linspace(w0, w1, je) + (i % 2) * (w1 - w0) / je / 2:
                p = a.punkte(np.array([t]), np.array([wi]), ab)[0]
                r = np.radians(wi)
                aus = np.cos(r) * a.U[j] + np.sin(r) * a.X
                M, o = lage(p, -a.T[j] + aus * rg.uniform(0.16, 0.30) + a.X * rg.uniform(-0.12, 0.12), aus)
                st.append((feder(l * rg.uniform(0.85, 1.2), br, 0.06, 0.4, 5, 7).matrix(M, o), p))
        aufsetzen(w, name, st, stoff, q, kante=0)

    kleid('gefieder', 0.03, 0.78, 9, -170, 180, 14, 0.125, 0.070, asche)
    kleid('halsfedern', 0.72, 0.99, 6, -165, 180, 11, 0.085, 0.042, dunkel)
    # Brustgeschirr eines Falkners: zerschlissenes Tuch über dem Gefieder um Rücken und Brust, Halstuch, Riemen
    tuch_ = a.feld(0.30, 0.64, -180, 180, (0.056, 0.018), 11, 41, 0.009, 2, 0.022, 4, 14) + a.feld(
        0.76, 0.90, -180, 180, (0.038, 0.030), 7, 33, 0.009, 5, 0.016, 4, 14
    )
    w.teil('geschirr', geheftet(w, tuch_), S.tuch(team='haupt'))
    w.teil('riemen', geheftet(w, a.ring(0.33, 0.026, 0.009, 0.056) + a.ring(0.58, 0.026, 0.009, 0.032)), S.leder('#2c1d14'))

    # Schwinge: Handschwingen fächern um das Handgelenk, Armschwingen am Unterarm, Schirmfedern am Oberarm; darüber zwei Lagen Deckfedern
    ix, K = w.ix, len(w.namen)

    def gew(**g):
        v = np.zeros(K, np.float32)
        for n, x in g.items():
            v[ix[n + '.L']] = x
        return v / v.sum()

    hand = [w.G[f'fi{i + 1}.L'][1] for i in range(4)]
    schwung_, armschwung, deck, rand = [], [], [], []
    for i in range(10):  # Handschwingen
        t = i / 9
        z = hand[0] * (1 - t) + hand[2] * t if t > 0.5 else hand[0] * (1 - 2 * t) + hand[1] * 2 * t
        z = hand[0] * max(0, 1 - 2 * t) + hand[1] * (1 - abs(2 * t - 1)) + hand[2] * max(0, 2 * t - 1)
        fuss = H + (hand[0] - H) * 0.20 * (1 - t)
        d = z - fuss
        M, o = lage(fuss + v3(0, 0, 0.004 * i), d, HOCH)
        g = gew(fi1=max(0, 1 - 2 * t) + 1e-4, fi2=1 - abs(2 * t - 1) + 1e-4, fi3=max(0, 2 * t - 1) + 1e-4)
        schwung_.append((feder(np.linalg.norm(d) * (1 + 0.05 * np.sin(i * 5)), 0.098, 0.10, 0.9, 5, 11, -0.05).matrix(M, o), g))
        M, o = lage(fuss + v3(0, 0, 0.016 + 0.004 * i), d, HOCH)
        deck.append((feder(np.linalg.norm(d) * 0.50, 0.094, 0.05, 0.5, 5, 7).matrix(M, o), g))
        rand.append((feder(np.linalg.norm(d) * 0.17, 0.066, 0.05, 0.4, 5, 6).matrix(M, o + v3(0, -0.014, 0.012)), g))
    for i in range(11):  # Armschwingen
        t = (i + 0.5) / 11
        fuss = H + (E - H) * t
        d = norm(v3(0.42 * (1 - t) + 0.02, 1, -0.12)) * (0.50 - 0.08 * t)
        g = gew(fi3=max(0, 0.55 - t) + 1e-4, fi4=0.55 * (1 - t) + 0.1, fl2=0.25 + 0.75 * t)
        for ziel, k, br, h in ((armschwung, 1.0, 0.092, 0.0), (deck, 0.62, 0.090, 0.016), (rand, 0.22, 0.070, 0.028)):
            M, o = lage(fuss + v3(0, -0.6 * h, 0.004 * (10 + i) + h), d, HOCH)
            ziel.append((feder(np.linalg.norm(d) * k * (1 + 0.06 * np.sin(i * 7)), br, 0.10 * k, 0.4, 5, 9 if k == 1 else 6).matrix(M, o), g))
    for i in range(7):  # Schirmfedern am Oberarm
        t = (i + 0.5) / 7
        fuss = E + (S0 - E) * t
        d = norm(v3(0.02, 1, -0.20)) * (0.40 - 0.08 * t)
        g = gew(fl1=1.0)
        for ziel, k, br, h in ((armschwung, 1.0, 0.095, 0.0), (deck, 0.66, 0.092, 0.020), (rand, 0.26, 0.074, 0.036)):
            M, o = lage(fuss + v3(0, -0.6 * h, 0.004 * (21 + i) * 0.8 + h), d, HOCH)
            ziel.append((feder(np.linalg.norm(d) * k, br, 0.10 * k, 0.4, 5, 9 if k == 1 else 6).matrix(M, o), g))

    def buendel(name, l, stoff):
        N = Netz(np.zeros((0, 3)), [], np.zeros((0, K), np.float32))
        for n, g in l:
            n.w = np.repeat(g[None], len(n.v), 0)
            N = N + n
        beidseits(w, name, N, stoff, kante=0)

    buendel('handschwingen', schwung_, glutfeder(tuple(H), 0.20, 0.72, radial=True))
    buendel('armschwingen', armschwung, glutfeder((0, 0.06, 0), 0.16, 0.50))
    buendel('deckfedern', deck, tfeder)
    buendel('randfedern', rand, asche)

    # Schwanz: Fächer kurzer Steuerfedern und drei lange, brennende Schmuckfedern
    steuer = []
    for i, x in enumerate(np.linspace(-1, 1, 9)):
        M, o = lage((x * 0.035, 0.30, 0.385 + 0.006 * (4 - abs(i - 4))), (x * 0.55, 1, -0.22), HOCH)
        steuer.append((feder(0.46 - 0.10 * abs(x), 0.092, 0.05, 0.3).matrix(M, o), (0, 0.34, 0.37)))
    aufsetzen(w, 'steuerfedern', steuer, glutfeder((0, 0.30, 0), 0.14, 0.46), q, kante=0)
    lang = Netz(np.zeros((0, 3)), [], np.zeros((0, K), np.float32))
    for x, l in ((0, 0.86), (0.42, 0.70), (-0.42, 0.70)):
        n = feder(l, 0.085, 0.02, 0.8, 5, 16, x * 0.16)
        n.v[:, 0] *= 1 + 0.45 * np.sin(n.v[:, 2] / l * 13)
        M, o = lage((x * 0.06, 0.32, 0.395), (x * 0.30, 1, -0.16), HOCH)
        n = n.matrix(M, o)
        t = np.clip((n.v[:, 1] - 0.36) / 0.76, 0, 1)
        W = np.zeros((len(n.v), K), np.float32)
        W[:, ix['schwanz1']], W[:, ix['schwanz3']] = np.clip(1 - 2 * t, 0, 1), np.clip(2 * t - 1, 0, 1)
        W[:, ix['schwanz2']] = 1 - W[:, ix['schwanz1']] - W[:, ix['schwanz3']]
        n.w = W
        lang = lang + n
    w.teil('schmuckfedern', lang, glutfeder((0, 0.36, 0), 0.10, 0.66, staerke=2.5), kante=0)

    # Kopf: Hakenschnabel, Brauenwulst, glühende Augen, Schopf aus Flammenfedern
    hornst = S.knochen('#4a4038', '#1c1612', '#0a0807')
    w.starr(
        'schnabel',
        rohr([(0, -0.355, 0.712), (0, -0.420, 0.716), (0, -0.475, 0.694), (0, -0.492, 0.640)], [0.038, 0.032, 0.021, 0.002], 10, 16, 0.72),
        'kopf',
        hornst,
    )
    w.starr('unterschnabel', rohr([(0, -0.350, 0.678), (0, -0.410, 0.672), (0, -0.452, 0.664)], [0.028, 0.021, 0.003], 9, 10, 1.1), 'kiefer', hornst)
    w.starr('wachshaut', spiegel(kapsel((0.012, -0.352, 0.738), (0.050, -0.300, 0.742), 0.016, 0.018, 8, 4)), 'kopf', dunkel)
    w.starr('auge', spiegel(kugel(0.0135, 10, 8, (0.052, -0.352, 0.716))), 'kopf', S.glut('#ff8a20', '#ffd070', 3.0, 20.0))
    w.starr(
        'zunge',
        rohr([(0, -0.33, 0.690), (0, -0.40, 0.686), (0, -0.43, 0.680)], [0.012, 0.010, 0.002], 6, 7),
        'kiefer',
        S.glut('#d83c08', '#ffa040', 3.0, 12.0),
    )
    schopf = [
        feder(l, 0.040, -0.10, 0.7, 5, 8).matrix(*lage((x * 0.8, -0.27 + 0.02 * i, 0.752), (x * 5, 1, 0.62 - 0.10 * i), HOCH))
        for i, (x, l) in enumerate(((0, 0.20), (0.018, 0.18), (-0.018, 0.18), (0.034, 0.15), (-0.034, 0.15)))
    ]
    w.starr('schopf', summe(schopf), 'kopf', glutfeder((0, -0.27, 0), 0.02, 0.17, staerke=2.4))
    # Fänge: drei Zehen vorn, eine hinten, lange Krallen
    ze, kz = finger((0.10, 0.065, 0.115), (0, -1, -0.55), 1.9, 3, 0.55, 0.45, 0.011)
    hi, hk = finger((0.10, 0.085, 0.115), (0, 1, -0.65), 1.5, 1, 0.0, 0.4, 0.012)
    w.paar('zehen', ze + hi, 'hl2', S.schuppen('#5a4632', '#8a6e4c', '#1c130c', 90.0, 0.1))
    w.paar('krallen', kz + hk, 'hl2', S.glatt('#100c0a', 0.3))
    w.h = 0.95

    ruhe = Haltung().dreh('huefte', 'x', -30).dreh('hals1', 'x', 10).dreh('kopf', 'x', 20)
    flugh = Haltung().dreh('huefte', 'x', -2).dreh('hals1', 'x', 26).dreh('kopf', 'x', -22).dreh('hl1.L', 'x', 60).dreh('hl1.R', 'x', 60)
    mit = [
        ('schwanz1', 'x', 6, 0.7),
        ('schwanz2', 'x', 9, 1.4),
        ('schwanz3', 'x', 11, 2.1),
        ('hals1', 'x', -4, 0.3),
        ('kopf', 'x', 4, 0.3),
        ('hl1.L', 'x', 5, 0.5),
        ('hl1.R', 'x', 5, 0.5),
    ]
    ende = fliegen(ruhe, 34, 6, 30)(0.0)
    # Angriff: steilt auf, Schwingen hoch, dann fahren beide Fänge weit nach vorn
    aus = schwinge(
        Haltung()
        .dreh('huefte', 'x', -52)
        .dreh('hals1', 'x', 4)
        .dreh('kopf', 'x', 44)
        .dreh('kiefer', 'x', 14)
        .dreh('hl1.L', 'x', 24)
        .dreh('hl1.R', 'x', 24)
        .dreh('hl2.L', 'x', 30)
        .dreh('hl2.R', 'x', 30)
        .dreh('schwanz1', 'x', 24),
        50,
        14,
        10,
        0,
        zurueck=10,
    )
    hieb = schwinge(
        Haltung()
        .dreh('huefte', 'x', -44)
        .dreh('hals1', 'x', 30)
        .dreh('kopf', 'x', 6)
        .dreh('kiefer', 'x', 34)
        .dreh('hl1.L', 'x', -62)
        .dreh('hl1.R', 'x', -50)
        .dreh('hl2.L', 'x', -44)
        .dreh('hl2.R', 'x', -44)
        .dreh('schwanz1', 'x', -6),
        2,
        -10,
        -14,
        8,
        zurueck=-20,
    )
    hieb.ort = v3(0, -0.10, -0.05)
    tot = (
        Haltung()
        .dreh('huefte', 'y', 26)
        .dreh('hals1', 'x', 44)
        .dreh('hals1', 'z', 30)
        .dreh('kopf', 'x', 10)
        .dreh('kopf', 'y', 50)
        .dreh('kiefer', 'x', 16)
        .dreh('hl1.L', 'x', 70)
        .dreh('hl1.R', 'x', 60)
        .dreh('schwanz1', 'x', -4)
        .dreh('schwanz2', 'z', 14)
        .dreh('schwanz3', 'z', 16)
    )
    schwinge(schwinge(tot, 4, 6, 4, 6, 'L'), -44, 4, 6, 46, 'R')
    return Einheit(
        w,
        0.95,
        {
            'idle': (6, fliegen(ruhe, 32, 6, 30, 0.06, mit=mit)),
            'walk': (8, fliegen(flugh, 36, 6, 34, 0.06, mit=mit)),
            'windup': (4, ablauf((0, ende), (1, aus))),
            'strike': (6, ablauf((0, aus), (0.32, hieb), (0.52, hieb), (1, ende))),
            'die': (6, sturz(w, ruhe, tot)),
        },
        flug=2.3,
    )
