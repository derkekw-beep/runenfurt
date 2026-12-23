"""Mutter Ysolde, die Totenrufende: hagere Frau in Witwentracht, blasse Augen, Räucherlampe und ein Schädel, den sie selbst gewaschen hat."""

from figuren.teile_e import schaedel
from figuren.teile_feldherren import *


def gesicht(b):
    k = b.kopf
    # Schmal, hohlwangig, scharfe Jochbeine, lange gerade Nase, dünne Lippen
    k.breiter([-1.0, -0.75, -0.4, -0.05, 0.5, 1.0], [0.84, 0.86, 0.90, 1.0, 0.97, 0.97])
    k.zug((0.62, -0.68, -0.44), (0.27, 0.42, 0.26), (-0.17, 0.17, 0)).zug((0.68, -0.72, -0.07), (0.24, 0.32, 0.13), (0.05, -0.08, 0.03))
    k.zug((0, -1.06, -0.02), (0.15, 0.3, 0.2), (0, -0.09, 0)).zug((0, -1.22, -0.25), (0.17, 0.34, 0.13), (0, -0.06, -0.07)).zug(
        (0.18, -1.0, -0.28), (0.12, 0.25, 0.12), (-0.03, 0, 0.01)
    )
    k.zug((0.42, -0.93, 0.24), (0.38, 0.28, 0.12), (0, -0.05, -0.015)).zug((0.40, -0.88, 0.10), (0.30, 0.25, 0.10), (0, 0.05, 0.01))
    k.zug((0, -1.10, -0.55), (0.44, 0.30, 0.13), (0, 0.07, 0)).zug((0, -1.02, -0.85), (0.26, 0.34, 0.16), (0, -0.05, -0.03)).zug(
        (0.36, -0.95, -0.72), (0.18, 0.3, 0.16), (0, 0.05, 0)
    )
    k.zug((0.45, -0.88, -0.13), (0.24, 0.24, 0.08), (0, 0.025, -0.01)).zug((0.62, -0.92, 0.16), (0.24, 0.25, 0.10), (0, -0.02, -0.04))
    k.zug((0, -1.10, -0.635), (0.40, 0.30, 0.07), (0, 0.075, 0.012)).zug((0.37, -0.98, -0.56), (0.13, 0.3, 0.10), (0, 0.02, -0.055)).lippen(
        1.0, 0.8
    ).lider(0.60, 0.14, aussen=0.14)
    k.falte([(0.06, 0.36), (0.05, 0.28), (0.06, 0.18)], 0.9, 1.8, 0.3)
    for z, x, x1, t in ((0.44, -0.50, 0.55, 0.45), (0.55, -0.52, 0.44, 0.5)):
        k.falte([(x, z - 0.05), (x * 0.4, z + 0.02), (x1 * 0.4, z), (x1, z - 0.04)], t, 2.0, 0.3, False)
    k.falte([(0.21, -0.24), (0.31, -0.36), (0.39, -0.52), (0.40, -0.66)], 1.6, 2.6, 0.6, seite=-1).falte(
        [(0.40, -0.56), (0.44, -0.66), (0.43, -0.78)], 0.9, 2.2, 0.4
    )
    k.falte([(0.26, -0.06), (0.42, -0.17), (0.62, -0.12)], 1.2, 2.0, 0.5, seite=-1).falte(
        [(0.30, -0.13), (0.46, -0.27), (0.66, -0.22)], 0.5, 2.4, 0.3
    )
    k.falte([(0.24, 0.17), (0.45, 0.20), (0.68, 0.10)], 1.6, 2.0, 0.3)
    for a, l in ((0.12, 0.12), (0.03, 0.14), (-0.06, 0.11)):
        k.falte([(0.71, 0.05 + a * 0.4), (0.71 + l * 0.5, 0.03 + a * 0.8), (0.71 + l, 0.01 + a * 1.2)], 0.5, 1.3, 0.2)
    for x in (0.05, 0.14, 0.23):
        k.falte([(x, -0.42), (x * 1.05, -0.49)], 0.6, 1.3, 0.2, spitz=0.45)  # Fältchen über der Oberlippe
    k.beulen(0.5, 6.0, 4).runzeln(lambda q: glattstufe(0.3, 0.1, q[:, 1]), 0.30)
    k.grundton('#b0a294', '#94705f', '#a89c86', '#584c50', '#86685f', 0.45, 0.75)
    adern = glattstufe(0.045, 0, np.abs(fraktal(k.q, 3.6, 3, 9))) * np.maximum(
        k.fleck((0.85, -0.5, 0.45), (0.3, 0.5, 0.4)), k.fleck((0.7, -0.7, -0.5), (0.3, 0.4, 0.3))
    )
    k.malen(adern, '#667078', 0.35).malen(k.strich([(0.28, 0.11), (0.46, 0.155), (0.66, 0.07)], 2.2, True), '#3a2a2a', 0.6)
    k.furchen_dunkeln('#44302c', 0.5)
    k.blick('#aebcc0', '#a59b90', (7, 3), 0.6, pupille=0.34, schein=0.10, rand='#39444a')


