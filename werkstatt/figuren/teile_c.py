"""Gemeinsames der Gruppe C (Schützen und Gesetzlose): geführte Waffen, lebendige Bögen und Ketten, Köcher, Riemen, Schulterkragen, Zopf, Pelz."""
from kit import *
from kit.figur import IX, richt
from kit.ruestung import wickel
from kit.wesen import Wesen

LEER = Netz(np.zeros((0, 3)), [])
RUMPF = ('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R', 'hals')
OBERARME = ('oarm.L', 'oarm.R')


# ------------------------------------------------------------ Werkstoffe
@S._merk
def steppstoff(farbe='#8a7a60', dunkel='#4a3c2c', team=None, weite=34.):
    """Gesteppter Waffenrock: Rauten aus Nähten, dazwischen gepolstert."""
    b = S.Bau('stepp')
    if team: farbe, dunkel = '#b6b6b6', '#7c7c7c'
    x = b.n('ShaderNodeSeparateXYZ', {0: b.ort()})
    u = b.math('MULTIPLY', b.math('ARCTAN2', x.outputs[0], b.math('MULTIPLY', x.outputs[1], -1.)), .17)
    n1 = b.math('ABSOLUTE', b.math('SINE', b.math('MULTIPLY', b.math('ADD', u, x.outputs[2]), weite)))
    n2 = b.math('ABSOLUTE', b.math('SINE', b.math('MULTIPLY', b.math('SUBTRACT', u, x.outputs[2]), weite)))
    naht = b.math('MINIMUM', n1, n2)
    c = b.misch(b.stufe(b.rausch(6, 5, .6), .36, .7), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(b.rausch(24, 4), .5, .8), .4), c, '#4a4a4a' if team else '#2e2519')
    c = b.misch(b.stufe(naht, .22, .0, 0, .75), c, '#303030' if team else '#1d150d')
    c = S._schmutz(b, c, '#303030' if team else '#1a120b', .7, .06)
    return b.fertig(c, .9, relief=b.stufe(naht, 0, .7), relief_staerke=.75, relief_weit=.014, team=team)


# ------------------------------------------------------------ Teile, die sich je Haltung neu formen
def beweglich(fig, name, netz, form, stoff, **kw):
    """Teil, dessen Punkte form(h, phase) für jede Haltung neu berechnet (Figurenkoordinaten, gleiche Flächen wie netz)."""
    n = netz.kopie()
    n.w = fig.w_starr(len(n.v), 'brust')
    return fig.teil(name, n, stoff, schwung=lambda ruhe, v, h, phase: form(h, phase) - v, **kw)


def fallen_gelassen(h, c, F, achse=0, boden=.05):
    """Beim Sterben gleitet die Waffe aus der Hand und liegt am Ende flach. achse: welche ihrer Achsen dann senkrecht steht (0: liegt auf der Seite, 1: auf dem Bauch)."""
    b = h.extra.get('fall', 0.)
    if b <= 0: return c, F
    z = norm(F[:, 2] * (1, 1, 1 - b) + (0, -.05 * b, 0))
    s = F[:, achse]
    s = s * (1 - b) + v3(0, 0, 1 if s[2] >= 0 or achse == 0 else -1) * b
    s = norm(s - z * (s @ z))
    x, y = (s, np.cross(z, s)) if achse == 0 else (np.cross(s, z), s)
    return c * (1, 1, 1 - b) + (0, 0, boden * b), np.stack([x, y, z], 1)


def waffenlage(fig, q, h, achse=0, oben=(0, .15, 1)):
    """Faustmitte und Achsen einer Waffe, deren Oberseite (-y) zum Himmel zeigt, gleich wie das Handgelenk rollt."""
    c, M = fig.griff(q)
    z = M[:, 2]
    u = np.asarray(oben, float)
    y = -norm(u - z * (u @ z))
    return fallen_gelassen(h, c, np.stack([np.cross(y, z), y, z], 1), achse)


def fuehre(fig, q, teile, k=1., schieb=(0, 0, 0), achse=0, sichtbar=None):
    """Armbrust, Büchse oder Wurfmesser in die Faust geben (Lauf +z, Oberseite -y). sichtbar: Name einer extra-Angabe; unter .5 ist das Teil weg (geworfen)."""
    for name, netz, stoff, *o in teile:
        lokal = netz.v * k + np.asarray(schieb, float)

        def form(h, phase, lokal=lokal):
            c, F = waffenlage(fig, q, h, achse)
            return c + lokal @ F.T * (sichtbar is None or h.extra.get(sichtbar, 1.) > .5)
        beweglich(fig, name, netz, form, stoff, **(o[0] if o else {}))


