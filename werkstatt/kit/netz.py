"""Netze als reine numpy-Felder: Grundformen, Verformen, Verbinden, Haut-Gewichte.
Einheit: Meter, Figur steht auf z = 0 und schaut nach -Y. Links der Figur = +X."""
import numpy as np

TAU = np.pi * 2
def v3(*a): return np.array(a, float)
def norm(a, axis=-1):
    n = np.linalg.norm(a, axis=axis, keepdims=True); return a / np.maximum(n, 1e-9)
def rot(achse, grad):
    """Drehmatrix um x, y, z oder einen Vektor (Grad, rechte Hand)."""
    a = {'x': v3(1, 0, 0), 'y': v3(0, 1, 0), 'z': v3(0, 0, 1)}[achse] if isinstance(achse, str) else norm(np.asarray(achse, float))
    t = np.radians(grad); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def ausrichten(von, nach):
    """Kleinste Drehung, die Richtung von auf nach legt."""
    a, b = norm(np.asarray(von, float)), norm(np.asarray(nach, float)); c = float(a @ b)
    if c > 1 - 1e-9: return np.eye(3)
    if c < -1 + 1e-9:
        q = v3(1, 0, 0) if abs(a[0]) < .9 else v3(0, 1, 0); return rot(np.cross(a, q), 180)
    return rot(np.cross(a, b), np.degrees(np.arccos(np.clip(c, -1, 1))))