def tracht(b):
    """Gebende und plissierter Kinnschleier aus Leinen, darüber der schwarze Witwenschleier."""
    k, fig = b.kopf, b.fig
    leinen = S.tuch('#b3aa98', '#6e6556', dreck=0.5)
    oval = lambda q: (q[:, 0] / 0.86) ** 2 + ((q[:, 2] + 0.04) / np.where(q[:, 2] > -0.04, 0.60, 0.78)) ** 2
    haube_ = kopfhuelle(b, lambda q: ((oval(q) > 1.0) | (q[:, 1] > -0.2)) & (q[:, 1] < 0.55) & (q[:, 2] > -0.80), 0.006, 24)
    b.dazu('haube', haube_, leinen, kante=0)
    w = np.linspace(0, TAU, 90)
    rand = [(np.sin(a) * 0.87, -0.04 + np.cos(a) * (0.61 if np.cos(a) > 0 else 0.79)) for a in w]
    R_ = np.array([k.p[np.where(k.q0[:, 1] < 0.2)[0]][i] for i in cKDTree(k.q0[k.q0[:, 1] < 0.2][:, [0, 2]]).query(rand)[1]])
    R_ = R_ + norm(R_ - k.ort(0, 0, 0)) * 0.006
    b.dazu('haubensaum', rohr(R_, 0.0030, 7), leinen, kante=0)
    # Kinnschleier: vom Kiefer in Falten auf die Brust
    nu, nv = 220, 34
    u, t = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
    oben = np.array(
        [
            k.ort(*p)
            for p in kurve(
                [
                    (-1.03, 0.10, 0.10),
                    (-1.0, -0.12, -0.26),
                    (-0.74, -0.62, -0.60),
                    (-0.36, -1.02, -0.83),
                    (0, -1.14, -0.88),
                    (0.36, -1.02, -0.83),
                    (0.74, -0.62, -0.60),
                    (1.0, -0.12, -0.26),
                    (1.03, 0.10, 0.10),
                ],
                nu,
            )
        ]
    )
    unten = b.lage(
        kurve(
            [
                (-0.140, 0.0, 1.475),
                (-0.148, -0.075, 1.41),
                (-0.125, -0.150, 1.315),
                (0, -0.190, 1.265),
                (0.125, -0.150, 1.315),
                (0.148, -0.075, 1.41),
                (0.140, 0.0, 1.475),
            ],
            nu,
        )
        * b.f,
        fig.w_starr(nu, 'brust'),
    )
    P = oben[:, None] * (1 - t)[None, :, None] + unten[:, None] * t[None, :, None]
    mitte = b.lage(fig.G['hals'][0][None], fig.w_starr(1, 'brust'))[0]
    aus = norm((P - mitte) * (1, 1, 0))
    falten = np.abs(((u * 26) % 2) - 1)[:, None] * 2 - 1
    P = P + aus * ((-0.030 * np.sin(np.pi * t) + falten * 0.0046 * glattstufe(0, 0.25, t))[..., None] + 0.004)
    P = b.hindernis(('hemd',)).hinaus(P.reshape(-1, 3), 0.006, 0.06).reshape(P.shape) + P
    b.dazu('kinnschleier', bahn(P, 0.002, 0), leinen, kante=0)
    # Schleier: gerundeter Rand um das Gesicht, fällt über Schultern und Rücken
    rand = kurve(
        [
            k.ort(-2.0, -1.55, -2.65),
            k.ort(-1.75, -1.0, -1.85),
            k.ort(-1.28, -0.42, -0.95),
            k.ort(-1.20, -0.40, -0.2),
            k.ort(-1.02, -0.52, 0.50),
            k.ort(-0.55, -0.72, 0.98),
            k.ort(0, -0.78, 1.13),
            k.ort(0.55, -0.72, 0.98),
            k.ort(1.02, -0.52, 0.50),
            k.ort(1.20, -0.40, -0.2),
            k.ort(1.28, -0.42, -0.95),
            k.ort(1.75, -1.0, -1.85),
            k.ort(2.0, -1.55, -2.65),
        ],
        90,
    )
    t = np.linspace(0, 1, 44)
    x = rand[:, None] + t[None, :, None] * np.array([0, 0.62, 0]) + t[None, :, None] * (rand - rand.mean(0))[:, None] * np.array([0.55, 0, 0.02])
    x[..., 2] += 0.05 * np.sin(np.pi * np.clip(t * 2, 0, 1))[None]
    fest = np.zeros(x.shape[:2], bool)
    fest[:, 0] = True
    x = tuchfall(x, fest, b.hindernis(('hemd', 'haube', 'aermelL', 'aermelR', 'kinnschleier')), schritte=130, abstand=0.006)
    b.dazu('schleier', bahn(x, 0.0025, 1, 0.0028), S.tuch('#1d1b1e', '#0c0b0d', dreck=0.2, rauh=0.8), kante=0)


