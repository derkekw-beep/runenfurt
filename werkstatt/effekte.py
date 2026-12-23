"""Effekte: Feuer, Rauch, Staub, Zauber als Bildfolgen aus kleinen echten Strömungssimulationen (3D, numpy + stroemung.c), dazu
gezeichnete Dinge aus Rauschen und Wachstum (Risse, Reif, Blitze, Runenkreis) und das Teilchenbild.
Aufruf: python effekte.py folge <name…>   rechnet Bildfolgen → $FX/<name>.npz und $FX/<name>.png (Ansicht auf dunklem Boden)
        python effekte.py packen           alle Folgen → engine/assets/fx/fx.webp + fx.json
        python effekte.py teilchen boden   Teilchenbild und Bodenflecken → engine/assets/fx/teilchen.webp, boden.webp
Bildformat: sRGB unvormultipliziert mit Alpha; engine/fx.js (sheet) rechnet linear weiter. 'glut' in fx.json: wie stark helle Stellen über
Weiß hinaus leuchten."""
import os, sys, json, math, time, ctypes, subprocess
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_k, '1')
import numpy as np
from scipy import fft as FT, ndimage as ND
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'engine', 'assets', 'fx'); FX = os.environ.get('FX') or '/tmp/claude-0/s/912902530416/scratchpad/fx'; os.makedirs(FX, exist_ok=True)
TAU = 2 * np.pi; F4 = np.float32
# ------------------------------------------------------------------------------------------------ Kerne in C
def _kern():
    q, so = os.path.join(HIER, 'stroemung.c'), os.path.join(FX, 'stroemung.so')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(q): subprocess.check_call(['cc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', so, q, '-lm'])
    return ctypes.CDLL(so)
K = _kern(); _p = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); _i, _f = ctypes.c_int, ctypes.c_float
def _pp(l): return (ctypes.POINTER(ctypes.c_float) * len(l))(*[_p(a) for a in l])
def glattstufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lin(h): h = h.lstrip('#'); return np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)], F4)
def spektral(form, steil=1.8, saat=0, von=0):
    """Rauschen, das an allen Rändern nahtlos weitergeht: gefiltertes weißes Rauschen, auf 0…1 gebracht (Mitte .5)."""
    rg = np.random.default_rng(saat); w = FT.rfftn(rg.normal(size=form).astype(F4)); k = np.sqrt(sum(np.square(g) for g in np.meshgrid(*[FT.fftfreq(n) * n for n in form[:-1]], FT.rfftfreq(form[-1]) * form[-1], indexing='ij'))); k[(0,) * len(form)] = 1; m = np.where(k > von, k ** -steil, 0); m[(0,) * len(form)] = 0; r = FT.irfftn(w * m, form).astype(F4); r /= r.std(); return np.clip(.5 + r * .22, 0, 1).astype(F4)
_wuerfel = None
def wuerfel():
    global _wuerfel
    if _wuerfel is None: _wuerfel = np.ascontiguousarray(spektral((64, 64, 64), 1.55, 7, 2))
    return _wuerfel
# ------------------------------------------------------------------------------------------------ Strömung
class Strom:
    """Kasten mit glatten Wänden (Boden y = 0). u, v, w Geschwindigkeit in Zellen je Schritt; d Rauch, T Hitze (0…1)."""
    def __init__(s, nx, ny, nz, saat=0):
        s.n = (nx, ny, nz); s.u, s.v, s.w, s.d, s.T = (np.zeros(s.n, F4) for _ in range(5)); s.rg = np.random.default_rng(saat); s.t = 0
        s.X, s.Y, s.Z = np.meshgrid(*[np.arange(m, dtype=F4) for m in s.n], indexing='ij'); s.mitte = ((nx - 1) / 2, 0, (nz - 1) / 2); s.C = [None, None]; s._neu(0); s._neu(1)
        k = [np.arange(m, dtype=F4) * np.pi / m for m in s.n]; s.k = np.meshgrid(*k, indexing='ij', sparse=True); q = sum(a * a for a in s.k); q[0, 0, 0] = 1; s.kq = 1 / q
    TAKT = 14      # so viele Schritte lebt ein Satz Rauschkoordinaten (zwei Sätze lösen einander ab, dann bleibt das Feine fein)
    def _neu(s, c): o = s.rg.uniform(0, 64, 3); s.C[c] = [s.X + F4(o[0]), s.Y + F4(o[1]), s.Z + F4(o[2])]
    def mischung(s): return float(abs(((s.t / s.TAKT) % 1) * 2 - 1))      # Gewicht des zweiten Satzes
    def ball(s, x, y, z, r, weich=1.5, rauh=.0, skala=.11, saat=0):
        d = np.sqrt((s.X - s.mitte[0] - x) ** 2 + (s.Y - y) ** 2 + (s.Z - s.mitte[2] - z) ** 2)
        if rauh: d = d * (1 + rauh * (s.rausch(skala, saat) - .5) * 2)
        return glattstufe(r + weich, r - weich, d).astype(F4)
    def rausch(s, skala, saat=0): o = np.random.default_rng(saat).uniform(0, 64, 3); R = wuerfel(); return ND.map_coordinates(R, [(s.X * skala + o[0]) % 63, (s.Y * skala + o[1]) % 63, (s.Z * skala + o[2]) % 63], order=1, output=F4)
    def druck(s, quelle=None):
        def hin(a, e):
            for ax in range(3): a = FT.dst(a, 2, axis=ax, norm='ortho') if ax == e else FT.dct(a, 2, axis=ax, norm='ortho')
            return a
        def her(a, e):
            for ax in range(3): a = FT.idst(a, 2, axis=ax, norm='ortho') if ax == e else FT.idct(a, 2, axis=ax, norm='ortho')
            return a
        U = []
        for e, a in enumerate((s.u, s.v, s.w)): h = hin(a, e); g = np.zeros_like(h); a_, b_ = [slice(None)] * 3, [slice(None)] * 3; a_[e] = slice(1, None); b_[e] = slice(None, -1); g[tuple(a_)] = h[tuple(b_)]; U.append(g)
        q = sum(k * a for k, a in zip(s.k, U))
        if quelle is not None: q = q - FT.dctn(quelle, 2, norm='ortho')
        q = q * s.kq; q[0, 0, 0] = 0; r = []
        for e, a in enumerate(U): a = a - s.k[e] * q; g = np.zeros_like(a); a_, b_ = [slice(None)] * 3, [slice(None)] * 3; a_[e] = slice(1, None); b_[e] = slice(None, -1); g[tuple(b_)] = a[tuple(a_)]; r.append(her(g, e).astype(F4))
        s.u, s.v, s.w = r
    def schritt(s, auftrieb=.05, schwer=.0, wirbel=.25, quelle=None, bremse=.0, kuehl=.02, kuehl4=.0, schwund=.0, extra=()):
        s.v += auftrieb * s.T - schwer * s.d
        o = np.zeros((4,) + s.n, F4); s.u, s.v, s.w = (np.ascontiguousarray(a, F4) for a in (s.u, s.v, s.w)); K.wirbelkraft(*map(_i, s.n), _p(s.u), _p(s.v), _p(s.w), _f(wirbel), _p(o)); s.druck(quelle)
        if bremse: s.u *= 1 - bremse; s.v *= 1 - bremse; s.w *= 1 - bremse
        ein = [np.ascontiguousarray(a, F4) for a in (s.u, s.v, s.w, s.d, s.T, *s.C[0], *s.C[1], *extra)]; aus = [np.empty(s.n, F4) for _ in ein]
        K.advekt(*map(_i, s.n), _p(ein[0]), _p(ein[1]), _p(ein[2]), _f(1.), _i(len(ein)), _pp(ein), _pp(aus)); s.u, s.v, s.w, s.d, s.T = aus[:5]; s.C = [aus[5:8], aus[8:11]]; s.t += 1
        s.T = np.maximum(0, s.T - kuehl - kuehl4 * s.T ** 4); s.d *= 1 - schwund
        if s.t % s.TAKT == 0: s._neu(1)
        if s.t % s.TAKT == s.TAKT // 2: s._neu(0)
        return aus[11:]
SONNE = np.array([-9, 16, 7], F4) / np.linalg.norm([-9, 16, 7])
def farbband(stuetzen):
    """Hitze 0…1 → Farbe (linear). stuetzen: [(T, '#farbe', Helligkeit)…]"""
    x = np.linspace(0, 1, 256); t = [a for a, _, _ in stuetzen]; c = np.array([lin(h) * k for _, h, k in stuetzen]); return np.stack([np.interp(x, t, c[:, i]) for i in range(3)], 1).astype(F4)
FEUER = farbband([(0, '#000000', 0), (.10, '#3a0800', .5), (.25, '#a32004', .8), (.42, '#ef5a0c', 1.), (.60, '#ff9a2c', 1.5), (.80, '#ffd27a', 2.4), (1, '#fff2cf', 3.6)])
def male(s, B, H, einheit, ax, ay, zoom, pitch=52, dicht=.35, frass=.7, weich=.55, fein=.055, tz=.35, leucht=1., tdicht=.35, tab=.10, farbe='#6b655c', sonne=1.25, himmel=.42, band=FEUER, glueh=.6, licht=.10, tief=None, ss=2, straff=0.):
    """Ein Bild der Wolke. einheit: Breite der Zelle in Feldern; zoom: Zellen des Kastens je Feld; pitch: Blickwinkel; frass: wie stark das Rauschen die Wolke zerfrisst; straff: dünn gewordenen Rauch auf diese Dichte zurückstrecken (die Deckung regelt dann allein dicht)."""
    d = np.ascontiguousarray(s.d if not straff else np.minimum(1.1, s.d * F4(straff / max(.03, float(np.percentile(s.d[s.d > .02], 92) if (s.d > .02).any() else 1)))), F4); T = np.ascontiguousarray(s.T, F4); n = list(map(_i, s.n)); tau = np.zeros(s.n, F4); K.lichttiefe(*n, _p(np.ascontiguousarray(d * dicht * licht * 10 * .32, F4)), *map(_f, SONNE), _p(tau))
    amb = np.exp(-ND.gaussian_filter(d, 5) * dicht * 5).astype(F4) * (.55 + .45 * np.clip(s.Y / s.n[1] * 2.2, 0, 1)).astype(F4); gw = ND.gaussian_filter(np.clip(T - .15, 0, 1), 4).astype(F4) * F4(glueh * 6); R = wuerfel()
    P = np.zeros(40, F4); p = math.radians(pitch); P[:17] = [einheit * zoom / (B * ss), s.mitte[0], s.mitte[2], ax, ay, math.cos(p), math.sin(p), .75, dicht, frass, fein, tz, leucht, tdicht, tab, tief or .75 * max(s.n), weich]; P[20:23] = lin(farbe); P[23:26] = np.array([1.06, 1., .88]) * sonne; P[26:29] = np.array([.86, .95, 1.12]) * himmel; P[29:32] = lin('#ff8a30') if glueh else 0
    aus = np.zeros((H * ss, B * ss, 7), F4); C = [np.ascontiguousarray(a, F4) for a in (*s.C[0], *s.C[1])]
    K.marsch(*n, _p(d), _p(T), _p(tau), _p(amb), _p(gw), _pp(C), _f(s.mischung()), _i(64), _p(R), _p(np.ascontiguousarray(band)), _p(P), _i(B * ss), _i(H * ss), _p(aus)); return aus.reshape(H, ss, B, ss, 7).mean((1, 3))
