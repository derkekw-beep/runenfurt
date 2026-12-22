"""Inquisitor Malachar, das Brandmal: kahler Schädel mit eingebranntem Zeichen, steifer schwarzer Kragen, weißes Ordenskleid, das Eisen noch heiß."""

from figuren.teile_feldherren import *


def zeichen(r=1.0):
    """Zeichen des Ordens, als Linien in (x, z): das wachende Auge, offener Ring mit Raute, darunter der Nagel. (Kein Kreuz im Ring: belastetes Zeichen.)"""
    w = np.radians(np.linspace(-150, 150, 40))
    return [np.stack([np.sin(w), np.cos(w)], 1) * r, np.array([(0, 0.46), (0.40, 0), (0, -0.46), (-0.40, 0), (0, 0.46)]) * r, np.array([(0, -0.46), (0, -1.45)]) * r]


def gesicht(b):
    k = b.kopf
    # Asketisch: hohe Stirn, hohle Wangen und Schläfen, Hakennase, Lippen wie ein Schnitt
    k.breiter([-1.0, -0.75, -0.4, 0, 0.5, 1.0], [0.90, 0.92, 0.92, 1.0, 0.98, 0.94])
    k.zug((0, -0.35, 1.0), (0.8, 0.9, 0.5), (0, 0, 0.07)).zug((0.86, -0.52, 0.34), (0.20, 0.36, 0.26), (-0.07, 0, 0)).zug(
        (0.62, -0.68, -0.42), (0.27, 0.42, 0.28), (-0.15, 0.15, 0)
    )
    k.zug((0.70, -0.72, -0.07), (0.24, 0.32, 0.14), (0.05, -0.08, 0.03)).zug((0, -1.06, 0.02), (0.15, 0.3, 0.16), (0, -0.13, 0)).zug(
        (0, -1.20, -0.24), (0.18, 0.34, 0.14), (0, -0.06, -0.09)
    ).zug((0.18, -1.0, -0.27), (0.12, 0.25, 0.12), (-0.02, 0, 0.02))
    k.zug((0.34, -0.98, 0.25), (0.44, 0.30, 0.13), (0, -0.085, -0.045)).zug((0.12, -1.0, 0.23), (0.14, 0.3, 0.10), (0, -0.03, -0.04)).zug(
        (0.40, -0.88, 0.09), (0.30, 0.25, 0.10), (0, 0.045, 0.0)
    )
    k.lippen(1.2, 0.8).zug((0.40, -0.98, -0.56), (0.12, 0.3, 0.10), (0, 0, -0.035)).zug((0, -1.0, -0.88), (0.28, 0.36, 0.16), (0, -0.08, -0.04)).zug(
        (0.80, -0.15, -0.56), (0.28, 0.45, 0.22), (0.05, 0, 0)
    )
    k.zug((0.14, -1.0, 0.22), (0.20, 0.3, 0.13), (0, -0.03, -0.06)).zug((0.66, -0.90, 0.24), (0.20, 0.3, 0.12), (0, 0, 0.035)).lider(
        0.56, 0.22, aussen=-0.03
    )
    k.falte([(0.085, 0.38), (0.06, 0.28), (0.085, 0.17)], 1.6, 2.0, 0.5)
    k.falte([(0.23, -0.22), (0.33, -0.35), (0.41, -0.52), (0.41, -0.70)], 1.9, 2.6, 0.5, seite=-1).falte(
        [(0.60, -0.24), (0.63, -0.42), (0.55, -0.62)], 1.0, 3.4, 0.2
    )
    k.falte([(0.26, -0.05), (0.42, -0.15), (0.62, -0.10)], 1.1, 1.9, 0.5, seite=-1).falte([(0.24, 0.17), (0.45, 0.19), (0.66, 0.10)], 1.5, 1.8, 0.3)
    for a, l in ((0.13, 0.11), (0.03, 0.13), (-0.06, 0.10)):
        k.falte([(0.72, 0.05 + a * 0.4), (0.72 + l * 0.5, 0.03 + a * 0.8), (0.72 + l, 0.01 + a * 1.2)], 0.6, 1.4, 0.2)
    k.beulen(0.5, 6.0, 4).runzeln(lambda q: glattstufe(0.3, 0.1, q[:, 1]) * glattstufe(0.4, 0.2, q[:, 2]), 0.2)
    k.grundton('#b39b88', '#91604f', '#ab9a80', '#54443e', '#7c5148', 0.40, 0.60, stoppeln=0.30)
    q = k.q
    k.malen(glattstufe(0.32, 0.5, q[:, 2] - 0.12 * np.abs(q[:, 0])) * glattstufe(-0.75, -0.4, q[:, 1]), '#6a6460', 0.28)  # Schatten geschorenen Haars
    adern = glattstufe(0.04, 0, np.abs(fraktal(q, 3.4, 3, 12))) * k.fleck((0.88, -0.45, 0.45), (0.25, 0.5, 0.4))
    k.malen(adern, '#66686c', 0.4)
    # Das Mal: Narbengewebe, tief eingebrannt, mit glänzendem Wulst
    for l in zeichen(0.15):
        P = [(x * 1.6, z + 0.57) for x, z in l]
        k.malen(k.strich(P, 13), '#a8705e', 0.55)
        k.falte(P, 1.5, 2.3, 1.0, False, 0.05).malen(k.strich(P, 5.2), '#5c2a20', 0.85)
    k.furchen_dunkeln('#3c241c', 0.5)
    k.blick('#7c7a60', '#c4b9ac', (0, 4), 0.3, pupille=0.32)


