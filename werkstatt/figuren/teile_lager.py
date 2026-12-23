"""Gemeinsames der Lager und Gruben: Stangen und Häute, zerschlissenes Tuch, Pelz, Feuer, Ketten, Räder, Vorräte, Schilde.
Maß wie bei allen Gebäuden: 1 Einheit = 1 Feld, Schauseite nach -Y."""
from kit import *
from kit.bauwerk import *
from kit.figur import Teil
from figuren.teile_e import leuchtmaske
from figuren.teile_f import totenschaedel, vereinfacht

# ---------------------------------------------------------------- Werkstoffe
HOLZ = lambda: S.holz('#5a4530', '#20150c')
ALTHOLZ = lambda: S.holz('#6a5a46', '#2a2016', alt=.8)
KOHLE = lambda: S.holz('#211a16', '#090706', alt=.12)          # verbranntes Holz
STRICK = lambda: S.tuch('#8a7650', '#3a2c1a', faden=300.)
LEINEN = lambda: S.tuch('#94886f', '#544936', dreck=.8)
HAEUTE = lambda: (S.leder('#7a6044', '#33241a', '#a08058'), S.fell('#5a4632', '#8a7050', '#20160e'), S.leder('#5c4632', '#241811', '#8a6a4a'))
ROSTEISEN = lambda: S.eisen(farbe='#77716a', dunkel='#352d27', rost=1.2, rauh=.5)
RUSS = lambda: S.glatt('#0a0806', .95)
TEAM = lambda: S.tuch(team='haupt')
GLUTBETT = lambda: S.lava('#1a1210', '#ff5a14', 9., 7., .16)


@S._merk
def flammenstoff(unten='#ffae52', mitte='#e4590c', oben='#6e1706', staerke=2.1):
    """Feuerzunge: am Fuß hell, nach oben rot und durchscheinend, am Rand ausgefranst (Ruhehöhe des Netzes 0..1)."""
    b = S.Bau('flamme')
    z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs[2]
    kern = b.math('SUBTRACT', 1., b.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing'])
    n = b.rausch(1., 4, .6, .8, b.n('ShaderNodeMapping', {0: b.ort(), 3: (9., 9., 2.6)}).outputs[0])
    hitze = b.math('ADD', b.math('SUBTRACT', b.math('MULTIPLY', kern, .75), b.math('MULTIPLY', z, .95)),
            b.math('MULTIPLY', b.math('SUBTRACT', n, .5), 1.1))
    c = b.misch(b.stufe(hitze, -.35, .12), oben, mitte)
    c = b.misch(b.stufe(hitze, .22, .75), c, unten)
    a = b.math('MULTIPLY', b.stufe(kern, .10, .55),
            b.stufe(b.math('ADD', b.math('SUBTRACT', 1.05, z), b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .9)), .0, .45), klemm=True)
    return leuchtmaske(b.fertig('#050201', 1., glut=b.math('MULTIPLY', b.stufe(hitze, -.4, .8, .35, 1.), staerke), glutfarbe=c, alpha=a), a)

# ---------------------------------------------------------------- Helfer
def an(teile, ort=(0, 0, 0), dreh=0, k=1., kipp=(0, 0)):
    """Baugruppe [(Netz, Stoff)] vergrößern, kippen (um x, um y), um z drehen und an einen Ort setzen."""
    o = tuple(ort) if len(ort) == 3 else (*ort, 0)
    return [(n.skaliert(k).gedreht('x', kipp[0]).gedreht('y', kipp[1]).gedreht('z', dreh).verschoben(*o), s) for n, s in teile]


def ohne_namen(teile):
    """Waffen und Schilde aus kit.ruestung (Name, Netz, Stoff) → (Netz, Stoff)."""
    return [(n, s) for _, n, s in teile]