# ------------------------------------------------------------------------------------------------ Entwickeln und ablegen
def bild(aus, glut=0., belichtung=1., rand=.10):
    """Linear vormultipliziert (rgb, a, Leuchten) → sRGB unvormultipliziert + Alpha. Wo es leuchtet, wächst die Deckung mit; glut: um so viel hebt der Shader volle Helligkeit wieder an."""
    rgb, a = aus[..., :3] * belichtung, np.clip(aus[..., 3], 0, 1); e = aus[..., 4:7].max(-1) * belichtung; a = np.maximum(a, 1 - np.exp(-e * 1.6)); c = rgb / np.maximum(a, 1e-3)[..., None]; m = c.max(-1, keepdims=True)
    # helle Stellen: der Shader macht aus 1 → 1 + glut; hier die Umkehrung davon
    if glut: q = np.linspace(0, 1, 512); kurve = q * (1 + glut * q * q); z = np.interp(np.minimum(m, 1 + glut), kurve, q); c = c / np.maximum(m, 1e-5) * z
    else: c = c / np.maximum(m, 1e-5) * np.minimum(m, 1)
    H, B = a.shape; r = np.minimum.reduce([np.broadcast_to(x, (H, B)) for x in (np.arange(B)[None] + .5, B - np.arange(B)[None] - .5, np.arange(H)[:, None] + .5, H - np.arange(H)[:, None] - .5)]); a = a * glattstufe(0, rand * B * .5, r); a = np.where(a < .012, 0, a)
    return np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), a[..., None]], -1).astype(F4)
def sichern(name, bilder, **info):
    """bilder: Liste (H, B, 4) sRGB 0…1 unvormultipliziert."""
    A = np.stack(bilder); np.savez_compressed(f'{FX}/{name}.npz', bilder=(A * 255 + .5).astype(np.uint8), info=json.dumps(info)); ansicht(name)
