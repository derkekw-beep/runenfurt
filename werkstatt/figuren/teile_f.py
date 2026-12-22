"""Gemeinsames der Goblins (Gruppe F): Haut, Grundkörper, Zähne, Knochenschmuck, Binden, Laub, Zielen mit den Händen, Verschwinden geworfener Waffen, Tod."""
from kit import *
from kit import figur as F
from kit.stoff import Bau, _merk, _schmutz
LEER = Netz(np.zeros((0, 3)), [])


# ---------------------------------------------------------------- Werkstoffe
@_merk
def wichthaut(farbe='#5d5c34', hell='#8a7a4c', dunkel='#262a18', rot='#7a4a34', matsch=.22, falten=.9, bemalung=None, russ=0.):
    """Goblinhaut: fleckig, runzlig, vorn heller, Rücken dunkel, Beine voll Schlamm. bemalung: Farbe von Aschestreifen; russ: verbrannte Flecken 0..1."""
    b = Bau('haut')
    ort = b.ort()
    achse = b.n('ShaderNodeSeparateXYZ', {0: ort}).outputs
    grob, mittel = b.rausch(6, 5, .62), b.rausch(24, 5, .62)
    c = b.misch(b.stufe(b.math('ADD', achse[1], b.math('MULTIPLY', b.math('SUBTRACT', grob, .5), .25)), .10, -.12, 0, .55), farbe, hell)
    c = b.misch(b.stufe(grob, .50, .74, 0, .85), c, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(b.rausch(11, 3), .56, .70), .45), c, rot)
    c = b.misch(b.math('MULTIPLY', b.stufe(mittel, .54, .70), .6), c, dunkel)
    flecken = b.stufe(b.zellen(48, 'F1'), .30, .14)
    c = b.misch(b.math('MULTIPLY', flecken, b.stufe(b.rausch(8, 2), .48, .6, 0, .6)), c, dunkel)
    w = b.rausch(1., 5, .62, 1.4, b.n('ShaderNodeMapping', {0: ort, 3: (46, 46, 96)}).outputs[0])
    rille = b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', w, .5)), .055, .0)
    c = b.misch(b.math('MULTIPLY', rille, .5 * min(1, falten)), c, '#14140c')
    if bemalung:
        welle = b.rausch(1., 2, .5, .6, b.n('ShaderNodeMapping', {0: ort, 3: (5, 5, 24)}).outputs[0])
        streifen = b.math('MULTIPLY', b.stufe(welle, .55, .58), b.stufe(b.rausch(60, 4, .7), .66, .46, 0, .85))
        c = b.misch(streifen, c, bemalung)
    if russ:
        c = b.misch(b.math('MULTIPLY', b.stufe(b.rausch(5, 6, .7), .42, .60), russ), c, '#0f0d0b')
    c = _schmutz(b, c, '#1a120b', .75, .06, matsch)
    hoehe = b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', b.zellen(170), .4), mittel), b.math('MULTIPLY', rille, 1.1 * falten))
    return b.fertig(c, .56, haut=.08, relief=hoehe, relief_staerke=.42, relief_weit=.006, glanz=.06)


@_merk
def laub(gruen='#3a4a1e', duerr='#6e5a2a', dunkel='#171c0c'):
    """Welkes Laub: jedes Blatt anders, Ränder dürr."""
    b = Bau('laub')
    n, f = b.rausch(17, 2), b.rausch(90, 3)
    c = b.misch(b.stufe(n, .40, .62), gruen, duerr)
    c = b.misch(b.math('MULTIPLY', b.stufe(b.rausch(9, 3), .48, .64), .8), c, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(f, .5, .7), .4), c, '#2a2212')
    return b.fertig(_schmutz(b, c, '#0b0d06', .8, .10), .62, relief=f, relief_staerke=.3, relief_weit=.003)


# ---------------------------------------------------------------- Körper
def formen(*fns):
    """Mehrere Verformungen des Grundkörpers hintereinander (für Mensch(formen=…))."""
    def fn(fig, v):
        for f in fns:
            v = f(fig, v)
        return v
    return fn