def gitterlappen(g, saat=0, frass=.22, dick=.012, loecher=.0, zacken=9.):
    """Zerschlissenes Tuch aus einem Gitter (u quer, v von oben 0 nach unten 1): Spalten enden verschieden tief, dazu Löcher."""
    g = np.asarray(g, float)
    nu, nv = g.shape[:2]
    rg = np.random.default_rng(saat)
    u = np.linspace(0, 1, nu)
    lang = 1 - frass * np.clip(.45 + .55 * np.sin(u * zacken * TAU / 2 + rg.uniform(0, 6)) * np.sin(u * zacken * 1.7 + rg.uniform(0,
            6)) + rg.normal(size=nu) * .16, 0, 1)
    t = np.linspace(0, 1, nv)
    h = np.stack([np.stack([np.interp(t * lang[i], t, g[i, :, k]) for k in range(3)], 1) for i in range(nu)])
    N = gitter(h)
    if loecher:
        p = np.stack(np.meshgrid(u, t, indexing='ij'), -1).reshape(-1, 2)
        n = fraktal(np.c_[p[:, 0] * 5, p[:, 1] * 5, p[:, 0] * 0 + saat], 1., 3, saat)
        N = N.teil((n < .62 - loecher) | (p[:, 1] < .08))
    return N.verdickt(dick)


def haengetuch(a, b, lang, saat=0, frass=.22, bausch=.05, wind=(0, 0, 0), dick=.012, loecher=0., nu=34, nv=18):
    """Tuch, das zwischen den Punkten a und b oben befestigt ist und lang tief hängt; wind verschiebt den Saum."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    q = norm(np.cross(b - a, (0, 0, 1)))
    w = np.linalg.norm(b - a)
    g = [[a + (b - a) * u - (0, 0, .06 * w * np.sin(np.pi * u)) + (0, 0,
            -lang * v) + q * bausch * np.sin(u * 11 * max(.6, w) + 1.7 * v + saat) * (.25 + v) + np.asarray(wind) * v ** 1.6
            for v in np.linspace(0, 1, nv)] for u in np.linspace(0, 1, nu)]
    return gitterlappen(g, saat, frass, dick, loecher)


def pelz(netz, n=900, laenge=.10, dicke=.010, richtung=(0, 0, -1), saat=0, wo=None, stehen=.45, krause=.3):
    """Zotteln auf einem Netz; richtung: Vektor, in den das Fell fällt; wo: Maske der Punkte."""
    rg = np.random.default_rng(saat)
    a = netz.normalen()
    m = np.arange(len(netz.v)) if wo is None else np.where(wo(netz.v))[0]
    i = rg.choice(m, n)
    r = np.tile(np.asarray(richtung, float), (n, 1))
    r = norm(r - a[i] * (r * a[i]).sum(1, keepdims=True) * .9)
    return R.straehnen(netz.v[i] + rg.normal(size=(n, 3)) * .01, norm(a[i] * stehen + r), laenge, dicke, 4, 3, krause, .35, saat)


def seil(punkte, r=.016, n=24, glatt=False):
    """Gedrehter Strick entlang einer Kurve."""
    N = rohr(kurve(punkte, n), r, 7)
    return N if glatt else N.genarbt(r * .5, 40, 1)


def wicklung(ort, r, achse=(0, 0, 1), n=4, d=.016):
    """Ein paar Schläge Strick um eine Stange oder einen Balkenstoß."""
    M = ausrichten((0, 0, 1), achse)
    return summe([ring(r, d, 14, 6).gedreht('x', 7 * (-1) ** i).verschoben(0, 0, (i - (n - 1) / 2) * d * 1.7).matrix(M, ort) for i in range(n)])


def kette(a, b, durchhang=.1, glied=.045, dick=.011):
    """Durchhängende Kette zwischen zwei Punkten."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 60)
    P = a + (b - a) * t[:, None] - np.outer(4 * t * (1 - t) * durchhang, (0, 0, 1))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(s[-1] / (glied * 1.35)))
    T = []
    for i in range(n):
        u = (i + .5) / n * s[-1]
        p = np.array([np.interp(u, s, P[:, k]) for k in range(3)])
        d = np.array([np.interp(min(s[-1], u + .02), s, P[:, k]) - np.interp(max(0, u - .02), s, P[:, k]) for k in range(3)])
        T.append(ring(glied * .55, dick, 9, 5).skaliert(.72, 1.25, 1).gedreht('y', 90 * (i % 2)).matrix(ausrichten((0, 1, 0), d), p))
    return summe(T)