def rauchlampe(b, griff):
    """Räuchergefäß an drei Ketten, durchbrochener Deckel, darin Glut. griff: Ort der haltenden Hand."""
    c = griff + v3(0, -0.012, -0.215)
    bronze = S.bronze(farbe='#8d7146', dunkel='#3a2c1a', rost=0.35)
    schale = drehteil(
        [(0, -0.060), (0.022, -0.058), (0.018, -0.046), (0.030, -0.038), (0.050, -0.018), (0.056, 0.002), (0.059, 0.006), (0.056, 0.010)],
        36,
        deckel=False,
    ).verdickt(0.003)
    deckel = drehteil(
        [(0.056, 0.012), (0.058, 0.016), (0.050, 0.034), (0.034, 0.056), (0.018, 0.070), (0.010, 0.084), (0.014, 0.090), (0.004, 0.100), (0, 0.102)],
        48,
        deckel=False,
    ).verdickt(0.0025)
    w = np.arctan2(deckel.v[:, 1], deckel.v[:, 0])
    loch = (np.cos(w * 8) > 0.35) & (deckel.v[:, 2] > 0.021) & (deckel.v[:, 2] < 0.050)
    b.dazu('lampe', (schale + deckel.teil(~loch)).verschoben(*c), bronze)
    b.dazu('lampenglut', kugel((0.040, 0.040, 0.030), 18, 12, c + (0, 0, 0.014)), S.glut('#e8641a', '#ffb050', 1.6, 40.0))
    ketten = [
        gliederkette(
            [
                c + v3(np.cos(a) * 0.056, np.sin(a) * 0.056, 0.010),
                griff * 0.4 + c * 0.6 + v3(np.cos(a) * 0.030, np.sin(a) * 0.030, 0.02),
                griff + v3(0, 0, -0.006),
            ],
            0.015,
            0.0014,
        )
        for a in (-0.6, 1.5, 3.6)
    ]
    b.dazu('lampenketten', summe(ketten) + gliederkette([c + (0, 0, 0.100), griff], 0.013, 0.0012), bronze, kante=0)
    return c


