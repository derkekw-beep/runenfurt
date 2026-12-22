"""Gemeinsames der Türme: massives Mauerwerk mit Kern und Eckquadern, Kragsteine, Schießscharten, Wappentücher, Ruß,
Untergrund, Kanonen und ihre Bedienung. Maß wie in kit/bauwerk.py: 1 = 1 Feld, Schauseite -Y."""
from kit import *
from kit.bauwerk import *

HAUT = ('kopf', 'kiefer', 'hals', 'hand.L', 'hand.R') + tuple(f'{k}.{q}' for k in ('fingA', 'fingB', 'fingC', 'daumA', 'daumB') for q in 'LR')


# ------------------------------------------------------------ Werkstoffe
def bruchstein(moos=.10): return S.fels('#8b8576', '#565044', moos, .9, .15, '#4b5230')
def eckstein(moos=.06): return S.fels('#aaa28f', '#6d6555', moos, .9, .12, '#4b5230')
def moertel(): return S.fels('#2a2620', '#14110e', 0., 1.2, .1)
def verbrannt(): return S.fels('#37322d', '#12100e', 0., 1.8, .5)
def eiche(achse=2): return S.holz('#59412b', '#23160d', 1., achse, .55)
def altholz(achse=2): return S.holz('#6a5842', '#2c2118', 1., achse, .75)
def schiefer(): return S.fels('#4b4f55', '#23262a', .16, 2.4, .1, '#4b5230')
def finster(): return S.glatt('#060505', .95)


