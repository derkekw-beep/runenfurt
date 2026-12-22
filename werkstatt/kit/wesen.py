"""Tiere, Drachen, Golems, Geister, Gefährte: eigenes Gerippe, Körper aus weichen Grundformen, Fell, Flügel, Gangarten.
Ein Wesen hat dieselbe Schnittstelle wie Mensch (teil, starr, stell, punkte) – Haltung, bewegung.folge und bild.probe funktionieren gleich.
Winkel wirken in Körperachsen auf die Ruhelage (keine Nullhaltung wie beim Menschen)."""
from .netz import *
from .figur import Teil, Haltung, haut, misch, wehen, TAU
from . import figur as F
class Wesen:
    """knochen: [(name, eltern|None, (kopf), (ende))] – Eltern zuerst; '.L' wird automatisch nach '.R' gespiegelt (Eltern ebenso)."""
    def __init__(s, knochen):
        K = []
        for n, p, a, b in knochen:
            K.append((n, p, np.array(a, float), np.array(b, float)))
            if n.endswith('.L'): sp = np.array([-1, 1, 1.]); K.append((n[:-2] + '.R', p[:-2] + '.R' if p and p.endswith('.L') else p, np.array(a, float) * sp, np.array(b, float) * sp))
        s.kette = [(n, p) for n, p, _, _ in K]; s.namen = [k[0] for k in K]; s.ix = {n: i for i, n in enumerate(s.namen)}; s.G = {n: (a, b) for n, p, a, b in K}; s.teile = []; s.h = max(max(a[2], b[2]) for a, b in s.G.values()); s.fuss = []; s.formen = []
    # ---- Teile
    def teil(s, name, netz, stoff, **kw): t = Teil(name, netz, stoff, **kw); s.teile.append(t); return t
    def w_starr(s, n, knochen):
        w = np.zeros((n, len(s.namen)), np.float32)
        for k, a in (knochen.items() if isinstance(knochen, dict) else [(knochen, 1.)]): w[:, s.ix[k]] = a
        return w
    def starr(s, name, netz, knochen, stoff, **kw): n = netz.kopie(); n.w = s.w_starr(len(n.v), knochen); return s.teil(name, n, stoff, **kw)
    def paar(s, name, netz, knochen, stoff, **kw):
        """Teil an knochen.L und gespiegelt an knochen.R."""
        s.starr(name + '.L', netz, knochen + '.L', stoff, **kw); return s.starr(name + '.R', netz.gespiegelt(), knochen + '.R', stoff, **kw)
    def tragen(s, teile, knochen, ort=(0, 0, 0), k=1., R=None):
        for n, z, st, *o in teile: s.starr(n, z.skaliert(k).matrix(R if R is not None else np.eye(3), ort), knochen, st, **(o[0] if o else {}))
    # ---- Körper aus Formen: jede Form gehört einem Knochen; daraus entstehen Oberfläche und Gewichte
    def form(s, knochen, art, *a, spiegel=None):
        """art 'kapsel' (a, b, ra, rb) oder 'kugel' (mitte, radius|(rx,ry,rz)) oder 'ab' (Kugel, die weggeschnitten wird). '.L' wird gespiegelt."""
        s.formen.append((knochen, art, a))
        if knochen.endswith('.L') or spiegel:
            sp = lambda p: (-p[0], p[1], p[2]); b = [sp(a[0]), sp(a[1]), *a[2:]] if art == 'kapsel' else [sp(a[0]), *a[1:]]; s.formen.append((knochen[:-2] + '.R' if knochen.endswith('.L') else knochen, art, tuple(b)))
        return s
    def _d(s, f, p): return sdf_kapsel(p, *f[2]) if f[1] == 'kapsel' else sdf_kugel(p, *f[2][:2])
    def koerper(s, name, stoff, weichheit=.05, feinheit=.022, rauh=0., rauh_skala=6., glatt=2, streuung=.05, nach=None, fein=0, formen=None, **kw):
        """Verschmilzt alle Formen zu einer Haut. nach(v) verformt die Punkte zum Schluss (Schnauze, Falten …)."""
        fo = formen or s.formen; voll = [f for f in fo if f[1] != 'ab']; ab = [f for f in fo if f[1] == 'ab']
        def fn(p):
            d = s._d(voll[0], p)
            for f in voll[1:]: d = weich(d, s._d(f, p), f[2][-1] if f[1] == 'x' else weichheit)
            for f in ab: d = weich_weg(d, s._d(f, p), weichheit * .5)
            return d
        P = []
        for f in voll:
            if f[1] == 'kapsel': r = max(np.max(f[2][2]), np.max(f[2][3]) if len(f[2]) > 3 else 0); P += [np.array(f[2][0]) - r, np.array(f[2][0]) + r, np.array(f[2][1]) - r, np.array(f[2][1]) + r]
            else: P += [np.array(f[2][0]) - np.array(f[2][1]), np.array(f[2][0]) + np.array(f[2][1])]
        P = np.array(P); n = sdf_netz(fn, P.min(0) - weichheit, P.max(0) + weichheit, feinheit, glatt); D = np.stack([np.maximum(s._d(f, n.v), -.0) for f in voll], 1); D -= D.min(1, keepdims=True); W = np.exp(-(D / streuung) ** 1.0 * 2); w = np.zeros((len(n.v), len(s.namen)), np.float32)
        for i, f in enumerate(voll): j = s.ix[f[0]]; w[:, j] = np.maximum(w[:, j], W[:, i])
        w[w < .03] = 0; n.w = w / w.sum(1, keepdims=True)
        if rauh: n = n.genarbt(rauh, rauh_skala)
        if nach is not None: n.v = nach(n.v)
        s.netz = n; s.h = max(s.h, n.v[:, 2].max()); return s.teil(name, n, stoff, fein=fein, **kw)
    def gewichte_von(s, netz, quelle=None, k=3):
        from scipy.spatial import cKDTree
        q = quelle or s.netz; d, i = cKDTree(q.v).query(netz.v, k); g = 1 / np.maximum(d, 1e-4) ** 2; g /= g.sum(1, keepdims=True); netz = netz.kopie(); netz.w = (q.w[i] * g[..., None]).sum(1).astype(np.float32); return netz
    def fell(s, stoff, laenge=.06, dicke=.006, n=3500, richtung=(0, 1, -.35), wo=None, saat=0, krause=.2, quelle=None, stehen=.45, name='fell'):
        """Haare auf der Haut. wo(v) → Dichte 0..1; laenge: Zahl oder fn(v)."""
        q = quelle or s.netz; rg = np.random.default_rng(saat); a = q.normalen(); d = np.ones(len(q.v)) if wo is None else np.clip(np.asarray(wo(q.v), float), 0, 1); i = rg.choice(len(q.v), n, p=d / d.sum()); from .ruestung import straehnen
        L = laenge(q.v[i]) if callable(laenge) else np.full(n, laenge); r = np.asarray(richtung(q.v[i]) if callable(richtung) else np.tile(richtung, (n, 1)), float); r = norm(r - a[i] * (r * a[i]).sum(1, keepdims=True) * .9); N = straehnen(q.v[i] - a[i] * .004, norm(a[i] * stehen + r), 1., dicke, 5, 3, krause, .35, saat); m = 5 * 3; V = N.v.reshape(n, m, 3); V = V[:, :1] * 0 + q.v[i][:, None] + (V - q.v[i][:, None]) * L[:, None, None]; N.v = V.reshape(-1, 3); N.w = np.repeat(q.w[i], m, 0); return s.teil(name, N, stoff, kante=0)
    # ---- Haltung
    def stell(s, h):
        R, P = {}, {}
        for k, p in s.kette:
            D = np.eye(3)
            for a, w in h.r.get(k, []): D = rot(a, w) @ D
            R[k] = (R[p] if p else np.eye(3)) @ D; P[k] = P[p] + R[p] @ (s.G[k][0] - s.G[p][0]) if p else s.G[k][0].copy()
        ver = np.array(h.ort, float)
        if h.boden and s.fuss: z = min((P[k] + R[k] @ (s.G[k][1] - s.G[k][0]))[2] - s.G[k][1][2] for k in s.fuss); ver = ver - (0, 0, z)
        s.R = R; s.P = {k: P[k] + ver for k in P}; s.ts = {k: s.P[k] - R[k] @ s.G[k][0] for k in P}; return np.stack([R[k] for k in s.namen]), np.stack([s.ts[k] for k in s.namen])
    def punkt(s, k, x): return s.R[k] @ np.asarray(x, float) + s.ts[k]
    def punkte(s, h, phase=0.):
        R, t = s.stell(h); r = []
        for T in s.teile:
            v = haut(T.netz.v, T.netz.w, R, t)
            if T.schwung: v = v + T.schwung(T.netz.v, v, h, phase)
            r.append(v)
        return r