def glattstufe(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# --- Rauschen (für Verformungen) ---
def _h(i, s): 
    x = np.sin(i[..., 0] * 127.1 + i[..., 1] * 311.7 + i[..., 2] * 74.7 + s * 19.19) * 43758.5453; return x - np.floor(x)
def rauschen(p, skala=1., saat=0):
    """Weiches Rauschen -1..1 an Punkten p (N,3)."""
    q = np.asarray(p) * skala; i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                r = r + w * _h(i + np.array([dx, dy, dz]), saat)
    return r * 2 - 1
def fraktal(p, skala=1., stufen=4, saat=0):
    return sum(rauschen(p, skala * 2 ** k, saat + k * 7) * .5 ** k for k in range(stufen)) / 1.6

class Netz:
    """v: Punkte (N,3) · f: Liste von Flächen (Tupel) · w: Gewichte je Punkt (N, Knochen) oder None · uv ungenutzt."""
    def __init__(s, v, f, w=None):
        s.v = np.asarray(v, float).reshape(-1, 3); s.f = [tuple(int(i) for i in x) for x in f]; s.w = w
    def kopie(s): return Netz(s.v.copy(), list(s.f), None if s.w is None else s.w.copy())
    def verschoben(s, *t): n = s.kopie(); n.v += np.array(t if len(t) == 3 else t[0], float); return n
    def gedreht(s, achse, grad, um=(0, 0, 0)):
        n = s.kopie(); c = np.asarray(um, float); n.v = (n.v - c) @ rot(achse, grad).T + c; return n
    def matrix(s, R, t=(0, 0, 0)): n = s.kopie(); n.v = n.v @ np.asarray(R).T + np.asarray(t, float); return n
    def skaliert(s, sx, sy=None, sz=None, um=(0, 0, 0)):
        k = np.array([sx, sx if sy is None else sy, sx if sz is None else sz], float); c = np.asarray(um, float); n = s.kopie(); n.v = (n.v - c) * k + c
        if np.prod(np.sign(k)) < 0: n.f = [t[::-1] for t in n.f]
        return n
    def gespiegelt(s): return s.skaliert(-1, 1, 1)
    def verformt(s, fn): n = s.kopie(); n.v = np.asarray(fn(n.v), float); return n
    def __add__(s, o):
        k = len(s.v); w = None
        if s.w is not None and o.w is not None: w = np.vstack([s.w, o.w])
        return Netz(np.vstack([s.v, o.v]), s.f + [tuple(i + k for i in t) for t in o.f], w)
    def __radd__(s, o): return s if o == 0 else NotImplemented
    def normalen(s):
        n = np.zeros_like(s.v); v = s.v
        for grad in {len(t) for t in s.f}:
            F = np.array([t for t in s.f if len(t) == grad])
            if grad == 3: q = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]])
            elif grad == 4: q = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]])
            else: q = sum(np.cross(v[F[:, i]], v[F[:, (i + 1) % grad]]) for i in range(grad))
            for i in range(grad): np.add.at(n, F[:, i], q)
        return norm(n)
    def kanten(s):
        e = set()
        for t in s.f:
            for i in range(len(t)): a, b = t[i], t[(i + 1) % len(t)]; e.add((a, b) if a < b else (b, a))
        return np.array(sorted(e))
    def geglaettet(s, runden=5, k=.5, fest=None):
        """Laplace-Glättung; fest: Maske der Punkte, die bleiben."""
        n = s.kopie(); e = n.kanten()
        if not len(e): return n
        for _ in range(runden):
            a = np.zeros_like(n.v); c = np.zeros(len(n.v)); np.add.at(a, e[:, 0], n.v[e[:, 1]]); np.add.at(a, e[:, 1], n.v[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1)
            d = a / np.maximum(c, 1)[:, None] - n.v
            if fest is not None: d[fest] = 0
            n.v += d * k
        return n
    def aufgeblasen(s, d): n = s.kopie(); n.v += s.normalen() * (d if np.isscalar(d) else np.asarray(d)[:, None]); return n
    def genarbt(s, staerke, skala, saat=0, stufen=3): return s.aufgeblasen(fraktal(s.v, skala, stufen, saat) * staerke)
    def teil(s, maske):
        """Nur Flächen, deren Punkte alle in der Maske liegen."""
        m = np.asarray(maske, bool); f = [t for t in s.f if all(m[i] for i in t)]; used = sorted({i for t in f for i in t}); mp = {a: b for b, a in enumerate(used)}
        n = Netz(s.v[used], [tuple(mp[i] for i in t) for t in f], None if s.w is None else s.w[used]); n.herkunft = np.array(used, int); return n
    def randkanten(s):
        c = {}
        for t in s.f:
            for i in range(len(t)): a, b = t[i], t[(i + 1) % len(t)]; k = (a, b) if a < b else (b, a); c.setdefault(k, []).append((a, b))
        return [e[0] for e in c.values() if len(e) == 1]
    def verdickt(s, d, innen=True):
        """Gibt einer offenen Schale Dicke (nach innen) und schließt den Rand."""
        n = s.normalen(); a = s.v; b = s.v - n * (d if np.isscalar(d) else np.asarray(d)[:, None]); k = len(a)
        f = list(s.f) + ([tuple(i + k for i in t[::-1]) for t in s.f] if innen else []) + [(j, i, i + k, j + k) for i, j in s.randkanten()]
        return Netz(np.vstack([a, b]), f, None if s.w is None else np.vstack([s.w, s.w]))

# --- Grundformen ---
def gitter(punkte, zu_u=False, zu_v=False, deckel=False):
    """punkte (nu, nv, 3) → Vierecke; zu_u/zu_v: Ring geschlossen; deckel: schließt die v-Enden (bei zu_u)."""
    P = np.asarray(punkte, float); nu, nv = P.shape[:2]; f = []
    for i in range(nu if zu_u else nu - 1):
        for j in range(nv if zu_v else nv - 1):
            a, b = i, (i + 1) % nu; c, d = j, (j + 1) % nv; f.append((a * nv + c, b * nv + c, b * nv + d, a * nv + d))
    v = P.reshape(-1, 3)
    if deckel and zu_u:
        c0, c1 = P[:, 0].mean(0), P[:, -1].mean(0); k = len(v); v = np.vstack([v, c0, c1])
        for i in range(nu): j = (i + 1) % nu; f += [(j * nv, i * nv, k), (i * nv + nv - 1, j * nv + nv - 1, k + 1)]
    return Netz(v, f)
def drehteil(profil, n=24, bogen=360, deckel=True):
    """Drehkörper um z: profil = [(radius, z), …] von unten nach oben."""
    p = np.asarray(profil, float); voll = bogen >= 360; a = np.linspace(0, np.radians(bogen), n, endpoint=not voll)
    P = np.stack([np.stack([np.cos(t) * p[:, 0], np.sin(t) * p[:, 0], p[:, 1]], 1) for t in a]); return gitter(P, voll, False, deckel and voll)
def kugel(r=1., n=20, m=12, mitte=(0, 0, 0)):
    t = np.linspace(-np.pi / 2, np.pi / 2, m); q = drehteil(np.stack([np.cos(t), np.sin(t)], 1), n, deckel=False); r = np.broadcast_to(np.asarray(r, float), 3); return q.skaliert(*r).verschoben(*mitte)
def kapsel(a, b, ra, rb=None, n=14, m=6):
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; L = np.linalg.norm(b - a); t = np.linspace(0, np.pi / 2, m)
    pr = [(ra * np.cos(x), -ra * np.sin(x)) for x in t[::-1]] + [(rb * np.cos(x), L + rb * np.sin(x)) for x in t]; return drehteil(pr, n, deckel=False).matrix(ausrichten((0, 0, 1), b - a), a)
def zylinder(a, b, ra, rb=None, n=16, fase=.0):
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; L = np.linalg.norm(b - a); c = fase
    pr = [(ra, 0), (rb, L)] if not c else [(ra - c, 0), (ra, c), (rb, L - c), (rb - c, L)]; return drehteil(pr, n).matrix(ausrichten((0, 0, 1), b - a), a)
def kasten(sx, sy, sz, fase=.0, mitte=(0, 0, 0)):
    """Quader mit gebrochenen Kanten."""
    c = min(fase, sx * .49, sy * .49, sz * .49); x, y, z = sx / 2, sy / 2, sz / 2
    def ring(ix, iy, k): X, Y = x - ix, y - iy; e = c if c else 0; return [(X - e, -Y, k), (X, -Y + e, k), (X, Y - e, k), (X - e, Y, k), (-X + e, Y, k), (-X, Y - e, k), (-X, -Y + e, k), (-X + e, -Y, k)]
    if not c:
        v = [(a * x, b * y, d * z) for d in (-1, 1) for b in (-1, 1) for a in (-1, 1)]; return Netz(v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]).verschoben(*mitte)
    r = [ring(c, c, -z), ring(0, 0, -z + c), ring(0, 0, z - c), ring(c, c, z)]; v = [p for q in r for p in q]
    f = [tuple(range(7, -1, -1)), tuple(range(24, 32))] + [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(3) for i in range(8)]; return Netz(v, f).verschoben(*mitte)
