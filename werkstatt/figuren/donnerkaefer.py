"""Bombenballon: Hülle aus zusammengeflickten Häuten und Tuchbahnen in Teamfarbe, geflochtener Korb voller Bomben, Feuerkorb; ein Skelett kappt mit dem Hackmesser das Seil der großen Bombe."""

from figuren.teile_h import *

MUND, HALS, OBEN = 1.20, 1.36, 2.56


def radius(z):
    """Umriss der Hülle über der Höhe."""
    z = np.asarray(z, float)
    t = np.clip((z - HALS) / (OBEN - HALS), 0, 1)
    bauch = 0.19 + 0.50 * np.sin(np.pi * t**0.86) ** 0.64
    return np.where(z < HALS, 0.19 + 0.03 * (HALS - z) / 0.16, bauch * np.sqrt(np.clip((1 - t) / 0.10, 0, 1)) ** 0.5)


def huellpunkt(a, z, ab=0.0, bahnen=10):
    """Punkt auf der Hülle: zwischen den Nähten wölbt sich jede Bahn nach außen; dazu Beulen."""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    t = np.clip((z - MUND) / (OBEN - MUND), 0, 1)
    beule = np.abs(np.sin(a * bahnen / 2)) ** 0.7 * 0.055 * np.sin(np.pi * t) ** 0.5
    r = radius(z) * (1 + 0.03 * np.sin(a * 2 + 1.3) * np.sin(np.pi * t)) + beule + ab
    return np.stack([np.cos(a) * r, np.sin(a) * r, z], -1)


def schlaff(ruhe, v, h, phase):
    """Beim Absturz fällt die Hülle in sich zusammen und liegt als zerknülltes Tuch hinter dem Korb."""
    b = glattstufe(0.0, 1.0, float(np.clip(h.extra.get('schlaff', 0.0), 0, 1)))
    w = (
        0.012
        * np.sin(TAU * phase + ruhe[:, 2] * 5 + np.arctan2(ruhe[:, 1], ruhe[:, 0]) * 2)[:, None]
        * norm(ruhe * (1, 1, 0) + 1e-6)
        * np.clip((ruhe[:, 2:] - MUND) / 0.5, 0, 1)
    )
    if b <= 0:
        return w
    t = np.clip((ruhe[:, 2] - MUND) / (OBEN - MUND), 0, 1)
    a = np.arctan2(ruhe[:, 1], ruhe[:, 0])
    oben = (ruhe[:, 1] < 0) * 1.0  # Vorderseite liegt obenauf
    falten = np.abs(np.sin(a * 5 + t * 9)) * 0.10 + np.abs(fraktal(ruhe, 2.6, 3, 4)) * 0.16
    ziel = np.stack(
        [
            ruhe[:, 0] * 1.10 + 0.10 * np.sin(t * 7),
            0.30 + t * 1.15 + ruhe[:, 1] * 0.22,
            0.025 + falten * np.sin(np.pi * np.clip(t * 0.9 + 0.08, 0, 1)) * (0.35 + 0.65 * oben) + 0.02 * oben,
        ],
        1,
    )
    return (ziel - v) * b + w * (1 - b)


def taue_fallen(ruhe, v, h, phase):
    """Die Taue liegen nach dem Absturz schlaff zwischen Korb und Hülle am Boden."""
    b = glattstufe(0.5, 0.62, ruhe[:, 2])[:, None] * glattstufe(0.0, 1.0, h.extra.get('schlaff', 0.0))
    return (np.stack([ruhe[:, 0] * 0.5, ruhe[:, 2] * 0.35 - 0.35 + ruhe[:, 1] * 0.2, 0.03 + 0 * v[:, 0]], 1) - v) * b


