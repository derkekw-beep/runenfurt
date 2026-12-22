"""Gemeinsames der Untoten (Gruppe D): Gerippe mit Spielmaßen, Augenglimmen, Panzerhemd über den Rippen, Dinge zwischen zwei Händen, Bomben."""
from kit import *

LEER = lambda: Netz(np.zeros((0, 3)), [])
FUNKE = lambda: S.glut('#ff5a10', '#ffc050', 2.8, 22.)      # brennende Lunte: hell, aber nicht weiß ausgebrannt


def flamme(r, saat=0):
    """Züngelnde Flamme mit ein paar stiebenden Funken, Fuß im Ursprung, Radius r."""
    n = drehteil([(0, -.5), (.62, -.25), (.80, .15), (.66, .65), (.40, 1.20), (.20, 1.75), (0, 2.30)], 14, deckel=False)
    n = n.aufgeblasen(.22 * fraktal(n.v, 1.6, 3, saat))
    n.v[:, 0] += .22 * np.sin(n.v[:, 2] * 2.2 + saat) * np.clip(n.v[:, 2], 0, 2)
    rg = np.random.default_rng(saat + 3)
    f = sum((stein(d, i, 0, 6).verschoben(*p) for i, (d, p) in enumerate(zip(rg.uniform(.08, .17, 7), np.c_[rg.normal(0, 1.0, 7), rg.normal(0, 1.0, 7), rg.uniform(-.2, 3.0, 7)]))), LEER())
    return (n + f).skaliert(r)
MASSE = {'kopf': 1.42, 'kiefer': 1.42, 'hand': 1.5, 'oarm': (1.08, 1.7), 'uarm': (1.05, 1.75), 'oschenkel': (.92, 1.6), 'uschenkel': (.92, 1.7), 'fuss': 1.4,
         'brust': (1.0, 1.22, 1.15), 'schluessel': (1.12, 1.35), 'huefte': (1., 1.15), 'bauch': (.95, 1.5), 'hals': (.9, 1.5)}


def gerippe(hoehe, knochen, weg=(), **masse):
    """Skelett mit kräftigen Knochen. masse überschreibt MASSE; weg: Knochen, die unter Kleidung liegen und entfallen."""
    fig = Mensch('skelett', hoehe=hoehe, haut=None, masse={**MASSE, **masse})
    finger_richten(fig)
    k = fig.koerper
    if weg:
        k = k.teil(fig.g(*weg) < .5)
    fig.teil('haut', k, knochen)
    return fig