class Verbund:
    """Mehrere Figuren als eine: Reiter auf Tier, Schütze auf Wagen, zwei Träger. glieder: [(figur, haltung_fn(h) → Haltung, traeger|None, knochen, versatz)].
    haltung_fn bekommt die gemeinsame Haltung (h.glied[i] gewinnt, falls gesetzt)."""
    def __init__(s, *glieder): s.g = glieder; s.teile = [T for g in glieder for T in g[0].teile]; s.h = glieder[0][0].h
    def punkte(s, h, phase=0.):
        r = []; hs = h.glied if hasattr(h, 'glied') else [h] * len(s.g)
        for (f, traeger, knochen, versatz), hh in zip(s.g, hs):
            v = f.punkte(hh, phase)
            if traeger is not None: R, t = traeger.R[knochen], traeger.ts[knochen]; basis = np.asarray(versatz, float); v = [(x + basis) @ R.T + t for x in v]
            elif versatz is not None: v = [x + np.asarray(versatz, float) for x in v]
            r += v
        return r
class Gemeinsam(Haltung):
    """Haltung eines Verbunds: Gemeinsam(h1, h2, …)."""
    def __init__(s, *h): super().__init__(h[0]); s.glied = list(h)
def zusammen(*fns): return lambda t: Gemeinsam(*(f(t) for f in fns))
# ---- Flügel: Grid zwischen Fingern; Knochen fl1 (Oberarm), fl2 (Unterarm), fl3 (Finger)
def fluegelknochen(schulter, ellbogen, hand, spitze, eltern='brust'): return [('fl1.L', eltern, schulter, ellbogen), ('fl2.L', 'fl1.L', ellbogen, hand), ('fl3.L', 'fl2.L', hand, spitze)]
def hautfluegel(w, haut_, bein, ansatz, finger, r=.02, durchhang=.12, zipfel=.25, nu=7, dick=.006):
    """Fledermaus-/Drachenflügel links und rechts. ansatz: Punkt am Rumpf hinten (Flügelansatz unten). finger: Liste der Fingerspitzen von außen nach innen (erste = Flügelspitze)."""
    S0, E, H = (w.G['fl1.L'][0], w.G['fl1.L'][1], w.G['fl2.L'][1]); fi = [np.asarray(f, float) for f in finger]; st = [(H, f) for f in fi] + [(E, np.asarray(ansatz, float) * .5 + fi[-1] * .5), (S0, np.asarray(ansatz, float))]; N = Netz(np.zeros((0, 3)), []); nv = 9
    for (a0, a1), (b0, b1) in zip(st, st[1:]):
        P = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(0, 1, nu)):
            for j, t in enumerate(np.linspace(0, 1, nv)): bog = np.sin(np.pi * u); L = 1 - zipfel * bog * t ** 1.5; p = (a0 + (a1 - a0) * t * L) * (1 - u) + (b0 + (b1 - b0) * t * L) * u; P[i, j] = p + v3(0, 0, -durchhang * bog * np.sin(np.pi * min(1, t * .9 + .1)) * np.linalg.norm(a1 - a0) * .35)
        N = N + gitter(P)
    def gw(v):
        d = [np.maximum(sdf_kapsel(v, a, b, 0.), 0) for a, b in ((S0, E), (E, H), (H, fi[0]))]; d[2] = np.minimum(d[2], np.min([sdf_kapsel(v, H, f, 0.) for f in fi], 0)); rumpf = np.linalg.norm(v[:, None] - np.linspace(S0, np.asarray(ansatz, float), 8)[None], axis=2).min(1); g = np.stack([1 / (x + .03) ** 2.5 for x in d] + [1.2 / (rumpf + .03) ** 2.5], 1); g /= g.sum(1, keepdims=True); W = np.zeros((len(v), len(w.namen)), np.float32)
        for i, k in enumerate(('fl1.L', 'fl2.L', 'fl3.L')): W[:, w.ix[k]] = g[:, i]
        e = dict(w.kette)['fl1.L']; W[:, w.ix[e]] += g[:, 3]; return W
    N = N.verdickt(dick); K = rohr([S0, E], [r * 1.5, r * 1.05], 8) + rohr([E, H], [r * 1.05, r * .85], 8) + sum((rohr([H, (H + f) / 2 + v3(0, 0, .015), f], [r * .8, r * .55, r * .15], 6, 10) for f in fi), Netz(np.zeros((0, 3)), [])) + kugel(r * 1.3, 8, 6, E) + kugel(r * 1.2, 8, 6, H) + rohr([H, H + norm(H - E) * r * 3 + v3(0, -r * 2, r * 2)], [r * .8, .001], 6)
    for n, st_, nm in ((N, haut_, 'flughaut'), (K, bein, 'fluegelknochen')):
        n.w = gw(n.v); w.teil(nm + '.L', n, st_, kante=0 if nm == 'flughaut' else 35); q = n.gespiegelt(); W = np.zeros_like(n.w)
        for a, i in w.ix.items(): W[:, w.ix[a[:-2] + {'.L': '.R', '.R': '.L'}[a[-2:]]] if a[-2:] in ('.L', '.R') else i] = n.w[:, i]
        q.w = W; w.teil(nm + '.R', q, st_, kante=0 if nm == 'flughaut' else 35)