def kurve(punkte, n=24):
    """Weiche Kurve (Catmull-Rom) durch Stützpunkte."""
    P = np.asarray(punkte, float); 
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 1 - 1e-6, n); i = t.astype(int); u = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
def rohr(punkte, radien, n=10, laengs=None, quer=1., deckel=True, auf=None):
    """Schlauch entlang einer Kurve; radien: Zahl oder Liste (wird verteilt); quer: Abflachung (Breite/Höhe)."""
    P = kurve(punkte, laengs) if laengs else np.asarray(punkte, float); m = len(P); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(radien)), radien) if np.ndim(radien) else np.full(m, float(radien))
    T = norm(np.gradient(P, axis=0)); u = np.asarray(auf, float) if auf is not None else (v3(0, 0, 1) if abs(T[0][2]) < .9 else v3(0, 1, 0)); u = norm(u - T[0] * (u @ T[0])); R = []
    for i in range(m):
        if i: u = norm(ausrichten(T[i - 1], T[i]) @ u); u = norm(u - T[i] * (u @ T[i]))
        w = np.cross(T[i], u); a = np.linspace(0, TAU, n, endpoint=False); R.append(P[i] + r[i] * (np.cos(a)[:, None] * w * quer + np.sin(a)[:, None] * u))
    return gitter(np.stack(R, 1), True, False, deckel)
def umriss(pts, dicke, fase=0., woelbung=None):
    """Platte aus einem 2D-Umriss (x, z), gegen den Uhrzeigersinn; Dicke in y; fase: abgeschrägter Rand; woelbung(x, z) → y-Versatz."""
    p = np.asarray(pts, float); n = len(p); c = p.mean(0); k = 1 - fase / max(1e-6, np.linalg.norm(p - c, axis=1).mean()); q = c + (p - c) * k; h = dicke / 2
    R = [np.c_[q[:, 0], np.full(n, -h), q[:, 1]], np.c_[p[:, 0], np.full(n, -h + min(fase, h * .9)), p[:, 1]], np.c_[p[:, 0], np.full(n, h - min(fase, h * .9)), p[:, 1]], np.c_[q[:, 0], np.full(n, h), q[:, 1]]]
    v = np.vstack(R + [[[c[0], -h, c[1]]], [[c[0], h, c[1]]]]); f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(3) for i in range(n)]
    f += [((i + 1) % n, i, 4 * n) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n + 1) for i in range(n)]
    N = Netz(v, f)
    if woelbung is not None: N.v[:, 1] += woelbung(N.v[:, 0], N.v[:, 2])
    return N