def warzen(n=70, saat=0, gross=(.004, .011)):
    """Warzen und Beulen auf der Haut."""
    def fn(fig, v):
        rg = np.random.default_rng(saat)
        a = Netz(v, fig.koerper.f).normalen()
        hand = fig.g('hand.L', 'hand.R', 'fingA.L', 'fingA.R', 'fingB.L', 'fingB.R', 'fingC.L', 'fingC.R', 'daumA.L', 'daumA.R', 'daumB.L', 'daumB.R', 'zeh.L', 'zeh.R')
        frei = np.where(hand < .2)[0]
        r = v.copy()
        for i in rg.choice(frei, n, replace=False):
            g = rg.uniform(*gross) * fig.h / 1.3
            r += a * (np.exp(-((v - v[i]) ** 2).sum(1) / (g * g * 1.6)) * g * .75)[:, None]
        return r
    return fn


def beule(knochen, ort, radius, weg, stufe=2.):
    """Schiebt eine Körperstelle hinaus: Bauch, Buckel. ort: Anteil entlang des Knochens; radius und weg in Körperhöhen."""
    def fn(fig, v):
        a, b = fig.G[knochen]
        m = a + (b - a) * ort + np.asarray(weg) * .3 * fig.h
        rumpf = fig.g('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R', 'hals')
        d = np.linalg.norm((v - m) / (np.asarray(radius) * fig.h), axis=1)
        return v + (np.exp(-d ** stufe) * rumpf)[:, None] * np.asarray(weg) * fig.h
    return fn


def goblin(hoehe=1.3, haut=None, gesicht=None, masse=None, extra=(), auge=('#c89a18', '#a89058', .8), fein=1, saat=0, zaehne=5, hauer=0.):
    """Goblinkörper mit Augen und schiefen Zähnen; extra: weitere Verformungen, hauer: Länge der Eckzähne."""
    m = {'kopf': (1.40, 1.45, 1.55), 'hals': (.75, .95), 'hand': 1.5, 'oarm': (1.08, .90), 'uarm': (1.16, 1.0), 'oschenkel': (.74, .92), 'uschenkel': (.76, .95), 'fuss': 1.35, 'brust': (.92, .94), 'bauch': (.92, .98, 1.08), 'schluessel': (.92, .95)}
    fig = Mensch('mann', hoehe=hoehe, haut=haut or wichthaut(), fein=fein, formen=formen(gesicht or goblingesicht(), *extra, warzen(60, saat)), masse={**m, **(masse or {})})
    fig.teil('augen', fig.augen, S.auge(*auge))
    gebiss(fig, zaehne, hauer, saat)
    return fig


def nase(fig):
    """Nasenspitze in Ruhelage."""
    v = fig.koerper.v[fig.g('kopf') > .6]
    return v[np.argmin(v[:, 1])]


def lippe(fig, x, z=-.74):
    """Punkt der Gesichtsoberfläche bei x, z (halbe Kopfmaße)."""
    m, h = kopfmass(fig)
    v = fig.koerper.v[fig.g('kopf', 'kiefer') > .6]
    d = np.hypot((v[:, 0] - m[0]) / h[0] - x, (v[:, 2] - m[2]) / h[2] - z)
    nah = v[d < .09] if (d < .09).any() else v[np.argsort(d)[:4]]
    return nah[np.argmin(nah[:, 1])]


def gebiss(fig, n=5, hauer=0., saat=0):
    """Schiefe Zähne, die über die Unterlippe stehen."""
    rg = np.random.default_rng(saat + 5)
    h = kopfmass(fig)[1]
    N = LEER
    for i, x in enumerate(np.linspace(-.30, .30, n)):
        l = h[2] * (rg.uniform(.10, .17) + (hauer if i in (0, n - 1) else 0))
        p = lippe(fig, x, -.80) + (0, .10 * h[1], 0)
        s = p + (rg.normal() * .12 * l + x * l * .6, -.30 * l - .06 * h[1], l)
        N = N + rohr([p, (p + s) / 2 + (0, -.10 * l, 0), s], [.055 * h[0], .045 * h[0], .004 * h[0]], 6, 6)
    fig.starr('zaehne', N, 'kiefer', S.knochen('#b0a070', '#5a4424'))


