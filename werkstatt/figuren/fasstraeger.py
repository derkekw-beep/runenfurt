"""Riesenskelett: Gebein eines Hünen, krumm wie ein Affe, eine Mörserbombe am Eisenring in der Linken, die Rechte schlägt zu. Speere stecken in den Rippen, gesprengte Fesseln, ein erbeutetes Banner als Schurz."""
from kit import *
from figuren.teile_d import *


def riesenbombe(r=.36):
    """Gusseiserne Mörserbombe mit Naht, Nieten und Traghenkel. Der Henkel liegt im Ursprung, die Kugel hängt darunter (−z)."""
    eisen, band = S.schwarzstahl(rauh=.68, rost=1.), S.eisen('#7c7873', '#3c3632', rost=1.5, rauh=.55)
    m = v3(0, 0, -r * 1.42)
    kug = kugel(r, 36, 22).genarbt(r * .030, 7, 3).verschoben(*m)
    reif = ring(r * 1.005, r * .055, 48, 8, 1.7).gedreht('x', 90).verschoben(*m) + ring(r * 1.005, r * .055, 48, 8, 1.7).verschoben(*m)
    a = np.linspace(0, TAU, 14, endpoint=False)
    niet = sum((kugel(r * .045, 8, 6, m + v3(np.cos(w), 0, np.sin(w)) * r * 1.06) + kugel(r * .045, 8, 6, m + v3(np.cos(w), np.sin(w), 0) * r * 1.06) for w in a), LEER())
    q = np.radians(np.linspace(-30, 210, 18))
    henkel = rohr(np.stack([np.cos(q) * r * .34, 0 * q, np.sin(q) * r * .34 - r * .30], 1), r * .075, 8)
    s = m + norm(v3(0, -.75, .66)) * r
    d = norm(s - m)
    stutzen = zylinder(s - d * .04, s + d * r * .20, r * .20, r * .17, 16, .006)
    lunte = rohr([s + d * r * .15, s + d * r * .40, s + d * r * .55 + v3(.03, 0, .05), s + d * r * .62 + v3(.05, -.02, .14)], .020, 7, 14)
    return [('kugel', kug, eisen), ('reifen', reif + niet + stutzen, band), ('henkel', henkel, band), ('lunte', lunte, S.tuch('#8a7452', '#4a3820')),
            ('funke', flamme(.052, 1).verschoben(*(s + d * r * .62 + v3(.05, -.02, .19))), FUNKE())]


def wegrollen(fig, r):
    """Beim Tod gleitet die Bombe aus der Hand und bleibt neben dem Toten liegen (h.extra['fall'])."""
    def fn(ruhe, v, h, phase):
        f = h.extra.get('fall', 0.)
        c, M = fig.griff('L')
        z = (c + M @ v3(0, 0, -r * 1.42))[2]
        return np.tile(v3(.45 * f, .15 * f, (r + .02 - z) * f ** .7), (len(v), 1))
    return fn


def huefttuch(fig, hoehe, tuch_, eisen):
    """Der Bund des Schurzes: verdrehtes Tuch, tief auf den Hüften, darüber eine schwere Kette, deren Ende herabhängt."""
    f = fig.h / 1.5
    A = np.linspace(0, TAU, 72, endpoint=False)
    z = np.full(72, fig.z(hoehe)) - .022 * f * np.cos(A - .5) + .012 * f * np.sin(A * 3)
    r = umfang(fig, z, A) + .016 * f
    r = np.convolve(np.r_[r[-6:], r, r[:6]], np.ones(9) / 9, 'same')[6:-6]
    P = np.stack([np.sin(A) * r, -np.cos(A) * r, z], 1)
    aus = np.stack([np.sin(A), -np.cos(A), 0 * A], 1)
    d = .030 * f * (1 + .16 * np.sin(A * 9) + .10 * np.sin(A * 17 + 1))
    W = np.linspace(0, TAU, 14, endpoint=False)
    n = gitter(np.array([[p + (e * np.cos(w) + v3(0, 0, 1.25) * np.sin(w)) * dd * (1 + .20 * np.cos(3 * w + 6 * a)) for w in W] for p, e, dd, a in zip(P, aus, d, A)]), True, True)
    n.f = [q[::-1] for q in n.f] if (n.normalen() * (n.v - np.repeat(P, 14, 0))).sum() < 0 else n.f
    fig.starr('bund', n, 'huefte', tuch_)
    K = kurve(np.vstack([P + aus * (d[:, None] + .008 * f) - (0, 0, .012 * f), (P + aus * (d[:, None] + .008 * f))[:1] - (0, 0, .012 * f)]), 57)
    K = np.vstack([K, K[-1] + np.array([(.012, -.012, -.05), (.016, -.018, -.10), (.018, -.02, -.15), (.018, -.02, -.20), (.018, -.02, -.25)]) * f])
    k = sum((ring(.026 * f, .0085 * f, 12, 6).skaliert(1.35, 1, 1).gedreht('x', 90 * (i % 2) + 20).matrix(ausrichten((1, 0, 0), b - a), (a + b) / 2) for i, (a, b) in enumerate(zip(K, K[1:]))), LEER())
    fig.starr('huefkette', k, 'huefte', eisen)