def rad(r=.34, breite=.07, speichen=8, bruch=()):
    """Speichenrad mit Eisenreif, Achse entlang x, Mitte im Ursprung. bruch: fehlende Speichen. → [(Netz, Stoff)]"""
    h = drehteil([(r * .86, -breite / 2), (r, -breite / 2), (r, breite / 2), (r * .86, breite / 2), (r * .86, -breite / 2)], 30, deckel=False)
    s = summe([balken((0, 0, 0), (r * .9 * np.cos(a), r * .9 * np.sin(a), 0), breite * .55)
            for i, a in enumerate(np.linspace(0, TAU, speichen, endpoint=False)) if i not in bruch])
    nabe = drehteil([(r * .13, -breite * .9), (r * .20, -breite * .5), (r * .20, breite * .5), (r * .13, breite * .9)], 14)
    reif = drehteil([(r * .99, -breite * .52), (r * 1.05, -breite * .52), (r * 1.05, breite * .52), (r * .99, breite * .52)], 30, deckel=False)
    return [(n.gedreht('y', 90), st) for n, st in ((summe([h, s, nabe]).genarbt(.006, 12), HOLZ()), (reif, ROSTEISEN()))]


def kiste(b=.36, t=.26, h=.24, saat=0):
    """Beschlagene Truhe aus Bohlen, steht auf z = 0. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    k = summe([kasten(b, t, h / 3 * .95, .012).verschoben(0, 0, h / 6 + i * h / 3)
            for i in range(3)] + [kasten(b * 1.04, t * 1.06, .03, .008).gedreht('x', rg.uniform(-2, 2)).verschoben(0, 0, h + .015)])
    e = summe([kasten(.035, t * 1.08, h * 1.02, .006).verschoben(x * b, 0, h / 2 + .012) for x in (-.36, .36)])
    return [(k, HOLZ()), (e, ROSTEISEN())]


def tonne(k=1., st=None):
    """Fass, aufrecht auf z = 0."""
    return [(n.verschoben(0, 0, .275).skaliert(k), s) for n, s in ohne_namen(R.fass(.55, .21, st))]


def sack(k=1., saat=0, liegt=False):
    """Zugebundener Sack."""
    n = drehteil([(0, 0), (.13, .005), (.17, .08), (.155, .20), (.09, .30), (.035, .335), (.055, .39), (.03, .40)], 20)
    n = n.genarbt(.022, 7, saat)
    n = n.gedreht('x', 82).verschoben(0, .15, .13) if liegt else n
    return n.skaliert(k)


def schild(art='rund', k=1.):
    """Schild in Teamfarbe, Mitte im Ursprung, Außenseite nach -y. → [(Netz, Stoff)]"""
    t = {'rund': lambda: R.rundschild(.30), 'dreieck': R.dreieckschild, 'turm': R.turmschild}[art]()
    return [(n.skaliert(k), s) for n, s in ohne_namen(t)]


def schaedel(ort, dreh=0, k=1., kipp=0, zelle=.013):
    """Menschenschädel (schaut nach -y), k = 1 ist etwa ein Fünftelfeld hoch."""
    return totenschaedel(zelle).skaliert(k).gedreht('x', kipp).gedreht('z', dreh).verschoben(*ort)


def knochenstueck(a, b, r=.018):
    """Langer Knochen mit verdickten Enden."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return kapsel(a, b, r, n=8, m=3) + kugel(r * 1.7, 8, 6, a) + kugel(r * 1.7, 8, 6, b)


def scheite(n=6, l=.30, r=.036, hoch=.24, saat=0):
    """Gegeneinandergelehnte Scheite einer Feuerstelle."""
    return summe([stamm((np.cos(a) * l, np.sin(a) * l, .02), (-np.cos(a) * .05, -np.sin(a) * .05, hoch), r, 0, i + saat)
            for i, a in enumerate(np.linspace(0, TAU, n, endpoint=False) + saat)])


