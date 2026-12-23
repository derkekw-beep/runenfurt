"""Grimma Blutaxt, Wolf des Nordens: Ruß über den Augen, Fell und Eisen, die Axt an der Schulter und ein Arm, der schief verheilt ist."""

from figuren.teile_feldherren import *


def gesicht(b):
    k = b.kopf
    # Kräftiger Kiefer, breite Jochbeine, einmal gebrochene Nase, gerade starke Brauen
    k.breiter([-1.0, -0.7, -0.3, 0.1, 0.6, 1.0], [1.04, 1.07, 1.04, 1.02, 1.0, 0.98])
    k.zug((0.80, -0.20, -0.55), (0.32, 0.5, 0.26), (0.045, -0.02, -0.02)).zug((0, -1.0, -0.86), (0.30, 0.36, 0.18), (0, -0.035, -0.02)).zug(
        (0.68, -0.74, -0.08), (0.25, 0.33, 0.15), (0.045, -0.06, 0.02)
    )
    k.zug((0.62, -0.68, -0.45), (0.24, 0.4, 0.22), (-0.06, 0.06, 0)).zug((0.36, -0.97, 0.25), (0.42, 0.3, 0.13), (0, -0.045, -0.035)).zug(
        (0, -1.0, 0.22), (0.18, 0.3, 0.12), (0, -0.03, -0.02)
    )
    k.zug((0, -1.06, -0.02), (0.14, 0.3, 0.15), (-0.025, -0.07, 0), False).zug((0, -1.20, -0.24), (0.22, 0.34, 0.15), (0.03, 0.02, -0.03), False).zug(
        (0.19, -1.02, -0.27), (0.13, 0.25, 0.12), (0.03, 0, 0)
    )
    k.zug((0.62, -0.92, 0.17), (0.26, 0.25, 0.11), (0, -0.03, -0.04)).zug((0.45, -0.90, -0.15), (0.24, 0.25, 0.08), (0, -0.02, -0.01))
    k.lippen().lider(0.38, 0.16, aussen=0.02)
    k.falte([(0.085, 0.38), (0.065, 0.29), (0.09, 0.18)], 1.0, 2.2, 0.4).falte([(0.24, 0.17), (0.45, 0.19), (0.66, 0.10)], 1.3, 1.8, 0.3)
    k.falte([(-0.50, 0.44), (-0.1, 0.50), (0.3, 0.46), (0.54, 0.50)], 0.5, 2.2, 0.3, False)
    k.falte([(0.22, -0.22), (0.33, -0.35), (0.42, -0.50), (0.43, -0.62)], 0.8, 2.8, 0.5, seite=-1).falte(
        [(0.27, -0.05), (0.43, -0.14), (0.62, -0.10)], 0.8, 2.0, 0.5, seite=-1
    )
    for a, l in ((0.13, 0.12), (0.04, 0.14), (-0.05, 0.10)):
        k.falte([(0.72, 0.05 + a * 0.4), (0.72 + l * 0.5, 0.03 + a * 0.8), (0.72 + l, 0.01 + a * 1.2)], 0.6, 1.4, 0.2)
    k.beulen(0.6, 7.0, 4).runzeln(lambda q: glattstufe(0.3, 0.1, q[:, 1]), 0.18)
    # Haut: vom Frost gerötet, Sommersprossen, alte Narbe durch die Lippe
    k.grundton('#b48a72', '#a4543f', '#ae8c6c', '#5a3e34', '#8d4c42', 0.85, 0.35)
    rg, q = np.random.default_rng(5), k.q
    vorn_ = np.where((q[:, 1] < -0.55) & (np.abs(q[:, 2] + 0.08) < 0.30) & (np.abs(q[:, 0]) < 0.80))[0]
    d, i = cKDTree(k.v[rg.choice(vorn_, 230)]).query(k.v)
    k.malen(glattstufe(1.0, 0.5, d / (np.random.default_rng(6).uniform(0.0008, 0.0020, 230)[i])), '#7a4a30', 0.55)
    narbe = [(0.16, -0.36), (0.20, -0.48), (0.17, -0.60), (0.24, -0.74)]
    k.falte(narbe, 1.3, 1.6, 0.9, False).malen(k.strich(narbe, [2, 4, 4, 2], rauh=0.4), '#cf9f8e', 0.7)
    k.furchen_dunkeln('#42241a', 0.5)
    # Kriegsbemalung: rußiges Band über den Augen, mit den Fingern gezogen; Ochsenblut vom Mund zum Kinn
    band = (
        np.exp(-(((q[:, 2] - 0.055 - 0.03 * np.abs(q[:, 0])) / (0.165 + 0.05 * fraktal(q, 9, 3, 3))) ** 4))
        * (q[:, 1] < 0.1)
        * glattstufe(1.10, 0.80, np.abs(q[:, 0]) + 0.12 * fraktal(q, 12, 3, 5))
    )
    k.malen(band * (0.95 + 0.35 * fraktal(q, 16, 3, 7)), '#1a1615', 0.95)
    for x, z0, z1 in ((-0.62, -0.02, -0.42), (-0.76, -0.04, -0.36), (-0.48, -0.05, -0.46)):
        k.malen(k.strich([(x, z0), (x * 1.01, (z0 + z1) / 2), (x * 0.96, z1)], [9, 8, 4], rauh=0.6, saat=int(-x * 90)), '#1a1615', 0.85)
    for x, w in ((0, 9), (0.155, 7), (-0.155, 7)):
        k.malen(k.strich([(x, -0.63), (x * 1.05, -0.78), (x * 1.0, -1.02)], [w, w, w * 0.6], rauh=0.5, saat=int(x * 50) + 9), '#6a1f17', 0.90)
    k.blick('#8fa6ae', '#cdc2b6', (-6, 1), 0.35)