def finger_richten(fig):
    """Setzt jedes Fingerglied genau zwischen seine beiden Gelenke; sonst fallen die äußeren Finger des Skeletts auseinander, sobald sich die Faust schließt."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v, k = fig.koerper.v, fig.koerper
    e = np.array([(t[i], t[(i + 1) % len(t)]) for t in k.f for i in range(len(t))])
    nr = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), False)[1]
    for q in ('.L', '.R'):
        H = fig.Q0['hand' + q]
        for g in ('fingA', 'fingB', 'fingC'):
            m = k.w[:, IX[g + q]] > .5
            a, b = (H @ x for x in fig.G[g + q])
            for n in np.unique(nr[m]):
                i = np.where(m & (nr == n))[0]
                x = v[i] @ H.T
                if len(i) < 5:      # lose Einzelpunkte ohne Fläche
                    v[i] = fig.G[g + q][0]
                    continue
                t = (x[:, 2].max() - x[:, 2]) / np.ptp(x[:, 2])
                oben, unten = x[t < .25].mean(0), x[t > .75].mean(0)
                achse = oben + (unten - oben) * ((t - .12) / .76)[:, None]
                ziel = a + (b - a) * t[:, None]
                d = ziel - achse
                d[:, 1] = 0
                d[:, 2] = ziel[:, 2] - x[:, 2]
                v[i] = (x + d) @ H


def fest(h, *seiten, zu=1.):
    """Knochenfaust um einen Stiel: Finger zu, Daumen quer davor."""
    for q in seiten:
        g = 1 if q == 'L' else -1
        h.faust(q, zu)
        h.setz('daumA.' + q).dreh('daumA.' + q, 'y', g * 20).dreh('daumA.' + q, 'z', -g * 46 * zu)
        h.setz('daumB.' + q).dreh('daumB.' + q, 'z', -g * 48 * zu)
    return h


def hinfallen(fig, h, art, mit=(), waffe=''):
    """Wie bewegung.fallen, aber der Tote liegt am Ende wirklich auf dem Boden und streckt die Füße. mit: Namen weiterer Teile, die nicht im Boden versinken dürfen, waffe: Hände, deren Waffe sich flach neben den Toten legt."""
    fn = A.fallen(h, art)

    def g(t):
        k = fn(t)
        for q in 'LR':
            k.dreh('fuss.' + q, 'x', (62 if art in ('vorn', 'knie') else 25) * k.extra['fall'])
        for q in waffe:
            k.dreh('hand.' + q, 'x', -80 * k.extra['fall'])
        z = min(v[:, 2].min() for T, v in zip(fig.teile, fig.punkte(k)) if T.name in ('haut', *mit))
        k.ort = k.ort - v3(0, 0, z * 1.8 / fig.h)
        return k
    return g


def augen(fig, stoff, r=.010, seiten=(1, -1), tief=.58, hoch=-.02):
    """Glimmen tief in den Augenhöhlen (r in Metern bei einem Skelett von 1,5 m und Kopfmaß 1.42)."""
    m, h = kopfmass(fig)
    f = h[2] / .162
    for g in seiten:
        fig.starr('augen', kugel(r * f, 8, 6, m + (g * .040 * f, -h[1] * tief, h[2] * hoch)), 'kopf', stoff)


def rumpfgewicht(fig, v):
    """Gewichte allein nach der Höhe: Hüfte, Bauch, Brust."""
    w = np.zeros((len(v), len(NAMEN)), np.float32)
    a, b = fig.G['bauch'][0][2], fig.G['brust'][0][2]
    br = glattstufe((a + b) / 2, b + .04 * fig.h, v[:, 2])
    hu = 1 - glattstufe(a - .02 * fig.h, (a + b) / 2, v[:, 2])
    w[:, IX['brust']], w[:, IX['huefte']] = br, hu
    w[:, IX['bauch']] = np.clip(1 - br - hu, 0, 1)
    return w / w.sum(1, keepdims=True)


def umfang(fig, z, A, hoch=.035, breit=16):
    """Größter Abstand des Rumpfs von der Körpermitte je Höhe z und Winkel A (gleich lange Felder; 0 = vorn, 90° = links)."""
    v = fig.koerper.v[fig.g('huefte', 'bauch', 'brust') > .5]
    a, r = np.degrees(np.arctan2(v[:, 0], -v[:, 1])), np.hypot(v[:, 0], v[:, 1])
    aus = np.zeros(len(A))
    for i, (zz, w) in enumerate(zip(z, np.degrees(A))):
        m = (np.abs(v[:, 2] - zz) < hoch * fig.h / 1.7) & (np.abs((a - w + 180) % 360 - 180) < breit)
        aus[i] = r[m].max() if m.any() else np.nan
    aus[np.isnan(aus)] = np.nanmin(aus)
    return aus


def rippenhemd(fig, oben=.80, unten=.52, ab=.02, zug=.55, zipfel=.0, loecher=0., saat=0, nu=72, nv=26, dicke=.008, bogen=(0, 360), glatt=3):
    """Ärmelloser Panzer oder Kettenhemd, das dem Brustkorb folgt. zug: wie weit es sich an den Schultern zum Hals schließt, loecher: Anteil der Fläche, der fehlt."""
    f = fig.h / 1.7
    voll = bogen == (0, 360)
    A = np.radians(np.linspace(*bogen, nu, endpoint=not voll))
    rg = np.random.default_rng(saat)
    P = np.zeros((nu, nv, 3))
    T = np.linspace(0, 1, nv)
    R = np.array([umfang(fig, np.full(nu, fig.z(oben + (unten - oben) * t)), A) for t in T]) + ab * f
    R = np.maximum(R, np.max(R, 0) * .74)
    mitte = R.mean()
    for j, t in enumerate(T):
        r = R[j] * (1 - zug * (1 - glattstufe(0, .22, t)) ** 1.5)
        z = fig.z(oben + (unten - oben) * t) + zipfel * f * t ** 8 * (np.sin(A * 21 + saat) * .4 + rg.uniform(-.6, .4, nu))
        P[:, j] = np.stack([np.sin(A) * r, -np.cos(A) * r, np.broadcast_to(z, nu)], 1)
    n = gitter(P, voll)
    n.f = [q[::-1] for q in n.f]
    n = n.geglaettet(glatt)
    if loecher:
        q = fraktal(n.v, 7.5 / mitte * .16, 3, saat)
        n = n.teil(q < np.quantile(q, 1 - loecher))
    n = Netz(n.v, n.f, rumpfgewicht(fig, n.v))
    return n.verdickt(dicke * f)


def riemen(fig, von, ueber, nach, breite=.05, ab=.02, dicke=.008, n=40):
    """Gurt schräg um den Brustkorb: vorn von der Schulter zur Hüfte und hinten zurück. von/nach: Höhenanteil, ueber: +1 von links oben nach rechts unten."""
    f = fig.h / 1.7
    A = np.linspace(0, TAU, n, endpoint=False)
    z = (von + nach) / 2 + (von - nach) / 2 * np.sin(A) * ueber
    R = umfang(fig, z * fig.h, A) + ab * f
    R = np.convolve(np.r_[R[-4:], R, R[:4]], np.ones(5) / 5, 'same')[4:-4]
    P = np.array([[(np.sin(a) * (r + d), -np.cos(a) * (r + d), fig.z(zz) + b) for d, b in ((0, -breite * f / 2), (dicke * f, -breite * f * .42), (dicke * f, breite * f * .42), (0, breite * f / 2))] for a, zz, r in zip(A, z, R)])
    k = gitter(P, True, True)
    k.f = [q[::-1] for q in k.f]
    k.w = rumpfgewicht(fig, k.v)
    return k


def entleert(marke='leer'):
    """Schwung-Funktion: der Teil verschwindet (geworfen), sobald h.extra[marke] > .5 ist."""
    return lambda ruhe, v, h, phase: (v.mean(0) - v) if h.extra.get(marke, 0) > .5 else 0 * v


def hinlegen(fig, q, ort, M, relativ=True):
    """Schwung-Funktion für ein Ding in der Faust q: beim Tod (h.extra['fall']) gleitet es aus der Hand und liegt am Ende im Rahmen M (Spalten: Schneide, quer, Stiel) am Ort.
    relativ: x und y zählen von der Hand aus, z vom Boden."""
    M, ort = np.asarray(M, float), np.asarray(ort, float)

    def fn(ruhe, v, h, phase):
        f = h.extra.get('fall', 0.) ** .8
        if not f:
            return 0 * v
        c, G = fig.griff(q)
        ziel = ort + ((c[0], c[1], 0) if relativ else 0)
        return ((v - c) @ G @ M.T + ziel - v) * f
    return fn


def schleppe(weht):
    """Lange Gewänder: was unter den Boden reichte, legt sich als Schleppe nach hinten."""
    def fn(ruhe, v, h, phase):
        d = weht(ruhe, v, h, phase)
        tief = np.maximum(.012 + .010 * np.sin(ruhe[:, 0] * 23) - v[:, 2] - d[:, 2], 0)
        d[:, 2] += tief
        d[:, 1] += tief * .7
        return d
    return fn


def zwischen_haenden(fig, mitte=(0, 0, 0)):
    """Schwung-Funktion für ein Ding, das beide Hände halten: sein Ursprung liegt mitten zwischen den Fäusten (mitte: Versatz im Rahmen des Dings).
    x läuft von der rechten zur linken Hand, z mit dem Brustkorb nach oben; h.extra['kipp'] neigt es (Grad, + = oben nach vorn)."""
    mitte = np.asarray(mitte, float)

    def fn(ruhe, v, h, phase):
        (cl, _), (cr, _) = fig.griff('L'), fig.griff('R')      # Lage der Fäuste in der eben gestellten Haltung
        x = norm(cl - cr) if np.linalg.norm(cl - cr) > 1e-3 else v3(1, 0, 0)
        auf = rot(x, h.extra.get('kipp', 0.)) @ fig.Gq['brust'] @ v3(0, 0, 1)
        z = norm(auf - x * (auf @ x))
        M = np.stack([x, np.cross(z, x), z], 1)
        return (ruhe + mitte) @ M.T + (cl + cr) / 2 - v
    return fn


def pfeilschaft(ort, richtung, laenge=.30, r=.006):
    """Abgebrochener Pfeil oder Speer, der im Leib steckt."""
    n = zylinder((0, 0, 0), (0, 0, laenge), r, r * .9, 7)
    return n.matrix(ausrichten((0, 0, 1), richtung), ort)


def nackenkette(fig, st, zu=1.12, bis=-1.75, offen=62, weit=1.45, zipfel=.35, saat=0):
    """Rest eines Kettengeflechts, das vom Helmrand über Nacken und Schultern hängt. offen: halber Winkel der Öffnung vorn."""
    m, h = kopfmass(fig)
    A = np.radians(np.linspace(offen, 360 - offen, 40))
    rg = np.random.default_rng(saat)
    P = np.zeros((40, 12, 3))
    for j, t in enumerate(np.linspace(0, 1, 12)):
        r = 1.04 + (weit - 1.04) * t ** 1.4
        z = -.05 + (bis + .05) * t + zipfel * t ** 5 * (np.sin(A * 9 + saat) * .5 + rg.uniform(-.5, .5, 40))
        P[:, j] = np.stack([np.sin(A) * r, -np.cos(A) * r, z], 1)
    n = gitter(P).skaliert(*(h * zu)).verschoben(*m)
    n.f = [q[::-1] for q in n.f]
    n.w = fig.w_starr(len(n.v), 'kopf')
    u = glattstufe(m[2] - .7 * h[2], m[2] - 1.6 * h[2], n.v[:, 2])
    n.w[:, IX['kopf']], n.w[:, IX['brust']] = 1 - u, u
    return fig.teil('nackenkette', n.verdickt(.008 * fig.h / 1.8), st)


def zerhauener_schild(r=.34, buckel=.085, kerben=((62, .20, 13), (205, .11, 9), (318, .15, 8)), rand=None):
    """Alter Rundschild mit ausgehauenen Kerben (Winkel, Tiefe als Anteil, halbe Breite in Grad), Eisenbändern und zwei steckenden Pfeilen. Mitte im Ursprung, Außenseite nach -y."""
    st = rand or S.eisen(rost=1.)
    A = np.linspace(0, TAU, 120, endpoint=False)
    g = np.degrees(A)
    k = np.ones(120)
    for w, t, b in kerben:
        k -= t * np.clip(1 - np.abs((g - w + 180) % 360 - 180) / b, 0, 1) ** .7
    q = np.linspace(.0, 1, 9)
    woelb = lambda x: .034 * (x / r) ** 2
    P = np.array([[(np.cos(a) * r * kk * u, woelb(r * kk * u), np.sin(a) * r * kk * u) for u in q] for a, kk in zip(A, k)])
    platte = gitter(P, True)
    platte.f = [t[::-1] for t in platte.f]
    platte = platte.verdickt(.020)
    eisen = LEER()
    heil = k > .985
    start = int(np.argmin(heil))
    lauf = []
    for i in list(range(start, start + 121)):
        if heil[i % 120]:
            lauf.append(P[i % 120, -1])
        else:
            if len(lauf) > 3:
                eisen = eisen + rohr(np.array(lauf) + (0, .006, 0), .013, 8)
            lauf = []
    for w in (18, 108, 198, 288):
        u = np.linspace(buckel * .8, r * .97, 8)
        eisen = eisen + gitter(np.array([[(x, woelb(x) - .005, z) for x in u] for z in (-.020, .020)])).verdickt(-.008).gedreht('y', w)
        eisen = eisen + sum((kugel(.009, 7, 5, (x, woelb(x) - .012, 0)) for x in u[2::2]), LEER()).gedreht('y', w)
    eisen = eisen + kugel((buckel, buckel * .75, buckel), 18, 12) + ring(buckel * 1.05, .010, 26, 6).gedreht('x', 90)
    pf = pfeilschaft((-.13, .0, .12), (-.25, -1, .30), .24, .008) + pfeilschaft((.09, .0, -.17), (.30, -1, .12), .15, .008)
    return [('schild', platte, S.teammetall()), ('beschlag', eisen, st), ('pfeile', pf, S.holz('#8a7050'))]


def gugel(fig, st, zu=1.12, offen=(.72, .92, -.26), ueber=.30, schulter=1.9, bis=-2.0, spitze=.35, zipfel=.25, saum=.05, saat=0, fein=1):
    """Kapuze mit Schulterkragen, eng am Kopf und vorn überstehend. offen: Halbachsen und Höhe der Gesichtsöffnung, ueber: wie weit der Rand vorragt,
    schulter/bis: Weite und Tiefe des Kragens, spitze: Zipfel am Hinterkopf, zipfel: ausgefranster Saum – alles in halben Kopfmaßen."""
    m, h = kopfmass(fig)
    n = 72
    pr = np.array([(schulter, bis), (schulter * .93, bis + .22), (schulter * .74, bis + .48), (1.10, -1.22), (1.02, -.95), (1.08, -.5), (1.13, -.05), (1.09, .32), (.96, .66), (.72, .93), (.40, 1.09), (.02, 1.14)])
    N = drehteil(kurve(np.c_[pr, 0 * pr[:, 0]], 40)[:, :2], n, deckel=False)
    v = N.v
    a, b, z0 = offen
    vorn = v[:, 1] < 0
    d = np.where(vorn, np.hypot(v[:, 0] / a, (v[:, 2] - z0) / b), 9.)
    N = N.teil(d > .97)
    v = N.v
    d = np.where(v[:, 1] < 0, np.hypot(v[:, 0] / a, (v[:, 2] - z0) / b), 9.)
    rand = d < 1.14
    v[rand, 0] *= (1.03 / np.maximum(d[rand], .5)) ** .8
    nah = np.exp(-np.maximum(d - 1, 0) * 3.) * (v[:, 1] < .1)
    v[:, 1] -= ueber * nah * (1 - .55 * glattstufe(z0 + .6 * b, z0 + 1.25 * b, v[:, 2])) * glattstufe(z0 - 1.3 * b, z0 - .3 * b, v[:, 2])
    hinten = np.clip(norm(v) @ norm(v3(0, .72, .70)), 0, 1) ** 9 * (v[:, 2] > 0)
    v += hinten[:, None] * v3(0, 1.25, .45) * spitze
    v[:, 2] -= .30 * glattstufe(.55, -1.25, v[:, 1]) * glattstufe(.15, .95, v[:, 2])      # Scheitel fällt nach vorn ab
    tief = glattstufe(-1.0, bis, v[:, 2])
    w = np.arctan2(v[:, 0], -v[:, 1])
    falte = np.sin(w * 7 + saat) * .6 + np.sin(w * 12 + 2 * saat + 1) * .4
    v[:, 0] *= 1 + tief * (.28 + .05 * falte)
    v[:, 1] *= 1 - tief * (.10 - .06 * falte)
    v[:, 2] += zipfel * glattstufe(bis + .5, bis, v[:, 2]) * (np.sin(w * 17 + saat) * .6 + np.sin(w * 29) * .4)
    N = N.geglaettet(2).skaliert(*(h * zu)).verschoben(*m)
    N = N.aufgeblasen(.012 * fig.h / 1.8 * fraktal(N.v, 9, 3, saat))
    f = fig.h / 1.8
    N = N.verdickt(saum * h[0])
    N.w = fig.w_starr(len(N.v), 'kopf')
    u = glattstufe(m[2] - .85 * h[2] * zu, m[2] - 1.45 * h[2] * zu, N.v[:, 2])
    s = u * .35 * glattstufe(.07 * f, .17 * f, np.abs(N.v[:, 0]))
    N.w[:, IX['kopf']] = 1 - u
    for q, g in (('L', 1), ('R', -1)):
        N.w[:, IX['schluessel.' + q]] = s * (N.v[:, 0] * g > 0)
    N.w[:, IX['brust']] = u - s
    return fig.teil('gugel', N, st, fein=fein)


# ---- Kulissen für die Kartenbilder
def grabstein(ort, art=0, k=1., drehung=0, neigung=(0, 0), saat=0):
    """Verwitterter Grabstein: 0 Rundbogen, 1 Steinkreuz, 2 schlichte Tafel, 3 abgebrochen."""
    if art == 1:
        n = kasten(.17, .13, 1.05, .025).verschoben(0, 0, .50) + kasten(.62, .125, .17, .025).verschoben(0, 0, .74) + kasten(.36, .30, .14, .03).verschoben(0, 0, .05)
    else:
        a = np.linspace(0, np.pi, 13)
        bogen_ = {0: [(.26 * np.cos(w), .62 + .22 * np.sin(w)) for w in a], 2: [(.25, .74), (-.25, .74)], 3: [(.26, .46), (.10, .58), (.02, .47), (-.12, .55), (-.26, .30)]}[art]
        n = umriss([(-.27, -.1), (.27, -.1)] + bogen_, .14, .025)
        if art == 0:
            n = n + umriss([(-.17, .10), (.17, .10)] + [(.17 * np.cos(w), .58 + .14 * np.sin(w)) for w in a], .155, .012)
    n = n.genarbt(.012, 6, saat).skaliert(k).gedreht('x', neigung[0]).gedreht('y', neigung[1]).gedreht('z', drehung)
    return n.verschoben(ort[0], ort[1], ort[2] if len(ort) > 2 else -.05)


def aufbruch(ort, r=.45, saat=0, hoch=.16):
    """Aufgeworfene Erde rund um ein Loch: Ringwall aus Schollen. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    x, y = ort[:2]
    A, q = np.linspace(0, TAU, 48, endpoint=False), np.linspace(0, 1, 14)
    P = np.array([[(x + np.cos(a) * r * 1.9 * u, y + np.sin(a) * r * 1.9 * u, hoch * np.exp(-((u - .55) / .20) ** 2) - .10 * (1 - u) ** 2 - .05 * u ** 6 + .02) for u in q] for a in A])
    n = gitter(P, True)
    n.v[:, 2] += fraktal(n.v, 6, 4, saat) * .055
    s = sum((stein((d := rg.uniform(.03, .10), d * rg.uniform(.7, 1.1), d * .7), int(rg.integers(99)), .5, 9).verschoben(x + np.cos(a) * b, y + np.sin(a) * b, hoch * .5) for a, b in zip(rg.uniform(0, TAU, 22), r * rg.uniform(.7, 1.6, 22))), LEER())
    return [(n, S.fels('#4a3a28', '#22180f', 0., 3., .2)), (s, S.fels('#54442f', '#281d12', 0., 3., .2))]