def ansicht(name, spalten=8, grund='#4a4a33', farbe='#ffffff'):
    z = np.load(f'{FX}/{name}.npz'); A = z['bilder'].astype(F4) / 255; i = json.loads(str(z['info'])); n, H, B, _ = A.shape; S = min(spalten, n); Z = -(-n // S); bg = lin(grund); g = i.get('glut', 0); L = A[..., :3] ** 2.2; L = L * (1 + g * L.max(-1, keepdims=True) ** 2) * lin(farbe); a = A[..., 3:]; O = L * a + bg * (1 - a * (1 - i.get('add', 0))); O = np.clip(np.where(O < .8, O, .8 + (1 - np.exp(-(O - .8) * 2.5)) * .2), 0, 1) ** (1 / 2.2)
    T = np.ones((Z * (H + 2), S * (B + 2), 3), F4) * .1
    for k in range(n): y, x = k // S * (H + 2), k % S * (B + 2); T[y:y + H, x:x + B] = O[k]
    Image.fromarray((T * 255).astype(np.uint8)).save(f'{FX}/{name}.png')
def schleife(l, n, ueber):
    """Endlosschleife: die Bilder nach dem Ende werden in die ersten eingeblendet (vormultipliziert, sonst gibt es Ränder)."""
    vor = lambda x: np.concatenate([x[..., :3] * x[..., 3:], x[..., 3:]], -1); r = [vor(x) for x in l]
    for i in range(ueber): k = (i + 1) / (ueber + 1); r[i] = r[n + i] * (1 - k) + r[i] * k
    return [np.concatenate([x[..., :3] / np.maximum(x[..., 3:], 1e-3), x[..., 3:]], -1).astype(F4) for x in r[:n]]
FOLGEN = {}
def folge(f): FOLGEN[f.__name__] = f; return f
# ------------------------------------------------------------------------------------------------ Feuer und Rauch
def _knall(name, saat, B, H, nb, einheit, ay, gross=1.12, russ=1., feuer=1., steigen=1., je=3, erde=.6, zoom=29, hoch=104, farbe='#4a423a', n=112, dehnen=.62, dauer=9, pitch=46, stoss=1., duenn=1.):
    s = Strom(n, hoch, n, saat); rg = np.random.default_rng(saat); r0 = 9. * gross; ball = s.ball(0, r0 * .5, 0, r0, 2.5, .22, .33, saat); s.T = ball * 1.; s.d = ball * .6; aus = []
    for j in range(14):      # Stöße: das Feuer bricht in ein paar Richtungen stärker aus
        a = j * 2.4 + rg.uniform(-.5, .5); h = rg.uniform(.0, 1.2); k = s.ball(math.cos(a) * r0 * .75, r0 * (.4 + h * .5), math.sin(a) * r0 * .75, r0 * .42, 2); f = rg.uniform(.8, 4.2) * gross * stoss; s.u += k * F4(math.cos(a) * f); s.w += k * F4(math.sin(a) * f); s.v += k * F4(h * f)
    staub = np.exp(-(s.Y / 5) ** 2) * s.ball(0, 0, 0, r0 * 2.0, 6, .5, .1, saat + 3); s.erde = np.zeros(s.n, F4)
    for b in range(nb):
        for q in range(je):
            t = b * je + q; qu = None
            if t < dauer: qu = (s.T > .30) * F4(dehnen * (1 - t / dauer)) * (.35 + 1.3 * s.rausch(.22, saat + t // 3)); s.T = np.minimum(1, s.T * 1.03)
            if t in (2, 4): s.d = np.maximum(s.d, staub * F4(erde))
            heiss = np.clip((s.T - .16) * 5, 0, 1) * np.clip((.80 - s.T) * 3, 0, 1); s.d = np.minimum(1.2, s.d + heiss * F4(.20 * russ) * (.4 + 1.2 * s.rausch(.09, saat + 9))); s.schritt(auftrieb=.085 * steigen, schwer=.004, wirbel=.60, quelle=qu, bremse=.022, kuehl=.010 / feuer, kuehl4=.030 / feuer, schwund=.002 + .012 * (b / nb))
        k = b / (nb - 1); A = male(s, B, H, einheit, .5, ay, zoom, pitch, dicht=.75 * (1 - .60 * k ** 1.5) * duenn, frass=.95 + .75 * k ** 1.3, weich=.80, fein=.17, tz=.85, leucht=1.15, tdicht=.45, tab=.17, farbe=farbe, sonne=2.3, himmel=.50, glueh=.8, licht=.14); aus.append(bild(A, 2.6))
    a = np.linspace(0, 1, nb); aus = [x * np.array([1, 1, 1, 1 - glattstufe(.78, 1.05, t)], F4) for x, t in zip(aus, a)]; print(name, f'{s.T.max():.2f} {s.d.max():.2f}'); sichern(name, aus, einheit=einheit, ax=.5, ay=ay, glut=2.6)
@folge
def explosion(): _knall('explosion', 5, 208, 208, 24, 3.4, .25)
@folge
def knall():
    """Kleinere Sprengung: kurzer Feuerstoß, viel aufgerissene Erde, wenig Rauch."""
    _knall('knall', 44, 160, 160, 18, 3.0, .27, gross=.95, russ=.9, feuer=.55, steigen=1.1, je=3, erde=1.1, zoom=27, hoch=92, n=92, farbe='#574a39', dehnen=.70, dauer=8, stoss=1.35, pitch=44)
WEISS = farbband([(0, '#000000', 0), (1, '#ffffff', 1)])
def ausklang(l, von=.75): a = np.linspace(0, 1, len(l)); return [x * np.array([1, 1, 1, 1 - glattstufe(von, 1.05, t)], F4) for x, t in zip(l, a)]
def grau(l, ziel=.97):
    """Helligkeit einer weißen Folge so strecken, dass die hellste Stelle fast Weiß ist (gefärbt wird im Spiel)."""
    A = np.stack(l); L = A[..., :3] ** 2.2; m = np.percentile(L.max(-1)[A[..., 3] > .35], 99.2); return [np.concatenate([np.clip(x[..., :3] ** 2.2 / m * ziel, 0, 1) ** (1 / 2.2), x[..., 3:]], -1) for x in l]
ROH = dict(farbe='#c9c6c0', sonne=1.5, himmel=.42, glueh=0, licht=.12, band=WEISS, leucht=0, tdicht=0)
def bild_roh(s, B, H, einheit, ax, ay, zoom, pitch, hoehe=0, **k):
    """wie male, für weiße Folgen; hoehe: Zellen über dem Boden, auf denen der Ankerpunkt liegt."""
    off = hoehe * math.cos(math.radians(pitch)) / (einheit * zoom / B) / H; return male(s, B, H, einheit, ax, ay - off, zoom, pitch, **{**ROH, **k})
@folge
def rauch():
    """Rauchballen: platzt auf, steigt, zerfasert. Hell gerechnet, Farbe kommt im Spiel dazu."""
    s = Strom(84, 84, 84, 3); rg = np.random.default_rng(12); aus = []
    for j in range(13): a = j * 2.4; h = rg.uniform(-.7, 1.); q = math.sqrt(1 - min(1, h * h)) * 8; k = s.ball(math.cos(a) * q, 30 + h * 7, math.sin(a) * q, rg.uniform(4, 7), 3); f = rg.uniform(.6, 3.2); s.d = np.maximum(s.d, k * F4(rg.uniform(.7, 1.1))); s.u += k * F4(math.cos(a) * f); s.w += k * F4(math.sin(a) * f); s.v += k * F4(h * f + .3)
    s.T = s.d * F4(.5)
    for b in range(18):
        for q in range(3): t = b * 3 + q; s.schritt(auftrieb=.045, wirbel=.60, quelle=(s.d > .3) * F4(.42 * max(0, 1 - t / 6)) * (.3 + 1.4 * s.rausch(.2, t // 2)) if t < 6 else None, bremse=.03, kuehl=.006, schwund=.004 + .010 * b / 18)
        f = b / 17; aus.append(bild(bild_roh(s, 128, 128, 2.4, .5, .5, 33, 50, 32, dicht=.60 * (1 - f) ** 1.5 + .05, frass=.85 + .35 * f, weich=.85, fein=.20, straff=1.)))
    sichern('rauch', ausklang(grau(aus), .55), einheit=2.4, ax=.5, ay=.5)
@folge
def staub():
    """Staubkranz: Ballen, die am Boden nach außen gedrückt werden und sich aufrollen."""
    s = Strom(128, 36, 128, 8); rg = np.random.default_rng(3); aus = []; r = np.hypot(s.X - s.mitte[0], s.Z - s.mitte[2]); mitte = np.exp(-(r / 12) ** 2 - (s.Y / 5) ** 2)
    for j in range(64):
        a = j * 2.4; q = rg.uniform(8, 21); g = rg.uniform(2.6, 6.0); k = s.ball(math.cos(a) * q, g * .5, math.sin(a) * q, g, 3); f = rg.uniform(1.6, 3.6) * (.5 + q / 24); s.d = np.maximum(s.d, k * F4(rg.uniform(.55, 1.1))); s.u += k * F4(math.cos(a) * f); s.w += k * F4(math.sin(a) * f); s.v += k * F4(rg.uniform(0, .9))
    for b in range(16):
        for q in range(3): t = b * 3 + q; s.schritt(auftrieb=0, wirbel=.60, quelle=(mitte * .75 * max(0, 1 - t / 8)).astype(F4) if t < 8 else None, bremse=.035, schwund=.004 + .010 * b / 16)
        f = b / 15; aus.append(bild(bild_roh(s, 176, 150, 3.6, .5, .47, 32, 58, dicht=.40 * (1 - f) ** 1.4 + .035, frass=.85 + .35 * f, weich=.85, fein=.22, straff=.95), rand=.12))
    sichern('staub', ausklang(grau(aus), .5), einheit=3.6, ax=.5, ay=.47)
@folge
def welle():
    """Druckwelle: Staub, der flach über den Boden gejagt wird – vorn dicht, dahinter in Fahnen ausgezogen (liegt; Rand bei r = 1)."""
    H = 176; g = (np.arange(H * 2) + .5) / H - 1; x, y = np.meshgrid(g, g); r = np.hypot(x, y); a = np.arctan2(y, x); aus = []; n = 11; R = wuerfel()
    def rz(f, q, v=0.): return ND.map_coordinates(R, [(32 + np.cos(a) * f) % 64, (32 + np.sin(a) * f) % 64, np.broadcast_to((q + v) % 64, a.shape)], order=1, mode='grid-wrap')
    for b in range(n):
        t = (b + .7) / n; e = 1 - (1 - t) ** 2; vorn = .10 + .80 * e; zacke = (rz(3.2, 5.) - .5) * .34 * e + (rz(9., 20., b * .3) - .5) * .13 * e; d = (r - zacke - vorn)       # Abstand zur Front
        fl = ND.map_coordinates(R, [(x * 13 * (1.35 - .6 * e) + 20) % 64, (y * 13 * (1.35 - .6 * e) + 20) % 64, np.full(r.shape, 7.)], order=1, mode='grid-wrap'); strich = rz(9. + 10 * r, r * 5.) * .34 + rz(40., r * 9.) * .16 + fl * .5; fahne = np.where(d < 0, np.exp(d / (.05 + .20 * e)), np.exp(-(d / .022) ** 2)); dicht = fahne * np.clip(strich * 3.2 - 1.05 - .5 * t, 0, 1.3) * (1 - .85 * t); al = 1 - np.exp(-dicht * 1.9)
        h = ND.gaussian_filter(dicht, 2.); gy, gx = np.gradient(h); hell = np.clip(.62 - (gx * -.6 + gy * .75) * 9 * -1, .22, 1.0)
        c = np.concatenate([np.repeat((hell ** (1 / 2.2))[..., None], 3, -1), np.clip(al, 0, 1)[..., None]], -1); c[..., 3] *= glattstufe(1., .93, r); aus.append(c.reshape(H, 2, H, 2, 4).mean((1, 3)).astype(F4))
    sichern('welle', aus, einheit=2.0, ax=.5, ay=.5, top=True)
@folge
def flamme():
    """Offene Flamme mit Ruß (Schleife)."""
    s = Strom(60, 100, 60, 17); quelle = s.ball(0, 4, 0, 9, 3); aus = []; n, ue, vor = 20, 7, 26
    for b in range(vor + n + ue):
        for q in range(2): t = b * 2 + q; f = quelle * np.clip(s.rausch(.16, 100 + t // 3) * 2.4 - .35, 0, 1); s.T = np.maximum(s.T, f); s.d = np.maximum(s.d, f * F4(.16)); heiss = np.clip((.55 - s.T) * 4, 0, 1) * (s.T > .10); s.d = np.minimum(1, s.d + heiss * F4(.012)); s.u += (F4(.10 * math.sin(t * .23)) + (s.rausch(.05, 300 + t // 5) - .5) * F4(.22)) * (s.T > .1); s.schritt(auftrieb=.20, wirbel=.40, bremse=.05, kuehl=.018, kuehl4=.02, schwund=.05)
        if b >= vor: aus.append(bild(male(s, 96, 136, 1.5, .5, .12, 33, 14, dicht=.35, frass=1.15, weich=.8, fein=.19, tz=1.1, leucht=.95, tdicht=.17, tab=.13, farbe='#3a332d', sonne=1.2, himmel=.4, glueh=.8), 2.4, rand=.10))
    sichern('flamme', schleife(aus, n, ue), einheit=1.5, ax=.5, ay=.12, glut=2.4, loop=True)
@folge
def brand():
    """Bodenfeuer: mehrere Feuerstellen auf einer verbrannten Fläche (Schleife)."""
    s = Strom(104, 84, 84, 27); rg = np.random.default_rng(4); quelle = np.zeros(s.n, F4); aus = []; n, ue, vor = 16, 6, 24
    for i in range(8): a, q = i * 2.4 + .6, math.sqrt((i + .3) / 8); quelle = np.maximum(quelle, s.ball(math.cos(a) * q * 33, 1., math.sin(a) * q * 24, rg.uniform(4, 9) * (1.15 - .5 * q), 4))
    for b in range(vor + n + ue):
        for q in range(2): t = b * 2 + q; f = quelle * np.clip(s.rausch(.13, 100 + t // 3) * 3. - .8, 0, 1) * F4(.85); s.T = np.maximum(s.T, f); heiss = np.clip((.5 - s.T) * 4, 0, 1) * (s.T > .10); s.d = np.minimum(1, s.d + heiss * F4(.03)); s.schritt(auftrieb=.24, wirbel=.50, bremse=.045, kuehl=.0165, kuehl4=.03, schwund=.045)
        if b >= vor: aus.append(bild(male(s, 160, 136, 2.8, .5, .24, 34, 30, dicht=.40, frass=1.15, weich=.8, fein=.18, tz=1.1, leucht=.95, tdicht=.17, tab=.13, farbe='#3a332d', sonne=1.4, himmel=.4, glueh=.8), 2.4, rand=.10))
    sichern('brand', schleife(aus, n, ue), einheit=2.8, ax=.5, ay=.24, glut=2.4, loop=True)
@folge
def qualm():
    """Rauchsäule, die aus Trümmern quillt und langsam abreißt."""
    s = Strom(84, 132, 84, 31); aus = []; quelle = np.maximum.reduce([s.ball(x, 4, z, r, 3) for x, z, r in ((0, 0, 9), (-9, 5, 6), (8, 6, 7), (3, -8, 6))])
    for b in range(-3, 20):
        for q in range(4):
            t = (b + 3) * 4 + q; an = glattstufe(74, 46, t); f = quelle * np.clip(s.rausch(.13, 40 + t // 4) * 3. - .8, 0, 1) * F4(an); s.d = np.maximum(s.d, f * F4(1.1)); s.T = np.maximum(s.T, f); s.u += F4(.016) * (s.d > .05); s.schritt(auftrieb=.135, wirbel=.60, bremse=.02, kuehl=.0045, schwund=.002)
        if b < 0: continue
        f = b / 19; aus.append(bild(bild_roh(s, 120, 168, 2.6, .42, .12, 34, 36, dicht=.50 * (1 - f) ** 1.2 + .05, frass=.95 + .35 * f, weich=.85, fein=.19, straff=1.), rand=.12))
    sichern('qualm', ausklang(grau(aus), .62), einheit=2.6, ax=.42, ay=.12)
@folge
def gift():
    """Träger Bodennebel (Schleife): zwei Schleier, die gegeneinander kreisen."""
    s = Strom(110, 26, 92, 41); aus = []; n = 18; R = wuerfel(); hol = lambda x, y, z: ND.map_coordinates(R, [x % 64, y % 64, z % 64], order=1, mode='grid-wrap', output=F4)
    r = np.hypot((s.X - s.mitte[0]) / 50, (s.Z - s.mitte[2]) / 41) + (hol(s.X * .06, s.Y * 0 + 3, s.Z * .06) - .5) * .5; maske = glattstufe(1.12, .45, r)
    for b in range(n):
        w = b / n * TAU; c, q = math.cos(w) * .8, math.sin(w) * .8; f1 = hol(s.X * .10 + c, s.Y * .16 + 8, s.Z * .13 + q); f2 = hol(s.X * .13 - c + 30, s.Y * .2 + q * .6, s.Z * .15 + c); h = 7 + 13 * hol(s.X * .055 + q * .6, s.Y * 0 + 40, s.Z * .06 - c * .6)
        s.d = (np.clip((f1 * .6 + f2 * .6) * 2.3 - .62, 0, 1.) * maske * glattstufe(h, h * .25, s.Y)).astype(F4); s.C[0] = s.C[1] = [s.X + F4(c * 5), s.Y + F4(q * 3), s.Z + F4(q * 5)]
        aus.append(bild(bild_roh(s, 152, 120, 3.0, .5, .44, 36, 56, dicht=.15, frass=1.05, weich=.85, fein=.16), rand=.18))
    sichern('gift', grau(aus), einheit=3.0, ax=.5, ay=.44, loop=True)
@folge
def wirbel():
    """Windhose aus Staub und Fetzen (Schleife): eine volle Drehung in n Bildern, die Schlieren laufen schraubig nach oben."""
    s = Strom(88, 124, 88, 51); x, z = s.X - s.mitte[0], s.Z - s.mitte[2]; h = s.Y / 124; x = x - 5 * np.sin(h * 4.2); r = np.hypot(x, z) + F4(.5); w = np.arctan2(z, x); Rk = 4.5 + 24 * h ** 1.5; aus = []; n = 16; R = wuerfel(); hol = lambda k, a, b, q: ND.map_coordinates(R, [(np.cos(a) * k + 20) % 64, (np.sin(a) * k + 20) % 64, (b + q) % 64], order=1, mode='grid-wrap', output=F4)
    for b in range(n):
        t = b / n * TAU; a = w + t + h * 10; f = hol(3.2, a, s.Y * .055 + r * .03, 3.) * .5 + hol(8., a, s.Y * .11 + r * .08, 21.) * .32 + hol(17., a, s.Y * .20, 40.) * .18; schale = np.exp(-((r - Rk) / (2.2 + 5.5 * h)) ** 2) + .35 * (r < Rk); d = schale * np.clip(f * 3.6 - 1.2, 0, 1.0) * glattstufe(1.0, .62, h)
        a2 = w + t; fuss = np.exp(-(s.Y / 5.5) ** 2) * glattstufe(34, 10, r) * np.clip(hol(4.5, a2 + np.log(r) * 1.8, r * .09, 50.) * 4.2 - 1.6, 0, 1); s.d = np.maximum(d, fuss).astype(F4); s.C[0] = s.C[1] = [(np.cos(a) * r + 60).astype(F4), (s.Y * .8).astype(F4), (np.sin(a) * r + 60).astype(F4)]
        aus.append(bild(bild_roh(s, 128, 176, 2.6, .5, .15, 38, 30, dicht=.20, frass=1.1, weich=.85, fein=.22), rand=.10))
    sichern('wirbel', grau(aus), einheit=2.6, ax=.5, ay=.15, loop=True)
@folge
def magie():
    """Zauberschlag: ein Schwall leuchtender Schwaden, der auseinanderreißt (weiß, wird gefärbt)."""
    s = Strom(84, 84, 84, 61); s.T = s.ball(0, 42, 0, 8, 2, .5, .2, 6); rg = np.random.default_rng(5); aus = []
    for j in range(13): a = j * 2.4; h = rg.uniform(-.9, .9); q = s.ball(math.cos(a) * 6, 42 + h * 6, math.sin(a) * 6, 3.6, 2); f = rg.uniform(1.5, 6); s.u += q * F4(math.cos(a) * f); s.v += q * F4(h * f); s.w += q * F4(math.sin(a) * f)
    for b in range(14):
        for q in range(2): t = b * 2 + q; s.schritt(auftrieb=.02, wirbel=.75, quelle=(s.T > .3) * F4(.75 * max(0, 1 - t / 6)) if t < 6 else None, bremse=.04, kuehl=.020, kuehl4=.03)
        f = b / 13; A = bild_roh(s, 128, 128, 2.4, .5, .5, 31, 50, 42, dicht=.1, frass=1.2, weich=.8, fein=.24, tz=1.8, leucht=1.5, tdicht=.07, tab=.22 + .12 * f, sonne=0, himmel=0, band=farbband([(0, '#000000', 0), (.25, '#8a8a8a', .6), (.6, '#dddddd', 1.), (1, '#ffffff', 2.2)])); aus.append(bild(A, 1.5))
    sichern('magie', ausklang(aus, .6), einheit=2.4, ax=.5, ay=.5, glut=1.5)
# ------------------------------------------------------------------------------------------------ Gezeichnetes: Linien, Blitze, Risse, Reif
from PIL import ImageDraw
def rausch2(H, B, skala, saat=0, z=0.):
    """Weiches Rauschen als Bild; skala: Rauschzellen über die Bildbreite."""
    y, x = np.mgrid[0:H, 0:B] / B * skala; o = np.random.default_rng(saat).uniform(0, 64, 2); return ND.map_coordinates(wuerfel(), [(x + o[0]) % 64, (y + o[1]) % 64, np.full(x.shape, (saat * 7.7 + z) % 64)], order=1, mode='grid-wrap', output=F4)
def linien(H, B, l, ss=3):
    """l: [(Punkte (n, 2) in Bildpunkten, Breite Anfang, Breite Ende, Stärke)] → Helligkeitsbild; Striche laufen spitz zu."""
    im = Image.new('F', (B * ss, H * ss), 0.); d = ImageDraw.Draw(im)
    for P, b0, b1, k in l:
        P = np.asarray(P, float) * ss; n = len(P) - 1
        for i in range(n):
            w = (b0 + (b1 - b0) * i / max(1, n)) * ss; v = k * min(1, w); w = max(1., w); d.line([tuple(P[i]), tuple(P[i + 1])], fill=float(v), width=int(round(w))); 
            if w > 2.5: x, y = P[i + 1]; d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=float(v))
    return np.asarray(im, F4).reshape(H, ss, B, ss).mean((1, 3))
def blitzweg(rg, a, b, rauh=.18, tiefe=6):
    P = [np.asarray(a, float), np.asarray(b, float)]
    for i in range(tiefe):
        Q = [P[0]]
        for p, q in zip(P, P[1:]): d = q - p; m = p + d * rg.uniform(.35, .65) + np.array([-d[1], d[0]]) * rg.normal() * rauh; Q += [m, q]
        P = Q
    return np.array(P)
def leuchten(I, tint='#cfe0ff', kern=1., weit=((1.2, .5), (4, .22), (11, .10)), rand=.05):
    """Helligkeit → Bild: heißer weißer Kern in farbigem Schein."""
    S = I * kern + sum(ND.gaussian_filter(I, w) * k * w * 1.6 for w, k in weit); a = 1 - np.exp(-S * 1.5); w = np.clip(ND.gaussian_filter(I, .6) * 1.5, 0, 1)[..., None]; c = lin(tint) * (1 - w) + w; H, B = I.shape; r = np.minimum.reduce([np.broadcast_to(x, (H, B)) for x in (np.arange(B)[None] + .5, B - np.arange(B)[None] - .5, np.arange(H)[:, None] + .5, H - np.arange(H)[:, None] - .5)])
    return np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), (a * glattstufe(0, rand * B + 2, r))[..., None]], -1).astype(F4)
@folge
def treffer():
    """Einschlag einer Waffe: kurzer Schein, Funken und Splitter nach einer Seite, ein Hauch Staub. Kein Stern."""
    N, n = 112, 7; rg = np.random.default_rng(8); st = [(rg.normal() * .85, rg.uniform(.5, 1.), rg.uniform(.7, 1.9), rg.uniform(.28, .60)) for _ in range(17)] + [(rg.uniform(-3, 3), rg.uniform(.25, .5), rg.uniform(.6, 1.2), .22) for _ in range(8)]; aus = []; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x + .12, y)
    for b in range(n):
        t = (b + .55) / n; e = 1 - (1 - t) ** 2.2; L = []
        for w, weit, br, lg in st: q0, q1 = weit * e * .93, weit * max(0, e - lg * (1.2 - t)) * .93; P = [((-.12 + math.cos(w) * q) * N / 2 + N / 2, (math.sin(w) * q + .25 * t * t * weit) * N / 2 + N / 2) for q in np.linspace(q1, q0, 5)]; L.append((P, .25, br * (1.2 - t), 1.7 * (1 - t ** 2)))
        I = linien(N, N, L); fleck = glattstufe(.36, .0, r / (.62 + .3 * e) + (rausch2(N, N, 9, 3) - .5) * 1.1) * (1 - t) ** 3 * 1.9; bl = leuchten(I + fleck, '#ffe9c8', 1.2, ((1.1, .4), (4, .12)))
        st_ = np.clip(rausch2(N, N, 9, 5, b * .5) * 2.6 - .95 - .5 * t, 0, 1) * glattstufe(.95, .1, r / (.35 + .75 * e)) * (1 - t) * .55; c = bl[..., :3] ** 2.2 * bl[..., 3:] + .30 * st_[..., None] * (1 - bl[..., 3:]); a = bl[..., 3] + st_ * (1 - bl[..., 3]); aus.append(np.concatenate([np.clip(c / np.maximum(a, 1e-3)[..., None], 0, 1) ** (1 / 2.2), a[..., None]], -1).astype(F4))
    sichern('treffer', aus, einheit=2., ax=.5, ay=.5, glut=1.2)
@folge
def hieb():
    """Schwung einer Klinge: verwischter Stahl, vorn hart, hinten ausgefranst."""
    N, n = 144, 7; y, x = (np.mgrid[0:N * 2, 0:N * 2] + .5) / N - 1; r = np.hypot(x + .42, y * 1.12) * 1.24; a = np.degrees(np.arctan2(y * 1.12, x + .42)); aus = []; R = wuerfel()
    for b in range(n):
        t = (b + .8) / n; vorn = -78 + 158 * (1 - (1 - t) ** 1.8); d = vorn - a; faser = ND.map_coordinates(R, [(r * 34) % 64, (a * .012 + 3) % 64, np.full(r.shape, 5.)], order=1, mode='grid-wrap') * .65 + ND.map_coordinates(R, [(r * 80) % 64, (a * .03 + 9) % 64, np.full(r.shape, 9.)], order=1, mode='grid-wrap') * .35
        lang = 105 - 35 * t; schweif = np.where(d > 0, np.exp(-d / (lang * .42)), np.exp(-(d / 1.6) ** 2)) * glattstufe(-80, -58, a) * glattstufe(84, 60, a); dicke = .27 * np.clip(1 - np.clip(d, 0, 200) / lang, .05, 1) ** .7 * glattstufe(-82, -20, a); aussen = 1.24 + .02 * np.sin(a * .09); q = (aussen - r) / np.maximum(dicke, .008); prof = glattstufe(-.12, .04, q) * np.clip(1 - q, 0, 1) ** 1.3; kante = np.exp(-((q - .07) / .07) ** 2)
        I = schweif * (prof * np.clip(faser * 2.4 - .55, 0, 1.2) * .8 + kante * .9 * glattstufe(.2, .6, faser + .25)) * (1 - glattstufe(.62, 1.05, t)); I = I.reshape(N, 2, N, 2).mean((1, 3)); al = 1 - np.exp(-I * 1.8); hell = np.clip(.38 + I * .75, 0, 1); aus.append(np.concatenate([np.repeat(hell[..., None] ** (1 / 2.2), 3, -1), al[..., None]], -1).astype(F4))
    sichern('hieb', aus, einheit=2., ax=.5, ay=.5, glut=.8)
@folge
def funke():
    """Entladung um einen Punkt: kurze verästelte Bögen, die springen."""
    N, n = 128, 10; aus = []
    for b in range(n):
        rg = np.random.default_rng(40 + b // 2); t = b / (n - 1); stark = (1, .45, .95, .5, .8, .35, .6, .25, .32, .12)[b]; L = []; m = np.array([N / 2, N / 2])
        for i in range(6 - int(t * 3)):
            w = rg.uniform(0, TAU); q = rg.uniform(.5, .92) * N / 2 * (.72 + .28 * (1 - t)); s0 = m + rg.normal(size=2) * 5; e = m + np.array([math.cos(w), math.sin(w)]) * q; P = blitzweg(rg, s0, e, .17, 5); L.append((P, 1.05 * stark + .25, .3, 1.5))
            for j in range(3): k = rg.integers(6, len(P) - 4); w2 = w + rg.choice([-1, 1]) * rg.uniform(.4, 1.); L.append((blitzweg(rg, P[k], P[k] + np.array([math.cos(w2), math.sin(w2)]) * q * rg.uniform(.15, .38), .2, 4), .55 * stark + .15, .15, .9))
        aus.append(leuchten(linien(N, N, L) * stark, '#a9c4ff', 1.4, ((1.2, .30), (5, .07))))
    sichern('funke', aus, einheit=2., ax=.5, ay=.5, glut=1.6)
@folge
def blitz():
    """Blitzschlag vom Himmel: Vorläufer, Hauptschlag mit Ästen, Nachschlag im selben Kanal."""
    B, H = 128, 352; fuss = np.array([B / 2, H - 14.])
    for saat in range(200):      # ein Weg, der im Bild bleibt und trotzdem ordentlich zackt
        rg = np.random.default_rng(saat); K_ = blitzweg(rg, (B * .62, -6), fuss, .12, 7); wx = np.ptp(K_[:, 0]); 
        if K_[:, 0].min() > 26 and K_[:, 0].max() < B - 26 and wx > 44: break
    aeste = []
    for j in range(11): k = int(rg.uniform(.08, .80) * len(K_)); w = math.pi / 2 + rg.choice([-1, 1]) * rg.uniform(.45, 1.05); lg = rg.uniform(26, 86); P = blitzweg(rg, K_[k], K_[k] + np.array([math.cos(w), math.sin(w)]) * lg, .17, 5); aeste.append((P, 1.5, .25, 1.1)); k2 = len(P) // 2; aeste.append((blitzweg(rg, P[k2], P[k2] + np.array([math.cos(w + .5), math.sin(w + .5)]) * lg * .4, .2, 4), .7, .2, .8))
    aus = []; y, x = np.mgrid[0:H, 0:B]; schein = np.exp(-(((x - fuss[0]) / 19) ** 2 + ((y - fuss[1]) / 8) ** 2))
    for kan, ast, breit in ((.35, .8, .8), (1.7, 1.5, 3.3), (1.4, .7, 2.6), (.35, .10, 1.), (1.4, .16, 2.4), (.6, .05, 1.3), (.2, 0, .7)):
        I = linien(H, B, [(K_, breit, breit * .8, 1.5)]) * kan + (linien(H, B, aeste) * ast if ast else 0) + schein * kan * .22; aus.append(leuchten(I, '#9db8ff', 1.5, ((1.4, .40), (6, .075), (14, .015)), .04))
    for a in aus: a[..., 3] *= np.clip(np.arange(H) / 26, 0, 1)[:, None]
    sichern('blitz', aus, einheit=2.5, ax=.5, ay=14 / H, glut=2.2)
@folge
def bogen():
    """Überspringender Funke zwischen zwei Punkten (von links nach rechts gespannt; das Spiel zieht ihn auf Länge)."""
    B, H = 256, 72; aus = []
    for b in range(6):
        rg = np.random.default_rng(90 + b); stark = (1, .8, 1., .55, .5, .22)[b]; P = blitzweg(rg, (4, H / 2), (B - 4, H / 2), .10, 6); L = [(P, 1.5 * stark + .4, 1.4 * stark + .4, 1.5)]
        for j in range(6): k = rg.integers(6, len(P) - 8); L.append((blitzweg(rg, P[k], P[k] + np.array([rg.uniform(8, 30), rg.uniform(-20, 20)]), .2, 4), .7 * stark, .2, .9))
        if b in (0, 2): L.append((blitzweg(rg, (4, H / 2), (B - 4, H / 2), .12, 6), .7, .7, .9))
        aus.append(leuchten(linien(H, B, L) * stark, '#a9c4ff', 1.4, ((1.2, .32), (5, .07)), .015))
    sichern('bogen', aus, einheit=4., ax=0., ay=.5, glut=1.6)
def _rissnetz(rg, N, zahl, weit, breite):
    L = []; m = np.array([N / 2, N / 2])
    def ast(p, w, lg, br, t):
        P = [p]; k = max(4, int(lg / (N * .035)))
        for i in range(k): w += rg.normal() * .30; p = p + np.array([math.cos(w), math.sin(w)]) * lg / k; P.append(p)
        L.append((P, br, .25, 1.))
        if t:
            for j in range(rg.integers(2, 4)): i = rg.integers(1, k); f = 1 - i / k; ast(P[i], w + rg.choice([-1, 1]) * rg.uniform(.5, 1.2), lg * rg.uniform(.25, .55), max(.5, br * f * .7), t - 1)
    for i in range(zahl): w = i / zahl * TAU + rg.normal() * .22; ast(m + np.array([math.cos(w), math.sin(w)]) * rg.uniform(0, .05) * N, w, N / 2 * weit * rg.uniform(.55, 1.), breite * rg.uniform(.6, 1.), 2)
    return L
@folge
def riss():
    """Aufgeplatzter Boden: tiefe Risse, vom Licht getroffene Kanten, losgesprengte Krumen (liegt)."""
    N = 288; rg = np.random.default_rng(15); K2 = ND.gaussian_filter(np.clip(linien(N, N, _rissnetz(rg, N, 8, .97, 5.2)) * 1.4, 0, 1), .5); y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y); kern = glattstufe(.17, .05, r + (rausch2(N, N, 16, 4) - .5) * .22); K2 = np.maximum(K2, kern)
    h = ND.gaussian_filter(K2, 1.1); hell = np.clip(ND.shift(h, (1.8, 1.4)) - h, 0, 1); dunkel = np.clip(ND.shift(h, (-2.2, -1.8)) - h, 0, 1); krumen = np.zeros((N, N), F4); kh = np.zeros((N, N), F4)
    for i in range(70): w, q = rg.uniform(0, TAU), abs(rg.normal()) * .33 + .06; g = rg.uniform(.006, .020) * (1.2 - q); px, py = math.cos(w) * q, math.sin(w) * q; d = np.hypot((x - px) * rg.uniform(.8, 1.3), (y - py) * rg.uniform(.8, 1.3)); m_ = glattstufe(g * 1.15, g * .8, d); krumen = np.maximum(krumen, m_); kh = np.where(m_ > .3, np.clip(.5 - ((x - px) + (y - py)) / g * .35, .08, 1), kh)
    ab = glattstufe(1., .55, r); a = np.clip(K2 * .95 + hell * .8 + dunkel * .45, 0, 1) * ab; c = (np.array([.018, .012, .008]) * K2[..., None] * .95 + np.array([.42, .34, .24]) * (hell * .8)[..., None]) / np.maximum(K2 * .95 + hell * .8 + dunkel * .45, 1e-3)[..., None]; ka = krumen * ab; c = c * (1 - ka[..., None]) + np.array([.26, .20, .14]) * (kh * ka)[..., None]; a = np.maximum(a, ka)
    sichern('riss', [np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), a[..., None]], -1).astype(F4)], einheit=2., ax=.5, ay=.5, top=True)
# Bewusst ohne die politisch belasteten Zeichen (Sig-, Odal-, Tyr- und Lebensrune)
RUNEN = ['0,0 0,1|0,.05 .6,.35|0,.35 .6,.65', '0,0 0,1|0,0 .6,.3 0,.6 .6,1', '0,1 0,0 .5,.35 0,.7', '0,0 0,1|0,.15 .55,.5 0,.85', '.0,0 .6,1|.6,0 0,1', '0,0 0,1|.6,0 .6,1|0,.35 .6,.65', '0,0 0,1|0,0 .5,.25 0,.5 .5,.75 0,1', '0,0 0,1|0,0 .5,.25|0,.25 .5,.5', '0,0 0,1|0,0 .5,.35', '0,0 0,1|.6,0 .6,1|0,0 .6,.5|.6,0 0,.5', '.3,0 .3,1|0,.5 .6,.25|0,.75 .6,.5', '0,1 0,0 .6,.3|.6,.3 .6,1', '0,0 0,1|.6,0 .6,1|0,0 .6,1|.6,0 0,1', '.5,0 0,.5 .5,1', '0,0 .55,.5 0,1 0,0', '.3,0 .3,1|0,.35 .6,.65']
@folge
def kreis():
    """Runenkreis: dünn in den Boden geritzt, abgenutzt, unterbrochen (weiß, liegt; Rand bei r = 1)."""
    N = 400; rg = np.random.default_rng(6); L = []; m = N / 2
    def ringlinie(r, b, k, wackel=.004): w = np.linspace(0, TAU, 220); q = r * (1 + wackel * np.interp(w, np.linspace(0, TAU, 40), rg.normal(size=40))) * m; return (np.c_[m + np.cos(w) * q, m + np.sin(w) * q], b, b, k)
    L += [ringlinie(.972, 2.6, 1.), ringlinie(.80, 1.25, .75), ringlinie(.935, .8, .5)]; n = 20
    for i in range(n):
        w = i / n * TAU + rg.normal() * .02; g = .105; mi = .868; hoch = np.array([math.cos(w), math.sin(w)]); quer = np.array([-hoch[1], hoch[0]])
        for zug in RUNEN[(i * 7) % 16].split('|'): P = [np.array([float(c) for c in q.split(',')]) for q in zug.split()]; L.append(([m + (hoch * (mi + (.5 - p[1]) * g + rg.normal() * .001) + quer * (p[0] - .3) * g) * m for p in P], 1.9, 1.5, 1.))
        if i % 5 == 0: w += TAU / n / 2; h2 = np.array([math.cos(w), math.sin(w)]); L.append(([m + h2 * .80 * m, m + h2 * .70 * m], 1.6, .3, .8))
    I = linien(N, N, L); alt = np.clip(rausch2(N, N, 26, 2) * 1.7 - .15, .15, 1) * np.clip(rausch2(N, N, 90, 3) * 2.2 - .2, .25, 1); I = I * alt; S = I * 1.25 + ND.gaussian_filter(I, 2.2) * .8 + ND.gaussian_filter(I, 7) * .55; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; a = (1 - np.exp(-S * 1.35)) * glattstufe(1., .985, np.hypot(x, y)); sichern('kreis', [np.concatenate([np.ones((N, N, 3), F4), a[..., None]], -1).astype(F4)], einheit=2., ax=.5, ay=.5, top=True)
@folge
def reif():
    """Reif auf dem Boden: Eisfilm mit Farnen aus Kristallen, am Rand ausgefranst (liegt)."""
    N = 320; rg = np.random.default_rng(23); L = []; m = N / 2
    def farn(p, w, lg, br, t):
        k = max(3, int(lg / 5)); e = p + np.array([math.cos(w), math.sin(w)]) * lg; L.append(([p, e], br, .25, .9))
        if t:
            for i in range(1, k): f = i / k; [farn(p + (e - p) * f, w + v * 1.05, lg * .36 * (1 - f * .8) * rg.uniform(.7, 1.1), br * .6, t - 1) for v in (-1, 1)]
    for i in range(150): w, q = i * 2.4 + rg.normal() * .5, math.sqrt((i + .5) / 150) * .84; farn(np.array([m + math.cos(w) * q * m, m + math.sin(w) * q * m]), w + rg.normal() * 1.3, rg.uniform(.05, .24) * m * (1.15 - q * .5), rg.uniform(.5, 1.1), 2)
    I = linien(N, N, L) * np.clip(rausch2(N, N, 12, 19) * 2.4 - .5, .12, 1); y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y); f = rausch2(N, N, 14, 8) * .6 + rausch2(N, N, 40, 9) * .4; film = np.clip((1.02 - r - (f - .5) * 1.1) * 3.2, 0, 1) * (.30 + .45 * np.clip(rausch2(N, N, 30, 11) * 2 - .5, 0, 1)); g = glattstufe(1., .80, r); h = ND.gaussian_filter(film + I * .6, .8); gy, gx = np.gradient(h); licht = np.clip(.72 - (gx + gy) * 1.6, .35, 1.2)
    a = np.clip(film * .78 + I * .75, 0, .95) * g; c = (np.array([.42, .58, .70]) * film[..., None] * .8 + np.array([.86, .95, 1.]) * I[..., None]) / np.maximum(film * .8 + I, 1e-3)[..., None] * licht[..., None]; sichern('reif', [np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), a[..., None]], -1).astype(F4)], einheit=2., ax=.5, ay=.5, top=True)