def klinge(laenge, breite, dicke=.012, spitze=.18, n=16, kruemmung=0., verjuengung=.75, hohl=.35):
    """Schwertklinge von z = 0 nach oben, Schneiden in ±x, Hohlkehle, Spitze; kruemmung biegt nach +x."""
    z = np.r_[np.linspace(0, 1 - spitze, n), 1 - spitze + spitze * np.linspace(0, 1, 7)[1:]]; w = np.where(z < 1 - spitze, 1 - (1 - verjuengung) * z / (1 - spitze), verjuengung * np.sqrt(np.clip(1 - np.clip((z - 1 + spitze) / spitze, 0, 1) ** 1.7, 0, 1))); w[-1] = .004
    R = []
    for zz, ww in zip(z, w):
        b, d = breite / 2 * ww, dicke / 2 * (.35 + .65 * ww); x0 = kruemmung * zz * zz; R.append([(x0 + a * b, y * d, zz * laenge) for a, y in ((1, 0), (.45, 1), (0, 1 - hohl), (-.45, 1), (-1, 0), (-.45, -1), (0, -1 + hohl), (.45, -1))])
    return gitter(np.array(R).transpose(1, 0, 2), True, False, True)
def ring(R, r, n=32, m=10, quer=1.): 
    a = np.linspace(0, TAU, n, endpoint=False); b = np.linspace(0, TAU, m, endpoint=False); return gitter(np.array([[((R + r * np.cos(t)) * np.cos(s), (R + r * np.cos(t)) * np.sin(s), r * quer * np.sin(t)) for t in b] for s in a]), True, True)
def stein(r=1., saat=0, kantig=.35, n=18, flach=1.):
    """Unregelmäßiger Brocken mit gebrochenen Flächen."""
    k = kugel(1, n, n // 2 + 2); rg = np.random.default_rng(saat); v = k.v.copy()
    for _ in range(9):
        d = norm(rg.normal(size=3)); h = rg.uniform(.62, .88); t = v @ d; v -= np.maximum(t - h, 0)[:, None] * d
    k.v = v; k = k.genarbt(.10 * kantig * 2, 2.2, saat); rr = np.broadcast_to(np.asarray(r, float), 3); return k.skaliert(rr[0], rr[1], rr[2] * flach)

# --- Weiche Körper aus Abstandsfeldern (Kreaturen, Köpfe, Stein) ---
def sdf_kugel(p, c, r): r = np.asarray(r, float); q = p - np.asarray(c, float); return np.linalg.norm(q, axis=-1) - r if r.ndim == 0 else (np.linalg.norm(q / r, axis=-1) - 1) * r.min()
def sdf_kapsel(p, a, b, ra, rb=None):
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; d = b - a; t = np.clip(((p - a) @ d) / max(1e-9, d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def weich(a, b, k):   # weiche Vereinigung
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def weich_weg(a, b, k): return -weich(-a, b, k)   # b weich aus a herausschneiden
def sdf_netz(fn, lo, hi, feinheit=.02, glatt=1):
    """Netz aus einem Abstandsfeld fn(punkte (…,3)) → (…); innen < 0."""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.maximum(4, np.ceil((hi - lo) / feinheit).astype(int) + 1); ax = [np.linspace(lo[i], hi[i], n[i]) for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D = fn(G.reshape(-1, 3)).reshape(n); v, f, _, _ = marching_cubes(D, 0., spacing=[(hi[i] - lo[i]) / (n[i] - 1) for i in range(3)])
    N = Netz(v + lo, f[:, ::-1]); N = N.geglaettet(glatt) if glatt else N
    if (N.normalen() * (N.v - N.v.mean(0))).sum() < 0: N.f = [t[::-1] for t in N.f]
    return N