def setze(fig, h, q, punkt, stiel=(0, 0, 1), pol=(.7, .5, -1)):
    """Faust q an einen festen Ort legen: Meter in Figurenkoordinaten (nicht im Schulterrahmen), stiel ebenso."""
    g = 1 if q == 'L' else -1
    h.frei(q)
    fig.stell(h)
    arm = np.linalg.norm(fig.G['uarm.' + q][0] - fig.G['oarm.' + q][0]) + np.linalg.norm(fig.G['hand.' + q][0] - fig.G['uarm.' + q][0])
    ort = (np.asarray(punkt, float) - fig.P['oarm.' + q]) / arm * (g, 1, 1)
    return h.greif(q, ort, np.asarray(stiel, float) * (g, 1, 1), 'welt', pol)


def bogen_an(fig, laenge=1.6, bauch=.17, gegen=0., dicke=(.020, .008), breit=1.4, holz=None, zier=None, ringe=(), pfeil=.78, spitze=None, feder='#b8ae98', griff=None):
    """Bogen in der linken Faust, Sehne und Pfeil an der rechten. extra['sehne'] 1: rechte Hand hält die Sehne; extra['pfeil'] 1: Pfeil liegt auf.
    bauch: Abstand Sehne–Griff, gegen: nach vorn gebogene Enden (Recurve), ringe: Zierringe an diesen Stellen (0 Griff … 1 Ende)."""
    t = np.linspace(-1, 1, 41)
    a = np.abs(t)
    radien = np.interp(a, [0, .12, 1], [dicke[0] * 1.1, dicke[0], dicke[1]])

    def lage(h):
        c, M = fig.griff('L')
        w, vorn, p, s = M[:, 2], M[:, 0], fig.griff('R')[0], h.extra.get('sehne', 0.)
        zug = c - p
        zug = zug - w * (zug @ w)
        if s > 0 and np.linalg.norm(zug) > .05: vorn = norm(vorn * (1 - s) + norm(zug) * s)
        hinten = -norm(vorn - w * (vorn @ w))
        return *fallen_gelassen(h, c, np.stack([np.cross(hinten, w), hinten, w], 1)), p, s

    def linie(auszug=0.):
        y = bauch * a ** 1.7 - gegen * glattstufe(.70, 1., a) + .34 * auszug * a ** 1.9
        z = t * laenge / 2 - np.sign(t) * .12 * auszug * a ** 2
        return np.stack([0 * t, y, z], 1)

    ende = bauch - gegen

    def stand(h):
        c, F, p, s = lage(h)
        hand = F.T @ (p - c)
        P = linie(max(0., hand[1] - ende) * s)
        nock = (P[0] + P[-1]) / 2 * (1 - s) + hand * s
        return c, F, P, nock

    def arme(P): return rohr(P, radien, 8, None, breit, auf=(1, 0, 0))

    def reifen(P):
        r = LEER
        for u in ringe:
            for i in {int(round((1 + u) * 20)), int(round((1 - u) * 20))}:
                T = norm(P[min(i + 1, 40)] - P[max(i - 1, 0)])
                r = r + ring(radien[i] * 1.15, radien[i] * .35, 14, 6, 2.2).skaliert(1, breit, 1).matrix(ausrichten((0, 0, 1), T), P[i])
        return r

    def sehne(P, nock): return rohr([P[0], nock, P[-1]], .0032, 5)
    pf = R.pfeil(pfeil, spitze)
    pf[2] = ('federn', pf[2][1], S.tuch(feder))

    def pfeillage(h, netz):
        c, F, P, nock = stand(h)
        if h.extra.get('pfeil', 0.) < .5: return np.tile(c, (len(netz.v), 1))
        ziel = v3(dicke[0] * 1.3, 0, .015)
        d = norm(ziel - nock)
        return c + (netz.v @ ausrichten((0, 0, 1), d).T + nock) @ F.T

    def welt(fn): return lambda h, phase: (lambda c, F, P, nock: c + fn(P, nock).v @ F.T)(*stand(h))
    P0 = linie()
    beweglich(fig, 'bogen', arme(P0), welt(lambda P, n: arme(P)), holz or S.holz('#5a3a22'))
    if ringe: beweglich(fig, 'bogenringe', reifen(P0), welt(lambda P, n: reifen(P)), zier or S.leder('#33221a'))
    g = wickel(-.055, .055, dicke[0] * 1.05, 10).skaliert(1, breit, 1)
    beweglich(fig, 'bogengriff', g, welt(lambda P, n: g), griff or S.leder('#33221a'))
    beweglich(fig, 'sehne', sehne(P0, v3(0, ende, 0)), welt(sehne), S.glatt('#c9bfa8', .7))
    for name, netz, st in pf: beweglich(fig, 'pfeil_' + name, netz, (lambda netz: lambda h, phase: pfeillage(h, netz))(netz), st)