def tieraugen(fig, st, k=1.):
    """Kleines Licht vor den Augäpfeln, damit der Blick auch in Spielgröße zu sehen ist."""
    h = kopfmass(fig)[1]
    for g in (1, -1):
        v = fig.augen.v[fig.augen.v[:, 0] * g > 0]
        p = v[np.argmin(v[:, 1])]
        fig.starr(f'blick{g}', kugel(np.array([.10, .05, .055]) * h[0] * k, 10, 7, p), 'kopf', st)


# ---------------------------------------------------------------- Kleidung und Schmuck
def umfang(fig, knochen, t, breit=.05):
    """Mitte und Radius des Glieds bei Anteil t des Knochens."""
    a, b = fig.G[knochen]
    s = fig.laengs(knochen)
    v = fig.koerper.v[(fig.g(knochen) > .5) & (np.abs(s - t) < breit)]
    m = v.mean(0)
    ax = norm(b - a)
    q = (v - m) - ((v - m) @ ax)[:, None] * ax
    return m, np.percentile(np.linalg.norm(q, axis=1), 85), ax


def binden(fig, knochen, st, von=.15, bis=.9, n=7, dick=.006, saat=0):
    """Lumpen, um ein Glied gewickelt: schräge, flache Ringe."""
    rg = np.random.default_rng(saat)
    N = LEER
    for t in np.linspace(von, bis, n):
        m, r, ax = umfang(fig, knochen, t)
        breite = np.linalg.norm(fig.G[knochen][1] - fig.G[knochen][0]) * (bis - von) / n * .72
        k = ring(r * 1.02, dick * fig.h / 1.3, 18, 6).skaliert(1, 1, breite / (dick * fig.h / 1.3))
        N = N + k.gedreht('x', rg.uniform(-14, 14)).gedreht('y', rg.uniform(-14, 14)).matrix(ausrichten((0, 0, 1), ax), m)
    fig.starr('binde_' + knochen, N, knochen, st)


def zahnkette(fig, n=15, tief=.10, saat=0, k=1., st=None):
    """Kette aus Zähnen, Krallen und Wirbeln um den Hals."""
    rg = np.random.default_rng(saat)
    f = fig.h / 1.3
    h0 = fig.G['hals'][0]
    v = fig.koerper.v[fig.g('brust', 'schluessel.L', 'schluessel.R', 'hals', 'bauch') > .5]
    N, S_ = LEER, []
    for a in np.linspace(-150, 150, n):
        w = np.radians(a)
        r = .072 * f
        q = h0 + (np.sin(w) * r * 1.15, 0, -tief * f * (.5 + .5 * np.cos(w)) + .012 * f)
        d = np.abs(v[:, 0] - q[0]) + np.abs(v[:, 2] - q[2])
        nah = v[np.argsort(d)[:12]]
        q[1] = (nah[:, 1].min() - .010 * f) if abs(a) < 95 else nah[:, 1].max() + .006 * f
        S_.append(q)
        l = rg.uniform(.028, .052) * f * k * (1 if abs(a) < 95 else .5)
        N = N + rohr([q, q + (0, -.10 * l, -.55 * l), q + (.10 * l, .10 * l, -l)], [.010 * f * k, .009 * f * k, .001], 6, 6)
    fig.starr('kette', N, 'brust', st or S.knochen())
    fig.starr('schnur', rohr(kurve(S_, 40), .004 * f, 5), 'brust', S.leder('#2a1c12'))


def nasenknochen(fig):
    """Knochen quer durch die Nase."""
    h = kopfmass(fig)[1]
    p = nase(fig) + (0, .20 * h[1], .06 * h[2])
    b = .34 * h[0]
    N = kapsel(p - (b, 0, 0), p + (b, 0, 0), .032 * h[0], n=8, m=4)
    for g in (1, -1):
        N = N + kugel(.055 * h[0], 8, 6, p + (g * b, 0, .03 * h[2])) + kugel(.05 * h[0], 8, 6, p + (g * b, 0, -.04 * h[2]))
    fig.starr('nasenknochen', N, 'kopf', S.knochen())


