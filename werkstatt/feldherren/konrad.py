"""Marschall Konrad: vierzig Jahre Krieg. Eisgrauer Bart, Narbe durch die Braue, zerbeulter Harnisch, Wolfspelz, die Hand am Schwertknauf."""

from figuren.teile_feldherren import *


def gesicht(b):
    k = b.kopf
    # Schädel: kantig, hohe Jochbeine, eingefallene Wangen, schwere Brauen, einmal gebrochene Nase
    k.zug((0.30, -1.0, 0.27), (0.42, 0.30, 0.15), (0, -0.085, -0.05)).zug((0.13, -1.0, 0.24), (0.14, 0.3, 0.12), (-0.01, -0.04, -0.03))
    k.zug((0.72, -0.70, -0.06), (0.24, 0.34, 0.16), (0.07, -0.07, 0.03)).zug((0.62, -0.66, -0.42), (0.26, 0.4, 0.24), (-0.10, 0.10, 0))
    k.zug((0.84, -0.12, -0.58), (0.30, 0.45, 0.26), (0.09, 0, -0.03)).zug((0, -0.98, -0.86), (0.36, 0.35, 0.20), (0, -0.07, -0.05))
    k.zug((0, -1.06, -0.02), (0.16, 0.30, 0.16), (0.03, -0.10, 0.02), False).zug((0, -1.18, -0.26), (0.24, 0.34, 0.16), (-0.03, -0.06, -0.06), False)
    k.zug((0.20, -1.02, -0.27), (0.13, 0.25, 0.12), (0.04, 0, 0.01)).zug((0, -1.08, -0.55), (0.42, 0.30, 0.10), (0, 0.05, 0))
    k.zug((0.46, -0.90, -0.16), (0.24, 0.25, 0.09), (0, -0.035, -0.02))  # Tränensäcke
    k.zug((0.60, -0.92, 0.17), (0.24, 0.25, 0.11), (0.0, -0.04, -0.045))  # Schlupflider
    k.lider(0.20, 0.10, aussen=0.12)
    # Falten eines Mannes, der vierzig Jahre in Wind und Rauch gestanden hat
    k.falte([(0.10, 0.42), (0.075, 0.30), (0.10, 0.14)], 1.9, 2.6, 0.5).falte([(-0.03, 0.38), (-0.02, 0.29), (-0.03, 0.20)], 0.8, 1.8, 0.3, False)
    k.falte([(-0.60, 0.38), (-0.30, 0.47), (0.02, 0.43), (0.34, 0.50), (0.66, 0.37)], 0.8, 2.6, 0.35, False)
    k.falte([(-0.44, 0.60), (-0.10, 0.58), (0.22, 0.63), (0.58, 0.54)], 0.6, 2.4, 0.3, False)
    k.falte([(0.23, -0.22), (0.34, -0.34), (0.45, -0.50), (0.46, -0.64)], 2.2, 3.2, 0.7, seite=-1)
    k.falte([(0.26, -0.05), (0.42, -0.15), (0.62, -0.10)], 1.1, 2.0, 0.7, seite=-1).falte(
        [(0.29, -0.13), (0.47, -0.26), (0.66, -0.21)], 0.7, 2.6, 0.3
    )
    for a, l in ((0.17, 0.10), (0.09, 0.15), (0.0, 0.13), (-0.09, 0.09)):
        k.falte([(0.71, 0.05 + a * 0.35), (0.71 + l * 0.5, 0.04 + a * 0.8), (0.71 + l, 0.02 + a * 1.2)], 0.8, 1.5, 0.3)
    k.falte([(0.24, 0.17), (0.45, 0.19), (0.66, 0.10)], 1.4, 1.8, 0.4)  # Lidfalte
    k.falte([(0.62, -0.22), (0.67, -0.40), (0.62, -0.58)], 0.9, 4.0, 0.2)
    k.beulen(0.8, 7.0).runzeln(lambda q: glattstufe(0.3, 0.1, q[:, 1]) * glattstufe(-0.7, -0.4, q[:, 2]), 0.30)
    # Haut: wettergegerbt, blass unter den Augen
    k.grundton('#a98672', '#8f5546', '#a89070', '#50403a', '#7d4a40', 0.60, 0.40)
    k.malen(glattstufe(0.18, 0.5, fraktal(k.q, 11, 3, 2)) * glattstufe(0.2, 0.6, k.q[:, 2]), '#6b4430', 0.35)
    k.furchen_dunkeln('#38201a', 0.6)
    narbe = [(-0.33, 0.55), (-0.40, 0.36), (-0.47, 0.20), (-0.56, -0.08), (-0.59, -0.30)]
    k.falte(narbe, 1.1, 1.8, 0.9, False).malen(k.strich(narbe, [2, 4.5, 4, 6, 2], rauh=0.5), '#cda693', 0.7).malen(
        k.strich(narbe, 1.5), '#7a3f36', 0.7
    )
    k.blick('#7b95a0', '#c4b8a8', (-10, 0), 0.4)