# ------------------------------------------------------------ Mauerwerk
def gemischt(netz, farben=('#8b8576', '#756e60', '#9d9583'), saat=0, moos=.10, moosfarbe='#4b5230'):
    """Quadermauer Stein für Stein in mehreren Tönen, damit die Fugen auch in Spielgröße zu lesen sind. → [(Netz, Stoff)]"""
    je = 32                                              # Punkte eines Quaders mit gebrochenen Kanten
    ton = np.random.default_rng(saat + 77).choice(len(farben), len(netz.v) // je + 1, p=(.50, .30, .20))
    dunkel = lambda f: '#' + ''.join(f'{int(int(f[i:i + 2], 16) * .62):02x}' for i in (1, 3, 5))
    return [(Netz(netz.v, [t for t in netz.f if ton[t[0] // je] == i]), S.fels(f, dunkel(f), moos, .9, .15, moosfarbe)) for i, f in enumerate(farben)]


def verzogen(netz, profil):
    """Böschung: profil(z) → Faktor, um den Grundrisse in dieser Höhe größer oder kleiner sind."""
    def fn(v):
        r = v.copy()
        r[:, :2] *= profil(v[:, 2])[:, None]
        return r
    return netz.verformt(fn)


def viereck(hx, hy, h, z0=0., lage=.23, block=.40, dicke=.18, saat=0, fehlt=None, tor=None, ecke=(.46, .27), rauh=.010):
    """Vierecksturm aus Quadern mit den Halbmaßen hx, hy → (Mauer, Eckquader, Kern).
    fehlt(seite, x, z) → True lässt Steine weg (Seite 0 vorn, 1 rechts, 2 hinten, 3 links; x läuft auf der Seite nach rechts), tor: (breite, hoehe) in der Mitte der Vorderseite."""
    rg = np.random.default_rng(saat)
    lage = h / round(h / lage)
    waende, quader = [], []
    for s in range(4):
        a, b = (hx, hy) if s % 2 == 0 else (hy, hx)
        weg = (lambda t, z, s=s, a=a: fehlt(s, -a + .1 + t * (2 * a - .2), z)) if fehlt else None
        w = mauer((-a + .1, -b + dicke / 2), (a - .1, -b + dicke / 2), h, lage, block, dicke, saat + s, z0, weg, (.5, *tor) if tor and s == 0 else None, rauh)
        waende.append(w.gedreht('z', 90 * s))
    n = int(round(h / (lage * 1.15)))
    for gx, gy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for j in range(n):
            z = z0 + (j + .5) * h / n
            if fehlt and (fehlt(0 if gy < 0 else 2, gx * hx * (1 if gy < 0 else -1), z) or fehlt(1 if gx > 0 else 3, gy * hy * (1 if gx > 0 else -1), z)): continue
            lx, ly = ecke if (j + (gx > 0) + (gy > 0)) % 2 else ecke[::-1]
            k = kasten(lx * rg.uniform(.92, 1.06), ly * rg.uniform(.92, 1.06), h / n * .97, .030)
            k.v += rg.normal(size=k.v.shape) * rauh * .7
            quader.append(k.verschoben(gx * (hx - lx / 2 + .022), gy * (hy - ly / 2 + .022), z))
    x, y = hx - .05, hy - .05
    kern = gitter(np.array([[(a * x, b * y, z) for z in np.linspace(z0, z0 + h - .02, 16)] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), True, False, True)
    return summe(waende), summe(quader), kern


def rundturm(r, h, z0=0., lage=.225, block=.38, dicke=.18, saat=0, fehlt=None, tuer=None, rauh=.010):
    """Runde Mauer mit dunklem Kern dahinter → (Mauer, Kern)."""
    lage = h / round(h / lage)
    return rundmauer(r, h, lage, block, dicke, saat, z0, 0., fehlt, tuer, rauh), drehteil([(r - .045, z) for z in np.linspace(z0, z0 + h - .02, 16)], 40)


def bresche(netz, orte, r=.35, saat=0):
    """Schwärzt Mauerteile rund um Brandherde: → (unversehrter Teil, verrußter Teil). orte: [(x, y, z)]."""
    n = np.array([np.linalg.norm((netz.v - o) * (1, 1, .55), axis=1) for o in np.asarray(orte, float)]).min(0)
    m = n < r * (1 + .5 * fraktal(netz.v, 4., 3, saat))
    ja = [t for t in netz.f if m[list(t)].mean() > .5]
    nein = [t for t in netz.f if not m[list(t)].mean() > .5]
    return Netz(netz.v, nein), Netz(netz.v, ja)


def geschwaerzt(teile, orte, r=.35):
    """Alle Steinteile in der Nähe der Brandherde verrußen; Tuch, Eisen und Glut bleiben."""
    neu = []
    for n, st in teile:
        if st.name.startswith(('fels', 'holz')):
            a, b = bresche(n, orte, r)
            neu += [(a, st)] * bool(a.f) + [(b, verbrannt())] * bool(b.f)
        else: neu.append((n, st))
    return neu


def kragsteine(p, q, n, z, tief=.24, breit=.13, hoch=.34, seite=1):
    """Reihe dreifach abgetreppter Kragsteine an einer Mauerflucht von p nach q; sie tragen eine Auskragung um tief (seite 1: rechts der Laufrichtung)."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    w = np.degrees(np.arctan2(*(q - p)[::-1]))
    T = []
    for i in range(n):
        o = p + (q - p) * (i + .5) / n
        for j in range(3):
            t = tief * (j + 1) / 3 + .06
            T.append(kasten(breit * (1 - .06 * j), t, hoch / 3 * .98, .018).verschoben(0, -seite * (t / 2 - .06), z - hoch + (j + .5) * hoch / 3).gedreht('z', w).verschoben(o[0], o[1], 0))
    return summe(T)


def kragring(r, n, z, tief=.20, breit=.12, hoch=.30, versatz=0.):
    """Dasselbe rund um einen runden Turm."""
    T = []
    for i in range(n):
        for j in range(3):
            t = tief * (j + 1) / 3 + .06
            T.append(kasten(breit * (1 - .06 * j), t, hoch / 3 * .98, .018).verschoben(0, -(r + t / 2 - .06), z - hoch + (j + .5) * hoch / 3).gedreht('z', (i + versatz) / n * 360))
    return summe(T)


def scharte(ort, winkel=0, h=.42, b=.055, rahmen=True):
    """Schießscharte mit hellem Gewände, ort = Mitte auf der Mauerfläche. → [(Netz, Stoff)]"""
    T = [(kasten(b, .06, h, .006).gedreht('z', winkel).verschoben(*ort), finster())]
    if rahmen:
        g = [kasten(.085, .07, h / 3 * .95, .014).verschoben(s * (b / 2 + .045 + .012 * (j % 2)), .010, (j - 1) * h / 3) for s in (1, -1) for j in range(3)] + [kasten(b + .22, .08, .085, .014).verschoben(0, .008, s * (h / 2 + .04)) for s in (1, -1)]
        T.append((summe(g).gedreht('z', winkel).verschoben(*ort), eckstein()))
    return T


def spitzbogen(b, h, n=9):
    """Umriss (x, z) eines Spitzbogens der Breite b und Höhe h, von links unten über die Spitze nach rechts unten."""
    r = b * .95
    k = h - np.sqrt(max(1e-6, r ** 2 - (r - b / 2) ** 2))
    w = np.linspace(0, np.arccos((r - b / 2) / r), n)
    li = [(-b / 2 + r - r * np.cos(a), k + r * np.sin(a)) for a in w]
    return [(-b / 2, 0)] + li + [(-x, z) for x, z in li[::-1][1:]] + [(b / 2, 0)]


def gewaende(b, h, y, breite_stein=.15, tief=.16, z0=0.):
    """Keilsteine rund um eine spitzbogige Öffnung."""
    P = np.array(spitzbogen(b, h, 7))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(L[-1] / .17)
    T = []
    for i in range(n):
        s = (i + .5) / n * L[-1]
        o, v, z = (np.array([np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1])]) for q in (s, s - .02, s + .02))
        w = np.degrees(np.arctan2(z[1] - v[1], z[0] - v[0]))
        k = kasten(L[-1] / n * .96, tief, breite_stein * (1 + .16 * (i % 2)), .022).verschoben(0, 0, breite_stein / 2)
        T.append(k.gedreht('y', -w).verschoben(o[0], y - tief * .30, z0 + o[1]))
    return summe(T)


def portal(b, h, y, breite_stein=.15, tief=.16, gitter_=0.):
    """Spitzbogiges Tor vor der Fläche y (vorn): Gewände, eisenbeschlagene Torflügel, gitter_: wie weit das Fallgatter herabhängt (0..1)."""
    P = np.array(spitzbogen(b, h, 7))
    halb = len(P) // 2
    innen = lambda x: np.interp(abs(x), P[halb:, 0], P[halb:, 1]) if abs(x) < b / 2 else 0
    m = max(4, int(round(b / .11)))
    nagel = [kugel(.016, 6, 4, (x, y - .088, z)) for z in (h * .18, h * .52) for x in np.linspace(-b * .42, b * .42, 8)]
    band = [kasten(b * .47, .018, .045, .006).verschoben(g * b * .245, y - .078, z) for z in (h * .18, h * .52) for g in (1, -1)]
    ziehring = [ring(.045, .010, 14, 6).gedreht('x', 90).verschoben(g * .07, y - .088, h * .36) for g in (1, -1)]
    T = [(gewaende(b, h, y, breite_stein, tief), eckstein()), (umriss(P[::-1], .04).verschoben(0, y - .012, 0), finster()),
         (summe([kasten(b / m * .93, .05, max(.05, innen(x) - .03), .008).verschoben(x, y - .045, innen(x) / 2) for x in (np.arange(m) + .5) / m * b - b / 2]), eiche()),
         (summe(band + nagel + ziehring), S.schwarzstahl(rost=.6))]
    if gitter_:
        z0 = h * (1 - gitter_)
        st = [zylinder((x, y - .10, z0 - .05), (x, y - .10, innen(x)), .014, None, 6) + zylinder((x, y - .10, z0 - .05), (x, y - .10, z0 - .13), .018, .002, 6) for x in np.linspace(-b / 2 + .07, b / 2 - .07, 6)]
        T.append((summe(st + [kasten(b * .96, .02, .03, .004).verschoben(0, y - .10, z) for z in np.arange(z0 + .02, h * .8, .13)]), S.schwarzstahl(rost=.8)))
    return T


def fuer_karte(teile, k, ort=(0, 0, 0), drehung=0):
    """Gebäudeteile fürs Kartenbild: Felder in Meter umrechnen (Faktor k), um z drehen und verschieben."""
    return [(n.skaliert(k).gedreht('z', drehung).verschoben(*ort), s) for n, s in teile]


def efeu(ort, r, von, bis, hoch, saat=0, dicht=900):
    """Alter Efeu an einem runden Turm (Mitte ort, Halbmesser r) zwischen den Winkeln von und bis (Grad, 0 = vorn), bis hoch hinauf. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    a, t = np.radians(rg.uniform(von, bis, dicht)), rg.uniform(0, 1, dicht)
    P = np.stack([np.sin(a), -np.cos(a), t * hoch], 1)
    strang = np.cos((np.degrees(a) - von) / (bis - von) * TAU * 2.5 + np.sin(t * 5 + saat))          # wächst in Strängen, dazwischen bleibt Mauer frei
    P = P[fraktal(P, 2.6, 3, saat) * 1.1 + .45 * strang + .22 - t * .42 > 0]
    blaetter, hell = [], rg.uniform(0, 1, len(P)) < .30
    for x, y, z in P:
        g = rg.uniform(.040, .072)
        b = Netz(np.array([[0, .010, 0], [.62 * g, 0, .25 * g], [.45 * g, 0, 1.0 * g], [0, -.012, 1.35 * g], [-.45 * g, 0, 1.0 * g], [-.62 * g, 0, .25 * g]]), [(0, 1, 2, 3), (0, 3, 4, 5)])
        d = r + rg.uniform(.015, .055)
        blaetter.append(b.gedreht('x', rg.uniform(8, 38)).gedreht('y', 180 + rg.normal() * 40).gedreht('z', np.degrees(np.arctan2(x, -y)) + rg.normal() * 18).verschoben(x * d, y * d, z))
    ranken = []
    for i in range(7):
        w = np.radians(von + (bis - von) * (i + .5) / 7 + rg.normal() * 3)
        h = hoch * rg.uniform(.45, .95)
        ranken.append(rohr([((r + .012) * np.sin(w + .16 * np.sin(q * 5 + i)), -(r + .012) * np.cos(w + .16 * np.sin(q * 5 + i)), h * q) for q in np.linspace(0, 1, 12)], np.linspace(.024, .008, 12), 5))
    T = [(summe([b for b, f in zip(blaetter, hell) if f]), S.fels('#4f5632', '#2f3520', 0., 2., 0.)), (summe([b for b, f in zip(blaetter, hell) if not f]), S.fels('#363c25', '#1d2114', 0., 2., 0.)), (summe(ranken), eiche(0))]
    return [(n.verschoben(*ort), s) for n, s in T]


# ------------------------------------------------------------ Tuch in Teamfarbe
def zeichen(g=1.):
    """Zeichen von Runenfurt: aufrechter Stein über zwei Wellenbalken. Striche als [(Punkte (x, z), Breite)]."""
    stein_ = [(x * g, z * g) for x, z in ((0, .03), (-.11, .03), (-.12, .22), (-.09, .37), (-.01, .45), (.08, .36), (.13, .18), (.12, .03), (0, .03))]
    return [(stein_, .072 * g), ([(0, .06 * g), (0, .39 * g)], .19 * g),
            ([(-.27 * g, -.20 * g), (-.13 * g, -.10 * g), (0, -.20 * g), (.13 * g, -.10 * g), (.27 * g, -.20 * g)], .062 * g), ([(-.21 * g, -.36 * g), (-.10 * g, -.27 * g), (0, -.36 * g), (.10 * g, -.27 * g), (.21 * g, -.36 * g)], .052 * g)]


def wappentuch(ort, b=.8, l=1.4, winkel=0, risse=.12, saat=0, bild=.8, saum=True, stange=True, falten=.028):
    """Schweres, zerschlissenes Hängetuch mit dunklem Saum und dem Zeichen von Runenfurt. ort = Mitte oben. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    nu, nv = 29, 26
    U, V = np.linspace(-.5, .5, nu), np.linspace(0, 1, nv)
    saumhoehe = 1 - risse * (.35 + .65 * np.abs(np.convolve(rg.normal(size=nu + 2), np.ones(3) / 3, 'valid'))).clip(0, 1.4) + risse * .4 * (1 - np.abs(U) * 2)

    def flaeche(u, t):
        """Lage eines Tuchpunkts: u -0,5..0,5 quer, t 0..1 abwärts."""
        w = np.sin(u * 15 + saat) * .6 + np.sin(u * 27 + saat * 2 + t * 2.) * .4
        return np.stack([u * b * (1 - .05 * t), -.03 - falten * w * (.35 + .65 * t) - .03 * np.sin(t * 2.6) , -t * l], -1)
    T = V[None] * saumhoehe[:, None]
    n = gitter(flaeche(np.repeat(U[:, None], nv, 1), T)).verdickt(.014)
    teile = [(n, S.tuch(team='haupt'))]
    streifen = []
    if saum:
        for g in (1, -1):
            u = np.linspace(g * .5, g * .425, 3)
            s = saumhoehe[-1 if g > 0 else 0]
            p = flaeche(np.repeat(u[:, None], nv, 1), np.repeat(V[None] * s * .985, 3, 0))
            p[..., 1] -= .010
            streifen.append(gitter(p if g < 0 else p[::-1]).verdickt(-.008))
    if bild:
        for P, br in zeichen(bild * b):
            P = np.asarray(P, float)
            P = np.vstack([np.linspace(P[i], P[i + 1], 6)[:-1] for i in range(len(P) - 1)] + [P[-1:]])
            d = norm(np.gradient(P, axis=0))
            q = np.stack([-d[:, 1], d[:, 0]], 1) * br / 2
            R_ = np.stack([P + q, P, P - q])
            p = flaeche(R_[..., 0] / b, .47 - R_[..., 1] / l)
            p[..., 1] -= .012
            streifen.append(gitter(p).verdickt(-.010))
    if streifen: teile.append((summe(streifen), S.tuch('#a8997a', '#5f543f', dreck=.7)))
    if stange: teile.append((zylinder((-b * .58, -.035, .015), (b * .58, -.035, .015), .026, None, 8) + kugel(.040, 8, 6, (-b * .60, -.035, .015)) + kugel(.040, 8, 6, (b * .60, -.035, .015)), eiche(0)))
    return [(m.gedreht('z', winkel).verschoben(*ort), s) for m, s in teile]


def ueberwurf(x, y, z, b=.6, vorn=.45, hinten=.25, tief=.30, winkel=0, saat=0, st=None):
    """Tuch, das über eine Brüstung hängt: vorn (-y) um vorn herab, hinten um hinten; tief: Mauerdicke."""
    rg = np.random.default_rng(saat)
    U, W = np.linspace(-.5, .5, 17), np.linspace(0, 1, 27)
    L = vorn + tief + hinten
    P = np.zeros((17, 27, 3))
    zf = 1 - .16 * rg.uniform(0, 1, 17)
    for i, u in enumerate(U):
        s = -vorn * zf[i] + W * (L - vorn * (1 - zf[i]))
        w = (np.sin(u * 16 + saat) + .5 * np.sin(u * 31 + 1)) * .018
        zz = np.where(s < 0, s, np.where(s > tief, -(s - tief), .012))
        yy = np.where(s < 0, -tief / 2 - .025 - w * np.clip(-s * 5, 0, 1), np.where(s > tief, tief / 2 + .025 + w * np.clip((s - tief) * 5, 0, 1), s - tief / 2))
        P[i] = np.stack([np.full(27, u * b), yy, zz], 1)
    return (gitter(P[::-1]).verdickt(-.014).gedreht('z', winkel).verschoben(x, y, z), st or S.tuch(team='haupt'))


def rundkrone(r, z, brust=.20, zinne=.26, n=9, saat=0, fehlt=None, weg=(), breit=.30, dicke=.19, versatz=0.):
    """Brüstung mit Zinnen auf einem runden Turm (Außenradius r), Fuß bei z."""
    return summe([rundmauer(r, brust, brust, .30, dicke, saat, z, 0., fehlt), zinnen_rund(r, z + brust - .02, n, breit, zinne, dicke, saat, weg).gedreht('z', versatz)])


def kegeldach(ort, r, hoch, saat=0, loch=None):
    """Steiles Schieferdach mit Bleispitze; loch(u, v) → True: dort fehlen Schindeln und die Sparren liegen frei. → [(Netz, Stoff)]"""
    x, y, z = ort
    T = [(ziegeldach(0, 0, 0, hoch, schindel=(.12, .17), saat=saat, fehlt=loch, art='kegel', r=r), schiefer()), (drehteil([(r * .10, hoch * .88), (r * .05, hoch * 1.0), (.012, hoch * 1.16), (0, hoch * 1.18)], 10, deckel=False), S.schwarzstahl(rost=.5))]
    if loch: T += [(summe([balken((np.cos(a) * r * .96, np.sin(a) * r * .96, .0), (0, 0, hoch * .97), .045) for a in np.linspace(0, TAU, 14, endpoint=False)] + [ring(r * (1 - t) * .95, .020, 24, 5).verschoben(0, 0, hoch * t) for t in (.05, .35, .65)]), verbrannt())]
    else: T.append((drehteil([(r * .97, .0), (.0, hoch * .97)], 30), eiche()))
    return [(n.verschoben(x, y, z), s) for n, s in T]


# ------------------------------------------------------------ Feuer
def flamme(ort, k=1., saat=0, zungen=9):
    """Loderndes Feuer aus einzelnen Zungen, gut .35 k hoch."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(zungen):
        a, q, h, w = rg.uniform(0, TAU), .055 * np.sqrt(rg.uniform(0, 1)), rg.uniform(.15, .36), rg.uniform(0, TAU)
        P = [(np.cos(a) * q, np.sin(a) * q, 0), (np.cos(a) * q * 1.3 + .02 * np.cos(w), np.sin(a) * q * 1.3, h * .35), (np.cos(a) * q * .6 + .03 * np.cos(w + 1), np.sin(a) * q * .6, h * .70), (np.cos(w) * .04, np.sin(w) * .02, h)]
        T.append(rohr(P, [.020, .034, .020, .002], 7, 12))
    return summe(T).skaliert(k).verschoben(*ort), S.glut('#e8400a', '#ffa93c', 1.5, 7.)


def wandfackel(ort, k=1., saat=0):
    """Pechfackel in einem eisernen Halter vor der Wand. → [(Netz, Stoff)]"""
    x, y, z = ort
    return [(rohr([(x, y + .05, z), (x, y - .03, z + .01), (x, y - .06, z + .12 * k)], .014 * k, 6, 8) + ring(.034 * k, .010 * k, 12, 6).verschoben(x, y - .06, z + .14 * k), S.schwarzstahl()),
            (zylinder((x, y - .055, z - .02), (x, y - .075, z + .24 * k), .020 * k, .030 * k, 8), eiche()), flamme((x, y - .075, z + .23 * k), .85 * k, saat)]


def feuerkorb(ort, k=1., saat=0):
    """Eiserner Korb voll glühender Scheite. → [(Netz, Stoff)]"""
    x, y, z = ort
    st = [rohr([(np.cos(a) * .07, np.sin(a) * .07, .0), (np.cos(a) * .12, np.sin(a) * .12, .10), (np.cos(a) * .15, np.sin(a) * .15, .24)], .010, 5, 7) for a in np.linspace(0, TAU, 9, endpoint=False)]
    korb = summe(st + [ring(r, .011, 20, 5).verschoben(0, 0, h) for r, h in ((.075, .01), (.122, .10), (.150, .22))] + [zylinder((0, 0, -.30), (0, 0, .0), .022, None, 8)])
    scheite = summe([balken((np.cos(a) * .11, np.sin(a) * .11, .10 + .02 * i), (-np.cos(a) * .10, -np.sin(a) * .10, .15 + .02 * i), .045) for i, a in enumerate((.2, 1.3, 2.4, 3.6))])
    T = [(korb, S.schwarzstahl(rost=.7)), (scheite, S.lava('#1a1210', '#ff5a10', 14., 5., .16)), flamme((0, 0, .16), 1.25, saat, 13)]
    return [(n.skaliert(k).verschoben(x, y, z), s) for n, s in T]


def setzschild(k=.62):
    """Mannshoher Schild in Teamfarbe, Mitte im Ursprung, Außenseite -y. → [(Netz, Stoff)]"""
    return [(n.skaliert(k), s) for _, n, s in R.turmschild(.60, .86)]


def liegt(teile, ort, winkel=0, kipp=80):
    """Dinge, die umgestürzt im Schutt liegen: nach hinten gekippt, um z gedreht, an den Ort geschoben."""
    return [(n.gedreht('x', -kipp).gedreht('z', winkel).verschoben(*ort), s) for n, s in teile]


# ------------------------------------------------------------ Umgebung
def grund(r, saat=0, gras=170, kiesel=26, frei=None, farbe=('#4d4233', '#2a231a')):
    """Festgetretener Boden rund um den Bau: Erde, Kiesel, ein paar dürre Grasbüschel am Mauerfuß. frei: Halbmaß des Baus. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat + 40)
    T = [(dreck(r, saat, .05), S.fels(*farbe, .06, 2.6, .25))]
    f = frei or r * .8
    a, q = rg.uniform(0, TAU, kiesel), rg.uniform(f, r * .98, kiesel)
    T.append((summe([stein((s, s * .8, s * .6), i, .4, 9).verschoben(x, y, .03) for i, (x, y, s) in enumerate(zip(np.cos(a) * q, np.sin(a) * q, rg.uniform(.020, .065, kiesel)))]), S.fels('#6f695c', '#38332b', .1, 2.)))
    if gras:
        nester = rg.uniform(0, TAU, 9)
        a = nester[rg.integers(0, 9, gras)] + rg.normal(0, .10, gras)
        q = rg.uniform(f * .98, r * .95, gras)
        w = np.stack([np.cos(a) * q, np.sin(a) * q, np.full(gras, .02)], 1)
        T.append((R.straehnen(w, np.tile([0, 0, 1.], (gras, 1)), .15, .007, 5, 3, .9, .4, saat), S.haar('#4f5230', '#8a8154')))
    return T


def kugelstapel(ort, r=.075, n=3, st=None):
    """Pyramide aus Kanonenkugeln."""
    x, y, z = ort
    T = [kugel(r, 12, 8, (x + (i - (m - 1) / 2) * 2 * r, y + (j - (m - 1) / 2) * 2 * r, z + r + (n - m) * r * 1.42)) for m in range(n, 0, -1) for i in range(m) for j in range(m)]
    return (summe(T), st or S.schwarzstahl(rost=.7, rauh=.5))


def faesser(orte, k=1.):
    """Pulverfässer an [(x, y, z)] (Boden des Fasses)."""
    a, b = R.fass(.34 * k, .13 * k)
    return [(summe([a[1].gedreht('z', i * 50).verschoben(x, y, z + .17 * k) for i, (x, y, z) in enumerate(orte)]), a[2]), (summe([b[1].verschoben(x, y, z + .17 * k) for x, y, z in orte]), b[2])]


def schanzkorb(ort, r=.22, h=.46, saat=0):
    """Geflochtener Korb voll Erde und Steine. → [(Netz, Stoff)]"""
    x, y, z = ort
    n, m = 18, 11
    a = np.linspace(0, TAU, n * 3, endpoint=False)
    ruten = []
    for j in range(m):
        t = (j + .5) / m
        rr = r * (1 + .05 * np.sin(t * 9 + saat)) + .016 * np.cos(a * n / 2 + np.pi * (j % 2))
        ruten.append(rohr(np.stack([np.cos(a) * rr, np.sin(a) * rr, np.full(len(a), t * h)], 1).tolist() + [[rr[0], 0, t * h]], h / m * .50, 5, deckel=False))
    pfosten = summe([zylinder((np.cos(b) * r, np.sin(b) * r, -.02), (np.cos(b) * r, np.sin(b) * r, h * (1.10 + .06 * np.sin(b * 5 + saat))), .016, .010, 6) for b in np.linspace(0, TAU, n // 2, endpoint=False)])
    return [(drehteil([(r * .97, 0), (r * .97, h * .9), (r * .5, h * 1.0), (0, h * 1.04)], 20, deckel=False).genarbt(.03, 9., saat).verschoben(x, y, z), S.fels('#4d4233', '#2a231a', .1, 2.6, .2)),
            ((summe(ruten) + pfosten).verschoben(x, y, z), S.holz('#7a6345', '#32241a', 1.4, 2, .5)), (steine((x, y), r * .7, 7, (.04, .08), saat, .03).verschoben(0, 0, z + h * .95), bruchstein())]


def balkenschutt(r, n, saat=0, d=.10, lang=(.6, 1.2), hoch=.35):
    """Kreuz und quer liegende, geborstene Balken."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(n):
        a, w, q = rg.uniform(0, TAU), rg.uniform(0, TAU), r * np.sqrt(rg.uniform(0, 1))
        L, m = rg.uniform(*lang) / 2, np.array([np.cos(a) * q, np.sin(a) * q, hoch * (1 - q / r) + .10])
        e = np.array([np.cos(w), np.sin(w), rg.uniform(-.35, .35)]) * L
        a_, b_ = m - e, m + e
        a_[2], b_[2] = max(a_[2], .05), max(b_[2], .05)
        T.append(balken(a_, b_, d * rg.uniform(.8, 1.1)))
    return summe(T)


# ------------------------------------------------------------ Kanonen (Maß: Meter der Bedienung; Lauf zeigt nach -Y, Schildzapfen im Ursprung)
def rohrlauf(l=1.9, r=.17, reifen=(), wulst=1.):
    """Geschützrohr mit Bodenstück, Traube, Friesen, Mündungskopf und Schildzapfen → (Rohr, Seele). reifen: zusätzliche Eisenringe (0 hinten … 1 Mündung)."""
    h, v = -.42 * l, .58 * l
    p = [(0, h - .30 * r * wulst), (r * .30, h - .26 * r), (r * .38, h - .05), (r * .26, h + .02), (r * .55, h + .05), (r * 1.10, h + .09), (r * 1.20, h + .13), (r * 1.20, h + .18), (r * 1.08, h + .20),
         (r * 1.02, -.08 * l), (r * 1.10, -.07 * l), (r * 1.10, -.035 * l), (r * .96, -.03 * l), (r * .84, .26 * l), (r * .93, .27 * l), (r * .93, .30 * l), (r * .80, .31 * l), (r * .74, .48 * l), (r * .84, .50 * l), (r * 1.02, .545 * l), (r * 1.04, .57 * l), (r * .94, v), (r * .60, v), (r * .56, v - .05), (r * .56, v - .22), (0, v - .22)]
    n = drehteil(p, 32, deckel=False)
    n = n + summe([ring(r * (1.05 - .30 * t), r * .10, 30, 7, 1.5).verschoben(0, 0, h + .12 + t * (v - h - .2)) for t in reifen]) if reifen else n
    zapfen = zylinder((-r * 1.65, 0, 0), (r * 1.65, 0, 0), r * .36, None, 14, .012)
    seele = zylinder((0, 0, v - .24), (0, 0, v - .012), r * .555, None, 18)
    return n.gedreht('x', 90) + zapfen, seele.gedreht('x', 90)


def blocklafette(l=1.35, b=.46, hoch=.50, rad=.17):
    """Schwere Räderlafette aus Eichenbohlen: abgetreppte Wangen, vier Blockräder, Richtkeil → (Holz, Eisen, Räder)."""
    d = .10
    stufen = [(-l * .40, .0), (-l * .40, hoch * .99), (-l * .12, hoch * .99), (-l * .12, hoch * .86), (l * .12, hoch * .86), (l * .12, hoch * .66), (l * .32, hoch * .66), (l * .32, hoch * .46), (l * .52, hoch * .46), (l * .52, 0)]
    wange = umriss([(x, z) for x, z in stufen[::-1]], d, .014).gedreht('z', 90)
    holz = summe([wange.verschoben(g * b / 2, 0, -hoch * .92) for g in (1, -1)] + [kasten(b + .30, .13, .13, .015).verschoben(0, y, -hoch * .92 + .02) for y in (-l * .27, l * .36)] + [kasten(b - .06, .10, .16, .012).verschoben(0, -l * .25, -hoch * .55), kasten(b * .55, .30, .12, .015).gedreht('x', 10).verschoben(0, l * .30, -hoch * .42)])
    eisen = summe([kasten(d * 1.15, .05, hoch * .62, .006).verschoben(g * b / 2, y, -hoch * .60) for g in (1, -1) for y in (-l * .34, l * .20)] + [ring(.105, .022, 16, 6).skaliert(1, 1, 1.6).gedreht('y', 90).verschoben(g * b / 2, 0, 0) for g in (1, -1)] + [kugel(.022, 7, 5, (g * (b / 2 + d * .55), y, z)) for g in (1, -1) for y, z in ((-l * .34, -.12), (-l * .34, -.30), (l * .20, -.22), (l * .20, -.36), (l * .42, -.34))] + [ring(.05, .013, 14, 6).gedreht('y', 90).verschoben(g * (b / 2 + d * .65), l * .42, -hoch * .60) for g in (1, -1)])
    raeder = summe([zylinder((g * (b / 2 + .06), y, 0), (g * (b / 2 + .16), y, 0), rad, None, 18, .015).verschoben(0, 0, -hoch * .92 + .02) for g in (1, -1) for y in (-l * .27, l * .36)])
    naben = summe([zylinder((g * (b / 2 + .15), y, 0), (g * (b / 2 + .20), y, 0), rad * .30, None, 10, .008).verschoben(0, 0, -hoch * .92 + .02) for g in (1, -1) for y in (-l * .27, l * .36)])
    return holz, eisen + naben, raeder


def geschuetz(l=1.9, r=.17, metall=None, reifen=(), hoch=.72, neig=0., rueck=.34, b=None):
    """Kanone samt Lafette als Ding; Haltung ist ein Wörterbuch: rueck 0..1 (Rücklauf), kipp 0..1 (Mündung schlägt hoch)."""
    lauf, seele = rohrlauf(l, r, reifen)
    holz, eisen, raeder = blocklafette(l * .72, b or r * 2.9, hoch * .72, hoch * .24)
    neige = lambda n: n.gedreht('x', neig).verschoben(0, 0, hoch)
    fest = lambda n: n.verschoben(0, 0, hoch)

    def bewegung(g, h):
        w = rot('x', -5. * h.get('kipp', 0.)) if g == 'lauf' else np.eye(3)
        o = np.array([0, 0, hoch])
        return w, o - w @ o + np.array([0, rueck * h.get('rueck', 0.), .02 * h.get('kipp', 0.)])
    return Ding([('lauf', neige(lauf), metall or S.bronze(), 'lauf'), ('seele', neige(seele), finster(), 'lauf'), ('wangen', fest(holz), eiche(1), 'lafette'), ('beschlag', fest(eisen), S.schwarzstahl(rost=.6), 'lafette'), ('raeder', fest(raeder), eiche(0), 'lafette')], bewegung, hoch)


# ------------------------------------------------------------ Geschützbedienung
def haltung_an(fig, h, q, punkt, stiel=(0, 0, 1), pol=(.7, .5, -1)):
    """Faust q an einen Ort in Figurenmetern legen (Welt, nicht Schulterrahmen)."""
    g = 1 if q == 'L' else -1
    h.frei(q)
    fig.stell(h)
    arm = np.linalg.norm(fig.G['uarm.' + q][0] - fig.G['oarm.' + q][0]) + np.linalg.norm(fig.G['hand.' + q][0] - fig.G['uarm.' + q][0])
    return h.greif(q, (np.asarray(punkt, float) - fig.P['oarm.' + q]) / arm * (g, 1, 1), np.asarray(stiel, float) * (g, 1, 1), 'welt', pol)


def luntenstock():
    """Gabelstock mit glimmender Lunte; die Glut sitzt .46 über dem Griff."""
    hz = eiche()
    gabel = rohr([(0, 0, .24), (.07, 0, .34), (.02, 0, .44)], [.014, .012, .006], 7, 10) + rohr([(0, 0, .24), (-.05, 0, .32), (-.02, 0, .38)], [.014, .010, .005], 7, 10)
    return [('stock', R.stiel(-.78, .26, .017, 0, 8), hz), ('gabel', gabel, S.schwarzstahl()), ('lunte', rohr([(.02, 0, .44), (.01, .02, .30), (.03, .01, .14), (0, .03, -.02)], .013, 6, 14), S.tuch('#8a7a5c')),
            ('glimmt', stein(.030, 3, 0, 8).verschoben(.022, 0, .46), S.glut('#ff6a18', '#ffd27a', 5.))]


def ansetzer():
    """Ladestock mit Holzkolben."""
    return [('stange', R.stiel(-.80, .95, .019, 0, 8), eiche()), ('kolben', zylinder((0, 0, .90), (0, 0, 1.12), .070, .070, 14, .012), altholz()), ('wischer', zylinder((0, 0, -.96), (0, 0, -.76), .055, .060, 12, .015).genarbt(.012, 30.), S.fell('#8a7f6c', '#b0a48c', '#3a3228'))]


def meister_haltungen(m, ort, loch):
    """Geschützmeister, der links hinter dem Rohr bei ort (x, y) steht: (Ruhe, zündet am Zündloch loch, weicht geduckt aus)."""
    grundstand = lambda vor, dreh, kopf_, w: Haltung().rumpf(vor, dreh=dreh).kopf(4, dreh=kopf_).dreh('huefte', 'z', w)
    ruhe = grundstand(5, 6, -10, 48).bein('L', vor=12, knie=12, seit=9).bein('R', vor=-10, knie=10, seit=9)
    haltung_an(m, ruhe, 'R', (-.10, -.38, 1.08), (.25, -.1, 1)).arm('L', vor=20, seit=18, beuge=66).faust('R').faust('L', .6)
    ziel = np.array([loch[0] - ort[0], loch[1] - ort[1], loch[2]])
    d = norm(ziel - (.12, -.26, loch[2] - .10))
    zuend = grundstand(18, 8, -6, 52).bein('L', vor=22, knie=24, seit=10).bein('R', vor=-14, knie=14, seit=10)
    haltung_an(m, zuend, 'R', ziel - d * .53, d).arm('L', vor=-14, seit=30, beuge=30).faust('R').faust('L', .3)
    weg_ = grundstand(-8, -22, 26, 40).bein('L', vor=8, knie=20, seit=14).bein('R', vor=-22, knie=26, seit=12).wurzel(-.10, .04)
    haltung_an(m, weg_, 'R', (-.32, -.28, 1.05), (.10, -.3, 1)).arm('L', vor=100, seit=22, beuge=100).faust('R').faust('L', .5)
    return ruhe, zuend, weg_


def kanonier(art='meister', hoehe=1.8):
    """Geschützbedienung: 'meister' mit Kesselhut, Brustblech und Rock in Teamfarbe, 'knecht' barhäuptig mit Bundhaube, Lederschürze und Ärmelbinden in Teamfarbe."""
    team, leder = S.tuch(team='haupt'), S.leder('#4a3222', boden=.12)
    ernst = Gesicht().kantig(.5).braue(.4).nase(.1, .2, .1)
    fig = Mensch('mann', hoehe=hoehe, haut=S.haut('#a87a5c', '#8f5038', '#4d3224', .55, .75, falten=.5), formen=ernst, masse={'kopf': 1.18, 'hand': 1.32, 'brust': (1., 1.12, 1.14), 'bauch': (1., 1.12, 1.15), 'oarm': (1., 1.22), 'uarm': (1., 1.24), 'oschenkel': (.92, 1.12), 'uschenkel': (.92, 1.16), 'fuss': 1.2})
    fig.teil('augen', fig.augen, S.auge('#3a3226', '#b3a893'))
    hose(fig, S.tuch('#4a4136', '#231d16'), .014, 1.9)
    stiefel(fig, S.leder('#2e2018', boden=.14), .55, .015, stulpe=.05)
    if art == 'meister':
        hemd(fig, team, .024, 1.75, .50, .01)
        fig.teil('rock', fig.rock(.61, .33, weite=.10, falten=9, ab=.032, nu=64), team, schwung=wehen(.02))
        brustplatte(fig, S.eisen(rost=.6), .040, True, 12)
        fig.teil('gurt', fig.guertel(.60, .055, ab=.052), leder)
        helm(fig, 'haube', S.kette(), 1.12)
        helm(fig, 'kessel', S.eisen(farbe='#8f9398', dunkel='#474a4e', rost=.6), leder, 1.22, hebe=.08)
        haare(fig, S.haar('#4a3a2c', '#8a7862'), .10, .006, 260, 'unten', 'bart', krause=.25)
    else:
        hemd(fig, S.tuch('#8a7c64', '#4a402f'), .020, 1.25, .50, .0)
        fig.teil('schurz', fig.rock(.70, .27, weite=.08, falten=5, ab=.040, bogen=(-72, 72), nu=36), S.leder('#6a4a30', '#2c1b10', boden=.2), schwung=wehen(.01))
        fig.teil('schurzband', fig.guertel(.615, .040, ab=.048), leder)
        fig.teil('schoss', fig.rock(.61, .40, weite=.07, falten=8, ab=.026, nu=60), team, schwung=wehen(.015))
        R.kapuze(fig, team, 1.16, .02, .04)
        haare(fig, S.haar('#2e2219', '#5a4636'), .05, .006, 240, 'unten', 'bart', krause=.3)
    handschuh(fig, S.leder('#5a3f2a'), .35, .010)
    haut_unter_kleidung_weg(fig)
    return fig


class Gruppe:
    """Haltungen eines Verbunds: Männern je eine Haltung, einem Ding (Geschütz) sein Wörterbuch."""
    def __init__(s, *h): s.glied = list(h)


def ruecklauf(t, hart=.25):
    """Geschütz während des Schusses: schlägt zurück und wird langsam wieder vorgezogen."""
    if t < hart: return dict(rueck=t / hart, kipp=t / hart)
    a = min(1, (t - hart) / (1 - hart))
    return dict(rueck=1 - .55 * a, kipp=max(0., 1 - 2.5 * a))


def haut_unter_kleidung_weg(fig, *mehr):
    """Nur Kopf und Hände behalten ihre Haut, der Rest liegt unter Stoff und würde sonst durchstechen."""
    fig.t_haut.netz = fig.koerper.teil(fig.g(*HAUT, *mehr) > .02)