def szene():
    h = Haltung().rumpf(-2, dreh=8).kopf(8, dreh=-8)
    h.greif('R', (0.02, -0.62, -0.36), (0.05, -0.02, 1), pol=(1, 0.2, -0.7)).greif(
        'L', (-0.36, -0.50, -0.56), (-0.55, -0.1, 0.8), pol=(1, 0.2, -0.8)
    ).faust('R').faust('L', 0.55, 0.3)
    b = Bueste(
        'mann',
        h,
        masse={
            'kopf': (1.12, 1.02, 1.04),
            'hals': (1.0, 0.96),
            'schluessel': (1.05, 1.02),
            'hand': (1.14, 1.02),
            'oarm': (1.0, 0.92),
            'uarm': (1.0, 0.92),
        },
    )
    gesicht(b)
    b.posieren(hautstoff(rauh=0.44), hautstoff(rauh=0.6), gebraucht('#a8917e', '#86584a', '#43332c', 4))
    fig, k = b.fig, b.kopf
    weiss, schwarz = S.tuch('#b9b1a0', '#6f6757', dreck=0.6), S.tuch('#232125', '#0e0d10', dreck=0.25)
    hemd(fig, weiss, 0.022, 1.60, 0.45, 0.022, 9)
    fig.teil('skapulier', aufgelegt(b, (0.085, 0.10, 0.105, 0.11), 1.46, 0.92, 0.010, ('hemd',), falten=0.004, dicke=0.004, saat=2), schwarz, fein=1)
    b.von_figur()
    for q in 'LR':  # weite Ärmel, innen weiß
        a, e = fig.G['uarm.' + q]
        n = drehteil([(0.054, -0.12), (0.062, 0.02), (0.078, 0.10), (0.104, 0.19), (0.110, 0.20)], 60, deckel=False)
        w = np.arctan2(n.v[:, 1], n.v[:, 0])
        n.v[:, :2] *= (1 + 0.09 * glattstufe(0, 0.2, n.v[:, 2]) * np.sin(w * 6 + 2 * np.sin(w * 2 + 1)))[:, None]
        n = n.verdickt(0.004).matrix(ausrichten((0, 0, 1), e - a), a)
        n.w = fig.w_starr(len(n.v), 'uarm.' + q)
        b.vom_koerper('aermel' + q, n, weiss, fein=1, kante=0)
    # Zeichen auf der Brust, Kette des Amts
    s = next(d for d in b.dinge if d.name == 'skapulier')
    hs = Hindernis(s.v[:2400], Netz(s.v, s.f).normalen()[:2400])
    linien = []
    for l in zeichen(0.046):
        l = kurve(l, 40)
        p = b.lage(np.c_[l[:, 0], np.full(40, -0.22), l[:, 1] + 1.325], fig.w_starr(40, 'brust'))
        linien.append(rohr(p + hs.hinaus(p, 0.003, 0.2), 0.0042, 6, None, 1.6))
    b.dazu('brustzeichen', summe(linien), S.tuch('#c3baa6', '#7d7462'), kante=0)
    # Steifer Kragen, hinten hoch bis über die Ohren
    w, t = np.radians(np.linspace(-148, 148, 90)), np.linspace(0, 1, 16)
    hoch = 0.055 + 0.145 * np.clip(np.cos(w * 0.56), 0, 1) ** 1.3
    r = 0.100 + 0.062 * t[None] ** 1.2 + 0.014 * np.cos(w)[:, None]
    P = np.stack(
        [np.sin(w)[:, None] * r * 1.08, np.cos(w)[:, None] * r + 0.002, 1.505 - 0.055 * (1 - np.cos(w))[:, None] * 0.9 + hoch[:, None] * t[None]], -1
    )
    P = b.lage(P.reshape(-1, 3), fig.w_starr(P[..., 0].size, 'brust')).reshape(P.shape)
    aussen = gitter(P)
    if ((aussen.v - P.mean((0, 1))) * aussen.normalen()).sum() < 0:
        aussen.f = [x[::-1] for x in aussen.f]
    b.dazu('kragen', aussen.verdickt(0.004), S.tuch('#232125', '#0e0d10', dreck=0.2), fein=1)
    b.dazu('kragenfutter', aussen.aufgeblasen(-0.0052).verdickt(0.001), S.tuch('#a89f8d', '#665e50', dreck=0.5), fein=1)
    b.dazu('kragensaum', rohr(P[:, -1], 0.0038, 8), S.eisen(farbe='#8f8a80', rost=0.4), kante=0)
    # Schwarzer Mantel über den Schultern
    p = pelerine(b, 0.125, 0.62, -128, 128, 110, 44, 0.50, 1.515)
    fest = np.zeros(p.shape[:2], bool)
    fest[:, 0] = True
    p = tuchfall(p, fest, b.hindernis(('hemd', 'aermelL', 'aermelR', 'skapulier')), schritte=120, abstand=0.006)
    b.dazu('mantel', bahn(p, 0.0035, 1, 0.0035), schwarz, kante=0)
    brauen(b, haarstoff('#4a4038', '#7a6e60', '#241d18'), 620, 0.0085, 0.185, wild=0.12, dick=0.00022)
    # Brandeisen: rußiger Stab, oben glüht das Zeichen
    griff, M = fig.griff('R')
    oben = lambda n: Netz(n.v @ M.T + griff, n.f)
    z1 = 0.37
    stab = zylinder((0, 0, -0.34), (0, 0, z1 - 0.10), 0.0085, 0.0075, 12) + zylinder((0, 0, z1 - 0.13), (0, 0, z1 - 0.09), 0.0115, 0.0115, 12, 0.003)
    b.dazu('stab', oben(stab), S.schwarzstahl(rost=0.6))
    b.dazu(
        'stabgriff',
        oben(zylinder((0, 0, -0.10), (0, 0, 0.10), 0.0145, 0.0135, 12) + R.wickel(-0.09, 0.09, 0.0145, 14)),
        altleder('#3a2516', '#150c06'),
    )
    eisen_ = summe(rohr(np.c_[l[:, 0], 0 * l[:, 0], l[:, 1] + z1], 0.0085, 8, None, 1.15) for l in (kurve(z, 50) for z in zeichen(0.062)))
    c = griff + M @ v3(0, 0, z1)
    b.dazu('eisen', eisen_.verschoben(*(c - (0, 0, z1))), S.glut('#e83a08', '#ff8a28', 2.3, 26.0), kante=0)
    funken = flocken(120, 6, (-0.75, 0.75), (0.2, 1.6), (0.95, 2.1), (0.0010, 0.0028)) + flocken(
        26, 8, (c[0] - 0.10, c[0] + 0.12), (c[1] - 0.05, c[1] + 0.1), (c[2], c[2] + 0.30), (0.0008, 0.0018)
    )
    pfaehle = summe(
        zylinder((x, y, 0.2), (x + n, y, z), 0.035, 0.028, 9).genarbt(0.006, 14)
        for x, y, z, n in ((-0.52, 1.5, 2.05, 0.03), (0.56, 1.35, 2.20, -0.04), (0.95, 2.1, 2.0, 0.05), (-0.98, 2.3, 1.95, 0.0))
    )
    return dict(
        gruppe=[b],
        stimmung='glut',
        hoehe=0.80,
        mitte=1.45,
        seite=-0.005,
        brenn=95,
        kulisse=False,
        schein=(0.60, 0.62, 0.75),
        dunst=1.1,
        umgebung=0.12,
        extra=[(funken, S.glut('#ff7a20', '#ffd890', 5.0, 60.0)), (pfaehle, S.holz('#2c2119', '#0e0906'))]
        + schwaden(c + (0, 0, 0.06), 0.5, 4, 0.04, 3, '#8a7a70', 0.06),
        licht=[
            ((-1.25, -1.6, 2.6), (0, 0, 1.55), 0.5, 66, '#f0e2cc'),
            ((1.5, 1.1, 2.0), (0, 0, 1.5), 0.5, 60, '#ff6a28'),
            (tuple(c + v3(0.02, -0.06, 0)), tuple(k.ort(-0.2, -0.9, -0.3)), 0.10, 1.7, '#ff6a20'),
            ((0.8, -2.4, 1.3), (0, 0, 1.5), 1.2, 9, '#d8b8a0'),
        ],
    )