def halstuch(fig, st=None, tief=.075, spitze=.10, ab=.020):
    """Zerschlissenes Tuch um Hals und Schultern, vorn und hinten spitz zulaufend."""
    f = fig.h / 1.3
    v = fig.koerper.v
    oben = fig.G['hals'][0][2]
    r = np.abs(v[:, 0]) / (.17 * f)
    rand = oben - f * (tief + spitze * np.clip(1 - r * 1.6, 0, 1) + .012 * np.sin(v[:, 0] * 150 / f))
    m = (fig.g('brust', 'schluessel.L', 'schluessel.R', 'hals') > .5) & (v[:, 2] > rand) & (v[:, 2] < oben + .035 * f) & (np.abs(v[:, 0]) < .17 * f)
    N = fig.huelle(m, ab, .007, 7)
    N.v = N.v + (fraktal(N.v, 22 / f, 3, 2) * .010 * f)[:, None] * N.normalen()
    fig.teil('halstuch', N, st or S.tuch(team='haupt'))


def kappe(fig, st, rand, zu=1.07, kipp=-10):
    """Eng sitzende Kappe aus Leder oder Blech mit umgelegtem Rand; Ohren bleiben frei."""
    m, h = kopfmass(fig)
    schale = drehteil([(1.05, -.10), (1.07, .05), (1.02, .40), (.84, .72), (.50, .96), (.02, 1.08)], 28, deckel=False).verdickt(.06)
    saum = ring(1.07, .055, 30, 6, 1.7).verschoben(0, 0, -.05)
    grat = sum((rohr(np.array([(1.07 * np.sin(p) * np.cos(a), 1.07 * np.sin(p) * np.sin(a), 1.09 * np.cos(p)) for p in np.linspace(0, 1.55, 12)]), .04, 5) for a in np.radians((90, 270))), LEER)
    for n, z, s in (('kappe', schale, st), ('kappenrand', saum + grat, rand)):
        fig.starr(n, z.gedreht('x', kipp).skaliert(*(h * zu)).verschoben(*m), 'kopf', s)


def gugel(fig, st, zu=1.12, spitz=.35, vorn=.30, tief=-.75):
    """Eng sitzende Kapuze: lässt Gesicht und Ohren frei, der Zipfel hängt nach hinten. vorn: wie weit der Rand über die Stirn ragt."""
    m, h = kopfmass(fig)
    a = np.radians(np.linspace(-118, 118, 34))
    T = np.linspace(0, 1, 15)
    P = np.zeros((34, 15, 3))
    for j, t in enumerate(T):
        z = tief + (1.12 - tief) * t
        r = np.sqrt(max(.0, 1 - (max(0, z) / 1.13) ** 2.4)) * (1 + .16 * glattstufe(-.2, tief, z))
        rand = np.abs(a) / a[-1]
        x, y = r * np.sin(a) * 1.02, r * np.cos(a) * 1.10
        y = y - vorn * rand ** 6 * glattstufe(-.6, .3, z) + spitz * 1.5 * glattstufe(.2, 1.1, z) * np.cos(a) ** 2 * (np.cos(a) > 0)
        P[:, j] = np.stack([x, y, np.full(34, z) + spitz * .35 * glattstufe(.5, 1.12, z) - .10 * rand ** 4 * (z > .5)], 1)
    N = gitter(P).skaliert(*(h * zu)).verschoben(*m)
    N = N.aufgeblasen(.010 * fig.h / 1.3 * fraktal(N.v, 11 / fig.h, 3, 5)).verdickt(.008 * fig.h / 1.3)
    fig.starr('gugel', N, 'kopf', st)