def haar(b):
    grau = haarstoff('#77746c', '#c4c0b4', '#2e2b28')
    wand = b.hindernis(('kragen_blech', 'kuerass'))
    kopfhaar(
        b,
        'haar',
        grau,
        9000,
        lambda q: haupthaar(q, 0.70, 0.26),
        lambda q: 0.020 + 0.022 * glattstufe(-0.3, 0.9, q[:, 1]),
        lambda q: np.stack([q[:, 0] * 0.3, 0.9 + 0 * q[:, 0], -0.25 + 0.2 * q[:, 2]], 1),
        stehen=0.55,
        hindernis=wand,
        schritte=7,
        schwer=0.35,
        krause=0.25,
        bueschel=700,
        zu=0.5,
    )
    unten = lambda q: np.stack([q[:, 0] * 0.35, -0.35 * glattstufe(-0.2, -0.9, q[:, 1]) - 0.05, -1 + 0 * q[:, 0]], 1)
    kopfhaar(
        b,
        'bart',
        haarstoff('#8a877e', '#d2cec2', '#3a3632'),
        12000,
        lambda q: bartwuchs(q),
        lambda q: 0.026 + 0.085 * glattstufe(0.0, -0.95, q[:, 1]) * glattstufe(-0.25, -0.75, q[:, 2]),
        unten,
        stehen=0.45,
        saat=2,
        hindernis=wand,
        schritte=14,
        schwer=0.6,
        krause=0.16,
        wellen=1.1,
        bueschel=420,
        zu=0.72,
    )
    kopfhaar(
        b,
        'schnauz',
        haarstoff('#6f6a60', '#b9b2a2', '#2e2a26'),
        2600,
        schnauzbart,
        lambda q: 0.030 + 0.028 * np.abs(q[:, 0]),
        lambda q: np.stack([q[:, 0] * 2.6 + 0.25 * np.sign(q[:, 0]), 0 * q[:, 0] - 0.30, -0.75 + 0 * q[:, 0]], 1),
        stehen=0.45,
        saat=3,
        hindernis=wand,
        schritte=10,
        schwer=0.8,
        krause=0.10,
        bueschel=160,
        zu=0.6,
    )
    brauen(b, haarstoff('#7a766c', '#bdb8aa', '#34302c'), 900, 0.016, 0.22, wild=0.4)