def bogenschuss(fig, ruhe, stand, vorn, zurueck, achse=(0, 0, 1), tief=(0, 0, 0), halb=.55, greifen=(-.16, .10, .55), pol=(1, .5, .25)):
    """(windup, strike) für Bogenschützen. stand: Körperhaltung im Anschlag; vorn/zurueck: Ort der Bogen- und der Zughand bei vollem Auszug (Meter);
    achse: Richtung des Bogens (gekippt für Schützen, die quer schießen); tief: Versatz beider Hände im halben Auszug; greifen: wohin die Zughand nach dem Schuss zum Köcher fährt."""
    vorn, zurueck, tief = v3(*vorn), v3(*zurueck), v3(*tief)

    def haltung(bogenhand, zughand, sehne, pfeil, koerper=stand, zu=.85):
        k = setze(fig, Haltung(koerper), 'L', bogenhand, achse, (.8, .2, -.8))
        setze(fig, k, 'R', zughand, achse, pol).faust('L').faust('R', zu, .5)
        k.extra.update(sehne=sehne, pfeil=pfeil)
        return k
    mitte = vorn + (zurueck - vorn) * halb
    a0 = haltung(vorn + tief, mitte + tief, 1, 1)
    a = haltung(vorn, zurueck, 1, 1)
    los = haltung(vorn + (0, -.02, .02), zurueck + (-.10, .10, .03), 0, 0, zu=.25)
    hol = haltung(vorn + tief * .7, greifen, 0, 0, zu=.6)
    leg = haltung(vorn + tief, mitte + tief, .9, 0)
    return A.folge((0, a0), (1, a)), A.folge((0, a), (.05, los), (.34, los), (.66, hol), (.97, leg), (1, a0))


def sterben(ruhe, art='hinten'):
    """Tod; Sehnen sind los, Pfeile weg. Wer nach vorn fällt, streckt die Füße, damit er flach liegt; wer zur Seite fällt, krümmt sich."""
    h = Haltung(ruhe)
    h.extra = {k: 0. for k in h.extra}
    fall = A.fallen(h, art)

    def fn(t):
        k = fall(t)
        if art in ('vorn', 'knie'):
            for q in 'LR': k.dreh('fuss.' + q, 'x', 68 * k.extra['fall'])
        elif art == 'seite':
            liegt = Haltung(k).arm('L', vor=105, seit=4, beuge=25).arm('R', vor=62, seit=-6, beuge=48).bein('L', vor=14, seit=-2, knie=26).bein('R', vor=44, seit=-6, knie=62)
            k = misch(k, liegt, k.extra['fall'])
        return k
    return fn


def haengelinie(a, b, laenge, zug=(0, 0, -1), n=48, boden=.02):
    """Durchhängende Linie fester Länge von a nach b; zug: Richtung, in die sie ausbaucht."""
    a, b, zug = np.asarray(a, float), np.asarray(b, float), norm(np.asarray(zug, float))
    d = np.linalg.norm(b - a)
    if d > laenge * .995: b = a + (b - a) * laenge * .995 / d
    t = np.linspace(0, 1, n)[:, None]
    lo, hi = 0., laenge
    for _ in range(18):
        s = (lo + hi) / 2
        P = a + (b - a) * t + zug * s * 4 * t * (1 - t)
        lo, hi = (s, hi) if np.linalg.norm(np.diff(P, axis=0), axis=1).sum() < laenge else (lo, s)
    P[:, 2] = np.maximum(P[:, 2], boden)
    return P


def kette_an(fig, name, linie, glieder, stoff, dick=.009, weit=.024):
    """Kette aus einzelnen Gliedern entlang linie(h, phase) → (n, 3)."""
    glied = ring(weit * .62, dick, 12, 6).skaliert(.80, 1.45, 1)

    def form(h, phase):
        P = linie(h, phase)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        m = (np.arange(glieder) + .5) / glieder * s[-1]
        Q = np.stack([np.interp(m, s, P[:, i]) for i in range(3)], 1)
        T = norm(np.gradient(Q, axis=0) + 1e-6)
        streck = max(.7, s[-1] / glieder / (weit * 1.32))
        u, r = v3(.3, .2, .93), []
        for i in range(glieder):
            u = u - T[i] * (u @ T[i])
            u = norm(u) if np.linalg.norm(u) > 1e-3 else norm(np.cross(T[i], v3(1, 0, 0)))
            x, z = (u, np.cross(u, T[i])) if i % 2 else (np.cross(T[i], u), u)
            r.append((glied.v * (1, streck, 1)) @ np.stack([x, T[i], z]) + Q[i])
        return np.vstack(r)
    netz = LEER
    for i in range(glieder): netz = netz + glied.verschoben(0, i * weit * 1.3, 0).gedreht('y', 90 * (i % 2))
    beweglich(fig, name, netz, form, stoff)


# ------------------------------------------------------------ Kleidung und Gepäck
def huellradius(punkte, richtungen):
    """Abstand der gespannten Hülle (2D) vom Ursprung je Richtung."""
    from scipy.spatial import ConvexHull
    e = ConvexHull(punkte).equations
    k = richtungen @ e[:, :2].T
    return np.where(k > 1e-6, -e[:, 2] / np.maximum(k, 1e-6), np.inf).min(1)