@folge
def glut():
    """Verkohlter Boden, in dem es noch glüht (liegt)."""
    N = 256; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y); w = np.arctan2(y, x); f1 = rausch2(N, N, 13, 31); f2 = rausch2(N, N, 34, 32); f3 = rausch2(N, N, 80, 33); ader = np.exp(-np.abs(f1 - .5) * 16) * .5 + np.exp(-np.abs(f2 - .5) * 11) * .5; I = np.clip(ader * 1.9 - .72, 0, 1.) * np.clip(f3 * 2.4 - .5, 0, 1.2) * glattstufe(.98, .15, r + (rausch2(N, N, 8, 35) - .5) * .5); I += np.clip(f3 * 6 - 4.6, 0, 1) * glattstufe(1., .5, r) * .7
    I = I + ND.gaussian_filter(I, 5) * .6; a = np.clip(I * 1.5, 0, 1); c = np.stack([np.interp(np.clip(I, 0, 1.2), [0, .3, .8, 1.2], v) for v in ((.45, .9, 1, 1), (.03, .16, .42, .72), (.0, .01, .06, .28))], -1); sichern('glut', [np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), a[..., None]], -1).astype(F4)], einheit=2., ax=.5, ay=.5, top=True, glut=1.6)
@folge
def schlund():
    """Strudel aus Finsternis (liegt, dreht sich im Spiel)."""
    N = 288; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y) + 1e-4; w = np.arctan2(y, x); R = wuerfel()
    def spirale(arme, zug, sk, z): q = w + np.log(r) * zug; return ND.map_coordinates(R, [(np.cos(q) * arme + 20) % 64, (np.sin(q) * arme + 20) % 64, (np.log(r) * sk + z) % 64], order=1, mode='grid-wrap')
    f = spirale(5., 2.3, 5., 9.) * .55 + spirale(12., 2.6, 10., 30.) * .30 + spirale(28., 2.4, 18., 50.) * .15; faden = np.clip(f * 4.2 - 2.15, 0, 1) * glattstufe(.10, .45, r) * glattstufe(1., .70, r); a = np.clip(glattstufe(1., .52, r + (f - .5) * .55) * 1.05, 0, 1) * .93; a = np.maximum(a, faden * .8); c = np.array([.012, .006, .022]) + faden[..., None] * np.array([.30, .17, .52]) * (.4 + .6 * r[..., None]) + np.array([.05, .02, .09]) * np.clip(f * 2 - .7, 0, 1)[..., None]
    sichern('schlund', [np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), a[..., None]], -1).astype(F4)], einheit=2., ax=.5, ay=.5, top=True)