def federfluegel(w, stoff, stoff2=None, n=(9, 9), lang=(.42, .26), breit=.05, r=.03, hinten=(0, 1, -.1)):
    """Vogelflügel: zwei Lagen einzelner Federn entlang fl1–fl3."""
    pts = [w.G['fl1.L'][0], w.G['fl2.L'][0], w.G['fl3.L'][0], w.G['fl3.L'][1]]; K = kurve(pts, 40); h = norm(np.asarray(hinten, float))
    for lage, (nn, L, st, dz) in enumerate(((n[0], lang[0], stoff, 0.), (n[1], lang[1], stoff2 or stoff, .012))):
        for i in range(nn):
            t = (i + .5) / nn; p = K[int(t * 39)]; aus = norm(pts[3] - pts[2]); d = norm(h * (1 - t ** 2 * .75) + aus * (t ** 1.6) * 1.1 + v3(0, 0, -.05)); l = L * (.75 + .45 * np.sin(np.pi * min(1, t * .85 + .1))); b = breit * (1 + .2 * (1 - t)); f = umriss([(x * b, z * l) for x, z in ((-.25, 0), (-.5, .35), (-.46, .75), (-.2, .97), (0, 1), (.2, .97), (.46, .75), (.5, .35), (.25, 0))][::-1], .004, .001, lambda x, z: 1.2 * x * x - .15 * (z / l) ** 2 * l); q = v3(0, 0, 1) - d * d[2]; q = norm(q); M = np.stack([np.cross(q, d), q * 1., d], 1); f = f.matrix(np.stack([np.cross(q, d), q, d], 1), p + v3(0, 0, dz)); k = 'fl1' if t < .33 else 'fl2' if t < .66 else 'fl3'; w.paar(f'feder{lage}_{i}', f, k, st)
    arm = rohr(K, [r * 1.6, r * 1.2, r * .8, r * .3], 8); q = w.gewichte_von.__self__; W = np.zeros((len(arm.v), len(w.namen)), np.float32); d = np.stack([sdf_kapsel(arm.v, *w.G[k], 0.) for k in ('fl1.L', 'fl2.L', 'fl3.L')], 1); g = 1 / (d + .01) ** 2; g /= g.sum(1, keepdims=True)
    for i, k in enumerate(('fl1', 'fl2', 'fl3')): W[:, w.ix[k + '.L']] = g[:, i]
    a = arm.kopie(); a.w = W; w.teil('fluegelarm.L', a, stoff2 or stoff); b = arm.gespiegelt(); W2 = np.zeros_like(W)
    for k in ('fl1', 'fl2', 'fl3'): W2[:, w.ix[k + '.R']] = W[:, w.ix[k + '.L']]
    b.w = W2; w.teil('fluegelarm.R', b, stoff2 or stoff)