def riemen(fig, von, nach, stoff, breite=.045, dicke=.010, ab=.03, name='riemen', knochen=('huefte', 'bauch', 'brust')):
    """Straffer Riemen quer um den Rumpf durch von und nach: (x, z), x in Anteilen der Körpergröße (+ links), z ebenso."""
    f, n = fig.h / 1.7, 64
    A_, B_ = v3(von[0], 0, von[1]) * fig.h, v3(nach[0], 0, nach[1]) * fig.h
    e1, e2 = norm(B_ - A_), v3(0, 1, 0)
    no = np.cross(e1, e2)
    m = fig.g(*RUMPF) > .5
    v = fig.koerper.v[m] - (A_ + B_) / 2
    v = v[np.abs(v @ no) < .03 * f]
    w = np.linspace(0, TAU, n, endpoint=False)
    ri = np.stack([np.cos(w), np.sin(w)], 1)
    r = huellradius(np.stack([v @ e1, v @ e2], 1), ri) + ab * f
    b, d, P = breite * f / 2, dicke * f, np.zeros((n, 6, 3))
    for j, (dr, dn) in enumerate(((0, -b), (d, -b * .85), (d * 1.1, 0), (d, b * .85), (0, b), (-d * .5, 0))):
        P[:, j] = (A_ + B_) / 2 + ((r + dr) * ri[:, 0])[:, None] * e1 + ((r + dr) * ri[:, 1])[:, None] * e2 + no * dn
    k = gitter(P, True, True)
    if (k.normalen() * (k.v - k.v.mean(0))).sum() < 0: k.f = [q[::-1] for q in k.f]
    return fig.teil(name, fig.mit_gewicht(k, 3, list(knochen)), stoff)


def abdraengen(fig, netz, ab, runden=2):
    """Schiebt Stoffpunkte, die der Haut zu nahe kommen, entlang der Hautnormalen auf den Abstand ab (Anteil bei 1,7 m)."""
    from scipy.spatial import cKDTree
    f, a, baum, n = fig.h / 1.7, fig.koerper.normalen(), cKDTree(fig.koerper.v), netz.kopie()
    for _ in range(runden):
        i = baum.query(n.v, 6)[1]
        d = ((n.v[:, None] - fig.koerper.v[i]) * a[i]).sum(2).mean(1)
        n.v += norm(a[i].mean(1)) * np.maximum(ab * f - d, 0)[:, None]
    return n


def schulterkragen(fig, stoff, oben=.845, unten=.70, weite=.05, ab=.035, falten=9, zaddeln=0, tief=.03, mitarm=.8, name='kragen', dicke=.007, nu=96, nv=12, saat=3, offen=0.):
    """Rundum geschlossener Schulterkragen (Gugel, Pelzkragen, Pelerine). zaddeln: Zahl der gezackten Lappen am Saum, offen: Winkel, der vorn frei bleibt."""
    f = fig.h / 1.7
    A_ = np.linspace(np.radians(offen / 2), TAU - np.radians(offen / 2), nu, endpoint=offen > 0)
    ri = np.stack([np.sin(A_), -np.cos(A_)], 1)
    m = (fig.g(*RUMPF) > .5) | ((fig.g(*OBERARME) > .5) & (fig.koerper.v[:, 2] > fig.G['uarm.L'][0][2]))
    v = fig.koerper.v[m]
    ph = np.random.default_rng(saat).uniform(0, TAU, 3)
    r, P = np.zeros(nu), np.zeros((nu, nv, 3))
    for j, t in enumerate(np.linspace(0, 1, nv)):
        z = fig.z(oben + (unten - oben) * t)
        s = v[np.abs(v[:, 2] - z) < .025 * f]
        r = np.maximum(r * .97, huellradius(s[:, :2], ri) + ab * f)
        w = (np.sin(A_ * falten + ph[0]) * .6 + np.sin(A_ * falten * 1.7 + ph[1]) * .4) * .012 * f * t
        zu = tief * f * t ** 4 * np.abs(((A_ * zaddeln / TAU) % 1) * 2 - 1) if zaddeln else 0
        P[:, j] = np.stack([ri[:, 0] * (r + weite * f * t ** 1.5 + w), ri[:, 1] * (r + weite * f * t ** 1.5 + w), np.broadcast_to(z + zu, nu)], 1)
    n = gitter(P, offen == 0)
    if (n.normalen()[:, 2]).mean() < 0: n.f = [q[::-1] for q in n.f]
    n = abdraengen(fig, n, ab)
    n = fig.mit_gewicht(n, 14, ['brust', 'schluessel.L', 'schluessel.R', *OBERARME])
    for q in OBERARME:
        weg = n.w[:, IX[q]] * (1 - mitarm)
        n.w[:, IX[q]] -= weg
        n.w[:, IX['brust']] += weg
    return fig.teil(name, n.verdickt(dicke * f), stoff)


def zopf(punkte, r=.022, n=60, windungen=7, spitze=.35):
    """Dreisträhniger Zopf entlang einer Kurve."""
    P = kurve(punkte, n)
    T = norm(np.gradient(P, axis=0))
    u = norm(np.cross(T, v3(1, 0, 0)))
    w = np.cross(T, u)
    t = np.linspace(0, 1, n)
    d = r * (1 - (1 - spitze) * t)
    z = LEER
    for i in range(3):
        p = t * windungen * TAU / 1.5 + i * TAU / 3
        z = z + rohr(P + w * (np.sin(p) * d * .85)[:, None] + u * (np.sin(2 * p) * d * .42)[:, None], d * .62, 7)
    return z


