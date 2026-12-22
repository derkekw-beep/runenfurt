"""Lauernder Busch: ein Dornbusch auf Goblinfüßen; in der dunklen Höhlung glimmen Augen, krallige Hände halten die Zweige."""
from kit import *
from kit import figur as F
from figuren.teile_f import *


class Kuppel:
    """Struppige Buschkuppel um den geduckten Goblin. kopf: Ort des Gesichts, davor bleibt eine Höhlung frei."""
    def __init__(s, kopf, breit=.43, unten=.23):
        s.kopf, s.breit, s.unten, s.oben = kopf, breit, unten, kopf[2] + .27

    def punkt(s, d, k=1.):
        """Richtung (oben = +z) → Punkt auf der Kuppel, k: Abstand (1 = Oberfläche)."""
        d = np.atleast_2d(np.asarray(d, float))
        r = k * (1 + .22 * fraktal(d, 1.7, 2, 4) + .10 * fraktal(d, 5., 2, 9))
        return np.stack([d[:, 0] * s.breit * r * (1.06 - .22 * d[:, 2]) + .02 * d[:, 2], d[:, 1] * s.breit * r * (1.04 - .20 * d[:, 2]) + .03, s.unten + np.maximum(d[:, 2], -.1) * (s.oben - s.unten) * r], 1)

    def frei(s, p, k=1.):
        q = p - s.kopf
        return (p[:, 1] < s.kopf[1] + .10) & ((q[:, 0] / (.165 * k)) ** 2 + ((q[:, 2] + .005) / (.115 * k)) ** 2 < 1)

    def streue(s, n, rg, k=1.):
        w = rg.uniform(0, TAU, n * 2)
        t = rg.uniform(0, 1, n * 2) ** .8
        d = np.stack([np.sin(w) * np.sqrt(1 - t * t), -np.cos(w) * np.sqrt(1 - t * t), t], 1)
        p = s.punkt(d, k)
        zu = ~s.frei(p)
        return p[zu][:n], norm(d + (0, 0, .1))[zu][:n]


def lumpen(ku, mitte, weit, saat):
    """Zerrissenes Tuch, das über dem Gestrüpp hängt."""
    rg = np.random.default_rng(saat)
    m = norm(np.asarray(mitte, float))
    M = ausrichten((0, 0, 1), m)
    P = []
    for w in np.linspace(0, TAU, 40, endpoint=False):
        rand = np.radians(weit) * (1 + .22 * np.sin(w * 3 + saat) + .16 * rg.uniform(-1, 1))
        P.append([(M @ v3(np.sin(t * rand) * np.cos(w), np.sin(t * rand) * np.sin(w), np.cos(t * rand))) for t in np.linspace(.02, 1, 9)])
    P = np.array(P)
    p = ku.punkt(P.reshape(-1, 3), 1.0)
    return gitter(p.reshape(P.shape), True).genarbt(.012, 14, saat).verdickt(.006)


def busch(fig, ku, knochen='huefte'):
    """Dunkler Kern, Dornranken, zwei Lagen Laub, Lumpen in Teamfarbe."""
    rg = np.random.default_rng(5)
    kern = kugel(1., 40, 26)
    kern.v = np.where(kern.v[:, 2:] > -.09, ku.punkt(kern.v, .84), kern.v)
    kern = kern.teil((kern.v[:, 2] > ku.unten - .06) & ~ku.frei(kern.v, 1.15))
    fig.starr('kern', kern.verdickt(.02), knochen, S.fell('#15180c', '#2a2c16', '#070805'))
    p, d = ku.streue(1300, rg, .95)
    fig.starr('laub', blaetter(p, d * .6 + rg.normal(size=p.shape) * .6 + (0, 0, -.25), .080, 1), knochen, laub('#36461c', '#665528'), kante=0)
    p, d = ku.streue(760, rg, 1.02)
    fig.starr('laub2', blaetter(p, d + rg.normal(size=p.shape) * .5, .078, 2), knochen, laub('#4a5a24', '#80692f'), kante=0)
    ranken, dornen, spitzen = LEER, LEER, []
    p, d = ku.streue(46, rg, .80)
    for i in range(len(p)):
        h_, orte, ri = zweig(p[i], d[i] + (0, 0, .35), rg.uniform(.22, .44), .0095, 1 if i % 3 else 0, i, .38)
        ranken = ranken + h_
        spitzen += list(zip(orte, ri))
    for o, r in spitzen:
        for _ in range(2):
            q = norm(np.cross(r, rg.normal(size=3)))
            o_ = o - r * rg.uniform(0, .05)
            dornen = dornen + zylinder(o_, o_ + q * .036 + r * .010, .0058, .0006, 5)
    fig.starr('ranken', ranken, knochen, S.holz('#4a3524', '#1c120a'))
    fig.starr('dornen', dornen, knochen, S.knochen('#7a6a48', '#3a2a18'))
    tuch_ = lumpen(ku, (.62, -.10, .78), 25, 1) + lumpen(ku, (-.65, .60, .55), 27, 2) + lumpen(ku, (-.22, -.50, .84), 20, 3)
    fig.starr('lumpen', tuch_, knochen, S.tuch(team='haupt'))
    w = np.linspace(0, TAU, 90, endpoint=False)
    r = ku.breit * (.86 + .06 * np.sin(w * 7))
    saum = np.array([[(np.sin(a) * (q + .03 * t), -np.cos(a) * (q + .03 * t) + .03, ku.unten + .06 - (.13 + .05 * np.sin(a * 11) + .03 * np.sin(a * 23)) * t) for t in np.linspace(0, 1, 6)] for a, q in zip(w, r)])
    fig.starr('saum', gitter(saum, True).verdickt(.006), knochen, S.tuch(team='haupt'))


