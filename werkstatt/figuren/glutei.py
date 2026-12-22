"""Phönixei: rissiges, von innen glühendes Ei im Aschenest aus verkohltem Geäst; zerrissenes Banner und Lanzenwimpel in Teamfarbe. Bebt vor dem Schlüpfen, zerspringt in Schalen."""

from figuren.teile_h import *

MITTE = v3(0, 0, 0.60)


def eiform(k=1.0, n=72, m=46):
    """Eihülle: unten breiter als oben."""
    e = kugel(1.0, n, m)
    s = e.v[:, 2]
    r = 0.345 * (1 - 0.13 * s) * k
    return Netz(np.stack([e.v[:, 0] * r, e.v[:, 1] * r, s * 0.46 * k], 1) + MITTE, e.f)


def geaest(rg, n):
    """Nest: krumme, verkohlte Äste, zu einem Ring geflochten, einzelne stehen ab."""
    st = []
    for i in range(n):
        a = rg.uniform(0, TAU)
        bogen = rg.uniform(0.45, 1.1) * rg.choice([-1, 1])
        r0, z0 = rg.uniform(0.36, 0.56), rg.uniform(0.05, 0.27)
        hoch = rg.uniform(-0.04, 0.10)
        P = []
        for t in np.linspace(0, 1, 6):
            w = a + bogen * t
            r = r0 + 0.10 * (t - 0.3) * rg.uniform(0.2, 1.4) + rg.normal() * 0.012
            P.append((np.cos(w) * r, np.sin(w) * r, z0 + hoch * t + rg.normal() * 0.012))
        d = rg.uniform(0.012, 0.024)
        st.append(rohr(P, [d, d * 0.85, d * 0.25], 6, 13))
    return summe(st)