def flechtwerk(r, z0, z1, reihen=11, staken=18):
    """Geflochtener Korb: Weidenruten schlängeln sich um senkrechte Staken."""
    st = [
        zylinder((np.cos(a) * r, np.sin(a) * r, z0), (np.cos(a) * r * 1.10, np.sin(a) * r * 1.10, z1 + 0.02), 0.011, 0.010, 6)
        for a in np.linspace(0, TAU, staken, endpoint=False)
    ]
    a = np.linspace(0, TAU, staken * 3, endpoint=False)
    for i in range(reihen):
        z = z0 + (z1 - z0) * (i + 0.5) / reihen
        k = r * (1 + 0.10 * (i + 0.5) / reihen) + 0.012 * np.cos(a * staken / 2 + np.pi * i)
        P = np.stack([np.cos(a) * k, np.sin(a) * k, np.full(len(a), z)], 1)
        d = (z1 - z0) / reihen * 0.58
        q = np.linspace(0, TAU, 6, endpoint=False)
        aus = np.stack([np.cos(a), np.sin(a), a * 0], 1)
        st.append(gitter(P[:, None] + aus[:, None] * (np.cos(q) * 0.010)[None, :, None] + HOCH * (np.sin(q) * d)[None, :, None], True, True))
    return summe(st)