def koecher(laenge=.56, r=.058, pfeile=10, leder=None, feder='#b8ae98', band=None, saat=0):
    """Köcher, Boden im Ursprung, Öffnung bei +z; Pfeilschäfte mit Federn ragen heraus."""
    rg = np.random.default_rng(saat)
    leder, band = leder or S.leder('#4a3020'), band or S.leder('#241810')
    huelle = drehteil([(0, 0), (r * .78, .0), (r * .82, .03), (r * .92, laenge * .55), (r, laenge), (r * .9, laenge), (r * .85, laenge * .9), (0, laenge * .88)], 20, deckel=False).skaliert(1, .78, 1)
    ringe = sum((ring(r * k, .007, 20, 6, 2.).skaliert(1, .78, 1).verschoben(0, 0, laenge * z) for z, k in ((.06, .84), (.55, .93), (.97, 1.01))), LEER)
    schaft, federn = LEER, LEER
    for i in range(pfeile):
        a, q = rg.uniform(0, TAU), r * .66 * np.sqrt(rg.uniform(0, 1))
        R_ = rot('x', rg.uniform(-7, 7)) @ rot('y', rg.uniform(-7, 7))
        ort, hoch = (np.cos(a) * q, np.sin(a) * q * .75, laenge * .8), rg.uniform(.20, .29)
        schaft = schaft + zylinder((0, 0, 0), (0, 0, hoch), .0055, .0055, 6).matrix(R_, ort)
        for g in (0, 120, 240): federn = federn + umriss([(.004, hoch - .13), (.026, hoch - .115), (.030, hoch - .02), (.004, hoch - .005)], .003).gedreht('z', g + a * 57).matrix(R_, ort)
    return [('koecher', huelle, leder), ('koecherband', ringe, band), ('schaefte', schaft, S.holz('#8a7050')), ('federn', federn, S.tuch(feder))]


def tasche(b=.10, h=.11, t=.045, leder=None, schnalle=None):
    """Gürteltasche mit Klappe, Oberkante im Ursprung, Außenseite -y."""
    leder = leder or S.leder('#4e3422')
    return [('tasche', kasten(b, t, h, .016).verschoben(0, 0, -h / 2) + kasten(b * 1.06, t * .5, h * .55, .010).verschoben(0, -t * .36, -h * .26), leder),
            ('schnalle', kasten(.022, .012, .030, .004).verschoben(0, -t * .66, -h * .48), schnalle or S.eisen(rost=.6))]


def pelz(fig, netz, stoff, laenge=.06, n=3000, richtung=(0, .2, -1), dicke=.006, wo=None, stehen=.5, saat=0, krause=.25, name='pelz'):
    """Haare auf einem Kleidungsstück (netz mit Gewichten)."""
    return Wesen.fell(fig, stoff, laenge, dicke, n, richtung, wo, saat, krause, netz, stehen, name)


def nur_haut(fig, *knochen):
    """Unter Kleidung liegende Haut weglassen: übrig bleiben nur diese Körperteile."""
    fig.t_haut.netz = fig.koerper.teil(fig.g(*knochen) > .02)


HAENDE = tuple(k + s for k in ('hand', 'fingA', 'fingB', 'fingC', 'daumA', 'daumB') for s in ('.L', '.R'))
KOPF = ('kopf', 'kiefer', 'hals')


def wadenwickel(fig, stoff, von=.12, bis=.98, lagen=7, ab=.020, seiten='LR', knochen='uschenkel'):
    """Schräg gewickelte Tuchstreifen um Unterschenkel oder Unterarm."""
    f = fig.h / 1.7
    for q in seiten:
        k = f'{knochen}.{q}'
        a, b = fig.G[k]
        ax, L = richt(a, b), np.linalg.norm(b - a)
        m = fig.g(k) > .4
        v = fig.koerper.v[m] - a
        s, u = v @ ax, norm(np.cross(ax, v3(0, 1, 0)))
        w = np.cross(ax, u)
        r = np.hypot(v @ u, v @ w)
        t = np.linspace(0, 1, lagen * 16)
        z = L * (von + (bis - von) * t)
        p, hb = t * lagen * TAU, L * (bis - von) / lagen * .62
        w0 = np.arctan2(v @ w, v @ u)
        nah = lambda zz, pp: (np.abs(s - zz) < .035 * f) & (np.cos(w0 - pp) > .6)
        rad = np.array([np.percentile(r[nah(zz, pp)], 75) if nah(zz, pp).any() else np.nan for zz, pp in zip(z, p)])
        rad = np.convolve(np.pad(np.where(np.isnan(rad), np.nanmean(rad), rad), 2, 'edge'), np.ones(5) / 5, 'valid') + ab * f * .55 + .004 * f * np.sin(t * lagen * TAU * .5)
        P = np.stack([np.stack([a + ax * (zz + e * hb) + (u * np.cos(pp) + w * np.sin(pp)) * (rr + d * f) for zz, pp, rr in zip(z, p, rad)]) for e, d in ((-1, 0), (0, .007), (1, .003))], 1)
        n = gitter(P)
        aus = n.v - a - np.outer((n.v - a) @ ax, ax)
        if (n.normalen() * aus).sum() < 0: n.f = [x[::-1] for x in n.f]
        n = n.verdickt(.006 * f)
        n.w = fig.w_starr(len(n.v), k)
        fig.teil(f'wickel_{k}', n, stoff)