def fessel(fig, q, st, glieder=5):
    """Eisenschelle am Handgelenk mit ein paar Gliedern der gerissenen Kette."""
    a, b = fig.G['uarm.' + q]
    e, c = norm(b - a), a + (b - a) * .80
    n = ring(.088, .024, 26, 8, 1.9).matrix(ausrichten((0, 0, 1), e), c)
    fig.starr('schelle', n, 'uarm.' + q, st)
    p = c + v3(.10 if q == 'L' else -.10, 0, 0)
    k = sum((ring(.034, .010, 12, 6).skaliert(.75, 1, 1.35).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(0, 0, -.058 * i) for i in range(glieder)), LEER())
    fig.starr('kette', k.matrix(ausrichten((0, 0, -1), e), p), 'uarm.' + q, st)


def bau():
    fig = gerippe(2.55, S.knochen('#bda67c', '#5c452a', '#20160d', s=.7), kopf=(1.12, 1.10), kiefer=(1.45, 1.28, 1.35), hals=(.75, 2.3), brust=(.98, 1.55, 1.50), schluessel=(1.42, 2.1),
                  oarm=(1.16, 2.3), uarm=(1.18, 2.5), hand=2.15, bauch=(.86, 2.3), huefte=(.95, 1.45), oschenkel=(.74, 2.2), uschenkel=(.74, 2.4), fuss=1.95)
    f = fig.h / 1.5
    rost, team = S.eisen('#8f8a84', '#4a4038', rost=1.5, rauh=.5), S.tuch(team='haupt')
    augen(fig, S.glut('#ff5a14', '#ffc060', 7.), .0115, tief=.64)

    # Erbeutetes Banner: Schurz vorn und hinten, schräge Schärpe über der Brust
    fig.teil('schurz', fig.rock(.50, .17, weite=.05, falten=5, tiefe=.024, zipfel=.10, bogen=(-46, 46), nu=34, nv=20, ab=.018), team, schwung=wehen(.03))
    fig.teil('schurz_h', fig.rock(.50, .18, weite=.06, falten=6, tiefe=.024, zipfel=.12, bogen=(122, 238), nu=40, nv=20, ab=.018), team, schwung=wehen(.03))
    huefttuch(fig, .505, team, rost)
    fig.teil('schaerpe', riemen(fig, .83, 1, .54, .15, .030, .014, 60), team)
    schulterplatte(fig, rost, .150, 2, 'R', stachel=3, hoch=.03)
    for q in 'LR':
        fessel(fig, q, rost)

    # Abgebrochene Speere und Pfeile im Brustkorb
    o = fig.G['brust'][0]
    holz_ = S.holz('#6b5236')
    for (x, y, z), r, l, d in (((.16, .10, .34), (.45, .75, .70), .62, .020), ((-.10, .16, .22), (-.35, .9, .35), .44, .017), ((.20, -.05, .16), (.9, -.35, .30), .30, .012), ((-.02, .18, .42), (.05, .8, .9), .36, .012)):
        fig.starr('speer', pfeilschaft(o + v3(x, y, z) * f * .62, r, l, d), 'brust', holz_)

    gib(fig, 'L', [(*t, dict(schwung=wegrollen(fig, .36))) for t in riesenbombe()], 1., dreh=90)
    ruhe = Haltung().rumpf(30, neig=-3, dreh=6).kopf(-30, dreh=-4)
    ruhe.bein('L', vor=20, knie=30, seit=15, ein=-10).bein('R', vor=4, knie=28, seit=16, ein=-14)
    ruhe.greif('L', (.42, -.34, -.62), (.1, -.35, 1), rahmen='welt', pol=(1, .5, -.2))
    ruhe.arm('R', vor=26, seit=22, beuge=34, hand=(-10, 0, 0))
    fest(ruhe, 'L')
    fest(ruhe, 'R', zu=.8)

    # Fausthieb von oben: der ganze Brustkorb wirft sich nach vorn
    aus = Haltung(ruhe).greif('R', (.42, .18, .80), (.1, .5, .9), pol=(1, .3, .1)).rumpf(-14, neig=6, dreh=-34).kopf(2, dreh=30)
    fest(aus, 'R')
    aus.bein('L', vor=30, knie=26, seit=14, ein=-10).bein('R', vor=-14, knie=34, seit=16, ein=-14)
    mitte = Haltung(aus).greif('R', (.10, -.80, .55), (.1, -.5, .9), pol=(1, .3, .1)).rumpf(18, dreh=8).kopf(-14, dreh=-6)
    zu = Haltung(ruhe).greif('R', (-.12, -.92, -.36), (.1, -.9, .3), pol=(1, .2, .2)).rumpf(52, neig=-4, dreh=30).kopf(-42, dreh=-20)
    fest(zu, 'R')
    zu.bein('L', vor=44, knie=52, seit=14, ein=-10).bein('R', vor=-24, knie=28, seit=16, ein=-14)
    zu.greif('L', (.62, -.05, -.42), (.1, -.35, 1), rahmen='welt', pol=(1, .5, -.2))
    zurueck = misch(zu, aus, .25)
    zurueck.greif('R', (.05, -.70, -.40), (.1, -.7, .6), pol=(1, .2, .2))
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.20, mitte), (.40, zu), (.62, zu), (1, zurueck))
    gang = A.gehen(ruhe, 24, 40, arme=30, vorlage=4, dreh=14, wiegen=9, seit=15, beuge=20, rahmen=.10)
    return Einheit(fig, 3.1, satz(ruhe, gang, schlag, hinfallen(fig, ruhe, 'knie'), atmen=2.), schritt=.42, ppu=64)