def szene():
    h = Haltung().rumpf(2, dreh=14).kopf(-3, dreh=0, neig=2)
    h.greif('R', (-0.30, -0.60, -0.56), (0.05, 0.10, 1), pol=(1, 0.4, -0.3)).arm('L', vor=4, seit=14, beuge=20).faust('R')
    b = Bueste(
        'mann',
        h,
        masse={
            'kopf': (1.08, 1.07, 1.05),
            'hals': (0.80, 1.22),
            'schluessel': (1.12, 1.15),
            'brust': (1.0, 1.14, 1.12),
            'hand': 1.12,
            'oarm': (0.98, 1.2),
            'uarm': (0.98, 1.15),
        },
    )
    gesicht(b)
    b.posieren(hautstoff())
    fig, stahl, rand = b.fig, S.eisen(farbe='#8d9196', dunkel='#4a4d52', rost=0.5, rauh=0.36), S.eisen(farbe='#7d7466', dunkel='#3a342c', rost=0.5)
    # Harnisch
    hemd(fig, S.kette(), 0.014, 1.95, 0.50, 0.0)
    kuerass(fig, stahl, 0.032, 0.016, 0.0)
    schienen(fig, stahl, ('uarm',), 0.022, 0.06, 0.84)
    buckel(fig, stahl, 'ellbogen', 0.058)
    handschuh(fig, S.leder('#3a291c', '#170e08'), 0.20, 0.010)
    stulpen(fig, stahl, 0.044, 0.070, 0.13, 'R')
    gib(fig, 'R', [(n, z.gedreht('x', 180), st) for n, z, st in R.schwert(0.95, 0.062, 0.25, 0.21, zier=rand, gr=S.leder('#2c1c12'), knauf=0.031)])
    b.von_figur()
    for d in b.dinge:
        if d.name == 'kuerass':
            verbeult(d, zahl=26, tief=0.005, weit=0.02, saat=4)
        if d.name.startswith('handschuh'):
            d.fein = 1
    for q in 'LR':
        schulterstueck(b, q, stahl, rand, saat=2)
    m = fig.G['hals'][0]
    profil = [(0.158, -0.060), (0.146, -0.030), (0.108, -0.004), (0.098, 0.022), (0.102, 0.062), (0.110, 0.074)]
    ring_ = drehteil(profil, 48, deckel=False).verdickt(0.004).skaliert(1, 1.12, 1).verschoben(m[0], m[1] - 0.010, m[2])
    b.vom_koerper('kragen_blech', Netz(ring_.v, ring_.f, fig.w_starr(len(ring_.v), 'brust')), stahl)
    # Mantel mit Wolfspelz
    pfad = [(0.115, -0.205, 1.25), (0.160, -0.185, 1.38), (0.190, -0.09, 1.525), (0.150, 0.06, 1.585), (0, 0.125, 1.590)]
    pfad = pfad + [(-x, y, z) for x, y, z in pfad[-2::-1]]
    kr = kragenrohr(b, 'pelz', pfad, (0.056, 0.030), S.fell('#3b352e', '#6a6054', '#14100c'))
    c = b.fig.punkt('brust', m)
    fall = lambda p: norm((p - c) * (1, 1, 0)) * 0.75 + (0, 0, -0.8)
    pelz_auf(
        b,
        'pelzhaar',
        kr.v,
        kr.f,
        haarstoff('#4c453c', '#a1978a', '#17130f'),
        15000,
        0.050,
        fall,
        0.55,
        0.00042,
        bueschel=900,
        zu=0.65,
        krause=0.2,
        schwer=0.4,
    )
    p = pelerine(b, 0.13, 0.62, -118, 118, 90, 40, 0.55, 1.56)
    fest = np.zeros(p.shape[:2], bool)
    fest[:, 0] = True
    p = tuchfall(p, fest, b.hindernis([d.name for d in b.dinge if d.name.startswith(('schulter', 'kuerass', 'hemd', 'schiene'))]), schritte=90)
    b.dazu('mantel', bahn(p, 0.003, 1), S.tuch('#2a3440', '#12161c', dreck=0.5), kante=0)
    haar(b)
    # Schließe: zwei Bronzescheiben, dazwischen eine Kette
    an = Hindernis(kr.v, Netz(kr.v, kr.f).normalen())
    ort = [an.v[an.baum.query(b.lage(v3(x, -0.26, 1.365)[None] * b.f, fig.w_starr(1, 'brust'))[0])[1]] + v3(0, -0.034, 0) for x in (0.15, -0.15)]
    scheibe = drehteil([(0, 0.012), (0.010, 0.011), (0.013, 0.006), (0.024, 0.007), (0.029, 0.003), (0.030, -0.004)], 28).gedreht('x', 90)
    bronze = S.bronze(farbe='#a07a48', rost=0.3)
    b.dazu('schliesse', summe([scheibe.gedreht('z', w).verschoben(*o) for o, w in zip(ort, (20, -20))]), bronze)
    tief = (ort[0] + ort[1]) / 2 + v3(0, -0.02, -0.050)
    b.dazu('schliessenkette', gliederkette([ort[0], tief, ort[1]], 0.024, 0.0030), bronze)
    # Hinter ihm die Fahnen, die er nie verloren hat
    holz, spitze = S.holz('#4a3828'), S.eisen(rost=0.6)
    extra = []
    for g, y, neig, tuch in ((-1, 1.15, 0.20, S.tuch('#2f4560', '#141d2a', dreck=0.4)), (1, 1.45, 0.26, S.tuch('#6a2a22', '#2a100c', dreck=0.5))):
        fuss, oben = v3(g * 0.16, y, 0.9), v3(g * (0.16 + neig * 0.75), y, 2.15)
        an = lambda t: fuss + (oben - fuss) * t
        extra += [
            (stange(fuss, oben, 0.016), holz),
            (fahne(an(0.52), an(0.96), 0.62, g, g + 2), tuch),
            (klinge(0.16, 0.045, 0.012, 0.8, 8, verjuengung=1.0).matrix(ausrichten((0, 0, 1), oben - fuss), oben), spitze),
        ]
    return dict(
        gruppe=[b],
        stimmung='burg',
        hoehe=0.77,
        mitte=1.462,
        seite=0.012,
        brenn=95,
        kulisse=False,
        extra=extra,
        dunst=1.1,
        umgebung=0.22,
        licht=[
            ((-1.3, -1.6, 2.6), (0, 0, 1.55), 0.55, 75, '#ffe0b8'),
            ((1.6, 1.1, 2.2), (0, 0, 1.5), 0.5, 34, '#8fb4d8'),
            ((0.8, -2.4, 1.35), (0, 0, 1.5), 1.2, 15, '#ffd0a0'),
            ((-0.9, 0.3, 2.6), (0.1, 1.3, 1.6), 0.5, 14, '#c8d4e4'),
        ],
    )