def seil(a, b, r=0.010, durch=0.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return rohr([a, (a + b) / 2 - v3(0, 0, durch), b], r, 6, 8)


def ballon():
    w = Wesen(
        [('huelle', None, (0, 0, 1.95), (0, 0, 2.5)), ('korb', 'huelle', (0, 0, 1.30), (0, 0, 0.3)), ('last', 'korb', (0, 0, 0.16), (0, 0, -0.1))]
    )
    rg = np.random.default_rng(7)
    tm = S.tuch(team='haupt')
    haeute = [
        S.leder('#8a6c4a', '#4a3420', '#b89a70', 0.75),
        S.leder('#6b5038', '#33231a', '#94744e', 0.75),
        S.leder('#9a8260', '#5a4630', '#c2a67c', 0.78),
    ]
    muster = ['t', 0, 2, 't', 1, 0, 't', 2, 1, 0]
    z = np.r_[np.linspace(MUND, HALS, 4)[:-1], HALS + (OBEN - HALS) * (0.5 - 0.5 * np.cos(np.linspace(0.12, np.pi * 0.985, 24)))]
    for i, m in enumerate(muster):
        a = np.linspace(i / 10 * TAU, (i + 1) / 10 * TAU, 9)
        w.starr(f'bahn{i}', gitter(huellpunkt(a[:, None], z[None])).verdickt(0.012), 'huelle', tm if m == 't' else haeute[m], schwung=schlaff)
    # Flicken mit groben Stichen, Nahtstiche an jeder Bahn
    stiche, flicken = [], [[], [], [], []]
    for i in range(17):
        a0, z0 = rg.uniform(0, TAU), rg.uniform(1.62, 2.40)
        r = float(radius(z0))
        ba, hz = rg.uniform(0.09, 0.17) / r, rg.uniform(0.08, 0.15)
        U, V = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7), indexing='ij')
        dr = rg.uniform(-0.5, 0.5)
        ecke = 1 - 0.16 * (np.abs(U) * np.abs(V)) + rg.normal(size=U.shape) * 0.03
        A_, Z_ = a0 + (U * np.cos(dr) - V * np.sin(dr)) * ba * ecke, z0 + (U * np.sin(dr) + V * np.cos(dr)) * hz * ecke
        flicken[int(rg.integers(4))].append(gitter(huellpunkt(A_, Z_, 0.010)).verdickt(-0.007))
        for u, v in [(s, k) for k in (-1, 1) for s in np.linspace(-0.8, 0.8, 5)] + [(k, s) for k in (-1, 1) for s in np.linspace(-0.8, 0.8, 5)]:

            def ort(g):
                x, y = (u * g, v * g)
                return huellpunkt(a0 + (x * np.cos(dr) - y * np.sin(dr)) * ba, z0 + (x * np.sin(dr) + y * np.cos(dr)) * hz, 0.020)

            stiche.append(zylinder(ort(0.84), ort(1.14), 0.005, 0.005, 4))
    for m, l in zip([haeute[0], haeute[1], haeute[2], tm], flicken):
        if l:
            w.starr('flicken', summe(l), 'huelle', m, schwung=schlaff)
    for i in range(10):
        a = i / 10 * TAU
        for q in np.linspace(1.42, 2.46, 20):
            d = 0.026 / max(0.2, float(radius(q)))
            stiche.append(zylinder(huellpunkt(a - d, q, 0.014), huellpunkt(a + d, q + 0.018, 0.014), 0.005, 0.005, 4))
    w.starr('stiche', summe(stiche), 'huelle', S.tuch('#b8a684', '#5a4a34'), schwung=schlaff)
    # Netz aus Tauen, Kopfplatte, Halsring, Schädel als Galionsfigur
    tau = S.tuch('#8a7552', '#40321f')
    netz_ = [rohr(huellpunkt(np.full(20, i / 10 * TAU + 0.02), np.linspace(1.70, 2.50, 20), 0.018), 0.0105, 6) for i in range(0, 10, 2)]
    for q in (1.70, 2.24):
        a = np.linspace(0, TAU, 60, endpoint=False)
        P = huellpunkt(a, np.full(60, q), 0.018)
        w_ = np.linspace(0, TAU, 6, endpoint=False)
        aus = np.stack([np.cos(a), np.sin(a), a * 0], 1)
        netz_.append(gitter(P[:, None] + aus[:, None] * (np.cos(w_) * 0.012)[None, :, None] + HOCH * (np.sin(w_) * 0.012)[None, :, None], True, True))
    w.starr('netz', summe(netz_), 'huelle', tau, schwung=schlaff)
    w.starr(
        'kappe',
        drehteil([(0.20, 2.485), (0.19, 2.530), (0.11, 2.570), (0.03, 2.598), (0, 2.605)], 20, deckel=False).verdickt(0.012),
        'huelle',
        S.eisen(rost=1.0),
        schwung=schlaff,
    )
    w.starr('halsring', ring(0.228, 0.016, 30, 8).verschoben(0, 0, MUND + 0.01), 'huelle', S.eisen(rost=0.8), schwung=schlaff)
    # Korb mit Tauen, Feuerkorb, Bomben
    w.starr('korb', flechtwerk(0.27, 0.16, 0.47), 'korb', S.holz('#7a5c3a', '#33230f', 1.6, 0, 0.3))
    w.starr('boden', drehteil([(0.001, 0.15), (0.28, 0.15), (0.28, 0.18), (0.001, 0.18)], 24, deckel=False), 'korb', S.holz('#5a4028'))
    w.starr('rand', ring(0.305, 0.024, 36, 8).verschoben(0, 0, 0.485), 'korb', S.leder('#4a3222'))
    w.starr(
        'taue',
        summe(
            [
                seil((np.cos(a) * 0.305, np.sin(a) * 0.305, 0.49), huellpunkt(a, 1.70 if i % 2 else 1.22, 0.015), 0.0095)
                for i, a in enumerate(np.linspace(0, TAU, 10, endpoint=False))
            ]
        ),
        'korb',
        tau,
        schwung=taue_fallen,
    )
    eisen = S.eisen(rost=0.9)
    w.starr(
        'feuerkorb',
        drehteil([(0.030, 0.90), (0.080, 0.94), (0.100, 1.02)], 14, deckel=False).verdickt(0.010)
        + summe(
            [seil((np.cos(a) * 0.10, np.sin(a) * 0.10, 1.01), (np.cos(a) * 0.21, np.sin(a) * 0.21, 1.21), 0.006) for a in np.radians((30, 150, 270))]
        ),
        'korb',
        eisen,
        schwung=lambda ruhe, v, h, phase: np.broadcast_to(v3(0.35, -0.05, -0.66) * h.extra.get('schlaff', 0.0), v.shape),
    )
    fl = flammenstoss((0, 0, 0.97), (0, 0, 1), 0.34, 0.085, 2, 4)
    w.starr(
        'flamme',
        fl,
        'korb',
        feuer(staerke=3.4, skala=11.0),
        kante=0,
        schwung=lambda ruhe, v, h, phase: (v3(0, 0, 0.98) - v) * glattstufe(0.0, 0.3, h.extra.get('schlaff', 0.0))
        + 0.02 * np.sin(TAU * phase + ruhe[:, 2:] * 20) * np.clip((ruhe[:, 2:] - 1.0) / 0.3, 0, 1) * v3(1, 0.6, 0.8),
    )
    for i, a in enumerate(np.radians((-50, 10, 75, 130, 190, 245))):
        o = v3(np.cos(a) * 0.355, np.sin(a) * 0.355, 0.29 + 0.03 * (i % 2))
        for n, netz, st, *_ in R.bombe(0.088):
            if n not in ('lunte', 'funke'):
                w.starr(n, netz.gedreht('y', 14 * (-1) ** i).verschoben(*o), 'korb', st)
        w.starr(
            'schlinge',
            seil(o + v3(0, 0, 0.08), (np.cos(a) * 0.31, np.sin(a) * 0.31, 0.48), 0.007)
            + ring(0.090, 0.007, 20, 6).gedreht('x', 90).gedreht('z', np.degrees(a) + 90).verschoben(*o),
            'korb',
            tau,
        )
    w.starr('fell', schurz((0, -0.325, 0.50), 0.34, 0.20, 3, 0.35), 'korb', tm, schwung=wehen(0.02))
    w.starr('fell_h', schurz((0, 0.325, 0.50), 0.34, 0.22, 4, 0.35), 'korb', tm, schwung=wehen(0.02))

    # Die große Bombe unter dem Korb fällt, wenn das Seil gekappt ist
    def fallen(ruhe, v, h, phase):
        f = h.extra.get('gekappt', 0.0)
        return (0, 0, 0.2) - v if f > 0.97 else np.broadcast_to((0, 0, -1.1 * f), v.shape)

    for n, netz, st, *_ in R.bombe(0.155):
        w.starr('gross_' + n, (netz.gedreht('x', 180) if n == 'bombe' else netz).verschoben(0, 0, -0.045), 'last', st, schwung=fallen)
    w.starr('lastseil', seil((0, 0, 0.15), (0, 0, 0.08), 0.012), 'last', tau)
    w.h = 2.60
    return w