def koerperpunkt(fig, winkel, hoehe, ab=.02):
    """Punkt am Rumpf: winkel in Grad (0 vorn, 90 links, 180 hinten, -90 rechts), hoehe als Anteil der Körpergröße."""
    A_ = np.radians(np.linspace(-20, 20, 7) + winkel)
    r = fig._bund(fig.z(hoehe), A_)[3] + ab * fig.h / 1.7
    return v3(np.sin(A_[3]) * r, -np.cos(A_[3]) * r, fig.z(hoehe))



def haube(fig, stoff, weit=1.0, tief=.30, zipfel=.35, kinn=.0, hals=.55, name='haube', saat=1, falten=.035):
    """Geschlossene Kapuze um den Kopf: Rand steht um tief vor die Stirn, zipfel zieht den Hinterkopf spitz aus, kinn schließt den Rand vor dem Kinn."""
    m, h = kopfmass(fig)
    nu, nv = 48, 26
    v = np.linspace(0, TAU, nu, endpoint=False)
    P = np.zeros((nu, nv + 1, 3))
    for j in range(nv + 1):
        ph = np.radians(46 + 134 * max(0, j - 1) / (nv - 1))
        eng = .90 if j == 0 else 1.           # umgeschlagener Rand
        x = 1.24 * weit * np.sin(ph) * np.sin(v) * eng
        z = 1.30 * weit * np.sin(ph) * np.cos(v) * eng + .06
        y = np.full(nu, -1.22 * np.cos(ph) * weit + .10 + (.10 if j == 0 else 0))
        vorn = glattstufe(95, 46, np.degrees(ph))
        y = y - tief * vorn * glattstufe(-.2, .9, z) - kinn * vorn * glattstufe(-.3, -1., z)
        spitz = np.exp(-((y - .95) ** 2 + (z - .75) ** 2 + (x * 1.1) ** 2) / .30) * zipfel
        y, z = y + spitz * 1.1, z + spitz * .55
        unten = glattstufe(-.55, -1.25, z)
        z = z - unten * hals
        x, y = x * (1 + .16 * unten), y * (1 + .10 * unten) + .10 * unten
        P[:, j] = np.stack([x, y, z], 1)
    n = gitter(P, True)
    if (n.normalen() * (n.v - (0, .1, 0))).sum() < 0: n.f = [q[::-1] for q in n.f]
    q = n.v * (3.2, 2.2, 1.1)
    n = n.aufgeblasen(falten * fraktal(q, 1., 3, saat)).skaliert(*h).verschoben(*m).verdickt(.007 * fig.h / 1.7)
    n.w = fig.w_starr(len(n.v), 'kopf')
    b = glattstufe(m[2] - .75 * h[2], m[2] - 1.7 * h[2], n.v[:, 2])
    n.w[:, IX['kopf']], n.w[:, IX['brust']] = 1 - b, b
    return fig.teil(name, n, stoff, fein=1)


def schlaefenhaar(fig, stoff, laenge=.22, n=120, dicke=.0055, seiten=(1, -1), krause=.25, saat=4):
    """Strähnen, die unter der Kapuze neben dem Gesicht herausfallen."""
    m, h = kopfmass(fig)
    rg = np.random.default_rng(saat)
    g = np.asarray(seiten, float)[rg.integers(0, len(seiten), n)]
    z = rg.uniform(-.05, .75, n)
    q = np.stack([g * (.93 - .30 * np.clip(z, 0, 1)), rg.uniform(-.72, -.40, n), z], 1)
    d = norm(np.stack([g * .30, np.full(n, -.55), np.full(n, -.8)], 1))
    k = R.straehnen(q * h + m, d, laenge * fig.h / 1.8, dicke * fig.h / 1.8, 8, 3, krause, .95, saat)
    k.w = fig.w_starr(len(k.v), 'kopf')
    b = glattstufe(m[2] - 1.0 * h[2], m[2] - 2.0 * h[2], k.v[:, 2]) * .8
    k.w[:, IX['kopf']], k.w[:, IX['brust']] = 1 - b, b
    return fig.teil('schlaefenhaar', k, stoff, kante=0)