# ---- Bewegungen
def flattern(h, hub=38, falten=26, wippen=.05, vorlage=0, mit=()):
    """Flügelschlag (fl1–fl3). t läuft im Kreis."""
    def fn(t):
        k = Haltung(h); f = TAU * t; a = hub * np.cos(f)
        for q, g in (('.L', -1), ('.R', 1)): k.dreh('fl1' + q, 'y', g * (a + 6)); k.dreh('fl2' + q, 'y', g * (hub * .35 * np.cos(f - .9) - falten * max(0, np.sin(f)) * .6)).dreh('fl2' + q, 'z', -g * falten * max(0, -np.sin(f)) * .5); k.dreh('fl3' + q, 'y', g * hub * .45 * np.cos(f - 1.5))
        k.ort = k.ort + np.array([0, 0, -wippen * np.cos(f - .4)]); wur = 'huefte' if 'huefte' in h.r or True else ''; 
        if vorlage: k.dreh(mit[0] if mit else 'brust', 'x', vorlage)
        k.extra['schlag'] = np.cos(f); return k
    return fn
def traben(h, schritt=26, heben=40, wippen=.03, beine=('vl', 'hl'), kopf='kopf', kopfnick=5, galopp=False, ruecken=0.):
    """Vierbeiner: Knochen vl1/vl2/vl3 (vorn: Oberarm, Unterarm, Pfote) und hl1/hl2/hl3 (hinten) je .L/.R. galopp: Vorder- und Hinterbeine paarweise."""
    ph = {'vl.L': 0., 'vl.R': .5, 'hl.L': .5, 'hl.R': 0.} if not galopp else {'vl.L': 0., 'vl.R': .12, 'hl.L': .55, 'hl.R': .67}
    def fn(t):
        k = Haltung(h)
        for b, p in ph.items():
            n, q = b.split('.'); f = TAU * (t + p); v = schritt * np.sin(f); z = heben * max(0, np.cos(f - .2)) ** 1.2; g = 1 if n == 'vl' else -1; k.dreh(f'{n}1.{q}', 'x', -v - (z * .35 if n == 'vl' else z * .30)); k.dreh(f'{n}2.{q}', 'x', z * (1. if n == 'vl' else .85)); k.dreh(f'{n}3.{q}', 'x', z * .35 + v * .4 - (0 if n == 'vl' else z * .3))
        s = np.sin(2 * TAU * t) if not galopp else np.sin(TAU * t); k.ort = k.ort + np.array([0, 0, wippen * abs(np.sin(TAU * t + .5)) if galopp else wippen * .5 * s]); k.dreh(kopf, 'x', kopfnick * s)
        if galopp or ruecken: k.dreh(h.extra.get('rumpf', 'huefte') if isinstance(h.extra.get('rumpf'), str) else 'huefte', 'x', (ruecken or 7) * np.sin(TAU * t + .6))
        k.extra['wind'] = .04 + (.05 if galopp else 0); return k
    return fn
