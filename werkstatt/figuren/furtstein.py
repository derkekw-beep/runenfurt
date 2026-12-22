"""Furtstein: uralter, schief stehender Runenstein auf einem Felssockel im Fluss. Die tief eingeschlagenen Runen sind Teamfläche und
Leuchtmaske zugleich – im Spiel glühen sie in der Farbe dessen, der den Stein hält. Am Fuß Schilf und alte Opfergaben."""
from figuren.teile_tuerme import *

TIEFE = .040                                             # Tiefe der Rillen
LAGE = lambda n: n.gedreht('x', -10).gedreht('y', 9).gedreht('z', -4).verschoben(.02, .06, .22)     # so schief steht der Stein


@S._merk
def runenlicht():
    """Grund der Rillen: neutral grau leuchtend, in Team- und Leuchtmaske."""
    b = S.Bau('runen')
    return b.fertig('#1c1c1c', .8, glut=b.stufe(b.rausch(7, 4, .6), .32, .68, .45, .95), glutfarbe='#e6e6e6', team='haupt')


def striche():
    """Alle Rillen als Strecken ((x0, z0), (x1, z1), halbe Breite) auf der Vorderseite."""
    T = []
    for P, br in zeichen(.50):
        T += [((a[0], a[1] + 1.02), (b[0], b[1] + 1.02), br * .56) for a, b in zip(P, P[1:])]
    w = np.radians(np.linspace(0, 360, 25))
    T += [((.305 * np.sin(a), 1.02 + .315 * np.cos(a)), (.305 * np.sin(b), 1.02 + .315 * np.cos(b)), .019) for a, b in zip(w, w[1:])]
    # Drei Runen darunter, jede aus geraden Kerben
    runen = [[((0, 0), (0, .10)), ((0, .26), (.085, .18)), ((.085, .18), (0, .10)), ((0, .10), (-.085, .18)), ((-.085, .18), (0, .26))],
             [((-.075, 0), (-.075, .24)), ((.075, 0), (.075, .24)), ((-.075, .24), (.075, 0)), ((.075, .24), (-.075, 0))],
             [((0, 0), (0, .26)), ((-.08, .05), (.08, .10)), ((-.08, .16), (.08, .21))]]
    for (x, z), r in zip(((-.235, .335), (.0, .30), (.235, .345)), runen):
        T += [((a[0] + x, a[1] + z), (b[0] + x, b[1] + z), .023) for a, b in r]
    return T


def runenstein():
    """→ (Stein, Rillengrund) in Ruhelage aufrecht, Fuß bei z = 0."""
    schnitte = [(v3(.55, -.10, .83), 1.42), (v3(-.75, .15, .64), 1.24), (v3(.10, .55, .83), 1.52), (v3(.92, -.35, .18), .53), (v3(-.95, -.28, .10), .48)]

    def roh(p):
        t = np.clip(p[..., 2] / 1.5, 0, 1)
        h = np.stack([.46 - .09 * t + .03 * np.sin(p[..., 2] * 5), .27 - .06 * t, np.full(t.shape, .85)], -1)
        q = np.abs(p - (0, 0, .70)) - h + .10
        d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - .10
        for n, a in schnitte: d = np.maximum(d, p @ (n / np.linalg.norm(n)) - a)
        return d + fraktal(p, 2.1, 3, 5) * .040 + fraktal(p, 9., 3, 8) * .012

    def rille(p):
        d = np.full(p.shape[:-1], 9.)
        x = p[..., [0, 2]]
        for a, b, w in STRICHE:
            a, b = np.array(a), np.array(b)
            e = b - a
            t = np.clip(((x - a) @ e) / (e @ e), 0, 1)
            d = np.minimum(d, np.linalg.norm(x - a - t[..., None] * e, axis=-1) - w)
        return np.where(p[..., 1] < 0, d, 9.)
    STRICHE = striche()

    def fertig(p):
        d = roh(p)
        nah = np.abs(d) < .10
        r = np.full(d.shape, 9.)
        r[nah] = rille(p[nah])
        return np.maximum(d, -np.maximum(r, -(d + TIEFE)))
    n = sdf_netz(fertig, (-.62, -.46, -.12), (.62, .46, 1.62), .0145, 1)
    tief = (roh(n.v) < -TIEFE * .50) & (rille(n.v) < .012)
    grund_ = [t for t in n.f if tief[list(t)].sum() >= 2]
    rest = [t for t in n.f if not tief[list(t)].sum() >= 2]
    return Netz(n.v, rest), Netz(n.v, grund_)