def feuerstelle(k=1., saat=0, aus=False):
    """Steinkranz mit Scheiten und Glut; die Flammen kommen als Oberteil (Flammen) dazu. → [(Netz, Stoff)]"""
    kranz = summe([stein((.085, .07, .065), i + saat, .5, 11).gedreht('z', i * 40).verschoben(.36 * np.cos(a), .36 * np.sin(a), .035)
            for i, a in enumerate(np.linspace(0, TAU, 12)[:11])])
    bett = stein((.27, .27, .07), 4, .5, 22).verschoben(0, 0, .02)
    T = [(kranz, S.fels('#5a544a', '#1c1814')), (scheite(6, .27, .036, .22, saat), KOHLE()),
            (bett, S.fels('#2a2624', '#0c0a09') if aus else GLUTBETT())]
    return [(n.skaliert(k), s) for n, s in T]


def plane(r, hoch, saat=0, ausgefranst=.22, falten=1., dick=.014, n=56, m=20, streck=(1., 1.)):
    """Zusammengesunkene Haut oder Zeltbahn: zerknitterter, am Rand zerrissener Haufen um den Ursprung."""
    a = np.linspace(0, TAU, n, endpoint=False)
    rand_ = 1 - ausgefranst * np.clip(.5 + 1.2 * fraktal(np.stack([np.cos(a) * 3, np.sin(a) * 3, a * 0], 1), 1., 3, saat), 0, 1)
    q = np.linspace(.02, 1, m)
    g = np.array([[(np.cos(w) * r * u * k * streck[0], np.sin(w) * r * u * k * streck[1], 0) for u in q] for w, k in zip(a, rand_)])
    N = gitter(g, True)
    v = N.v
    u = np.hypot(v[:, 0] / streck[0], v[:, 1] / streck[1]) / r
    grat = 1 - np.abs(fraktal(v, 2.2 / r, 3, saat + 4)) * 2
    v[:, 2] = np.clip(hoch * (1 - u ** 1.8) * (.55 + .45 * grat) + falten * .05 * (1 - np.abs(fraktal(v, 7., 2, saat + 9)) * 2.4) + .03, .012, None)
    return N.verdickt(dick, innen=False)


def zaunpfahl(ort, h, r=.035, kipp=(0, 0), saat=0):
    """Schiefer, angespitzter Pfahl."""
    return stamm((0, 0, -.08), (0, 0, h), r, .10, saat).gedreht('x', kipp[0]).gedreht('y', kipp[1]).verschoben(*ort[:2],
            ort[2] if len(ort) > 2 else 0)


def standarte(ort, h=1.5, b=.50, l=.80, dreh=0, saat=0, kopf=True, kipp=0, loecher=.06, frass=.24):
    """Querholzbanner auf einem Pfahl: breites, zerrissenes Tuch in Teamfarbe, obenauf ein Schädel. → [(Netz, Stoff)]"""
    T = [(stamm((0, .03, -.08), (0, .03, h), .030, .10, saat), HOLZ()),
            (stamm((-b * .62, 0, h - .16), (b * .62, 0, h - .13), .022, 0, saat + 1), HOLZ()),
            (wicklung((0, .015, h - .15), .042, (0, 0, 1), 4, .012), STRICK())]
    T.append((haengetuch((-b / 2, -.025, h - .16), (b / 2, -.025, h - .135), l, saat, frass, .035, (0, -.05, 0), .012, loecher), TEAM()))
    if kopf: T.append((schaedel((0, -.01, h + .03), 0, .95), S.knochen()))
    return an(T, ort, dreh, 1., (0, kipp))