def haar(b):
    k = b.kopf
    kupfer = haarstoff('#7c5236', '#b88e62', '#35200f')
    wand = b.hindernis(('pelz', 'schuppen'))
    # straff nach hinten gestrichen, an den Schläfen zu Zöpfen geflochten
    kopfhaar(
        b,
        'haar',
        kupfer,
        15000,
        lambda q: haupthaar(q, 0.62, 0.08),
        lambda q: 0.10 + 0.16 * glattstufe(-0.6, 0.7, q[:, 1]),
        lambda q: np.stack([q[:, 0] * 0.10, 1 + 0 * q[:, 0], 0.12 - 0.60 * glattstufe(-0.2, 0.8, q[:, 1]) + 0.15 * glattstufe(0.5, 1.0, q[:, 2])], 1),
        stehen=0.10,
        hindernis=b.hindernis(('pelz',)),
        schritte=14,
        schwer=0.55,
        krause=0.05,
        wellen=1.3,
        bueschel=420,
        zu=0.6,
    )
    kopfhaar(
        b,
        'flaum',
        kupfer,
        90,
        lambda q: haupthaar(q, 0.60, 0.05) * glattstufe(-0.35, -0.55, q[:, 1]),
        0.09,
        lambda q: np.stack([q[:, 0] * 0.8, -0.25 + 0 * q[:, 0], 0.3 - q[:, 2] * 0.6], 1),
        stehen=0.6,
        saat=4,
        schritte=12,
        schwer=1.0,
        krause=0.5,
    )
    brauen(b, haarstoff('#6e3f24', '#9a6640', '#2c140a'), 520, 0.0095, 0.215, wild=0.12, dick=0.00024)
    bein = S.knochen('#c2ae86', '#7a6040')
    for g in (1, -1):
        for i, (z, y, x1, y1, z1, r) in enumerate(((0.0, -0.06, 0.125, -0.245, 1.225, 0.0195),)):
            a = k.ort(g * 1.02, y, z)
            e = b.lage(v3(g * x1, y1, z1 + (0.075 if g > 0 else 0))[None], b.fig.w_starr(1, 'brust'))[0]
            P = kurve([a, k.ort(g * 1.17, y - 0.12, z - 0.55), a * 0.35 + e * 0.65 + v3(g * 0.012, -0.050, 0.05), e], 30)
            P = P + wand.hinaus(P, r * 1.25, 0.08)
            flechtzopf(b, f'zopf{g}{i}', P, kupfer, r, 7, 2800, spitz=0.7, saat=i + g + 1, quaste=0.04, lose=0.10)
            p, d = P[25], norm(P[26] - P[25])
            b.dazu(
                f'perle{g}{i}',
                drehteil([(1.0, -1.2), (1.18, -0.9), (1.05, 0), (1.18, 0.9), (1.0, 1.2)], 18, deckel=False)
                .verdickt(0.2)
                .skaliert(r * 0.92)
                .matrix(ausrichten((0, 0, 1), d), p),
                bein,
            )