def umkippen(h, seite=1, wurzel='huefte', tief=0.):
    """Tod eines Tiers oder Golems: einknicken, zur Seite fallen."""
    def fn(t):
        k = Haltung(h); a = np.clip(t / .35, 0, 1); b = np.clip((t - .2) / .8, 0, 1); b = b * b * (3 - 2 * b)
        for n in ('vl1', 'vl2', 'hl1', 'hl2'):
            for q in ('.L', '.R'): k.dreh(n + q, 'x', (25 if n.endswith('2') else -18) * a * (1 - .3 * b))
        k.dreh(wurzel, 'y', seite * 88 * b); k.extra['fall'] = b; return k
    return fn
def drache_flug(h): return flattern(h, 34, 30, .06)
def absturz(h, wurzel='huefte', fluegel=True):
    """Tod eines Fliegers: Flügel klappen, Körper dreht sich weg und sinkt (das Spiel lässt ihn zusätzlich fallen)."""
    def fn(t):
        k = Haltung(h); a = t * t * (3 - 2 * t)
        if fluegel:
            for q, g in (('.L', -1), ('.R', 1)): k.dreh('fl1' + q, 'y', g * 62 * a); k.dreh('fl2' + q, 'z', -g * 40 * a); k.dreh('fl3' + q, 'z', -g * 30 * a)
        k.dreh(wurzel, 'x', 38 * a).dreh(wurzel, 'y', 70 * a); return k
    return fn
