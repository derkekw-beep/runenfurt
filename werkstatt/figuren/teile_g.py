"""Gemeinsames der Gruppe G (Riesen, Golems, Schleim): Körperzüge, hängende Ketten, Pelz, Steinblöcke, Runen, zusätzliche Gelenke."""
from kit import *
from kit import figur as F


def leer():
    return Netz(np.zeros((0, 3)), [])


def summe(netze):
    return sum(netze, leer())


# ---- Körper
def formen(gesicht, *beulen):
    """Gesicht plus Beulen am Leib. Beule: (Ort, Radien, Weg) in Anteilen der Körperhöhe; x ≠ 0 wirkt auf beide Seiten."""
    def fn(fig, v):
        v = gesicht(fig, v) if gesicht else v.copy()
        h, w = v[:, 2].max(), fig.g('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R')
        for ort, radien, weg in beulen:
            for g in ((1, -1) if ort[0] else (1,)):
                s = np.array([g, 1, 1.])
                d = np.linalg.norm((v / h - np.array(ort) * s) / np.array(radien), axis=1)
                v = v + (np.exp(-d * d * 1.6) * np.clip(w * 1.4, 0, 1))[:, None] * np.array(weg) * s * h
        return v
    return fn


def finger_eng(fig, k=.55):
    """Führt die gespreizten Finger der Ruhelage zusammen, damit eine leere Faust geschlossen wirkt. Gleich nach dem Anlegen der Figur aufrufen."""
    for q in 'LR':
        w = fig.g(*[f + '.' + q for f in ('fingA', 'fingB', 'fingC')])
        a, b = fig.G['fingA.' + q][0], fig.G['fingC.' + q][1]
        Q = fig.Q0['hand.' + q].T
        laengs, quer = Q @ v3(0, 0, -1), Q @ v3(0, 1, 0)
        v = fig.koerper.v
        m = w > .3
        t = np.clip((v - a) @ laengs / (np.linalg.norm(b - a) * 1.1), 0, 1)
        s = (v - v[m].mean(0)) @ quer
        v -= quer * (s * k * t ** .6 * np.clip(w, 0, 1))[:, None]


def geballt(h, q):
    """Leere, fest geschlossene Faust mit quer liegendem Daumen."""
    g = 1 if q == 'L' else -1
    h.faust(q, 1.32, 0).setz('daumA.' + q).setz('daumB.' + q)
    h.dreh('daumA.' + q, 'z', -g * 30).dreh('daumA.' + q, 'x', 30)
    return h.dreh('daumB.' + q, 'z', -g * 60).dreh('daumB.' + q, 'x', 30)