def lenker():
    """Skelett im Korb: Lederhaube, Halstuch in Teamfarbe, Hackmesser."""
    f = Mensch(
        'skelett',
        hoehe=0.98,
        haut=S.knochen(),
        fein=0,
        masse={
            'kopf': 1.55,
            'kiefer': 1.55,
            'hand': 1.6,
            'oarm': (1.12, 1.8),
            'uarm': (1.08, 1.8),
            'brust': (1.0, 1.2, 1.15),
            'schluessel': (1.1, 1.35),
            'hals': (0.9, 1.5),
        },
    )
    f.t_haut.netz = f.koerper.teil(f.g('uschenkel.L', 'uschenkel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R') < 0.5)  # was im Korb steckt, sieht niemand
    m, h = kopfmass(f)
    trage(
        f, 'kopf', [('augen', spiegel(kugel(0.009, 8, 6, (0.026, 0, 0))), S.glut('#ff3a0a', '#ff9040', 4.0))], ort=m + (0, -h[1] * 0.60, -h[2] * 0.02)
    )
    haube = kugel(1.10, 24, 16)
    haube = haube.teil((haube.v[:, 2] > 0.02) | ((haube.v[:, 1] > -0.15) & (haube.v[:, 2] > -0.55))).verdickt(0.06)
    trage(
        f,
        'kopf',
        [
            ('haube', haube, S.leder('#3c281b')),
            ('wulst', ring(1.10, 0.09, 26, 8).gedreht('x', 4).verschoben(0, 0, 0.06), S.fell('#5a4a3a', '#8a7860', '#241a12', 3.0)),
        ],
        m,
        h,
    )
    c = f.G['hals'][0] * 0.5 + f.G['hals'][1] * 0.5
    trage(
        f,
        'brust',
        [
            ('halstuch', ring(0.062, 0.024, 26, 9, 1.2).genarbt(0.006, 30), S.tuch(team='haupt')),
            ('zipfel', schurz((0.03, 0.060, 0.0), 0.07, 0.22, 5), S.tuch(team='haupt')),
        ],
        c - (0, 0, 0.022),
    )
    gib(f, 'R', R.hackmesser(0.42), 0.72)
    return f