@folge
def saeule():
    """Lichtschacht: Strahlen, die durch Staub fallen (weiß)."""
    B, H, n = 96, 192, 10; y, x = np.mgrid[0:H, 0:B]; u = (x + .5) / B * 2 - 1; v = 1 - (y + .5) / H; aus = []; R = wuerfel()
    for b in range(n):
        t = b / (n - 1); st = lambda k, z: ND.map_coordinates(R, [(u * k * (1 + .25 * v) + 20) % 64, (v * 1.2 + z) % 64, np.full(u.shape, 11. + t * 2)], order=1, mode='grid-wrap'); strahl = np.clip(st(5, 3.) * 1.7 - .35, 0, 1) * .6 + np.clip(st(14, 9.) * 1.8 - .5, 0, 1) * .4; staubig = .6 + .8 * ND.map_coordinates(R, [(u * 7 + 5) % 64, (v * 13 - t * 3) % 64, np.full(u.shape, 30.)], order=1, mode='grid-wrap'); I = strahl * staubig * np.exp(-(u / .48) ** 2 * (1.15 - .3 * v)) * np.exp(-v * 1.5) * glattstufe(1., .55, v) * glattstufe(.0, .16, v) * math.sin(math.pi * min(1, (t * .92 + .08)) ** .6) * 1.5
        aus.append(np.concatenate([np.ones((H, B, 3), F4), (1 - np.exp(-I))[..., None]], -1).astype(F4))
    sichern('saeule', aus, einheit=1.6, ax=.5, ay=.10)