def drapiert(fig, maske, abstand=.03, dicke=.010, glatt=14, falten=.012, dichte=9., richtung=(1, 0, .4)):
    """Stoffbahn, die am Körper liegt (Schärpe, Wickel): glatte Hülle mit Falten quer zur Richtung."""
    n = fig.huelle(maske, abstand, dicke, glatt)
    f = fig.h / 1.8
    k = np.sin(n.v @ norm(np.array(richtung, float)) / f * dichte * TAU + 2.2 * rauschen(n.v / f, 3.)) * .6 + fraktal(n.v / f, 5., 3) * .9
    n.v = n.v + norm(n.normalen()) * (k * falten * f * np.r_[np.ones(len(n.v) // 2), -np.ones(len(n.v) - len(n.v) // 2)])[:, None]
    return n


def pelz(netz, laenge=.08, dicke=.006, n=2500, richtung=(0, 0, -1), stehen=.35, wo=None, saat=0, krause=.25, schwer=.6):
    """Zottiges Fell auf einem Netz mit Gewichten; wo(v) → Dichte 0..1."""
    rg = np.random.default_rng(saat)
    a = netz.normalen()
    p = np.ones(len(netz.v)) if wo is None else np.clip(np.asarray(wo(netz.v), float), 0, 1)
    i = rg.choice(len(netz.v), n, p=p / p.sum())
    r = norm(a[i] * stehen + np.asarray(richtung, float))
    k = R.straehnen(netz.v[i] + rg.normal(size=(n, 3)) * dicke, r, laenge, dicke, 5, 3, krause, schwer, saat)
    if netz.w is not None:
        k.w = np.repeat(netz.w[i], 15, 0)
    return k


# ---- Dinge mit eigenem Leben
def wehe(staerke=.03, **k):
    """Wie wehen(), aber der Stoff legt sich auf den Boden, statt darin zu verschwinden."""
    fn = wehen(staerke, **k)

    def g(ruhe, v, h, phase):
        d = fn(ruhe, v, h, phase)
        d[:, 2] += np.maximum(.012 - (v + d)[:, 2], 0)
        return d
    return g


def gelenk(fig, name, netz, stoff, knochen, um, bewegung, **kw):
    """Teil an einem Knochen mit eigenem Gelenk. bewegung(h, phase) → (Drehmatrix, Versatz) in Achsen der Ruhelage, Drehpunkt um."""
    um = np.asarray(um, float)
    n = netz.kopie()

    def fn(ruhe, v, h, phase):
        M, t = bewegung(h, phase)
        neu = (ruhe - um) @ np.asarray(M).T + um + np.asarray(t, float)
        return neu @ fig.R[knochen].T + fig.ts[knochen] - v
    return fig.starr(name, n, knochen, stoff, schwung=fn, **kw)


def glied(r, d, quer=.62):
    """Ovales Kettenglied in der x-z-Ebene."""
    a = np.linspace(0, TAU, 12, endpoint=False)
    P = np.stack([np.cos(a) * r * quer, 0 * a, np.sin(a) * r], 1)
    b = np.linspace(0, TAU, 6, endpoint=False)
    aus = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    return gitter(np.array([[p + d * (np.cos(t) * o + np.sin(t) * v3(0, 1, 0)) for t in b] for p, o in zip(P, aus)]), True, True)


def haengekette(fig, name, knochen, ort, laenge, r, stoff, pendel=.25, dick=.26):
    """Kette, die an einem Punkt des Körpers frei herabhängt und auf dem Boden liegen bleibt. h.extra['zug'] = Vektor, der sie zur Seite reißt."""
    n = max(2, int(laenge / (r * 1.5)))
    netz, mitte = leer(), []
    for i in range(n):
        g = glied(r, r * dick).gedreht('z', 90 * (i % 2) + 12 * np.sin(i * 2.1))
        netz = netz + g
        mitte += [(i + .5) * r * 1.5] * len(g.v)
    mitte, lokal = np.array(mitte), netz.v.copy()
    netz.v[:, 2] -= mitte

    def fn(ruhe, v, h, phase):
        A = fig.punkt(knochen, ort)
        zug = h.extra.get('zug', 0)
        d = v3(0, 0, -1) + (np.asarray(zug, float) if np.ndim(zug) else 0) + v3(.6, 1, 0) * pendel * np.sin(TAU * phase)
        d = norm(d)
        s = mitte / mitte.max()
        weg = A + d * mitte[:, None] + v3(0, 0, -1) * (np.linalg.norm(d[:2]) * .5 * s ** 2 * mitte)[:, None]
        frei = np.clip((A[2] - r * .5) / max(1e-6, -d[2]), 0, None)
        rest = np.maximum(mitte - frei, 0) if d[2] < -.05 else 0 * mitte
        weg[:, 2] = np.maximum(weg[:, 2], r * .45)
        weg = weg + np.stack([np.sin(rest / r * .9) * r * 1.6, rest * .35, 0 * rest], 1)
        Q = ausrichten((0, 0, -1), d)
        flach = rot('x', 80)
        return np.where((rest > 0)[:, None], lokal @ flach.T, lokal @ Q.T) + weg - v
    return fig.starr(name, netz, knochen, stoff, schwung=fn)


# ---- Freie Dinge und Hände, die sie halten
def ding(fig, name, netz, stoff, lage, **kw):
    """Teil, das nicht am Körper klebt: netz ist um seinen eigenen Ursprung gebaut, lage(h, phase) → (Matrix, Ort) in Figurenkoordinaten (auch Maßstab möglich)."""
    def fn(ruhe, v, h, phase):
        M, t = lage(h, phase)
        return ruhe @ np.asarray(M).T + np.asarray(t, float) - v
    knochen = fig.namen[0] if isinstance(fig, Wesen) else 'huefte'
    return fig.starr(name, netz, knochen, stoff, schwung=fn, **kw)


def fass_an(fig, h, q, ort, stiel=(0, 0, 1), pol=None):
    """Hand q an einen Ort in Figurenkoordinaten legen (fig.stell(h) muss vorher gelaufen sein). Gespeichert wird im Brustrahmen, damit sich Haltungen weich mischen."""
    s = np.array([1. if q == 'L' else -1., 1, 1])
    lang = np.linalg.norm(fig.G['uarm.' + q][0] - fig.G['oarm.' + q][0]) + np.linalg.norm(fig.G['hand.' + q][0] - fig.G['uarm.' + q][0])
    B = fig.Gq['brust']
    return h.greif(q, (np.asarray(ort, float) - fig.P['oarm.' + q]) @ B * s / lang, np.asarray(stiel, float) @ B * s, 'brust', pol)


def freihaendig(fig, h, q, pol=None):
    """Gleiche Haltung, aber die mitgreifende Hand q hat ein eigenes Ziel an derselben Stelle: so gleitet sie weich vom Stiel zurück in die Ruhelage."""
    fig.stell(h)
    ort, M = fig.griff(q)
    return fass_an(fig, Haltung(h), q, ort, M[:, 2], pol)


def beide(fig, h, ort, stiel=(0, 0, 1), pol=None):
    """Beide Hände spiegelbildlich an einen Ort (x nach außen)."""
    fig.stell(h)
    for q, g in (('L', 1), ('R', -1)):
        fass_an(fig, h, q, np.array(ort) * (g, 1, 1), np.array(stiel) * (g, 1, 1), pol)
    return h


def haarboden(fig, stoff, unten=-.25, vorn=.45, dick=.012):
    """Dunkle, haarfarbene Kappe unter den Strähnen, damit keine Kopfhaut durchscheint."""
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    w = (fig.g('kopf') > .5) & (q[:, 2] > unten) & ((q[:, 1] > -.25) | (q[:, 2] > vorn)) & (np.abs(q[:, 0]) < 1.05)
    return fig.teil('haarboden', fig.huelle(w, dick, .006, 3), stoff)


def gib_fest(fig, q, teile, k=1., dreh=0):
    """Wie gib(), aber die Waffe sinkt nie in den Boden und legt sich beim Sterben (extra 'fall') flach hin."""
    alle = np.vstack([z.v for _, z, *_ in teile]) * k

    def fn(ruhe, v, h, phase):
        c, M = fig.griff(q)
        M = M @ rot('z', dreh)
        w, fall = M[:, 2], h.extra.get('fall', 0.)
        flach = norm(w * (1, 1, 0) + 1e-6)
        Q = ausrichten(w, norm(w * (1 - fall) + flach * fall))
        unten = (alle @ (Q @ M).T + c)[:, 2].min()
        return (v - c) @ Q.T + c + v3(0, 0, max(0., .015 - unten)) - v
    for name, z, st, *o in teile:
        fig.halte(name, z.skaliert(k), q, st, None, dreh, schwung=fn, **(o[0] if o else {}))


def aufliegen(fig, fn, sink=.03, fuesse=0):
    """Tod: der Leib liegt in jedem Bild auf dem Boden auf (sink: wie tief er in Höhenanteilen einsinken darf; fuesse: Grad, um die sich die Füße beim Fall nach vorn strecken)."""
    haut_ = [(n.v[::7], n.w[::7]) for n in ([fig.koerper] if isinstance(fig, Mensch) else [T.netz for T in fig.teile if not T.schwung])]
    mass = fig.h / 1.8 if isinstance(fig, Mensch) else 1.

    def g(t):
        k = fn(t)
        if fuesse:
            for q in 'LR':
                k.dreh('fuss.' + q, 'x', fuesse * k.extra.get('fall', t))
        R_, t_ = fig.stell(k)
        tief = min(F.haut(v, w, R_, t_)[:, 2].min() for v, w in haut_)
        k.ort = np.array(k.ort, float) + v3(0, 0, (-tief - sink * fig.h * k.extra.get('fall', t)) / mass)
        return k
    return g


def nach(fn, tun):
    """Bewegung nachbearbeiten: tun(Haltung) → Haltung."""
    return lambda t: tun(fn(t))


# ---- Bewuchs und Besatz
def besatz(fig, maske, n, abstand, saat=0):
    """n Stellen auf der Haut mit Mindestabstand (m): [(Ort, Normale, Gewicht)] – für Dornen, Steine, Nieten."""
    rg = np.random.default_rng(saat)
    netz = fig.koerper if isinstance(fig, Mensch) else fig.netz
    a, i = netz.normalen(), np.where(maske)[0]
    r = []
    for k in rg.permutation(i):
        if all(np.linalg.norm(netz.v[k] - p) > abstand for p, _, _ in r):
            r.append((netz.v[k], a[k], netz.w[k]))
        if len(r) == n:
            break
    return r


def aufsetzen(netz, w):
    """Starres Stück mit dem Gewicht einer Hautstelle: wandert mit der Haut."""
    n = netz.kopie()
    n.w = np.tile(np.asarray(w, np.float32), (len(n.v), 1))
    return n


def dorn(l, r, saat=0, ecken=7):
    """Geschmiedeter Dorn mit Fuß von z = 0 bis l, leicht krumm geschlagen."""
    k = np.random.default_rng(saat).normal(size=2) * .05 * l
    P = [(0, 0, -r * .5), (0, 0, r * .25), (0, 0, l * .3), (k[0] * .4, k[1] * .4, l * .65), (k[0], k[1], l)]
    return rohr(P, [r * 1.35, r * 1.25, r * .85, r * .45, .001], ecken)


def ast(ort, richtung, laenge, r, tiefe, rg, krumm=.55):
    """Knorriger, kahler Zweig mit Verästelungen."""
    ort, richtung = np.asarray(ort, float), norm(np.asarray(richtung, float))
    b = ort + richtung * laenge
    m = (ort + b) / 2 + rg.normal(size=3) * laenge * .12
    n = rohr([ort, m, b], [r, r * .75, r * .5 if tiefe else .001], 6, 7)
    for _ in range(rg.integers(2, 4) if tiefe else 0):
        n = n + ast(b, richtung + rg.normal(size=3) * krumm + (0, 0, .15), laenge * rg.uniform(.55, .85), r * .5, tiefe - 1, rg, krumm)
    return n


# ---- Golems: lose Stücke auf einem Gerippe
class Stuecke:
    """Körper aus starren Brocken. Beim Sterben (extra 'bruch' 0..1) bricht er auseinander: jedes Stück fällt, dreht sich und bleibt liegen."""
    def __init__(s, w, weit=.30, saat=0):
        s.w, s.weit, s.rg, s.st = w, weit, np.random.default_rng(saat), []

    def neu(s, knochen, netz, stoff, *dazu):
        """dazu: [(Netz, Stoff)], die fest auf dem Stück sitzen (Runen, Nieten)."""
        s.st.append((knochen, netz, [(netz, stoff), *dazu]))

    def paar(s, knochen, netz, stoff, *dazu):
        l, r = (knochen + '.L', knochen + '.R') if knochen + '.L' in s.w.ix else (knochen, knochen)
        s.neu(l, netz, stoff, *dazu)
        s.neu(r, netz.gespiegelt(), stoff, *[(n.gespiegelt(), st) for n, st in dazu])

    def _lage(s, b):
        """Je Stück: Drehung, Mitte vorher, Mitte nachher."""
        r = []
        for (kn, netz, _), (achse, winkel, wurf, hoch) in zip(s.st, s.plan):
            R_, t_ = s.w.R[kn], s.w.ts[kn]
            v = netz.v[::3] @ R_.T + t_
            c = v.mean(0)
            spaet = .30 * np.clip(c[2] / s.w.h, 0, 1)
            u = np.clip((b - spaet) / .62, 0, 1)
            Q = rot(achse, winkel * u ** 1.3)
            q = (v - c) @ Q.T
            ziel = np.array([c[0] * (1 + s.weit) + wurf[0], c[1] * (1 + s.weit) + wurf[1], -q[:, 2].min() + hoch])
            aus = 1 - (1 - u) ** 1.6
            z = c[2] + (ziel[2] - c[2]) * u ** 2
            r.append((Q, c, np.array([c[0] + (ziel[0] - c[0]) * aus, c[1] + (ziel[1] - c[1]) * aus, max(z, -q[:, 2].min())])))
        return r

    def fertig(s):
        s.plan = [(norm(s.rg.normal(size=3)), s.rg.uniform(50, 160), s.rg.normal(size=2) * s.weit * .45, s.rg.uniform(0, .16) * s.w.h * (i % 3 == 0)) for i in range(len(s.st))]
        gruppen = {}
        for i, (kn, _, teile) in enumerate(s.st):
            for n, st in teile:
                gruppen.setdefault(id(st), (st, []))[1].append((i, kn, n))
        for j, (st, l) in enumerate(gruppen.values()):
            netz = summe([n for _, _, n in l])
            nr = np.concatenate([np.full(len(n.v), i) for i, _, n in l])
            netz.w = np.vstack([s.w.w_starr(len(n.v), kn) for _, kn, n in l])

            def fn(ruhe, v, h, phase, nr=nr):
                b = h.extra.get('bruch', 0.)
                if b <= 0:
                    return 0 * v
                neu = v.copy()
                for i, (Q, c, z) in enumerate(s._lage(b)):
                    m = nr == i
                    if m.any():
                        neu[m] = (v[m] - c) @ Q.T + z
                return neu - v
            s.w.teil(f'stuecke{j}', netz, st, schwung=fn, kante=28)


def verloeschen(ruhe, v, h, phase):
    """schwung für Kern, Glut und Stoff eines zerbrechenden Golems: sinkt zusammen."""
    b = np.clip(h.extra.get('bruch', 0.) * 1.5, 0, 1)
    c = v.mean(0) * (1, 1, 0) + v3(0, 0, .02)
    return (c + (v - c) * np.array([1 - .25 * b, 1 - .25 * b, 1 - .96 * b]) - v) if b else 0 * v


def stapfen(h, schritt=20, heben=32, wiegen=6, dreh=8, arme=15, vorlage=3, wippen=.0):
    """Gang für Wesen mit Beinen aus oschenkel/uschenkel/fuss."""
    def fn(t):
        k = Haltung(h)
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        for q, p in (('L', 0.), ('R', .5)):
            f = TAU * (t + p)
            vor, knie = schritt * np.sin(f), heben * max(0., np.cos(f - .25)) ** 1.3
            k.dreh('oschenkel.' + q, 'x', -vor - knie * .6).dreh('uschenkel.' + q, 'x', knie).dreh('fuss.' + q, 'x', vor - knie * .4)
            k.dreh('oarm.' + q, 'x', arme * np.sin(f)).dreh('uarm.' + q, 'x', -arme * .5 * (1 - np.sin(f)))
        k.dreh('huefte', 'y', wiegen * c).dreh('huefte', 'z', -dreh * .5 * s).dreh('brust', 'z', dreh * 1.3 * s).dreh('brust', 'y', -wiegen * .7 * c).dreh('brust', 'x', vorlage).dreh('kopf', 'z', -dreh * .7 * s)
        for q in 'LR':
            k.dreh('oschenkel.' + q, 'y', -wiegen * c)
        k.extra['wind'] = .03
        return k
    return fn


def zerbrechen(h):
    """Tod eines Golems: Knie geben nach, dann zerfällt er."""
    def fn(t):
        k = Haltung(h)
        k.dreh('brust', 'x', 14 * min(1, t * 3)).dreh('kopf', 'x', 12 * min(1, t * 3))
        k.extra['bruch'] = t
        return k
    return fn


def haengetuch(fig, name, netz, knochen, ort, stoff, dreh=0, steif=.3, staerke=.03, **kw):
    """Tuch aus lappen(), dessen Oberkante an ort fest am Knochen sitzt; der Rest hängt der Schwere nach. steif: 1 folgt ganz dem Knochen, 0 fällt senkrecht."""
    lokal, D, ort = netz.v.copy(), rot('z', dreh), np.asarray(ort, float)
    tief = -lokal[:, 2]

    def fn(ruhe, v, h, phase):
        M = fig.R[knochen] @ D
        d = norm(M @ v3(0, 0, -1) * steif + v3(0, 0, -1) * (1 - steif))
        t = np.clip(tief / tief.max(), 0, 1)
        weht = t ** 1.5 * (h.extra.get('wind', 0) + staerke * np.sin(TAU * phase - t * 2.2 + lokal[:, 0] * 5))
        neu = fig.punkt(knochen, ort) + (lokal * (1, 1, 0)) @ M.T + d * tief[:, None] + weht[:, None] * (M @ v3(0, -1, 0))
        neu[:, 2] = np.maximum(neu[:, 2], .012)
        return neu + verloeschen(ruhe, neu, h, phase) - v
    return fig.starr(name, netz.matrix(D, ort), knochen, stoff, schwung=fn, **kw)


# ---- Stein, Eis, Runen
def block(sx, sy, sz, saat=0, rauh=.035, schnitt=.16, n=8):
    """Gebrochener Felsquader: abgeschlagene Ecken, unebene Flächen."""
    u = np.linspace(-1, 1, n)
    v, f, merk = [], [], {}
    for achse in range(3):
        for g in (-1, 1):
            i0 = {}
            for i, a in enumerate(u):
                for j, b in enumerate(u):
                    p = [0., 0., 0.]
                    p[achse], p[(achse + 1) % 3], p[(achse + 2) % 3] = g, a, b
                    key = tuple(np.round(p, 5))
                    if key not in merk:
                        merk[key] = len(v)
                        v.append(p)
                    i0[i, j] = merk[key]
            for i in range(n - 1):
                for j in range(n - 1):
                    q = (i0[i, j], i0[i + 1, j], i0[i + 1, j + 1], i0[i, j + 1])
                    f.append(q if g > 0 else q[::-1])
    v = np.array(v)
    rg = np.random.default_rng(saat)
    for _ in range(11):
        d = norm(rg.choice([-1, 1], 3) * rg.uniform(.15, 1, 3))
        t = v @ d
        h = np.abs(d).sum() * (1 - rg.uniform(.3, 1.6) * schnitt)
        v = v - np.maximum(t - h, 0)[:, None] * d
    v = v * (1 + .06 * rg.normal(size=3) * (v[:, [1, 2, 0]]))
    k = Netz(v * np.array([sx, sy, sz]) / 2, f)
    return k.genarbt(rauh * min(sx, sy, sz), 3.2 / max(sx, sy, sz), saat, 3)


def saeule(h, r, saat=0, ecken=6, schraeg=.35):
    """Basaltsäule von z = 0 bis h: sechskantig, Kopf schräg gebrochen."""
    rg = np.random.default_rng(saat)
    a = np.linspace(0, TAU, ecken, endpoint=False) + rg.uniform(-.14, .14, ecken)
    q = r * rg.uniform(.86, 1.1, ecken)
    x, y = np.cos(a) * q, np.sin(a) * q
    k = rg.normal(size=2) * schraeg
    ringe = [(1., 0.), (1.02, h * .33), (.98, h * .66), (1., h - r * .12), (.86, h)]
    P = np.array([[(x[i] * s, y[i] * s, z + (x[i] * k[0] + y[i] * k[1]) * (z / h) ** 3) for s, z in ringe] for i in range(ecken)])
    return gitter(P, True, False, True)


def zapfen(l, r, saat=0, ecken=6, krumm=.12, stumpf=.0):
    """Splitter aus Eis oder Stein von z = 0 bis zur Spitze l."""
    rg = np.random.default_rng(saat)
    a = np.linspace(0, TAU, ecken, endpoint=False) + rg.uniform(-.25, .25, ecken)
    q = r * rg.uniform(.7, 1.12, ecken)
    k = rg.normal(size=2) * krumm * l
    ringe = [(.80, 0.), (1., l * .16), (.80, l * .48), (.50, l * .78), (stumpf, l)]
    P = np.array([[(np.cos(a[i]) * q[i] * s + k[0] * (z / l) ** 2, np.sin(a[i]) * q[i] * s + k[1] * (z / l) ** 2, z + rg.uniform(-.05, .05) * l * (0 < z < l)) for s, z in ringe] for i in range(ecken)])
    return gitter(P, True, False, True)


def buendel(h, r, n=7, saat=0, streu=.35):
    """Bündel stehender Basaltsäulen von z = 0 an, in der Mitte am höchsten."""
    rg = np.random.default_rng(saat)
    orte = [(0., 0.)] + [(np.cos(a) * r * 1.72, np.sin(a) * r * 1.72) for a in np.radians(np.arange(30, 390, 60))]
    return [saeule(h * (1 if i == 0 else rg.uniform(1 - streu, .92)), r, saat * 10 + i).verschoben(x, y, 0) for i, (x, y) in enumerate(orte[:n])]


def gletscher(farbe='#7d9ba6', tief='#1b3f52', schnee=.45, schmutz=.35):
    """Altes Gletschereis: innen dunkelblau, an Kanten hell und stumpf, feine Sprünge, Schmutzbänder, oben Firnschnee."""
    b = S.Bau('gletscher')
    n = b.rausch(3.2, 7, .62, .8)
    f = b.rausch(22, 5, .65)
    blick = b.n('ShaderNodeLayerWeight', {'Blend': .42}).outputs['Facing']
    c = b.misch(b.stufe(b.math('ADD', b.math('MULTIPLY', n, .8), b.math('MULTIPLY', blick, .45)), .38, .80), tief, farbe)
    weg = b.n('ShaderNodeVectorMath', {0: b.ort(), 1: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 3.}).outputs[1]}, operation='ADD').outputs[0]
    v = b.zellen(4.2, 'DISTANCE_TO_EDGE', 0, weg)
    riss = b.math('MULTIPLY', b.stufe(v, .016, .0), b.stufe(b.rausch(5, 3), .48, .62))
    c = b.misch(b.math('MULTIPLY', riss, .55), c, '#c4dbe2')
    band = b.rausch(1., 5, .6, 1.2, b.n('ShaderNodeMapping', {0: b.ort(), 3: (2.5, 2.5, 13.)}).outputs[0])
    c = b.misch(b.math('MULTIPLY', b.stufe(band, .56, .70), schmutz), c, '#3a3a34')
    c = b.misch(b.math('MULTIPLY', b.kante(.014), .55), c, '#c9dde3')
    c = b.misch(b.stufe(b.hoehlung(.10), .7, .15, 0, .7), c, '#0d222e')
    oben = b.n('ShaderNodeSeparateXYZ', {0: b.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    firn = b.stufe(b.math('ADD', oben, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(9, 6, .7), .5), 1.5)), 1.1 - schnee, 1.3 - schnee)
    c = b.misch(b.math('MULTIPLY', firn, .85), c, '#c3ccd0')
    return b.fertig(c, b.math('ADD', .20, b.math('ADD', b.math('MULTIPLY', f, .25), b.math('MULTIPLY', firn, .5))), relief=b.math('ADD', n, b.math('SUBTRACT', b.math('MULTIPLY', f, .35), b.math('MULTIPLY', riss, .4))), relief_staerke=.5, relief_weit=.018, haut=.12, glanz=.25)


def richte(netz, ort, nach, dreh=0):
    """Teil, das von z = 0 nach oben gebaut ist, an einen Ort setzen und in eine Richtung drehen."""
    return netz.gedreht('z', dreh).matrix(ausrichten((0, 0, 1), np.asarray(nach, float)), ort)


# Bewusst ohne die politisch belasteten Zeichen (Sig-, Odal-, Tyr- und Lebensrune)
RUNEN = [[(0, -1, 0, 1), (0, 1, .6, .45), (0, .3, .6, -.25)], [(-.5, -1, -.5, 1), (.5, -1, .5, 1), (-.5, .35, .5, -.35)], [(-.3, -1, -.3, 1), (-.3, 1, .4, .5), (.4, .5, -.3, 0), (-.3, 0, .4, -.5), (.4, -.5, -.3, -1)],
         [(-.5, -1, -.5, 1), (.5, -1, .5, 1), (-.5, 1, 0, .45), (.5, 1, 0, .45)], [(-.4, -1, -.4, 1), (-.4, 1, .5, .5), (.5, .5, -.4, .05), (-.4, .05, .5, -1)], [(0, -1, 0, 1), (-.6, .55, .6, -.1)],
         [(-.55, -1, .55, 1), (.55, -1, -.55, 1)], [(-.2, -1, -.2, 1), (-.2, .5, .4, 0), (.4, 0, -.2, -.5)]]


def rune(art, g=.1, breit=.16, tief=.02):
    """Runenzeichen in der x-z-Ebene, zeigt nach −y; g: halbe Höhe. → Netz aus Strichen."""
    r = []
    for x0, z0, x1, z1 in RUNEN[art % len(RUNEN)]:
        a, b = v3(x0 * .8, 0, z0) * g, v3(x1 * .8, 0, z1) * g
        L = np.linalg.norm(b - a)
        w = np.degrees(np.arctan2(b[0] - a[0], b[2] - a[2]))
        r.append(kasten(g * breit, tief, L + g * breit * .8, tief * .3).gedreht('y', w).verschoben(*((a + b) / 2)))
    return summe(r)


def lappen(breite, laenge, falten=3, tiefe=.03, zipfel=.12, saat=0, nu=18, nv=12, weit=1.15, dicke=.008, woelb=0.):
    """Herabhängendes, unten zerfetztes Tuch: Oberkante auf z = 0, Schauseite −y. woelb: biegt die Ränder nach hinten."""
    rg = np.random.default_rng(saat)
    U, T, ph = np.linspace(-1, 1, nu), np.linspace(0, 1, nv), rg.uniform(0, TAU, 3)
    riss = zipfel * laenge * (np.sin(U * 9 + ph[0]) * .5 + rg.uniform(-.8, .5, nu))
    P = np.zeros((nu, nv, 3))
    for j, t in enumerate(T):
        P[:, j] = np.stack([U * breite / 2 * (1 + (weit - 1) * t), tiefe * (np.sin(U * np.pi * falten + ph[1]) * .7 + np.sin(U * np.pi * falten * 1.7 + ph[2]) * .4) * (.25 + t) + woelb * U ** 2, -laenge * t + riss * t ** 4], 1)
    n = gitter(P)
    n.f = [q[::-1] for q in n.f]
    return n.verdickt(dicke)


# ---- Moorschleim (kraftkloss, kraftkloss_mittel, kraftkloss_k)
def schleimhaut(farbe='#4a4c22', hell='#7f7c3a', dunkel='#191a0c', dicht=.80):
    """Zäher, trüber Moorschleim: nass, zum Rand hin dicht, mit Schlieren und Blasen; Eingeschlossenes schimmert durch."""
    b = S.Bau('schleim')
    n = b.rausch(4.5, 6, .62, 1.2)
    f = b.rausch(17, 4, .6)
    blasen = b.zellen(20, 'SMOOTH_F1')
    c = b.misch(b.stufe(n, .36, .68), farbe, hell)
    c = b.misch(b.math('MULTIPLY', b.stufe(f, .52, .74), .55), c, dunkel)
    c = b.misch(b.stufe(b.hoehlung(.10), .7, .15, 0, .8), c, dunkel)
    rand = b.n('ShaderNodeLayerWeight', {'Blend': .30}).outputs['Facing']
    a = b.math('ADD', dicht, b.math('ADD', b.math('MULTIPLY', rand, .5), b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .35)), klemm=True)
    return b.fertig(c, .16, relief=b.math('ADD', b.math('MULTIPLY', n, 1.4), b.math('ADD', b.math('MULTIPLY', f, .4), b.math('MULTIPLY', blasen, .7))), relief_staerke=.45, relief_weit=.02, haut=.18, glanz=.8, alpha=a)