def kette(ort_fn, glieder, r=.034, dick=.011):
    """Grobe Kette entlang ort_fn(0..1)."""
    P = np.array([ort_fn(t) for t in np.linspace(0, 1, glieder + 1)])
    glied = ring(r * .62, dick, 10, 6).skaliert(.80, 1.55, 1)
    T = []
    for i in range(glieder):
        d = norm(P[i + 1] - P[i])
        T.append(glied.gedreht('y', 90 * (i % 2) + 12).matrix(ausrichten((0, 1, 0), d), (P[i] + P[i + 1]) / 2))
    return summe(T)


def schilf(nester, saat=0):
    """Schilfhalme mit Kolben und flachen Blättern. nester: [(x, y, Zahl)]."""
    rg = np.random.default_rng(saat)
    w, kolben, halme = [], [], []
    for x, y, n in nester:
        a, q = rg.uniform(0, TAU, n), .10 * np.sqrt(rg.uniform(0, 1, n))
        w.append(np.stack([x + np.cos(a) * q, y + np.sin(a) * q, np.full(n, -.02)], 1))
        for _ in range(max(1, n // 9)):
            f = np.array([x + rg.normal() * .05, y + rg.normal() * .05, 0])
            s = f + (rg.normal() * .07, rg.normal() * .05, rg.uniform(.46, .66))
            halme.append(rohr([f, (f + s) / 2 + (.01, 0, 0), s, s + (0, 0, .07)], [.008, .007, .006, .002], 5, 10))
            kolben.append(kapsel(s - (0, 0, .11), s - (0, 0, .01), .020, .018, 8, 4))
    w = np.vstack(w)
    blatt = R.straehnen(w, np.tile([0, 0, 1.], (len(w), 1)), .50, .013, 7, 3, .42, .32, saat)
    return [(blatt, S.haar('#46502a', '#7c7a42')), (summe(halme), S.haar('#5c5a34', '#8a8250')), (summe(kolben), S.fell('#4a3222', '#7a5a3c', '#1c120a'))]


def sockel():
    """Flacher, zerklüfteter Fels: oben bemoost, unten nass und dunkel."""
    trocken, nass = S.fels('#6b665b', '#322f29', .34, 1.7, .6, '#4a5228'), S.fels('#35332d', '#141311', .10, 1.7, .5, '#3a4424')
    platte = stein((.70, .58, .30), 4, .8, 40).verschoben(0, .02, .0)
    platte = platte.verformt(lambda v: np.c_[v[:, :2], np.minimum(v[:, 2], .20 + .05 * fraktal(v, 3., 3, 2))])
    T = [(platte, trocken)]
    T.append((summe([stein((s, s * .8, s * h), i, .7, 16).gedreht('z', w).verschoben(x, y, z) for i, (x, y, z, s, h, w) in enumerate(((-.50, -.22, .06, .25, .60, 20), (.52, -.10, .05, .24, .7, 70), (.34, .42, .08, .26, .8, 10), (-.40, .40, .06, .25, .7, 50), (.18, -.46, .02, .20, .55, 0)))]), trocken))
    T.append((summe([stein((s, s * .85, s * .5), i + 9, .6, 13).gedreht('z', i * 53).verschoben(np.cos(a) * q, np.sin(a) * q * .85, -.01) for i, (a, q, s) in enumerate(((3.4, .70, .13), (4.0, .74, .09), (4.6, .70, .12), (5.2, .72, .10), (5.8, .68, .13), (.3, .72, .11), (2.6, .70, .12), (1.2, .70, .10)))]), nass))
    return T


def opfergaben():
    """Schädel, Knochen, Schale mit Münzen und verstreute Münzen auf dem Sockel."""
    d = np.load(f'{R.HIER}/basis/schaedel.npz')
    kopf = Netz(d['v'].astype(float), [tuple(int(i) for i in q if i >= 0) for q in d['f']])
    kopf = kopf.verschoben(*(-kopf.v.mean(0))).skaliert(1.05).gedreht('x', -12)

    def knochen_(a, b, r=.016):
        a, b = np.array(a, float), np.array(b, float)
        q = norm(np.cross(b - a, (0, 0, 1))) * r * .8
        return kapsel(a, b, r * .72, r * .72, 8, 4) + summe([kugel(r * 1.05, 8, 6, tuple(e + s * q)) for e in (a, b) for s in (1, -1)])
    gebein = summe([kopf.gedreht('z', -24).verschoben(-.36, -.38, .30), kopf.skaliert(.92).gedreht('y', 70).gedreht('z', 40).verschoben(.44, -.30, .25), knochen_((-.20, -.52, .22), (-.02, -.44, .23)), knochen_((-.14, -.42, .235), (-.10, -.60, .19)), knochen_((.24, -.50, .18), (.40, -.42, .23), .014)])
    rg = np.random.default_rng(8)
    muenze = lambda x, y, z: zylinder((0, 0, -.004), (0, 0, .004), .021, None, 10, .002).gedreht('x', rg.uniform(-25, 25)).gedreht('y', rg.uniform(-25, 25)).verschoben(x, y, z)
    muenzen = summe([muenze(.12 + rg.normal() * .035, -.47 + rg.normal() * .030, .255 + .008 * i / 4) for i in range(16)] + [muenze(rg.uniform(-.28, .42), rg.uniform(-.56, -.36), .215) for _ in range(12)])
    schale = drehteil([(.030, 0), (.055, .012), (.082, .045), (.088, .062)], 20, deckel=False).verdickt(.007).verschoben(.12, -.47, .205)
    return [(gebein, S.knochen('#b5a380', '#6d5534')), (muenzen, S.gold(rost=.1)), (schale, S.bronze(farbe='#6a5034', dunkel='#2c2014', rost=.5))]


def heil():
    stein_, licht = runenstein()
    alt = S.fels('#7d786c', '#3a372f', .36, 1.5, .35, '#4a5228')
    T = [(LAGE(stein_), alt), (LAGE(licht), runenlicht())] + sockel()
    # Opferkette, zweimal um den Fuß des Steins gelegt, mit einem Amulett
    um = lambda z0, w0: lambda t: v3(.515 * np.cos(w0 + t * TAU), .335 * np.sin(w0 + t * TAU), z0 + .035 * np.sin(t * TAU * 2 + w0) - .05 * np.cos(w0 + t * TAU + 1.6))
    eisen = S.schwarzstahl(rost=.9)
    T.append((LAGE(summe([kette(um(.155, 0), 44), kette(um(.225, 1.3), 44)])), eisen))
    T.append((kette(lambda t: v3(-.40 - .22 * t, -.24 - .22 * t, .37 - .20 * t - .06 * np.sin(np.pi * t)), 9), eisen))
    T += opfergaben() + schilf(((-.64, .16, 34), (.66, .20, 40), (-.50, .52, 30), (.42, .60, 26), (-.72, -.14, 14)), 3)
    # Seerosenblätter im stillen Wasser vor dem Fels
    blatt = lambda r: Netz(*(lambda a: (np.vstack([[0, 0, .012], np.stack([np.cos(a) * r, np.sin(a) * r, .006 + .006 * np.cos(a * 3)], 1)]), [(0, i, i + 1) for i in range(1, len(a))]))(np.linspace(.25, TAU - .25, 18)))
    T.append((summe([blatt(r).gedreht('z', w).verschoben(x, y, 0) for x, y, r, w in ((-.70, -.42, .075, 20), (-.80, -.30, .060, 140), (.66, -.44, .070, 200), (.78, -.34, .055, 60))]), S.fels('#48542a', '#252c14', 0., 6., .1)))
    return T


def bau():
    teile = heil()                                       # alle Zustände zeigen denselben Stein
    return Bauwerk(lambda z: teile, 1.7)