def schiefer_arm(b):
    """Der linke Unterarm ist auf halber Länge geknickt verheilt: Ellbogen und Hand bleiben, die Mitte steht heraus, dort sitzt der Wulst."""
    a, e = b.fig.G['uarm.L']
    A, E = (b.fig.punkt('uarm.L', x) for x in (a, e))
    laengs = norm(E - A)
    heraus = norm(v3(0, -0.35, 1) - laengs * (laengs @ v3(0, -0.35, 1)))

    def nach(v, w, p):
        t = (v - a) @ (e - a) / np.sum((e - a) ** 2)
        knick = np.clip(1 - np.abs(2 * t - 1), 0, 1) ** 0.85 * glattstufe(0.35, 0.8, w[:, IX['uarm.L']])
        quer = p - A - np.outer((p - A) @ laengs, laengs)
        return p + heraus * (knick * 0.036)[:, None] + norm(quer) * (np.exp(-(((t - 0.5) / 0.10) ** 2)) * w[:, IX['uarm.L']] * 0.008)[:, None]

    b.nach = nach


def szene():
    h = Haltung().rumpf(2, dreh=14).kopf(0, dreh=-6, neig=-3)
    h.greif('R', (-0.10, -0.46, -0.42), (0.09, 0.20, 1), pol=(1, 0.3, -0.6)).mitgreifen('L', 0.165, pol=(1, -0.05, -0.55)).faust('R').faust('L')
    b = Bueste(
        'frau',
        h,
        masse={
            'kopf': (1.10, 1.12, 1.08),
            'hals': (0.85, 1.28),
            'schluessel': (1.22, 1.35),
            'brust': (1.0, 1.08, 1.10),
            'oarm': (1.0, 1.45),
            'uarm': (1.0, 1.40),
            'hand': 1.20,
        },
    )
    gesicht(b)
    schiefer_arm(b)
    b.posieren(hautstoff(rauh=0.50), hautstoff(rauh=0.6), gebraucht('#a88470', '#944c3c', '#43302a', 5))
    fig, leder, eisen_ = b.fig, altleder('#4a3222', '#1c100a', '#7d5e40'), S.eisen(farbe='#868a8e', dunkel='#44474b', rost=0.7, rauh=0.42)
    hemd(fig, S.tuch('#4a3a30', '#221812', dreck=0.6), 0.016, 1.92, 0.45, 0.010)
    v = fig.koerper.v
    rumpf = fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R', 'huefte') > 0.5
    fig.teil('koller', fig.huelle(rumpf & (v[:, 2] < fig.G['hals'][0][2] - 0.02) & (v[:, 2] > fig.z(0.5)), 0.026, 0.006, 18), leder, fein=1)
    sch = lamellen(b, (0.150, 0.165, 0.165, 0.160, 0.165, 0.17), 1.41, 1.06, 8, 11, 0.012, ('koller',), 3)
    fig.teil('schuppen', sch, eisen_, kante=30)
    fig.teil('gurt', aufgelegt(b, (0.21, 0.21), 1.075, 0.985, 0.024, ('koller',), falten=0, dicke=0.008), altleder('#3a2517', '#150c06'), fein=1)
    schienen(fig, leder, ('uarm',), 0.020, 0.10, 0.90, 'R')
    # Linker Unterarm: Wickel und Eisenspangen über dem alten Bruch
    a, e = fig.G['uarm.L']
    schienen(fig, S.tuch('#9c8d74', '#5a4a38', dreck=0.8), ('uarm',), 0.019, 0.06, 0.96, 'L')
    A = norm(e - a)
    for i, w in enumerate((15, 95, 175, 275)):
        r_ = rot(A, w) @ norm(np.cross(A, v3(0, 1, 0)))
        P = np.array([a + (e - a) * t + r_ * 0.054 * (1.12 - 0.30 * t) for t in np.linspace(0.12, 0.90, 14)])
        n = rohr(P, 0.0052, 6, None, 1.9)
        n.w = fig.w_starr(len(n.v), 'uarm.L')
        fig.teil(f'spange{i}', n, eisen_)
    for t in (0.18, 0.38, 0.64, 0.84):
        n = ring(0.056 * (1.13 - 0.30 * t), 0.0060, 30, 8, 2.1).matrix(ausrichten((0, 0, 1), A), a + (e - a) * t)
        n.w = fig.w_starr(len(n.v), 'uarm.L')
        fig.teil(f'schnuerung{t}', n, leder)
    # Bartaxt
    schneide_ = kurve(
        [(0.098, -0.105), (0.126, -0.185), (0.158, -0.215), (0.196, -0.150), (0.214, -0.060), (0.214, 0.030), (0.196, 0.105), (0.168, 0.152)], 60
    )
    schneide_[4:-4, 0] -= 0.005 * np.clip(fraktal(np.c_[schneide_, schneide_[:, 0] * 0] * 60, 1.0, 2, 4)[4:-4], 0, 1)  # Scharten
    blatt = np.vstack(
        [
            [(-0.03, -0.045)],
            kurve([(0.04, -0.046), (0.075, -0.062), (0.098, -0.105)], 12)[:-1],
            schneide_,
            kurve([(0.168, 0.152), (0.12, 0.085), (0.075, 0.056), (0.04, 0.046)], 14)[1:],
            [(-0.03, 0.045)],
        ]
    )
    z1 = 0.455
    klinge_ = umriss(blatt, 0.030, 0.004)
    klinge_.v[:, 1] *= np.clip(1.05 - klinge_.v[:, 0] / 0.215, 0.06, 1)
    schneide = S.eisen(farbe='#a4a8ac', dunkel='#4c4e52', rost=0.55, rauh=0.32)
    axt_ = [
        ('axt', klinge_.verschoben(0, 0, z1), schneide),
        (
            'auge',
            zylinder((0, 0, z1 - 0.07), (0, 0, z1 + 0.07), 0.029, 0.027, 16, 0.005) + kasten(0.05, 0.045, 0.075, 0.010).verschoben(-0.036, 0, z1),
            schneide,
        ),
        ('stiel', R.stiel(-0.42, z1 + 0.10, 0.0185, 0.008, 14), S.holz('#5b4029', '#20130a')),
        ('wickel', R.wickel(-0.12, 0.11, 0.0205, 16), leder),
    ]
    gib(fig, 'R', axt_, 1.0, dreh=258)
    b.von_figur()
    # Bärenfell über den Schultern
    pfad = [(0.150, -0.170, 1.31), (0.185, -0.150, 1.41), (0.205, -0.06, 1.515), (0.150, 0.075, 1.575), (0, 0.125, 1.585)]
    pfad = pfad + [(-x, y, z) for x, y, z in pfad[-2::-1]]
    kr = kragenrohr(b, 'pelz', pfad, (0.062, 0.032), S.fell('#2e241c', '#5a4a3a', '#0e0a07'))
    c = fig.punkt('brust', fig.G['hals'][0])
    pelz_auf(
        b,
        'pelzhaar',
        kr.v,
        kr.f,
        haarstoff('#3f3127', '#8f7a64', '#120c08'),
        17000,
        0.058,
        lambda p: norm((p - c) * (1, 1, 0)) * 0.8 + (0, 0, -0.7),
        0.6,
        0.00044,
        bueschel=800,
        zu=0.7,
        krause=0.28,
        schwer=0.4,
    )
    haar(b)
    aeste, staemme = tannen([(-1.5, 4.2, 4.2), (-0.7, 5.6, 5.0), (0.35, 4.6, 4.4), (1.25, 3.8, 3.9), (1.9, 5.8, 5.2), (-2.4, 5.8, 5.0)], 2)
    extra = [(aeste, S.haar('#26302c', '#8fa0a6')), (staemme, S.holz('#2c2622')), (flocken(300, 4), S.glatt('#e6ecf0', 0.8))]
    return dict(
        gruppe=[b],
        stimmung='frost',
        hoehe=0.83,
        mitte=1.43,
        seite=-0.02,
        brenn=95,
        kulisse=False,
        extra=extra,
        schein=(0.6, 0.30, 0.55),
        dunst=1.0,
        umgebung=0.22,
        licht=[
            ((-1.3, -1.6, 2.5), (0, 0, 1.55), 0.55, 72, '#f2ead8'),
            ((1.6, 1.1, 2.2), (0, 0, 1.5), 0.5, 46, '#9cc4e4'),
            ((0.8, -2.4, 1.3), (0, 0, 1.5), 1.2, 13, '#d8c8bc'),
            ((1.3, -1.3, 1.5), (0.2, -0.2, 1.15), 0.4, 18, '#c8d2d8'),
        ],
    )