def firstzelt(b, t, h, stoffe, saat=0, vorn=.30, fehlt=(), falten=.030, ueber=.10, loecher=0.):
    """Zelt mit First entlang y über b × t × h: Bahnen quer über den First (stoffe wechseln sich ab), vorn zurückgeschlagene Eingangsklappen.
    vorn: Breite der Öffnung am Boden (0 = zu), fehlt: Nummern fehlender Bahnen. → [(Netz, Stoff)]"""
    n = len(stoffe)
    T = {}
    def punkt(y, v):   # v -1..1: linker Saum über den First zum rechten
        a = abs(v)
        y_ = -t / 2 - ueber + (t + 2 * ueber) * y
        durch = .05 * h * np.sin(np.pi * y * 3) ** 2 + .05 * h * np.sin(np.pi * y)
        sack = .10 * h * np.sin(np.pi * a) * (.7 + .3 * np.sin(y * 9 + saat))
        welle = falten * a ** 1.5 * np.sin(y * TAU * 5.5 + 2 * a + saat + (v > 0) * 2)
        return (np.sign(v) * (b / 2 * a ** .95 + .02) + np.sign(v) * welle, y_, max(.012, h * (1 - a) - durch * (1 - a) - sack * .6 + .02))
    for i in range(n):
        if i in fehlt: continue
        g = np.array([[punkt((i + x * 1.04) / n, v) for v in np.linspace(-1, 1, 41)] for x in np.linspace(0, 1, 11)])
        N = gitter(g)
        if loecher: q = fraktal(N.v, 4., 3, saat + i); N = N.teil(q < .60 - loecher)
        T.setdefault(id(stoffe[i]), (stoffe[i], []))[1].append(N.verdickt(.014).genarbt(.006, 6, i))
    r = [(summe(l), s) for s, l in T.values()]
    for y, off in ((-t / 2, vorn), (t / 2, 0)):   # Giebelwände: vorn zwei Klappen, hinten geschlossen
        for s in (-1, 1):
            g = []
            for x in np.linspace(0, 1, 13):
                sp = []
                for v in np.linspace(0, 1, 13):
                    auf = off * v ** .8
                    innen, aussen = auf, b / 2 * .97 * v ** .95
                    X = innen + (aussen - innen) * x
                    sp.append((s * X, y - (.13 * (1 - x) ** 2 * v * (off > 0)) + .02 * np.sin(x * 14 + saat) * v,
                            max(.015, h * (1 - v) - .07 * h * (1 - v))))
                g.append(sp)
            r.append((gitter(np.array(g)).verdickt(.012), stoffe[0]))
    r.append((summe([gitter(np.array([[(x * b * .46 * v, y, h * (1 - v) * .9) for v in np.linspace(0, 1, 6)] for x in np.linspace(-1, 1, 8)]))
            for y in (-t / 2 + .16,)]), RUSS()))
    return r


def firstgestaenge(b, t, h, r=.035, kreuz=.30, kaputt=False):
    """Gekreuzte Giebelstangen und Firststange zu firstzelt; kreuz: wie weit die Enden über den First ragen."""
    T = [stamm((0, -t / 2 - .22, h - .02), (0, t / 2 + .22, h - .02), r, 0, 1)]
    for y in (-t / 2 - .06, t / 2 + .06):
        for s in (-1, 1):
            a, o = v3(s * b / 2 * 1.06, y, -.06), v3(0, y, h)
            T.append(stamm(a, o + norm(o - a) * kreuz * (.25 if kaputt and s > 0 and y < 0 else 1), r, .06, int(s + 5 + y * 3)))
    return summe(T)


def leinen_abspannung(paare, r=.010):
    """Zeltleinen mit Heringen: [(oben, unten)]. → (Seile, Pflöcke)"""
    s = summe([rohr([a, (np.asarray(a) + b) / 2 - (0, 0, .03), b], r, 5, 8) for a, b in paare])
    p = summe([zylinder(np.asarray(b) + (0, 0, -.05), np.asarray(b) + norm(np.asarray(b, float) - a) * (.05, .05, 0) + (0, 0, .11), .018, .014,
            7) for a, b in paare])
    return s, p


def gestalt(fig, haltung, ort=(0, 0, 0), dreh=0, k=.72):
    """Mensch in fester Haltung als Teil eines Gebäudes oder einer Kulisse (k = .72 Felder je Meter). → [(Netz, Stoff)]"""
    return an([(Netz(v, t.netz.f), t.stoff) for t, v in zip(fig.teile, fig.punkte(haltung, .3))], ort, dreh, k)