class Schleim:
    """Schleimleib auf einem Gerippe. extra: 'hoch' Streckung, 'vor' Überhang nach vorn, 'lache' 0..1 zerfließt, 'welle' Stärke der Wellen."""
    def __init__(s, knochen, hoehe):
        s.w = Wesen(knochen)
        s.H = hoehe

    def verformen(s, p, h, phase):
        """Ort eines Punktes nach Strecken, Neigen und Zerfließen."""
        H, e = s.H, h.extra
        hoch, vor, lache = e.get('hoch', 1.), e.get('vor', 0.), e.get('lache', 0.)
        q = np.array(p, float)
        z = np.clip(q[:, 2] / H, 0, None)
        breit = hoch ** -.5 * (1 + e.get('welle', .02) * np.sin(TAU * phase - z * 4.5)) * (1 + .22 * (1 - np.clip(z * 3, 0, 1)) * max(0, 1 - hoch) * 2)
        q[:, 0] *= breit
        q[:, 1] = q[:, 1] * breit - vor * H * z ** 1.4
        q[:, 2] *= hoch
        if lache:
            q[:, :2] *= (1 + .55 * lache * (1 - .45 * np.clip(z, 0, 1)))[:, None]
            q[:, 2] = q[:, 2] * (1 - lache) + lache * (.085 * H * np.tanh(z * 3))
        return q

    def leib(s, stoff, **kw):
        """Haut aus den Formen; dazu Laufspuren und Tropfnasen, die nach unten ziehen."""
        n = s.w.koerper('schleim', stoff, schwung=lambda ruhe, v, h, phase: s.verformen(v, h, phase) - v, **kw).netz
        k = 1.25 / s.H
        d = fraktal(n.v * k * (6.5, 6.5, 1.3), 1., 3, 5) + .5 * rauschen(n.v * k * (15, 15, 2.4), 1., 9)
        n.v += n.normalen() * ((d * .050 + .018 * np.maximum(rauschen(n.v * k, 11., 4) - .35, 0) * 2.5) / k)[:, None]
        n.v[:, 2] = np.maximum(n.v[:, 2], .004)

    def ding(s, name, netz, knochen, stoff, liegt=70., **kw):
        """Starres Fundstück im Schleim: wandert mit, wird aber nicht verbogen; beim Zerfließen sinkt es um und bleibt liegen."""
        achse = norm(np.random.default_rng(len(s.w.teile)).normal(size=3) * (1, 1, .3))

        def fn(ruhe, v, h, phase):
            c = v.mean(0)
            neu = s.verformen(c[None], h, phase)[0]
            l = h.extra.get('lache', 0.)
            r = (v - c) @ rot('x', 38 * h.extra.get('vor', 0.)).T
            if l:
                r = r @ rot(achse, liegt * l).T
            neu[2] = max(neu[2], .008 - r[:, 2].min())
            return r + neu - v
        return s.w.starr(name, netz, knochen, stoff, schwung=fn, **kw)

    def dinge(s, teile, knochen, **kw):
        """Mehrteiliges Fundstück (Waffe, Schild): [(Name, Netz, Stoff)] am Platz, bewegt sich als eines."""
        alle = summe([n for _, n, *_ in teile])
        achse = norm(np.random.default_rng(len(s.w.teile)).normal(size=3) * (1, 1, .3))
        liegt = kw.pop('liegt', 70.)

        def fn(ruhe, v, h, phase):
            R_, t_ = s.w.R[knochen], s.w.ts[knochen]
            g = alle.v @ R_.T + t_
            c = g.mean(0)
            neu = s.verformen(c[None], h, phase)[0]
            l = h.extra.get('lache', 0.)
            Q = rot(achse, liegt * l) @ rot('x', 38 * h.extra.get('vor', 0.))
            neu[2] = max(neu[2], .008 - ((g - c) @ Q.T)[:, 2].min())
            return (v - c) @ Q.T + neu - v
        for name, n, st, *_ in teile:
            if len(n.v):
                s.w.starr(name, n, knochen, st, schwung=fn, **kw)

    def glimmen(s, radien, farbe='#6f7a2a', kern='#a8a860', staerke=.5):
        """Fahles Leuchten unter dem Saum."""
        n = drehteil([(.3, .010), (.80, .012), (.96, .016), (1.0, .026), (.94, .040), (.80, .046)], 60, deckel=False)
        a = np.arctan2(n.v[:, 1], n.v[:, 0])
        n.v[:, :2] *= (np.array(radien) * (1 + .05 * np.sin(a * 5 + 1) + .035 * np.sin(a * 9))[:, None])
        n.v[:, 2] *= s.H / 1.2
        s.w.starr('glimmen', n, s.w.namen[0], S.glut(farbe, kern, staerke, 9.), schwung=lambda ruhe, v, h, phase: s.verformen(v, h, phase) - v)


def gerippeteil(haltung, maske, kopf=1.25):
    """Stück eines Menschenskeletts in einer Haltung, als starres Netz. maske(fig) → Punkte, die bleiben. → (Netz, fig)"""
    fig = Mensch('skelett', hoehe=1.5, masse={'kopf': kopf, 'kiefer': kopf, 'hand': 1.45, 'oarm': (1.05, 1.5), 'uarm': (1.05, 1.55), 'brust': (1., 1.12, 1.1)})
    R_, t_ = fig.stell(haltung)
    k = fig.koerper
    n = Netz(F.haut(k.v, k.w, R_, t_), k.f).teil(maske(fig))
    return Netz(n.v, n.f), fig