def rascheln(fig, ku, st=.010):
    """Alles Laub zittert ein wenig, außen stärker. h.extra['platt']: das Gestrüpp sackt zum Boden zusammen."""
    def fn(ruhe, v, h, phase):
        k = st * (1 + 2.5 * h.extra.get('beben', 0.))
        r = np.linalg.norm(ruhe - fig.G['huefte'][0], axis=1)[:, None]
        zittern = k * r / ku.breit * np.stack([np.sin(TAU * phase + ruhe[:, 2] * 21), np.cos(TAU * phase + ruhe[:, 0] * 17), .6 * np.sin(TAU * phase + ruhe[:, 1] * 19)], 1)
        return zittern + sacken(ruhe, v, h, phase)

    def sacken(ruhe, v, h, phase):
        return -h.extra.get('platt', 0.) * np.maximum(v[:, 2:], 0) * (0, 0, 1)
    for T in fig.teile:
        if T.name in ('laub', 'laub2', 'ranken', 'dornen'):
            T.schwung = fn
        elif T.name in ('kern', 'lumpen'):
            T.schwung = sacken
        elif T.name == 'saum':
            wind = wehen(.02)
            T.schwung = lambda *a: wind(*a) + sacken(*a)


def _beben(h, k):
    h.extra['beben'] = k
    return h


def zusammenfallen(fig, ruhe):
    """Der Busch kippt zur Seite, die Beine strecken sich."""
    fall = tod(fig, ruhe, 'seite', 0)

    def fn(t):
        k = fall(t)
        b = A.weg(np.clip((t - .2) / .7, 0, 1))
        k.rumpf(60).kopf(-52)
        k.bein('L', vor=100 - 40 * b, knie=118 - 50 * b, seit=14).bein('R', vor=88 - 10 * b, knie=118 - 20 * b, seit=14)
        k.boden = False
        k.wurzel()
        R_, t_ = fig.stell(k)
        unten = min(np.percentile(F.haut(T.netz.v[::5], T.netz.w[::5], R_, t_)[:, 2], 4 if T.name == 'kern' else 0) for T in fig.teile if T.name in ('haut', 'kern'))
        k.wurzel(0, 0, -unten * 1.8 / fig.h)
        k.extra['platt'] = .45 * b
        return _beben(k, .4 * (1 - b))
    return fn


def bau():
    fig = goblin(1.3, wichthaut('#4d5230', '#6f6a42', '#1d2214', '#6a4430', matsch=.30), goblingesicht(), {'kopf': (1.26, 1.34, 1.40), 'fuss': 1.6, 'uschenkel': (.80, 1.05), 'hand': 1.75, 'uarm': (1.1, 1.0)}, auge=('#e8b020', '#c09030', 5.), saat=31, zaehne=6)
    hose(fig, S.leder('#33291c', boden=.12), .014, 1.2)
    tieraugen(fig, S.glut('#e8a010', '#ffe080', 4.), .8)
    ruhe = Haltung().rumpf(60).kopf(-52).bein('L', vor=100, knie=118, seit=14).bein('R', vor=88, knie=118, seit=14)
    m, h = kopfmass(fig)
    gesicht = ablage(fig, ruhe, 'kopf', m + h * (0, -.95, -.15))
    ku = Kuppel(gesicht)
    halten = [lege(fig, ruhe, q, gesicht + (g * .175, .0, -.07), (-g * .3, -.2, 1), pol=(1, .3, -.6)) for q, g in (('L', 1), ('R', -1))][-1]
    halten.faust('L', .6, .5).faust('R', .6, .5)
    # Der Busch entsteht um die geduckte Haltung und hängt am Becken
    fig.stell(ruhe)
    R0, t0, anfang = fig.R['huefte'], fig.ts['huefte'], len(fig.teile)
    busch(fig, ku)
    for T in fig.teile[anfang:]:
        T.netz.v = (T.netz.v - t0) @ R0
    rascheln(fig, ku)
    fig.h = ku.oben + .08
    # Gang: hastiges Trippeln, der Busch schaukelt; Angriff: er duckt sich, springt auf, die Krallen fahren heraus
    def lauern(t):
        return _beben(Haltung(ruhe).dreh('kopf', 'z', 12 * np.sin(TAU * t)), .15)

    def trippeln(t):
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        k = Haltung(ruhe).dreh('huefte', 'y', 6 * c).dreh('huefte', 'z', -7 * s)
        for q, p in (('L', 0), ('R', .5)):
            f = TAU * (t + p)
            k.bein(q, vor=84 + 26 * np.sin(f), knie=98 + 34 * max(0, np.cos(f - .25)), seit=12)
        return _beben(k, .5)
    ducken = _beben(Haltung(ruhe).bein('L', vor=112, knie=140, seit=22).bein('R', vor=102, knie=140, seit=22), .3)
    packen = _beben(Haltung(ruhe).dreh('huefte', 'x', 12).bein('L', vor=92, knie=66, seit=12).bein('R', vor=30, knie=62, seit=12), 1.)
    for q, g in (('L', 1), ('R', -1)):
        lege(fig, packen, q, ablage(fig, packen, 'kopf', m + h * (g * .8, -2.9, -1.)), (-g * .2, -.4, 1), pol=(1, .3, -.3)).faust(q, .3, .2)
    return Einheit(fig, 1.30, {'idle': (4, lauern), 'walk': (6, trippeln), 'windup': (4, A.folge((0, ruhe), (1, ducken))), 'strike': (6, A.folge((0, ducken), (.32, packen), (.5, packen), (1, ruhe))), 'die': (6, zusammenfallen(fig, ruhe))}, schritt=.50)