def aufsetzen(fig, h, q, vor, seit=8, ein=0, ferse=0.):
    """Bein so weit beugen, dass sein Fuß auf derselben Höhe steht wie der andere (für Ausfallschritte)."""
    o = 'R' if q == 'L' else 'L'
    tief = lambda s: min((fig.R[k + s] @ fig.G[k + s][i] + fig.ts[k + s])[2] - fig.G[k + s][i][2] for k in ('fuss.', 'zeh.') for i in (0, 1))
    best = None
    for knie in np.linspace(2, 120, 60):
        h.bein(q, vor=vor, seit=seit, ein=ein, knie=knie, fuss=ferse)
        fig.stell(h)
        d = abs(tief(q) - tief(o))
        if best is None or d < best[0]: best = (d, knie)
    return h.bein(q, vor=vor, seit=seit, ein=ein, knie=best[1], fuss=ferse)


def langhaar(fig, stoff, laenge=.55, n=520, dicke=.0075, bis=68, vorn=-.86, welle=.012, eng=.75, ab=.055, saat=5):
    """Glattes langes Haar mit Mittelscheitel: Strähnen laufen am Schädel nach hinten hinter die Ohren und hängen den Rücken hinab. bis: wie weit nach vorn es an den Seiten reicht (Grad von hinten)."""
    m, h = kopfmass(fig)
    f, rg = fig.h / 1.8, np.random.default_rng(saat)
    a = np.radians(rg.uniform(-bis, bis, n))
    s = np.abs(a) / np.radians(bis)
    los = norm(np.stack([np.sign(a) * rg.uniform(.02, .10, n), .35 + (vorn - .35) * s ** .8 + rg.normal(0, .05, n), np.full(n, .78) + .22 * (1 - s)], 1))
    ziel = norm(np.stack([np.sin(a) * .92, np.cos(a) * .92, -.34 - .10 * rg.uniform(0, 1, n)], 1))
    w = np.arccos(np.clip((los * ziel).sum(1), -1, 1))[:, None]
    lage = 1.05 + .10 * rg.uniform(0, 1, n)[:, None]
    P = []
    for t in np.linspace(0, 1, 8): P.append((np.sin((1 - t) * w) * los + np.sin(t * w) * ziel) / np.sin(w) * lage * h + m)
    ende, L, ph = P[-1], laenge * f * rg.uniform(.75, 1.05, n), rg.uniform(0, TAU, n)
    mitte = np.stack([ende[:, 0] * eng, np.maximum(ende[:, 1], m[1] + h[1] * .85) + .02 * f, ende[:, 2]], 1)
    hoehen = np.linspace(fig.z(.52), fig.G['hals'][0][2], 14)
    rv = fig.koerper.v[fig.g(*RUMPF) > .5]
    ruecken = np.array([rv[np.abs(rv[:, 2] - z) < .04 * f, 1].max(initial=0) for z in hoehen]) + ab * f      # Haar liegt außen auf Rüstung und Kleidung
    for t in np.linspace(0, 1, 8)[1:]:
        q = ende + (mitte - ende) * glattstufe(0, .5, t)
        q[:, 2] -= L * t
        q[:, 0] += welle * f * np.sin(ph + t * 7) * t
        q[:, 1] = np.maximum(q[:, 1], np.interp(q[:, 2], hoehen, ruecken) * glattstufe(0, .25, t)) + welle * f * np.cos(ph + t * 6) * t + .02 * f * (lage[:, 0] - 1.05) * 8 * t
        P.append(q)
    P = np.stack(P, 1)
    T = norm(np.gradient(P, axis=1))
    u = norm(np.cross(T, v3(.31, .5, .81)))
    v = np.cross(T, u)
    k = P.shape[1]
    r = dicke * f * np.r_[.7, np.ones(k - 5), .85, .65, .4, .1]
    eck = np.linspace(0, TAU, 3, endpoint=False)
    V = (P[:, :, None] + (np.cos(eck)[:, None] * u[:, :, None] + np.sin(eck)[:, None] * v[:, :, None]) * r[None, :, None, None]).reshape(-1, 3)
    b = np.arange(n)[:, None, None] * k * 3 + np.arange(k - 1)[None, :, None] * 3
    i = np.arange(3)[None, None]
    j = (i + 1) % 3
    haar_ = Netz(V, np.stack([b + i, b + j, b + 3 + j, b + 3 + i], -1).reshape(-1, 4).tolist())
    haar_.w = fig.w_starr(len(V), 'kopf')
    g = glattstufe(m[2] - .8 * h[2], m[2] - 2.4 * h[2], V[:, 2]) * .9
    haar_.w[:, IX['kopf']], haar_.w[:, IX['brust']] = 1 - g, g
    haar_ = fig.teil('langhaar', haar_, stoff, kante=0)
    q = (fig.koerper.v - m) / h
    haut_ = (fig.g('kopf') > .6) & (((q[:, 2] > .52) & (q[:, 1] > -.78)) | ((q[:, 1] > .25) & (q[:, 2] > -.55)))
    fig.teil('haaransatz', fig.huelle(haut_, .010, .006, 4), stoff)
    return haar_