def bau():
    b, l = ballon(), lenker()
    fig = Verbund((b, None, None, None), (l, b, 'korb', (0, -0.03, 0.18)))
    fig.h = 2.60
    steht = (
        Haltung()
        .rumpf(10, dreh=-10)
        .kopf(8, dreh=6)
        .bein('L', vor=8, knie=10, seit=8)
        .bein('R', vor=-6, knie=10, seit=8)
        .greif('R', (0.30, -0.62, -0.18), (0.10, -0.35, 0.9))
        .greif('L', (0.25, -0.62, -0.42), (-0.3, -0.9, 0.1))
        .faust('R')
        .faust('L', 0.8, 0.6)
    )

    def schwebt(vor, stark):
        """Pendeln: der Korb hinkt der Hülle nach."""

        def fn(t):
            f = TAU * t
            h = (
                Haltung()
                .dreh('huelle', 'x', vor * 0.5 + 1.2 * np.sin(f))
                .dreh('huelle', 'y', stark * np.sin(f))
                .dreh('korb', 'y', -stark * 2.0 * np.sin(f - 0.9))
                .dreh('korb', 'x', -vor * 1.6 + 1.6 * np.cos(f))
            )
            h.ort = v3(0, 0, 0.030 * np.sin(f))
            return Gemeinsam(
                h, Haltung(steht).dreh('brust', 'z', 9 * np.sin(f)).dreh('kopf', 'z', 12 * np.sin(f + 0.8)).dreh('kopf', 'x', 5 * np.cos(f))
            )

        return fn

    ruhe = schwebt(0, 1.6)
    hoch = Haltung(steht).greif('R', (0.35, -0.05, 0.92), (0.25, 0.45, 0.85)).rumpf(-10, dreh=-26).kopf(18, dreh=14)
    tief = Haltung(steht).greif('R', (-0.05, -0.86, -0.30), (-0.15, -0.95, -0.10)).rumpf(44, dreh=16).kopf(10, dreh=0)

    def ausholen(t):
        k = t * t * (3 - 2 * t)
        return Gemeinsam(Haltung().dreh('huelle', 'x', -2 * k).dreh('korb', 'x', 5 * k), misch(steht, hoch, k))

    def kappen(t):
        """Hieb bei 30 %, danach fällt die Bombe; der entlastete Ballon macht einen Satz nach oben. Zuletzt hängt eine neue am Haken."""
        k, z = glattstufe(0, 0.30, t), glattstufe(0.62, 1.0, t)
        h = Haltung().dreh('huelle', 'x', -2 + 4 * k - 2 * z).dreh('korb', 'x', 5 - 12 * k + 7 * z)
        h.ort = v3(0, 0, 0.12 * np.sin(np.pi * np.clip((t - 0.25) / 0.75, 0, 1)))
        h.extra['gekappt'] = np.clip((t - 0.26) / 0.5, 0, 1) ** 1.6 if t < 0.93 else 0.0
        return Gemeinsam(h, misch(misch(hoch, tief, k), steht, z))

    def stuerzt(t):
        k = t * t * (3 - 2 * t)
        h = Haltung().dreh('huelle', 'x', 4 * k).dreh('korb', 'x', -74 * k).dreh('korb', 'y', 16 * k)
        h.extra.update(schlaff=np.clip(t * 1.15 - 0.1, 0, 1), gekappt=min(1.0, t * 3))
        s = misch(steht, Haltung(steht).rumpf(46).kopf(30).arm('R', vor=130, seit=30, beuge=20).arm('L', vor=110, seit=50, beuge=20), k)
        s.ik = {} if t > 0.3 else s.ik
        g = Gemeinsam(h, s)
        P = [v for T, v in zip(fig.teile, fig.punkte(g)) if T.schwung is None]
        h.ort = v3(0, 0, -min(v[:, 2].min() for v in P) * k)
        return g

    return Einheit(
        fig, 2.60, {'idle': (6, ruhe), 'walk': (8, schwebt(5, 2.2)), 'windup': (4, ausholen), 'strike': (6, kappen), 'die': (6, stuerzt)}, flug=0.55
    )