def vereinfacht(netz, zelle):
    """Fasst Punkte in Würfeln der Kantenlänge zelle zusammen (kleiner Zierrat braucht keine 11 000 Punkte)."""
    k = np.floor(netz.v / zelle).astype(int)
    _, inv = np.unique(k, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = inv.max() + 1
    v = np.stack([np.bincount(inv, netz.v[:, i], n) for i in range(3)], 1) / np.bincount(inv, minlength=n)[:, None]
    f = [tuple(dict.fromkeys(inv[list(t)].tolist())) for t in netz.f]
    return Netz(v, list({frozenset(t): t for t in f if len(t) > 2}.values()))


def totenschaedel(zelle=.014):
    """Menschenschädel als Zierrat (etwa 20 cm hoch, um den Ursprung, schaut nach -y)."""
    d = np.load(HIER + '/basis/schaedel.npz')
    return vereinfacht(Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']]), zelle)


def lederriemen(fig, von='L', st=None, breite=.045, ab=.02):
    """Riemen schräg über die Brust und den Rücken (von der Schulter 'L' oder 'R' zur anderen Hüfte)."""
    g = 1 if von == 'L' else -1
    f = fig.h / 1.8
    S0, H = fig.G['schluessel.' + von][1] * (.62, 1, 1), fig.G['huefte'][1]
    a0 = np.array([S0[0], 0, S0[2] + .03 * f])
    b0 = np.array([-g * .13 * f, 0, H[2]])
    ax = norm(b0 - a0)
    seit = norm(np.cross(ax, (0, 1, 0)))
    v = fig.koerper.v[fig.g('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R') > .5]
    m = (a0 + b0) / 2
    P = []
    for w in np.linspace(0, TAU, 44, endpoint=False):
        d = np.cos(w) * ax + np.sin(w) * v3(0, 1, 0)
        nah = np.abs((v - m) @ seit) < .035 * f
        P.append(m + d * (((v[nah] - m) @ d).max() + ab * f))
    P = np.array(P)
    P = (np.roll(P, 1, 0) + P * 2 + np.roll(P, -1, 0)) / 4
    N = gitter(np.stack([P - seit * breite * f / 2, P + seit * breite * f / 2], 1), True)
    N = N.verdickt(.008 * f)
    fig.teil('riemen' + von, fig.mit_gewicht(N, 3, ['brust', 'bauch', 'huefte']), st or S.leder('#33221a'))


def borstenkamm(fig, st, laenge=.17, dicke=.007, n=420, von=-60, bis=125, breit=.10, neig=18, saat=0):
    """Steifer Borstenkamm auf der Scheitellinie. von/bis: Winkel über den Kopf (0 = Scheitel, negativ = Stirn), neig: nach hinten geneigt."""
    m, h = kopfmass(fig)
    v = fig.koerper.v[(fig.g('kopf') > .5) & (np.abs(fig.koerper.v[:, 0]) < .14 * h[0])]
    wv = np.degrees(np.arctan2(v[:, 1] - m[1], v[:, 2] - m[2]))
    rg = np.random.default_rng(saat)
    w = rg.uniform(von, bis, n)
    r = np.array([np.linalg.norm(v[np.argmin(np.abs(wv - a))] - m) for a in w])
    a = np.radians(w)
    x = rg.normal(size=n) * breit * h[0]
    p = m + np.stack([x, np.sin(a) * r * .97, np.cos(a) * r * .97], 1)
    b = np.radians(w + neig)
    d = np.stack([x * 1.5 / h[0], np.sin(b), np.cos(b)], 1)
    voll = .55 + .45 * np.sin(np.pi * np.clip((w - von) / (bis - von), .06, .94)) ** .6
    N = R.straehnen(p, d, 1., 1., 5, 3, .10, .06, saat)
    V = N.v.reshape(n, 5, 3, 3)
    mitte = V.mean(2, keepdims=True)
    wurzel = p[:, None, None]
    V = wurzel + (mitte - wurzel) * (laenge * fig.h / 1.3 * voll)[:, None, None, None] + (V - mitte) * dicke * fig.h / 1.3
    N.v = V.reshape(-1, 3)
    fig.starr('kamm', N, 'kopf', st, kante=0)


def feder(laenge=.22, breite=.035, biegung=.25):
    """Einzelne Feder: Kiel im Ursprung, Spitze nach +z, Fläche nach ±y, nach +y gebogen."""
    u = [(-.10, 0), (-.40, .22), (-.50, .55), (-.40, .82), (0, 1), (.40, .82), (.50, .55), (.40, .22), (.10, 0)]
    N = umriss([(x * breite, z * laenge) for x, z in u][::-1], .004, .001, lambda x, z: biegung * z * z / laenge + 1.5 * x * x / breite)
    return N + rohr([(0, biegung * t * t * laenge - .003, t * laenge) for t in np.linspace(-.12, .98, 6)], [.0035, .001], 4)


# ---------------------------------------------------------------- Laub und Zweige
def blaetter(orte, richtungen, groesse=.05, saat=0, breit=.55):
    """Viele Blätter in einem Netz: je Ort eines, Spitze zeigt in die Richtung, längs gefaltet."""
    rg = np.random.default_rng(saat)
    n = len(orte)
    d = norm(np.asarray(richtungen, float) + rg.normal(size=(n, 3)) * .35)
    q = norm(np.cross(d, norm(rg.normal(size=(n, 3)))))
    o = np.cross(q, d)
    l = (groesse * rg.uniform(.65, 1.35, n))[:, None]
    b = l * breit * .5
    P = np.asarray(orte, float)
    hang = np.array([0, 0, -1.]) * l * .22
    V = np.stack([P, P + d * l * .35 + q * b + o * b * .45, P + d * l * .70 + q * b * .75 + o * b * .35 + hang * .5, P + d * l + hang,
                  P + d * l * .70 - q * b * .75 + o * b * .35 + hang * .5, P + d * l * .35 - q * b + o * b * .45, P + d * l * .55 + hang * .3], 1)
    k = np.arange(n)[:, None] * 7
    F_ = np.concatenate([k + (0, 1, 6, 0), k + (1, 2, 3, 6), k + (6, 3, 4, 5), k + (0, 6, 5, 0)])
    return Netz(V.reshape(-1, 3), [tuple(dict.fromkeys(t)) for t in F_.tolist()])


def zweig(a, d, laenge, r=.008, gabeln=2, saat=0, krumm=.25):
    """Knorriger Zweig mit Seitentrieben. → (Netz, Liste der Punkte für Laub, Richtungen)"""
    rg = np.random.default_rng(saat)
    N, orte, ri = LEER, [], []

    def trieb(a, d, l, r, tiefe):
        nonlocal N
        P = [np.asarray(a, float)]
        for _ in range(3):
            d = norm(d + rg.normal(size=3) * krumm)
            P.append(P[-1] + d * l / 3)
        N = N + rohr(P, [r, r * .75, r * .30], 5, 7)
        for t in (1, 2, 3):
            orte.append(P[t])
            ri.append(d)
        if tiefe:
            for i in range(1, 3):
                trieb(P[i], norm(d + rg.normal(size=3) * .9), l * rg.uniform(.45, .7), r * .6, tiefe - 1)
    trieb(a, norm(np.asarray(d, float)), laenge, r, gabeln)
    return N, np.array(orte), np.array(ri)


# ---------------------------------------------------------------- Haltung und Bewegung
def lege(fig, h, q, ort, stiel, pol=None):
    """Hand q in Haltung h an einen Ort in Figurenkoordinaten legen; der Stiel zeigt in Richtung stiel. Danach fest zum Brustkorb."""
    fig.stell(h)
    o, u, k = 'oarm.' + q, 'uarm.' + q, 'hand.' + q
    lang = np.linalg.norm(fig.G[u][0] - fig.G[o][0]) + np.linalg.norm(fig.G[k][0] - fig.G[u][0])
    B_, seite = fig.Gq['brust'], np.array([1 if q == 'L' else -1, 1, 1.])
    return h.greif(q, B_.T @ (np.asarray(ort, float) - fig.P[o]) / lang * seite, B_.T @ norm(np.asarray(stiel, float)) * seite, pol=pol)


def ablage(fig, h, knochen, punkt):
    """Ort eines Punktes der Ruhelage in Haltung h."""
    fig.stell(h)
    return fig.punkt(knochen, punkt)


def ueber_bein(fig, staerke=.03, luft=.022):
    """schwung-Funktion für Röcke: weht wie wehen(), liegt aber immer außen auf Schenkeln und Schienbeinen, statt vom Knie durchstoßen zu werden."""
    wind = wehen(staerke)
    glieder = []
    for q in 'LR':
        for a, b in (('oschenkel.', 'uschenkel.'), ('uschenkel.', 'fuss.')):
            glieder.append((a + q, b + q, [umfang(fig, a + q, t)[1] + luft * fig.h / 1.3 for t in (.25, .75)]))
    mitte = fig.G['huefte'][0] * (1, 1, 0)

    def fn(ruhe, v, h, phase):
        n = len(v) // 2      # rock() liefert erst die Oberseite, dann die Unterseite: beide wandern gemeinsam
        weht = wind(ruhe, v, h, phase)
        w = v0 = (v + weht)[:n]
        ruhe = ruhe[:n]
        aus = norm((ruhe - mitte) * (1, 1, 0)) @ fig.R['huefte'].T
        z = ruhe[:, 2]
        ab_gurt = glattstufe(0, .25, (z.max() - z) / np.ptp(z))      # am Gurt bleibt der Stoff, wo er ist
        for a, b, (r0, r1) in glieder:
            A_, ax = fig.P[a], fig.P[b] - fig.P[a]
            t = np.clip((w - A_) @ ax / (ax @ ax), 0, 1)
            rel = w - A_ - t[:, None] * ax
            r = r0 + (r1 - r0) * t
            e = norm(ax)
            u = norm(aus - (aus @ e)[:, None] * e * ((t > 0) & (t < 1))[:, None])
            nah = (rel * u).sum(1)
            wurzel = nah ** 2 - (rel ** 2).sum(1) + r ** 2
            w = w + u * np.where(wurzel > 0, np.maximum(0, np.sqrt(np.maximum(wurzel, 0)) - nah) * ab_gurt, 0)[:, None]
        return weht + np.tile(w - v0, (2, 1))
    return fn


def weg_wenn(marke):
    """schwung-Funktion: das Teil verschwindet, solange h.extra[marke] über .5 liegt (geworfener Speer, abgeschossene Rakete)."""
    def fn(ruhe, v, h, phase):
        if h.extra.get(marke, 0) <= .5:
            return 0.
        m = v.mean(0)
        return v[np.argmin(((v - m) ** 2).sum(1))] - v
    return fn


def fluechtig(teile, marke):
    """Hängt weg_wenn(marke) an alle Teile einer Waffe."""
    return [(n, z, st, {**(o[0] if o else {}), 'schwung': weg_wenn(marke)}) for n, z, st, *o in teile]


def flamme(k=1., saat=0):
    """Züngelnde Flamme über dem Ursprung."""
    rg = np.random.default_rng(saat)
    N = LEER
    for i in range(6):
        a, l = i / 6 * TAU, rg.uniform(.10, .20)
        x, y = .030 * np.cos(a), .030 * np.sin(a)
        N = N + rohr([(x * .4, y * .4, -.01), (x, y, l * .35), (x * .7 + .012, y * .7, l * .7), (x * .2 + .02, y * .2, l)], [.018, .030, .016, .001], 7, 10)
    return N.skaliert(k)


def zuengeln(ruhe, v, h, phase):
    """Flammen flackern: nach oben hin stärker."""
    z = ruhe[:, 2] - ruhe[:, 2].min()
    return np.stack([.22 * z * np.sin(TAU * phase * 2 + z * 30), .22 * z * np.cos(TAU * phase * 3 + z * 26), .18 * z * np.sin(TAU * phase * 3)], 1)


def nur_wenn(marke):
    """schwung-Funktion: das Teil ist nur zu sehen, solange h.extra[marke] über .5 liegt (Mündungsfeuer)."""
    def fn(ruhe, v, h, phase):
        return 0. if h.extra.get(marke, 0) > .5 else v.mean(0) - v
    return fn


def tod(fig, h, art='hinten', hand=80, leer=None):
    """Umfallen und liegen bleiben: der Körper ruht mit seiner tiefsten Stelle auf dem Boden, Waffen fallen flach (hand: Drehung des Handgelenks)."""
    f = A.fallen(h, art)

    def fn(t):
        k = f(t)
        b = A.weg(np.clip((t - .2) / .6, 0, 1))
        for q in 'LR':
            k.dreh('hand.' + q, 'x', (-hand if art == 'vorn' else hand) * b)
        if art == 'seite':
            k.arm('L', vor=30 + 75 * b, seit=6, beuge=40 - 20 * b).arm('R', vor=30 + 20 * b, seit=14 - 30 * b, beuge=40)
        if leer:
            k.extra[leer] = 1.
        k.boden = False
        k.wurzel()
        R_, t_ = fig.stell(k)
        z = F.haut(fig.koerper.v[::3], fig.koerper.w[::3], R_, t_)[:, 2].min()
        return k.wurzel(0, 0, -z * 1.8 / fig.h)
    return fn