@folge
def heil():
    """Aufsteigende Glutpunkte in leisem Licht (Schleife, weiß)."""
    N, n = 112, 16; rg = np.random.default_rng(3); P = [(rg.uniform(-.7, .7), rg.random(), rg.uniform(.5, 1.25), rg.uniform(0, TAU), rg.uniform(.45, 1.)) for _ in range(17)]; y, x = np.mgrid[0:N, 0:N] + .5; aus = []
    for b in range(n):
        I = np.zeros((N, N), F4)
        for px, ph, g, w, h in P: t = (ph + b / n) % 1; cx = N * (.5 + px * .42 * (1 - .25 * t) + .035 * math.sin(w + t * 5)); cy = N * (.86 - t * .74 * h); k = math.sin(math.pi * t) ** .7; d = ((x - cx) ** 2 + ((y - cy) / 1.5) ** 2); I += k * (np.exp(-d / (.8 * g) ** 2) * 1.5 + np.exp(-d / (3.2 * g) ** 2) * .16)
        z = rausch2(N, N, 6, 4, math.sin(b / n * TAU) * 1.2); I += np.clip(z * 1.6 - .5, 0, 1) * np.exp(-((x / N - .5) / .30) ** 2 - ((y / N - .82) / .16) ** 2) * .16; aus.append(np.concatenate([np.ones((N, N, 3), F4), (1 - np.exp(-I * 1.4))[..., None]], -1).astype(F4))
    sichern('heil', aus, einheit=2., ax=.5, ay=.16, loop=True)
@folge
def eis():
    """Eiskristalle schießen aus dem Boden (in Cycles gerendert, geschosse.py eiskristalle) in einer Wolke aus Reif."""
    K1 = np.load(f'{FX}/g_eiskristalle.npz')['bilder'].astype(F4) / 255; S1 = schliff('staub', np.load(f'{FX}/staub.npz')['bilder']).astype(F4) / 255; aus = []; n = len(K1); H, B = K1.shape[1:3]
    for b in range(n):
        q = min(15, 1 + b * 15 // n); sb = np.asarray(Image.fromarray((S1[q] * 255).astype(np.uint8)).resize((B, int(B * S1.shape[1] / S1.shape[2])), Image.LANCZOS), F4) / 255; w = np.zeros((H, B, 4), F4); o = int(H * .625 - sb.shape[0] * .53); y0 = max(0, o); h = min(H - y0, sb.shape[0] - (y0 - o)); w[y0:y0 + h] = sb[y0 - o:y0 - o + h]
        nc = w[..., :3] ** 2.2 * np.array([.72, .88, 1.]); na = w[..., 3:] * .72; kc = K1[b][..., :3] ** 2.2; ka = K1[b][..., 3:]; vorn = na * glattstufe(.45, .75, np.arange(H) / H)[:, None, None]; hint = na * (1 - glattstufe(.45, .75, np.arange(H) / H)[:, None, None]); a = ka + hint * (1 - ka); c = kc * ka + nc * hint * (1 - ka); c = nc * vorn + c * (1 - vorn); a = vorn + a * (1 - vorn); aus.append(np.concatenate([np.clip(c / np.maximum(a, 1e-3), 0, 1) ** (1 / 2.2), a], -1).astype(F4))
    sichern('eis', ausklang(aus, .72), einheit=3.2, ax=.5, ay=.375)
@folge
def wurzel():
    """Wurzelwerk (in Cycles gerendert, geschosse.py wurzelwerk): wächst heraus; fx.sheet({ halt }) lässt es stehen und wieder versinken."""
    K = np.load(f'{FX}/g_wurzelwerk.npz')['bilder'].astype(F4) / 255; sichern('wurzel', list(K), einheit=2.7, ax=.5, ay=.36)
@folge
def glanz():
    N = 64; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y); sichern('glanz', [np.concatenate([np.ones((N, N, 3), F4), (np.exp(-(r / .32) ** 2) * .8 + np.exp(-(r / .11) ** 2) * .2)[..., None] * glattstufe(1, .7, r)[..., None]], -1).astype(F4)], einheit=2., ax=.5, ay=.5)