def ueber_beine(fig, wehend, ab=.026, weich=.016):
    """Nachschwingen für Röcke: schiebt danach alle Punkte vor die Oberschenkel, die im Schritt sonst durch den Stoff stoßen. ab: Abstand von der Haut (Anteil bei 1,7 m)."""
    f, stufen, bein_ = fig.h / 1.7, np.linspace(0, 1.2, 13), {}
    for q in 'LR':
        k = 'oschenkel.' + q
        a, b = fig.G[k]
        ax, L = richt(a, b), np.linalg.norm(b - a)
        d = fig.koerper.v[fig.g(k, 'uschenkel.' + q) > .5] - a
        t = d @ ax / L
        r = np.linalg.norm(d - np.outer(t * L, ax), axis=1)
        bein_[k] = a, ax, L, np.array([np.percentile(r[np.abs(t - s) < .06], 80) for s in stufen])

    def fn(ruhe, v, h, phase):
        p = v + wehend(ruhe, v, h, phase)
        for k, (a, ax, L, radius) in bein_.items():
            A_, ax_ = fig.punkt(k, a), fig.R[k] @ ax
            d = p - A_
            t = d @ ax_ / L
            quer = d - np.outer(t * L, ax_)
            r = np.linalg.norm(quer, axis=1)
            n0 = ruhe - a
            n0 = norm(n0 - np.outer(n0 @ ax, ax)) @ fig.R[k].T      # wohin der Punkt in Ruhe vom Bein aus zeigt
            fehlt = r - np.interp(t, stufen, radius) - ab * f
            m = weich * f
            neu = np.where(fehlt < m, m * np.exp(np.minimum(fehlt / m, 1) - 1), fehlt)      # Reihenfolge der Stofflagen bleibt erhalten
            zone = glattstufe(0, .25, t) * glattstufe(1.2, 1.0, t)
            p = p + norm(quer / np.maximum(r, 1e-6)[:, None] + n0) * ((neu - fehlt) * zone)[:, None]
        return p - v
    return fn


def haaransatz(fig, stoff, hoehe=.36):
    """Glatt anliegendes Haar über der Stirn, wo die Kapuze den Schädel nicht bedeckt; in der Mitte ein Scheitel."""
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    fig.teil('stirnhaar', fig.huelle((fig.g('kopf') > .6) & (q[:, 2] > hoehe + .16 * np.exp(-(q[:, 0] / .30) ** 2)), .012, .006, 4), stoff)


def brauen(fig, stoff, hoehe=.13, schraeg=.10, dicke=.0032, n=150, laenge=.020, dicht=.035, saat=6):
    """Augenbrauen als kurze, nach außen gestrichene Haare. hoehe: über der Kopfmitte (halbe Kopfhöhen), schraeg: wie weit sie innen tiefer sitzen als außen."""
    m, h = kopfmass(fig)
    f, rg = fig.h / 1.8, np.random.default_rng(saat)
    g, t = rg.choice([-1, 1], n), rg.uniform(0, 1, n)
    x = g * (.15 + .50 * t)
    z = hoehe + schraeg * (np.sin(np.pi * .62 * t) - .5) + rg.normal(0, dicht, n) * (1 - .7 * t)
    v = fig.koerper.v[fig.g('kopf') > .6]
    v = v[v[:, 1] < m[1] - .4 * h[1]]
    q = np.stack([x * h[0] + m[0], z * h[2] + m[2]], 1)
    d = np.linalg.norm(v[:, None, [0, 2]] - q[None], axis=2)
    y = np.take_along_axis(np.broadcast_to(v[:, 1:2], d.shape), np.argsort(d, 0)[:3], 0).min(0)
    P = np.stack([q[:, 0], y - .001 * f, q[:, 1]], 1)
    r = np.stack([g * 1., np.full(n, -.10) + .5 * t, .55 - 1.0 * t], 1)
    k = R.straehnen(P, r, laenge * f, dicke * f, 5, 3, .18, .1, saat)
    k.w = fig.w_starr(len(k.v), 'kopf')
    return fig.teil('brauen', k, stoff, kante=0)


def gib_los(fig, q, teile, k=1., dreh=0, kipp=0, achse=1, boden=.04):
    """Wie gib(), aber beim Sterben fällt die Waffe aus der Faust und liegt flach (achse: ihre dann senkrechte Achse, 1 = Klinge flach)."""
    dazu = rot('y', kipp) @ rot('z', dreh)
    for name, netz, stoff, *o in teile:
        lokal = netz.v * k

        def form(h, phase, lokal=lokal):
            c, M = fig.griff(q)
            c, F = fallen_gelassen(h, c, M @ dazu, achse, boden)
            return c + lokal @ F.T
        beweglich(fig, name, netz, form, stoff, **(o[0] if o else {}))


def liegend(schwung, boden=.03):
    """Stoffschwung, der beim Sterben zusätzlich zu Boden sinkt (lose Tuchenden, Schleier)."""
    def fn(ruhe, v, h, phase):
        b = h.extra.get('fall', 0.)
        d = schwung(ruhe, v, h, phase) * (1 - b)
        d[:, 2] -= np.maximum(v[:, 2] - boden, 0) * b * .92
        return d
    return fn