def bau():
    rg = np.random.default_rng(11)
    richt = [
        norm(v3(np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)))
        for a, b in (
            (-1.3, 0.15),
            (-0.1, 0.30),
            (0.9, -0.10),
            (2.0, 0.25),
            (3.1, -0.15),
            (4.2, 0.45),
            (-1.9, -0.75),
            (1.0, 1.05),
            (4.0, 1.35),
            (0.3, -0.95),
        )
    ]
    w = Wesen(
        [('nest', None, (0, 0, 0), (0, 0, 0.2)), ('ei', 'nest', (0, 0, 0.16), tuple(MITTE))]
        + [(f's{i}', 'ei', tuple(MITTE + d * v3(0.34, 0.34, 0.45)), tuple(MITTE + d * v3(0.44, 0.44, 0.55))) for i, d in enumerate(richt)]
    )
    # Schale: zufällige Bruchstücke, dazwischen klafft die Glut
    e = eiform().genarbt(0.006, 9, 2)
    F = np.array([f for f in e.f])
    c = e.v[F].mean(1)
    zitter = np.stack([fraktal(c, 7.0, 3, i * 9) for i in range(3)], 1) * 0.16
    q = norm((c - MITTE) / v3(0.34, 0.34, 0.46) + zitter)
    zahl = np.argmax(q @ np.array(richt).T, 1)
    schale = glutriss('#4e4037', '#86725f', 4.2, 0.030, 0.75, 2.8, 2.6)

    def scherbe(i, d):
        m = MITTE + d * v3(0.34, 0.34, 0.45)
        aus = norm(d * v3(1, 1, 0) + (1e-3, 0, 0))
        hoehe = np.degrees(np.arcsin(d[2]))   # am Ende liegt jede Scherbe flach: Wölbung nach oben oder als offene Schale
        weit, dreh = rg.uniform(0.36, 0.62), (90 + hoehe if i % 2 else hoehe - 90) + rg.uniform(-14, 14)
        achse = np.cross(HOCH, aus)

        def fn(ruhe, v, h, phase):
            b = h.extra.get('bruch', 0.0)
            v2 = d * h.extra.get('spalt', 0.0) * 0.05
            if b <= 0:
                return np.broadcast_to(v2, v.shape)
            R = rot(achse, dreh * b)
            r = (v - m) @ R.T
            tief = -r[:, 2].min() + 0.015 + 0.10 * (weit < 0.45)
            z = m[2] * (1 - b) ** 2 + 0.35 * np.sin(np.pi * min(1, b * 1.25)) * (b < 0.8) + tief * b * b
            return r + (m + aus * weit * b) * (1, 1, 0) + (0, 0, z) - v

        return fn

    for i, d in enumerate(richt):
        s = Netz(e.v, [e.f[k] for k in np.nonzero(zahl == i)[0]])
        s = s.teil(np.isin(np.arange(len(e.v)), np.unique(F[zahl == i])))
        rand = np.array(s.randkanten())  # Bruchkanten glätten: das Gitter der Eihülle soll man nicht sehen
        for _ in range(5):
            summe_, n_ = np.zeros_like(s.v), np.zeros(len(s.v))
            for x, y in ((0, 1), (1, 0)):
                np.add.at(summe_, rand[:, x], s.v[rand[:, y]])
                np.add.at(n_, rand[:, x], 1)
            am = n_ > 0
            s.v[am] = 0.5 * s.v[am] + 0.5 * summe_[am] / n_[am][:, None]
        z = s.v.mean(0)
        s.v = z + (s.v - z) * 0.965
        w.starr(f'schale{i}', s.verdickt(0.022), f's{i}', schale, schwung=scherbe(i, d), kante=30)
    # Glut im Innern: sinkt beim Zerbrechen zu einem Häufchen zusammen

    def sinken(ruhe, v, h, phase):
        b = glattstufe(0.1, 0.9, h.extra.get('bruch', 0.0))
        ziel = np.stack([v[:, 0] * 1.05, v[:, 1] * 1.05, 0.10 + (v[:, 2] - 0.14) * 0.20], 1)
        return (ziel - v) * b

    w.starr('glut', eiform(0.935, 40, 26), 'ei', S.glut('#d02c02', '#ff8c28', 2.8, 7.0), schwung=sinken)
    # Aschenest
    asche = drehteil([(0, 0.03), (0.20, 0.13), (0.36, 0.15), (0.50, 0.13), (0.62, 0.05), (0.74, 0.0)], 44, deckel=False)
    asche = asche.genarbt(0.030, 5, 3)
    w.starr('asche', asche, 'nest', S.fels('#6d6863', '#2c2826', 0.0, 7.0, 0.2))
    w.starr('geaest', geaest(rg, 74), 'nest', S.holz('#2a211c', '#0c0907', 1.4, 0, 0.25))
    w.starr('glutholz', geaest(np.random.default_rng(5), 9), 'nest', glutriss('#1d1613', '#3a2c25', 13.0, 0.08, 1.0, 2.8, 5.0))
    w.starr(
        'funken',
        summe(
            [
                stein((r, r, r * 0.7), i, 0.7, 8).verschoben(np.cos(a) * q_, np.sin(a) * q_, 0.12 + 0.05 * (q_ < 0.5))
                for i, (a, q_, r) in enumerate(zip(rg.uniform(0, TAU, 16), rg.uniform(0.38, 0.62, 16), rg.uniform(0.012, 0.026, 16)))
            ]
        ),
        'nest',
        S.glut('#d02c02', '#ff8c28', 2.6, 14.0),
    )
    fed = []
    for i in range(6):
        a = i / 6 * TAU + 0.3
        M, o = lage((np.cos(a) * 0.44, np.sin(a) * 0.44, 0.20), (np.cos(a + 0.7), np.sin(a + 0.7), rg.uniform(0.0, 0.25)), (0, 0, 1))
        fed.append(feder(rg.uniform(0.24, 0.36), 0.070, -0.08, 0.4).matrix(M, o))
    w.starr('federn', summe(fed), 'nest', glutfeder((0, 0, 0.1), 0.48, 0.78, radial=True), kante=0)
    # Banner in Teamfarbe: über den Nestrand gelegt, dazu eine zerbrochene Lanze mit Wimpel
    tm = S.tuch(team='haupt')
    for k, (a0, a1) in enumerate(((-146, -44), (24, 104))):
        P = np.zeros((30, 10, 3))
        for i, a in enumerate(np.radians(np.linspace(a0, a1, 30))):
            for j, t in enumerate(np.linspace(0, 1, 10)):
                r, z = np.interp(t, [0, 0.25, 0.45, 1], [0.40, 0.50, 0.60, 0.72]), np.interp(
                    t, [0, 0.25, 0.45, 0.7, 1], [0.23, 0.33, 0.30, 0.16, 0.02]
                )
                r += 0.022 * np.sin(a * 13 + k) * t + 0.05 * (t > 0.8) * np.sin(a * 5)
                z += 0.012 * np.sin(a * 9 + 2 * k) * (1 - t) + 0.10 * max(0, t - 0.45) * (np.sin(a * 31) + np.sin(a * 19 + 1) + 0.6)
                P[i, j] = (np.cos(a) * r, np.sin(a) * r, max(0.012, z + 0.05 * np.sin(a * 17) * (t > 0.95)))
        w.starr(f'banner{k}', gitter(P).verdickt(-0.008), 'nest', tm)
    fuss, spitze = v3(0.40, 0.30, 0.06), v3(0.60, 0.44, 1.16)
    ri = norm(spitze - fuss)
    w.starr(
        'lanze',
        rohr([fuss, spitze], [0.017, 0.014], 8) + zylinder(spitze, spitze + ri * 0.05 + v3(0.012, 0, 0), 0.010, 0.001, 5),
        'nest',
        S.holz('#5a4028', '#20140c'),
    )
    P = np.array(
        [
            [
                fuss
                + ri * (0.68 + 0.40 * u)
                + v3(t * 0.34, 0.06 * np.sin(t * 5) + 0.02 * t, -0.10 * t * t - 0.5 * (u - 0.5) * t * 0.30 + 0.02 * np.sin(u * 9) * t)
                for t in np.linspace(0, 1, 12)
            ]
            for u in np.linspace(0, 1, 8)
        ]
    )
    w.starr(
        'wimpel',
        gitter(P).verdickt(0.006),
        'nest',
        tm,
        schwung=lambda ruhe, v, h, phase: np.stack(
            [0 * v[:, 0], 0.035 * np.clip((ruhe[:, 0] - 0.5) / 0.3, 0, 1.4) * np.sin(TAU * phase + ruhe[:, 0] * 9), 0 * v[:, 0]], 1
        ),
    )
    w.h = 1.20

    def ruht(t, wild=1.0):
        k = Haltung().dreh('ei', 'y', 1.3 * wild * np.sin(TAU * t)).dreh('ei', 'x', 0.8 * wild * np.cos(TAU * t))
        k.extra['spalt'] = 0.25 + 0.25 * np.sin(TAU * t) ** 2
        return k

    def bebt(t):
        k = Haltung().dreh('ei', 'y', 4.5 * t * np.sin(t * 15)).dreh('ei', 'x', 3.0 * t * np.cos(t * 12))
        k.extra['spalt'] = 0.25 + 0.8 * t
        return k

    def stoesst(t):
        k = Haltung().dreh('ei', 'y', 4.5 * (1 - t) * np.sin(15 + t * 17)).dreh('ei', 'x', 3.0 * (1 - t) * np.cos(12 + t * 13))
        k.extra['spalt'] = 0.25 + 1.2 * (1 - t) * (0.6 + 0.4 * np.cos(t * 9))
        return k

    def zerbricht(t):
        k = Haltung()
        k.extra['spalt'] = 1.2 * (1 - t)
        k.extra['bruch'] = np.clip(t * 1.05 - 0.05, 0, 1)
        return k

    return Einheit(
        w,
        1.20,
        {'idle': (6, ruht), 'walk': (6, lambda t: ruht(t, 2.2)), 'windup': (4, bebt), 'strike': (5, stoesst), 'die': (6, zerbricht)},
        schritt=0.5,
    )