# ---------------------------------------------------------------- Bewegtes
def zungen(ort, r, h, n=9, saat=0):
    """Verteilt n schlanke Feuerzungen auf einen Kreis (Radius r): innen hoch, außen niedrig. → Liste für Flammen"""
    rg = np.random.default_rng(saat)
    l = [(ort[0], ort[1], ort[2], r * .46, h)]
    for i in range(n - 1):
        w, q = i / (n - 1) * TAU * 2 + rg.uniform(-.3, .3), r * (.42 if i % 2 else .80)
        l.append((ort[0] + np.cos(w) * q, ort[1] + np.sin(w) * q, ort[2] - .02, r * rg.uniform(.28, .40),
                h * rg.uniform(.42, .62) * (1.35 if i % 2 else 1.)))
    return l


class Flammen:
    """Züngelndes Feuer als Oberteil mit dirs 1. zungen: [(x, y, z, breite, höhe)]. Die Haltung ist die Zeit im Kreis (0..1)."""
    def __init__(s, zungen, saat=0, stoff=None, funken=10):
        rg = np.random.default_rng(saat)
        s.z = [(np.array(z, float), rg.uniform(0, TAU)) for z in zungen]
        profil = [(.0, -.04), (.62, .04), (.96, .16), (1., .28), (.80, .46), (.52, .64), (.26, .82), (.10, .94), (.0, 1.02)]
        n = [drehteil(profil, 14, deckel=False).skaliert(.30, .30, 1).genarbt(.05, 4., i + saat) for i in range(len(zungen))]
        s.teile = [Teil(f'flamme{i}', q.verschoben(i * .37, i * .21, 0), stoff or flammenstoff()) for i, q in enumerate(n)]
        s.grund = [q.v / (.30, .30, 1) for q in n]
        s.f = rg.uniform(0, 1, (funken, 5))
        if funken: s.teile.append(Teil('funken', summe([stein(.010, i, 0, 5) for i in range(funken)]), S.glut('#ff7a20', '#ffd080', 7.)))
        s.weit = max(np.hypot(*z[:2]) for z in zungen) + .10
        s.h = max(z[2] + z[4] for z in zungen)
    def punkte(s, t, phase=0.):
        r = []
        for v, (z, p) in zip(s.grund, s.z):
            q = v.copy()
            h = np.clip(q[:, 2], 0, 1.1)
            hoch = 1 + .16 * np.sin(TAU * t * 2 + p) + .10 * np.sin(TAU * t + 2 * p)
            zug = np.sin(TAU * (t - .85 * h) + p) * .75 * h ** 1.3 + .30 * np.sin(TAU * (2 * t - 1.6 * h) + 2 * p) * h
            schmal = 1 - .22 * np.sin(TAU * (t - h) + p) * h
            q[:, 0] = (q[:, 0] * schmal + zug * .55) * z[3]
            q[:, 1] = (q[:, 1] * schmal + np.cos(TAU * (t - .7 * h) + p) * .22 * h) * z[3]
            q[:, 2] *= z[4] * hoch
            r.append(q + z[:3])
        if len(s.f):
            f = s.teile[-1].netz
            k = len(f.v) // len(s.f)
            v = f.v.copy()
            for i, (a, b, c, d, e) in enumerate(s.f):
                u = (t + a) % 1
                w = TAU * b
                o = np.array([np.cos(w) * c * s.weit + .10 * np.sin(TAU * (u + d)), np.sin(w) * c * s.weit, s.h * (.35 + u * (.6 + .5 * e))])
                v[i * k:(i + 1) * k] = v[i * k:(i + 1) * k] * (1.5 * np.sin(np.pi * u) + .05) + o
            r.append(v)
        return r


def flackern(n=5):
    """Bewegungen für Flammen: nur Ruhe, im Kreis."""
    return {'idle': (n, lambda t: t)}