def szene():
    h = Haltung().rumpf(3, dreh=-10).kopf(7, dreh=4, neig=4)
    h.greif('R', (-0.30, -0.52, -0.42), (1, 0.10, 0.25), pol=(1, 0.5, -0.8)).greif(
        'L', (0.10, -0.62, -0.02), (-0.75, 0.1, 0.5), pol=(1, 0.3, -1)
    ).faust('R', 0.28, 0.2).faust('L', 0.85, 0.7)
    b = Bueste(
        'frau',
        h,
        masse={
            'kopf': (1.12, 1.08, 1.06),
            'hals': (1.0, 0.92),
            'schluessel': (1.0, 0.92),
            'oarm': (1.0, 0.82),
            'uarm': (1.0, 0.82),
            'hand': (1.14, 0.98),
        },
    )
    gesicht(b)
    b.posieren(hautstoff(rauh=0.56), hautstoff(rauh=0.6), gebraucht('#a59888', '#8a6a5e', '#4a4444', 3))
    fig = b.fig
    schwarz = S.tuch('#2a272b', '#121013', dreck=0.3)
    hemd(fig, schwarz, 0.020, 1.3, 0.45, 0.012)
    b.von_figur()
    for q in 'LR':  # weite, schwere Ärmel
        a, e = fig.G['uarm.' + q]
        n = drehteil([(0.052, -0.10), (0.058, 0.02), (0.072, 0.10), (0.100, 0.20), (0.108, 0.215)], 60, deckel=False)
        w = np.arctan2(n.v[:, 1], n.v[:, 0])
        n.v[:, :2] *= (1 + 0.10 * glattstufe(0, 0.2, n.v[:, 2]) * np.sin(w * 7 + 2 * np.sin(w * 2)))[:, None]
        n = n.verdickt(0.004).matrix(ausrichten((0, 0, 1), e - a), a)
        n.w = fig.w_starr(len(n.v), 'uarm.' + q)
        b.vom_koerper('aermel' + q, n, schwarz, fein=1, kante=0)
    tracht(b)
    kopfhaar(
        b,
        'straehnen',
        haarstoff('#8d8a86', '#c9c6c0', '#4a4648'),
        90,
        lambda q: np.exp(-(((q[:, 0] - 0.78) / 0.05) ** 2) - ((q[:, 2] - 0.30) / 0.06) ** 2) * (q[:, 1] < -0.2),
        0.21,
        lambda q: np.tile((0.10, -0.55, -1.0), (len(q), 1)),
        stehen=0.25,
        hindernis=b.hindernis(('haube', 'kinnschleier')),
        schritte=18,
        schwer=1.2,
        krause=0.06,
        bueschel=4,
        zu=0.6,
        dick=0.0003,
    )
    # Schädel in der Rechten
    c, M = fig.griff('R')
    oben, kiefer = schaedel()
    lage = lambda n: n.skaliert(0.185).gedreht('x', 8).gedreht('y', 6).gedreht('z', -16).verschoben(*(c + v3(0.015, -0.045, 0.115)))
    knochen = S.knochen('#c2b28e', '#7d6a48')
    b.dazu('schaedel', lage(oben) + lage(kiefer), knochen)
    griff, _ = fig.griff('L')
    c = rauchlampe(b, griff)
    # Gruft: Quader und ein Bord voller Schädel
    rg, reihe = np.random.default_rng(3), []
    k = schaedel()[0]
    for z in (1.29, 1.71):
        for x in np.arange(-0.72, 0.8, 0.165):
            reihe.append(
                k.skaliert(0.17)
                .gedreht('y', rg.normal() * 7)
                .gedreht('z', rg.normal() * 22)
                .verschoben(x + rg.normal() * 0.015, 1.05 + rg.normal() * 0.03, z + rg.normal() * 0.006)
            )
    wand = [
        (summe(reihe), S.knochen('#9a8c6c', '#55462c')),
        (mauer(1.45, (-1.0, 1.0), (0.6, 2.4), 0.22, 6), S.fels('#5e5c58', '#34332f', 0.0, 1.2, 0.2)),
        (summe(kasten(2.2, 0.42, 0.05, 0.008).verschoben(0, 1.12, z) for z in (1.165, 1.585, 2.0)), S.fels('#6a675f', '#3a3833', 0.1, 1.5, 0.2)),
    ]
    return dict(
        gruppe=[b],
        stimmung='gruft',
        hoehe=0.78,
        mitte=1.455,
        brenn=95,
        kulisse=False,
        extra=wand + schwaden(c + (0, 0, 0.10), 0.62, 5, 0.06, 2),
        dunst=2.2,
        umgebung=0.13,
        licht=[
            ((-1.2, -1.7, 2.5), (0, 0, 1.55), 0.55, 62, '#dfe6ea'),
            ((1.5, 1.0, 2.2), (0, 0, 1.5), 0.5, 26, '#7fb0c8'),
            (tuple(c + v3(-0.02, -0.10, 0.10)), tuple(b.kopf.ort(0, -0.6, -0.3)), 0.10, 1.1, '#ff9a48'),
            ((0.8, -2.4, 1.3), (0, 0, 1.5), 1.2, 9, '#d8c0a8'),
            ((-1.2, 0.1, 2.6), (0.2, 1.2, 1.5), 0.6, 14, '#9fc0cc'),
        ],
    )