# ------------------------------------------------------------------------------------------------ Teilchen und Bodenflecken
def teilchen():
    """Acht Zellen zu 128 (4 × 2), Helligkeit zählt: 0 Glühen, 1 Funke, 2 Glutstück, 3 Rauch, 4 Staubring, 5 Brocken, 6 Staubwolke, 7 Asche."""
    N = 128; M = 3; g = (np.arange(N * M) + .5) / (N * M) * 2 - 1; x, y = np.meshgrid(g, g); r = np.hypot(x, y); w = np.arctan2(y, x); G = N * M; Z = []; f = lambda k, i: rausch2(G, G, k, i)
    def zelle(l, a): a = np.clip(a, 0, 1) * glattstufe(.99, .90, np.maximum(np.abs(x), np.abs(y))); a_ = a.reshape(N, M, N, M).mean((1, 3)); l_ = (np.clip(l, 0, 1) * a).reshape(N, M, N, M).mean((1, 3)) / np.maximum(a_, 1e-3); l_ = np.where(a_ < .004, l_[a_ > .3].mean() if (a_ > .3).any() else 1, l_); Z.append(np.dstack([l_, l_, l_, a_]))
    zelle(np.ones_like(r), np.exp(-(r / .20) ** 2) * .55 + np.exp(-(r / .45) ** 2) * .45)
    zelle(np.ones_like(r), np.clip(np.exp(-(x / (.050 + .035 * (1 - y))) ** 2) * glattstufe(-.95, -.55, -y * -1 * -1) * 0 + np.exp(-(x / np.maximum(.012, .075 * np.clip((1 - y) / 1.7, 0, 1) ** .8)) ** 2) * glattstufe(-.92, -.70, y) * glattstufe(.95, -.6, y), 0, 1))
    k = r + (f(5, 1) - .5) * .55; zelle(np.clip(1.15 - f(9, 2) * .9 + (1 - k) * .3, .25, 1), glattstufe(.46, .36, k) + np.exp(-(r / .55) ** 2) * .22)
    d = np.clip(1 - (r + (f(5, 3) - .5) * .9) / .86, 0, 1); q = np.clip(d * 1.6, 0, 1) * np.clip(f(11, 4) * 1.5 + .05, .2, 1); h = ND.gaussian_filter(d + f(9, 5) * .35, 6); gy, gx = np.gradient(h); zelle(np.clip(.93 - (gx + gy) * 14, .55, 1), glattstufe(.02, .75, q) * .92)
    ww = lambda k, i: ND.map_coordinates(wuerfel(), [(np.cos(w) * k + 9 + i) % 64, (np.sin(w) * k + 9) % 64, (r * 6 + i) % 64], order=1, mode='grid-wrap'); q = (r - .74 - (ww(2.4, 1) - .5) * .26); zelle(np.clip(.6 + ww(9, 5) * .5, 0, 1), np.where(q > 0, np.exp(-(q / .05) ** 2), np.exp(q / .16)) * np.clip(ww(7, 3) * 2.8 - .8, 0, 1))
    def brocken(saat, zahl=7, gr=.60):
        rg = np.random.default_rng(saat); H_ = np.full(r.shape, 9.); NX = np.zeros_like(r); NY = np.zeros_like(r); NZ = np.ones_like(r)
        for i in range(zahl + 4):
            a = i / zahl * TAU + rg.normal() * .25 if i < zahl else rg.uniform(0, TAU); nz = rg.uniform(.15, .75) if i < zahl else rg.uniform(.75, .97); nxy = math.sqrt(1 - nz * nz); n_ = np.array([math.cos(a) * nxy, math.sin(a) * nxy, nz]); e = gr * rg.uniform(.72, 1.); z = (e - x * n_[0] - y * n_[1]) / n_[2]; m = z < H_; H_ = np.where(m, z, H_); NX, NY, NZ = (np.where(m, c, o) for c, o in zip(n_, (NX, NY, NZ)))
        n1, n2 = f(16, saat), f(40, saat + 1); l = np.clip(NX * -.48 + NY * -.62 + NZ * .55, 0, 1) * 1.15 + .16; l = l * (.72 + .5 * n1) * (.85 + .3 * n2); return l, glattstufe(0, .05, H_ + (n1 - .5) * .10)
    zelle(*brocken(5)); d = np.clip(1 - (r + (f(4, 13) - .5) * .8) / .92, 0, 1); zelle(np.clip(.92 + (f(8, 14) - .5) * .5, .5, 1), d ** 1.4 * (.35 + .9 * f(9, 15)) * 1.1)
    k = np.hypot(x * 1.25 + (f(4, 21) - .5) * .8, y * .85 + (f(4, 22) - .5) * .8) + (f(14, 23) - .5) * .5; zelle(np.clip(.35 + f(12, 24) * .7, .1, 1), glattstufe(.47, .42, k) * glattstufe(.30, .36, f(9, 25) + .12))
    A = np.zeros((N * 2, N * 4, 4), F4)
    for i, z in enumerate(Z): A[i // 4 * N:i // 4 * N + N, i % 4 * N:i % 4 * N + N] = z
    im = Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f'{ZIEL}/teilchen.webp', quality=88, method=6, alpha_quality=95, exact=True); b = Image.new('RGBA', im.size, (90, 60, 40, 255)); b.alpha_composite(im); b.convert('RGB').save(f'{FX}/teilchen.png'); print('teilchen', os.path.getsize(f'{ZIEL}/teilchen.webp') // 1024, 'KB')
def boden():
    """Flecken, die den Boden abdunkeln (weiß = unverändert, schwarz = voller Fleck): Ruß, aufgewühlte Erde, Blut."""
    N = 256; y, x = (np.mgrid[0:N, 0:N] + .5) / N * 2 - 1; r = np.hypot(x, y); w = np.arctan2(y, x); f = lambda k, i: rausch2(N, N, k, i); R = wuerfel(); ww = lambda k, i, q=3.: ND.map_coordinates(R, [(np.cos(w) * k + 9 + i) % 64, (np.sin(w) * k + 9) % 64, (r * q + i) % 64], order=1, mode='grid-wrap'); Z = []
    strahl = ww(7, 2, 1.5) * .6 + ww(17, 5, 2.) * .4; k = r + (f(6, 1) - .5) * .35 + (.5 - strahl) * .42 * glattstufe(.2, .8, r) + (f(15, 2) - .5) * .30; Z.append(np.clip(glattstufe(.98, .10, k) * (.72 + .5 * f(20, 3)) * glattstufe(1., .82, r), 0, 1))
    k = r + (f(9, 17) - .5) * .42; korn = np.clip(f(34, 12) * 2.6 - 1., 0, 1); aus = np.clip(ww(6, 7, 5.) * 1.6 + f(22, 18) * 1.4 - 1.35, 0, 1) * glattstufe(1., .45, r) * glattstufe(.25, .5, r); Z.append(np.clip(glattstufe(.62, .22, k) * (.6 + .5 * f(16, 14)) + aus * .55 * (.4 + .6 * korn) + korn * glattstufe(.95, .3, r) * .3, 0, 1) * glattstufe(1., .85, r))
    rg = np.random.default_rng(9); m = np.zeros((N, N), F4)
    for i in range(15): a, q = rg.uniform(0, TAU), rg.uniform(0, .26); g = rg.uniform(.09, .22); m = np.maximum(m, glattstufe(1.12, .92, np.hypot((x - math.cos(a) * q) / g, (y - math.sin(a) * q) / g / rg.uniform(.7, 1.2)) + (f(12, 30) - .5) * .6))
    for i in range(46): a = rg.normal() * 1.1 + .6; q = .28 + abs(rg.normal()) * .28; g = rg.uniform(.007, .034) * (1.25 - q); dx, dy = x - math.cos(a) * q, y - math.sin(a) * q; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); m = np.maximum(m, glattstufe(1.15, .85, np.hypot(u / g / rg.uniform(1.2, 3.), v / g)))
    Z.append(m * (.80 + .25 * f(10, 33)) * glattstufe(1., .93, r)); A = 1 - np.clip(np.concatenate(Z, 1), 0, 1); im = Image.fromarray((A * 255 + .5).astype(np.uint8)).convert('RGB'); im.save(f'{ZIEL}/boden.webp', quality=82, method=6); im.save(f'{FX}/boden.png'); print('boden', os.path.getsize(f'{ZIEL}/boden.webp') // 1024, 'KB')
# ------------------------------------------------------------------------------------------------ Packen
def zuschnitt(A, i):
    """Leere Ränder und unsichtbare Schlussbilder weg; Fußpunkt und Maßstab wandern mit."""
    al = A[..., 3]; voll = [k for k in range(len(A)) if al[k].max() > 5]
    if not i.get('loop'): A = A[:voll[-1] + 1]
    H, W = A.shape[1:3]; m = A[..., 3].max(0) > 3; r, c = np.where(m.any(1))[0], np.where(m.any(0))[0]
    y0, y1, x0, x1 = max(0, r[0] - 2), min(H, r[-1] + 3), max(0, c[0] - 2), min(W, c[-1] + 3); i = dict(i); ax, ay = i.get('ax', .5), i.get('ay', .5)
    i['ax'] = round((ax * W - x0) / (x1 - x0), 4); i['ay'] = round((ay * H - (H - y1)) / (y1 - y0), 4); i['einheit'] = round(i['einheit'] * (x1 - x0) / W, 4)
    return A[:, y0:y1, x0:x1], i
# Letzter Schliff vor dem Packen: Rauschen, das mit der Wolke wächst, frisst runde Ränder an und fleckt die Fläche; dazu mehr Kontrast von Ballen zu Ballen.
# (kante, flecken, kontrast, dunkel, dunst) – dunkel: abkühlende Glut wird rußig statt ziegelrot; dunst: feiner Staub, der die Ballen verbindet
SCHLIFF = {'explosion': (.5, .32, .9, .5, .12), 'knall': (.55, .32, .9, .46, .2), 'staub': (.95, .24, .9, 0, 1.5), 'rauch': (.75, .18, .9, 0, .4), 'qualm': (.7, .16, .8, 0, .3)}
def schliff(n, A):
    kante, flecken, kontrast, dunkel, dunst = SCHLIFF[n]; N, H, W = A.shape[:3]; rg = np.random.default_rng(len(n) * 7 + 1); G = 160
    R = sum(q * (lambda u: (u - u.mean()) / u.std())(ND.gaussian_filter(rg.normal(size=(24, G, G)), (2.2, s, s), mode='wrap')) for q, s in ((.55, 5.), (.45, 2.6), (.4, 1.35))); R = np.clip(R / R.std() * .22 + .5, 0, 1); Y, X = np.mgrid[:H, :W].astype(float); aus = np.zeros_like(A)
    for k in range(N):
        z = A[k].astype(float) / 255; a = z[..., 3]; g = a.sum()
        if g < 1: continue
        cx, cy = (X * a).sum() / g, (Y * a).sum() / g; rad = max(6., math.sqrt((a > .25).sum() / math.pi) + .12 * W); m = 34. / rad
        r = ND.map_coordinates(R, [np.full((H, W), 2 + k * .35), (Y - cy) * m + 80, (X - cx) * m + 80], order=1, mode='wrap'); r2 = ND.map_coordinates(R, [np.full((H, W), 12 + k * .35), (Y - cy) * m * 1.9 + 30, (X - cx) * m * 1.9 + 50], order=1, mode='wrap')
        spaet = min(1., k / (N * .25)); L = z[..., :3].max(-1); w = ND.gaussian_filter(a, W / 16) + 1e-4; Lm = ND.gaussian_filter(L * a, W / 16) / w; f = np.clip((L + .04) / (Lm + .04), .4, 1.5) ** kontrast * (1 + flecken * (r2 - .5) * 2 * (.35 + .65 * spaet))
        c = np.clip(z[..., :3] * f[..., None], 0, 1)
        if dunkel: heiss = glattstufe(.62, .95, c.max(-1)); q = (1 - heiss) * spaet; c = c * (1 - q * dunkel * (1 - .55 * c.max(-1)))[..., None]; grau = c.mean(-1, keepdims=True); c = c + (grau * np.array([1.12, 1., .88]) - c) * (q * .38)[..., None]
        fr = kante * (.45 + .55 * spaet); am = max(.02, np.percentile(a[a > .01], 97)) if (a > .01).any() else 1.; b = np.clip(a / am, 0, 1); a2 = np.minimum(b, np.clip((b - fr * .55 * r) / (1 - fr * .5), 0, 1)) * am
        a2 = a2 * (1 - .22 * min(1, dunst)); hz = np.minimum(.8, ND.gaussian_filter(a, W / 13) * dunst * np.clip(-.05 + 1.5 * r2, 0, 1.4)); hc = np.stack([ND.gaussian_filter(c[..., q] * a, W / 15) / (ND.gaussian_filter(a, W / 15) + 1e-3) for q in range(3)], -1); aa = a2 + hz * (1 - a2); c = (c * a2[..., None] + hc * (hz * (1 - a2))[..., None]) / np.maximum(aa, 1e-4)[..., None]; a2 = aa; aus[k] = (np.concatenate([np.clip(c, 0, 1), a2[..., None]], -1) * 255 + .5).astype(np.uint8)
    return aus
def reifrand(A):
    """Der Reif läuft fleckig aus, statt als Scheibe zu enden."""
    H, W = A.shape[1:3]; rg = np.random.default_rng(5); r = sum(q * (lambda u: u / u.std())(ND.gaussian_filter(rg.normal(size=(H, W)), s, mode='wrap')) for q, s in ((.6, W / 16), (.4, W / 34), (.25, W / 70))); Y, X = np.mgrid[:H, :W]; d = np.hypot((X - W / 2) / (W / 2), (Y - H / 2) / (H / 2))
    B = A.copy(); B[..., 3] = (A[..., 3] * glattstufe(1., .42, d + r * .17) * np.clip(.78 + r * .22, .3, 1)).astype(np.uint8); return B
def nurpunkte(A):
    """Aufsteigende Glutpunkte ohne den blassen Schein darunter (der bekäme Stufen; weiches Licht macht das Teilchen 'glow')."""
    a = A[..., 3] / 255.; B = A.copy(); B[..., 3] = (np.clip((a - .2) / .62, 0, 1) * 255).astype(np.uint8); return B
KLEINER = {'welle': .75, 'saeule': .6, 'gift': .8, 'heil': .85, 'reif': .85}      # weiche Folgen kommen mit weniger Punkten aus (der Maßstab steht in Einheiten, bleibt also gleich)
def kleiner(A, f):
    r = []
    for z in A: p = z.astype(float) / 255; p[..., :3] *= p[..., 3:]; g = (round(z.shape[1] * f), round(z.shape[0] * f)); q = np.stack([np.asarray(Image.fromarray(p[..., k].astype(np.float32)).resize(g, Image.LANCZOS)) for k in range(4)], -1); q[..., :3] /= np.maximum(q[..., 3:], 1e-3); r.append((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8))
    return np.stack(r)
def packen(breite=2048):
    X = {}
    for n in FOLGEN:
        if not os.path.exists(f'{FX}/{n}.npz'): print('FEHLT:', n); continue
        z = np.load(f'{FX}/{n}.npz'); X[n] = zuschnitt(schliff(n, z['bilder']) if n in SCHLIFF else reifrand(z['bilder']) if n == 'reif' else nurpunkte(z['bilder']) if n == 'heil' else z['bilder'], json.loads(str(z['info'])))
    for n, f in KLEINER.items():
        if n in X: X[n] = (kleiner(X[n][0], f), X[n][1])
    # gleich große Zellen kommen in dasselbe Raster (weniger Verschnitt); hohe zuerst, Restbreiten werden mit kleineren gefüllt
    gr = {}
    for n, (A, i) in X.items(): gr.setdefault(A.shape[1:3], []).append(n)
    frei = [(0, 0, breite, 10 ** 6)]; lage = {}; H = 0
    def passt(bw, bh):
        best = None
        for f in frei:
            if f[2] >= bw and f[3] >= bh and (best is None or (f[1], f[3], f[0]) < (best[1], best[3], best[0])): best = f
        return best
    for (ch, cw), namen in sorted(gr.items(), key=lambda q: -q[0][0] * 10 - len(q[1])):
        for n in namen:
            N = X[n][0].shape[0]; b = None
            kand = []
            for sp in range(1, min(N, breite // (cw + 2)) + 1):      # Spaltenzahl suchen, die am wenigsten Höhe kostet
                ze = -(-N // sp); f = passt(sp * (cw + 2), ze * (ch + 2))
                if f: kand.append((max(H, f[1] + ze * (ch + 2)), (sp * ze - N) * cw * ch, f[1], sp, ze, f))
            _, _, _, sp, ze, f = min(kand, key=lambda q: q[:4]); bw, bh = sp * (cw + 2), ze * (ch + 2); x, y = f[0], f[1]; lage[n] = (x + 1, y + 1, sp); H = max(H, y + bh); neu = []
            for (a, b_, c, d) in frei:      # freie Rechtecke zerschneiden
                if x >= a + c or x + bw <= a or y >= b_ + d or y + bh <= b_: neu.append((a, b_, c, d)); continue
                if x > a: neu.append((a, b_, x - a, d))
                if x + bw < a + c: neu.append((x + bw, b_, a + c - x - bw, d))
                if y > b_: neu.append((a, b_, c, y - b_))
                if y + bh < b_ + d: neu.append((a, y + bh, c, b_ + d - y - bh))
            frei = [p for i, p in enumerate(neu) if not any(i != j and q[0] <= p[0] and q[1] <= p[1] and q[0] + q[2] >= p[0] + p[2] and q[1] + q[3] >= p[1] + p[3] and (q != p or j < i) for j, q in enumerate(neu))]
    H = (H + 3) // 4 * 4; M = np.zeros((H, breite, 4), np.uint8); info = {}
    for n, (A, i) in X.items():
        x, y, sp = lage[n]; N, ch, cw = A.shape[:3]
        for k in range(N):
            z = A[k].astype(F4) / 255; a = z[..., 3]; g = ND.gaussian_filter(a, 6) + 1e-4; voll = np.stack([ND.gaussian_filter(z[..., c] * a, 6) / g for c in range(3)], -1); t = glattstufe(.0, .06, a)[..., None]; c = z[..., :3] * t + np.clip(voll, 0, 1) * (1 - t)      # unter durchsichtigen Stellen die Farbe der Nachbarn: keine Säume, kleineres Bild
            X0, Y0 = x + k % sp * (cw + 2), y + k // sp * (ch + 2); M[Y0:Y0 + ch, X0:X0 + cw] = (np.concatenate([c, a[..., None]], -1) * 255 + .5).astype(np.uint8)
        info[n] = {'x': x, 'y': y, 'cw': cw, 'ch': ch, 'step': [cw + 2, ch + 2], 'cols': sp, 'first': 0, 'n': N, 'loop': bool(i.get('loop')), 'top': bool(i.get('top')), 'units': i['einheit'], 'ax': i['ax'], 'ay': round(i['ay'], 4), **({'glut': i['glut']} if i.get('glut') else {})}
    Image.fromarray(M).save(f'{ZIEL}/fx.webp', quality=int(os.environ.get('GUETE', 78)), method=6, alpha_quality=70, exact=True); json.dump({'size': [breite, H], 'sheets': info}, open(f'{ZIEL}/fx.json', 'w'), separators=(',', ':')); print('fx', M.shape, os.path.getsize(f'{ZIEL}/fx.webp') // 1024, 'KB'); b = Image.new('RGBA', (breite, H), (74, 74, 51, 255)); b.alpha_composite(Image.fromarray(M)); b.convert('RGB').resize((breite // 2, H // 2)).save(f'{FX}/fx.png')
if __name__ == '__main__':
    was, rest = sys.argv[1], sys.argv[2:]
    if was == 'folge':
        for n in rest or FOLGEN: t0 = time.time(); FOLGEN[n](); print(n, f'{time.time() - t0:.0f} s', flush=True)
    elif was == 'ansicht': [ansicht(n) for n in rest]
    else: [{'packen': packen, 'teilchen': teilchen, 'boden': boden}[n]() for n in sys.argv[1:]]
