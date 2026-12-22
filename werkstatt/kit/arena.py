"""Arenen: Gelände, Fluss, Brücken, Bewuchs, Mauern – gerendert als ein großes Bild, das im Spiel genau unter der Kamera auf dem Boden liegt.
Maß: 1 Einheit = 1 Feld. Spielfeld X −9…9 (Spiel x 0…18), Y −16…16 (Spiel z = 16 − Y: die eigene Seite liegt bei −Y, vorn). Fluss |Y| < 1, Brücken bei X = ±5.5, 2 Felder breit.
Türme stehen bei (±5.5, ±9.5) und (0, ±13). Sichtbar ist X ±14, Y ±24. Das Spielfeld selbst muss flach (Höhe um 0) und lesbar bleiben: ruhiger Boden, nichts Hohes darin."""
import os, math, time, numpy as np, bpy
from mathutils import Matrix, Vector
from PIL import Image
from .netz import *
from . import bild as B, stoff as S
EL_FELD = math.radians(58); PPF = 64; BREIT, HOCH = 28, 2608 / PPF / math.sin(EL_FELD)     # Bildgröße 1792 × 2608
TEX = os.environ.get('WERKSTATT_TEX') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'texturen')
# ---------------------------------------------------------------- Lage der Dinge (X, Y Felder → 0..1)
def innen(X, Y, rand=.6): return glattstufe(rand, -rand, np.maximum(np.abs(X) - 9, np.abs(Y) - 16))       # 1 im Spielfeld
def strecke(X, Y, a, b): a, b = np.asarray(a, float), np.asarray(b, float); p = np.stack([X, Y], -1) - a; d = b - a; t = np.clip(p @ d / (d @ d), 0, 1); return np.linalg.norm(p - t[..., None] * d, axis=-1)
def wege(X, Y, breite=1.5):
    """Trampelpfade: Bergfried → Außentürme → Brücken, auf beiden Seiten gleich."""
    d = np.full(X.shape, 99.); aY = np.abs(Y); aX = np.abs(X)
    for a, b in (((5.5, 0), (5.5, 9.5)), ((5.5, 9.5), (4.6, 12.)), ((4.6, 12.), (0, 13.))): d = np.minimum(d, strecke(aX, aY, a, b))
    r = fraktal(np.stack([X, Y, X * 0], -1).reshape(-1, 3), .55, 3, 4).reshape(X.shape) * .9; return glattstufe(breite + .75, breite - .75, d + r)
def plaetze(X, Y, r=1.7, rm=2.4): return np.maximum(glattstufe(r + .25, r - .25, np.hypot(np.abs(X) - 5.5, np.abs(Y) - 9.5)), glattstufe(rm + .25, rm - .25, np.hypot(X, np.abs(Y) - 13)))   # Turmplätze
def ufer(X, Y, breite=.9, saat=0):
    """1 am Wasser, 0 im Land; die Uferlinie ist unregelmäßig, bleibt aber bei |Y| ≈ 1."""
    n = fraktal(np.stack([X, np.sign(Y) * 3, X * 0], -1).reshape(-1, 3), .8, 4, saat).reshape(X.shape) * .22; return glattstufe(1.05 + breite, 1.05, np.abs(Y) + n)
def flussbett(X, Y, tief=.6, saat=0):
    """Höhe des Flussbetts (0 am Land, −tief in der Mitte)."""
    n = fraktal(np.stack([X, np.sign(Y) * 3, X * 0], -1).reshape(-1, 3), .8, 4, saat).reshape(X.shape) * .16; return -tief * glattstufe(1.12, .72, np.abs(Y) + n)
def rauh(X, Y, skala=.5, saat=0, stufen=4): return fraktal(np.stack([X, Y, X * 0], -1).reshape(-1, 3), skala, stufen, saat).reshape(X.shape)      # −1..1
def draussen(X, Y): return np.maximum(np.maximum(np.abs(X) - 9, np.abs(Y) - 16), 0)       # Abstand vom Spielfeld
# ---------------------------------------------------------------- Boden
def lage(tex, skala=5., farbe='#ffffff', hell=1., saett=.85, relief=1., rauheit=.9, kontrast=1.): return dict(tex=tex, skala=skala, farbe=farbe, hell=hell, saett=saett, relief=relief, rauheit=rauheit, kontrast=kontrast)
def _bodenstoff(lagen, bruch=.55, bruchskala=2.2):
    """Bis zu vier Lagen echter Bodentexturen (kit.arena.lage); die Gewichte der Lagen 1–3 stehen im Punktattribut 'zonen'. Ränder brechen an Höhe und Rauschen auf."""
    b = S.Bau('boden'); p = b.n('ShaderNodeNewGeometry').outputs['Position']; z = b.n('ShaderNodeSeparateColor', {0: b.n('ShaderNodeAttribute', attribute_name='zonen').outputs['Color']}); farbe = hoehe = rau = None
    def bildn(n, art, v):
        k = b.n('ShaderNodeTexImage', {'Vector': v}); f = os.path.join(TEX, f'{n}_{art}.jpg'); k.image = bpy.data.images.load(f, check_existing=True); k.image.colorspace_settings.name = 'sRGB' if art == 'f' else 'Non-Color'; return k.outputs[0]
    gross = b.rausch(.35, 3, .5, 0, p); fleck = b.rausch(.13, 3, .5, 0, p)
    for i, L in enumerate(lagen):
        v1 = b.n('ShaderNodeMapping', {0: p, 3: (1 / L['skala'],) * 3}).outputs[0]; v2 = b.n('ShaderNodeMapping', {0: p, 1: (3.7, 1.9, 0), 2: (0, 0, .7), 3: (1 / L['skala'] / 1.37,) * 3}).outputs[0]; m = b.stufe(gross, .46, .54); c = b.misch(m, bildn(L['tex'], 'f', v1), bildn(L['tex'], 'f', v2)); h = b.misch(m, bildn(L['tex'], 'h', v1), bildn(L['tex'], 'h', v2)); h = b.n('ShaderNodeSeparateColor', {0: h}).outputs[0]
        c = b.n('ShaderNodeHueSaturation', {'Saturation': L['saett'], 'Value': L['hell'], 'Color': c}).outputs[0]; c = b.misch(1., c, L['farbe'], 'MULTIPLY')
        if L['kontrast'] != 1: c = b.n('ShaderNodeBrightContrast', {0: c, 2: (L['kontrast'] - 1)}).outputs[0]
        c = b.misch(b.stufe(fleck, .30, .70, 0, .38), c, b.misch(1., c, '#8a8a8a', 'MULTIPLY'))      # großflächige Helligkeitsunterschiede
        hr = b.math('MULTIPLY', h, L['relief'])
        if farbe is None: farbe, hoehe, rau = c, hr, L['rauheit']; continue
        w = b.math('ADD', z.outputs[i - 1], b.math('MULTIPLY', b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', b.rausch(bruchskala, 6, .65, 0, p), .7), b.math('MULTIPLY', h, .3)), .5), bruch * 1.6)); w = b.math('MULTIPLY', b.stufe(w, .40, .60), b.stufe(z.outputs[i - 1], .0, .08)); farbe = b.misch(w, farbe, c); hoehe = b.n('ShaderNodeMix', {0: w, 2: hoehe, 3: hr}).outputs[0]; rau = b.n('ShaderNodeMix', {0: w, 2: rau, 3: L['rauheit']}).outputs[0]
    ao = b.hoehlung(.5); farbe = b.misch(b.stufe(ao, .8, .25, 0, .65), farbe, '#120e0a'); return b.fertig(farbe, rau, relief=hoehe, relief_staerke=.75, relief_weit=.10)
def gelaende(sc, hoehe, zonen, lagen, schritt=.09, **k):
    """hoehe(X, Y) → Z; zonen(X, Y) → (…, 3) Gewichte der Lagen 1–3 über Lage 0. Gibt eine Funktion z(x, y) zurück (zum Aufstellen)."""
    nx, ny = int(30 / schritt), int(52 / schritt); X, Y = np.meshgrid(np.linspace(-15, 15, nx), np.linspace(-26, 26, ny), indexing='ij'); Z = np.asarray(hoehe(X, Y), float); W = np.clip(np.asarray(zonen(X, Y), float), 0, 1).reshape(-1, 3); g = gitter(np.stack([X, Y, Z], -1)); me = bpy.data.meshes.new('gelaende'); f = np.array(g.f, np.int32); me.vertices.add(len(g.v)); me.vertices.foreach_set('co', g.v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.validate(); me.shade_smooth()
    a = me.color_attributes.new('zonen', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[W, np.ones(len(W))].astype(np.float32).ravel()); me.materials.append(_bodenstoff(lagen, **k)); sc.collection.objects.link(bpy.data.objects.new('gelaende', me))
    from scipy.interpolate import RegularGridInterpolator as I
    q = I((X[:, 0], Y[0]), Z, bounds_error=False, fill_value=0.); return lambda x, y: q(np.stack([np.asarray(x, float), np.asarray(y, float)], -1))
# ---------------------------------------------------------------- Aufstellen
def ding(sc, teile, ort=(0, 0, 0), dreh=0., k=1.):
    """teile: [(Netz, Stoff)] einmal aufstellen."""
    for g, st in teile: sc.collection.objects.link(_ob(_netz(g, st), ort, dreh, k))
def _netz(g, st, glatt=38):
    me = bpy.data.meshes.new('d'); me.from_pydata(g.v.tolist(), [], g.f); me.validate(); a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT')
    if len(me.vertices) == len(g.v): a.data.foreach_set('vector', g.v.astype(np.float32).ravel())
    me.materials.append(st); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(glatt)); return me
def _ob(me, ort, dreh=0., k=1., kipp=(0, 0)): o = bpy.data.objects.new('d', me); o.location = tuple(float(c) for c in ort); o.rotation_euler = (math.radians(kipp[0]), math.radians(kipp[1]), math.radians(dreh)); o.scale = (k,) * 3 if np.isscalar(k) else tuple(k); return o
def streue(sc, varianten, orte, groesse=(.8, 1.2), kipp=6, saat=0):
    """Viele Kopien verstreuen. varianten: Liste von [(Netz, Stoff), …]; orte (N, 3)."""
    rg = np.random.default_rng(saat); M = [[_netz(g, st) for g, st in v] for v in varianten]
    for p in np.asarray(orte): 
        d, k, ki = rg.uniform(0, 360), rg.uniform(*groesse), rg.normal(size=2) * kipp
        for me in M[int(rg.integers(len(M)))]: sc.collection.objects.link(_ob(me, p, d, k, ki))
def orte(n, z, wo, saat=0, abstand=0., bereich=(-14.5, 14.5, -25, 25)):
    """n zufällige Punkte mit Wahrscheinlichkeit wo(X, Y) 0..1 auf dem Gelände z; abstand: Mindestabstand (Felder)."""
    rg = np.random.default_rng(saat + 77); m = max(20000, n * 30); x, y = rg.uniform(*bereich[:2], m), rg.uniform(*bereich[2:], m); q = np.clip(wo(x, y), 0, 1) > rg.uniform(0, 1, m); x, y = x[q], y[q]
    if abstand:
        r = []; zellen = {}
        for a, b in zip(x, y):
            i, j = int(a // abstand), int(b // abstand)
            if any((a - c) ** 2 + (b - d) ** 2 < abstand ** 2 for u in (-1, 0, 1) for v in (-1, 0, 1) for c, d in zellen.get((i + u, j + v), ())): continue
            zellen.setdefault((i, j), []).append((a, b)); r.append((a, b))
            if len(r) >= n: break
        x, y = np.array(r).T if r else (np.zeros(0), np.zeros(0))
    x, y = x[:n], y[:n]; return np.stack([x, y, z(x, y)], -1)
# ---------------------------------------------------------------- Bewuchs und Kleinteile: liefern Varianten für streue
def gras(farben=('#4c5226', '#8a8248'), hoch=.22, halme=22, breit=.012, weit=.16, n=5, biegung=.8):
    from .ruestung import straehnen
    r = []
    for i in range(n): rg = np.random.default_rng(i); a = rg.uniform(0, TAU, halme); q = np.sqrt(rg.uniform(0, 1, halme)) * weit; w = np.stack([np.cos(a) * q, np.sin(a) * q, a * 0 - .02], 1); d = norm(np.stack([np.cos(a) * .5, np.sin(a) * .5, a * 0 + 1.], 1) + rg.normal(size=(halme, 3)) * .15); r.append([(straehnen(w, d, hoch, breit, 4, 3, .4, biegung, i), S.haar(*farben))])
    return r
def _blattwolke(n, r, blatt, saat, flach=.8, hohl=.55):
    """n Blätter (Rauten) auf einer unregelmäßigen Kugelwolke."""
    rg = np.random.default_rng(saat); d = norm(rg.normal(size=(n, 3))); d[:, 2] = np.abs(d[:, 2]) * .9 - .15; q = r * (hohl + (1 - hohl) * rg.uniform(0, 1, n) ** .5) * (1 + .35 * fraktal(d * 2., 1.2, 3, saat)); c = d * q[:, None] * (1, 1, flach); u = norm(np.cross(d + rg.normal(size=(n, 3)) * .6, (0, 0, 1))); v = norm(np.cross(u, d + rg.normal(size=(n, 3)) * .5)); l = blatt * rg.uniform(.6, 1.3, n)[:, None]; P = np.stack([c - u * l * .5, c - v * l, c + u * l * .5, c + v * l], 1).reshape(-1, 3); return Netz(P, np.arange(n * 4).reshape(-1, 4))
def blattstoff(farbe='#3c4a20', hell='#6a7434', dunkel='#1a200e'):
    b = S.Bau('blatt'); o = b.n('ShaderNodeObjectInfo').outputs['Random']; n = b.rausch(7, 3); c = b.misch(b.stufe(n, .35, .65), farbe, hell); c = b.misch(b.math('MULTIPLY', o, .4), c, dunkel); c = b.misch(b.stufe(b.hoehlung(.35), .7, .1, 0, .85), c, '#0a0c06'); return b.fertig(c, .75, haut=.1)
def busch(farben=('#3a4620', '#667036', '#181d0c'), r=.45, n=4, blaetter=420, blatt=.075): return [[(_blattwolke(blaetter, r, blatt, i), blattstoff(*farben))] for i in range(n)]
def ast_baum(saat=0, hoch=3.2, dick=.17, tiefe=5, schief=.12, weit=.55, spitze=None):
    """Kahler Baum: (Netz der Äste, Liste der Astspitzen)."""
    rg = np.random.default_rng(saat); T = []; E = []
    def ast(a, d, l, r, t):
        m = a + d * l * .5 + rg.normal(size=3) * l * .07; b = a + d * l + rg.normal(size=3) * l * .06; T.append(rohr([a, m, b], [r, r * .82, r * .62], 7 if t > 2 else 5, 7))
        if t <= 1: E.append(b); return
        for _ in range(3 if t >= tiefe - 1 else int(rg.integers(2, 4))): ast(b - d * l * rg.uniform(0, .25), norm(d + rg.normal(size=3) * weit + (0, 0, .12)), l * rg.uniform(.62, .82), r * .60, t - 1)
    ast(np.array([0, 0, -.2]), norm(v3(rg.normal() * schief, rg.normal() * schief, 1)), hoch * .34, dick, tiefe); n = len(T); from .bauwerk import summe; w = [rohr([(0, 0, .25), (np.cos(a) * dick * 2, np.sin(a) * dick * 2, .05), (np.cos(a) * dick * 4.5, np.sin(a) * dick * 4.5, -.12)], [dick * .8, dick * .5, dick * .15], 6, 7) for a in rg.uniform(0, TAU, 5)]; return summe(T + w), np.array(E)
def toter_baum(n=4, farben=('#4a3f33', '#1d1712'), **k): return [[(ast_baum(i * 3 + 1, **k)[0], S.holz(*farben))] for i in range(n)]
def laubbaum(n=4, farben=('#36421c', '#5e6a30', '#141a0a'), rinde=('#43382c', '#1a140f'), blatt=.11, dichte=46, **k):
    r = []
    for i in range(n):
        g, E = ast_baum(i * 5 + 2, **{'hoch': 3.4, **k}); L = [_blattwolke(dichte, .42, blatt, i * 100 + j, .8, .2).verschoben(*e) for j, e in enumerate(E)]; from .bauwerk import summe; r.append([(g, S.holz(*rinde)), (summe(L), blattstoff(*farben))])
    return r
def tanne(n=4, hoch=3.6, breit=1.05, farben=('#27351f', '#4a5a34', '#0e140b'), rinde=('#3c3026', '#17110c'), kahl=0., schnee=False):
    """Fichte aus hängenden Astkränzen. kahl 0..1: fehlende Äste."""
    from .ruestung import straehnen
    r = []
    for i in range(n):
        rg = np.random.default_rng(i + 9); W = []; D = []; Lg = []
        for t in np.linspace(.10, .98, 26):
            m = int(16 * (1 - t) + 5); R = breit * (1 - t) ** .85
            for a in np.linspace(0, TAU, m, endpoint=False) + rg.uniform(0, 1):
                if rg.uniform() < kahl: continue
                for q in np.linspace(.10, 1, 7): p = v3(np.cos(a) * R * q, np.sin(a) * R * q, hoch * t - R * q * .42 * q); W += [p] * 5; d = v3(np.cos(a), np.sin(a), -.45); D += [norm(d + rg.normal(size=3) * .75) for _ in range(5)]
        g = straehnen(np.array(W), np.array(D), .17, .011, 3, 3, .2, .35, i); T = [(rohr([(0, 0, -.2), (rg.normal() * .04, rg.normal() * .04, hoch * .5), (0, 0, hoch)], [.11, .07, .012], 8, 12), S.holz(*rinde)), (g, S.haar(farben[0], farben[1]))]
        if schnee: T.append((straehnen(np.array(W)[::4] + (0, 0, .05), np.array(D)[::4], .17, .020, 3, 3, .2, .35, i + 50), S.fels('#dfe6ea', '#a9b8c4', 0., 1., .1)))
        r.append(T)
    return r
def felsen(n=5, stoff=None, kantig=.55, flach=.7): return [[(stein((1, .85, flach), i * 7 + 1, kantig, 22).genarbt(.05, 3., i), stoff or S.fels('#6b665c', '#312d27', .45, .8))] for i in range(n)]
def kiesel(n=6, stoff=None): return [[(stein((1, .8, .6), i * 5, .3, 9), stoff or S.fels('#77726a', '#3b372f', 0., 2.))] for i in range(n)]
def knochenreste(n=4):
    from .figur import HIER; d = np.load(HIER + '/basis/schaedel.npz'); s = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']]); k = S.knochen(); s.v -= s.v.mean(0); r = [[(s.gedreht('x', 60 * (i - 1)), k)] for i in range(2)]; b = lambda i: rohr([(-.16, 0, 0), (-.10, .01, .01), (.10, -.01, .01), (.16, 0, 0)], [.030, .016, .016, .032], 7, 8); r += [[(b(i), k)] for i in range(max(1, n - 2))]; return r
def zaun(p, q, saat=0, hoch=.7): from .bauwerk import stamm, summe, balken; rg = np.random.default_rng(saat); p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); n = max(2, int(L / 1.1)); P = [p + (q - p) * t for t in np.linspace(0, 1, n)]; T = [stamm((*a, -.1), (*(a + rg.normal(size=2) * .06), hoch * rg.uniform(.85, 1.1)), .055, .1, i, 7) for i, a in enumerate(P)]; T += [stamm((*a, hoch * h + rg.normal() * .05), (*b, hoch * h + rg.normal() * .06), .035, 0, i, 6) for i, (a, b) in enumerate(zip(P, P[1:])) for h in (.42, .78) if rg.uniform() > .15]; return [(summe(T), S.holz('#5a4a3a', '#241b13', 1., 0))]
# ---------------------------------------------------------------- Wasser und Brücken
def wasser(sc, tief='#101a1c', flach='#2c3a34', hoehe=-.20, art='wasser', welle=1., halb=1.7):
    """Wasserfläche; im Spiel bewegt sie sich (Maske R). art: 'wasser', 'lava' (leuchtet, Maske R und B), 'eis' (steht still, keine Maske), 'sumpf'."""
    b = S.Bau('wasser'); p = b.n('ShaderNodeNewGeometry').outputs['Position']; y = b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[1]; e = b.stufe(b.math('ADD', b.math('ABSOLUTE', y), b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(.9, 4, .55, 0, p), .5), .5)), .35, 1.0); n = b.rausch(1., 5, .6, .4, b.n('ShaderNodeMapping', {0: p, 3: (1.3, 3.6, 1)}).outputs[0]); c = b.misch(e, tief, flach); c = b.misch(b.stufe(n, .52, .74, 0, .35), c, flach)
    if art == 'lava': r = b.zellen(1.1, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: p, 1: b.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 1.2}).outputs[1]}, operation='ADD').outputs[0]); k = b.stufe(r, .22, .0); m = b.fertig(b.misch(b.stufe(n, .4, .6), '#1a0e0a', '#3a1a0e'), .8, relief=b.stufe(r, 0, .3), relief_staerke=.8, relief_weit=.1, glut=b.math('ADD', b.math('MULTIPLY', k, 5.), .35), glutfarbe=b.misch(k, '#c22a06', '#ff9a3a'), team='haupt')
    elif art == 'eis': r = b.zellen(.8, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: p, 1: b.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 1.5}).outputs[1]}, operation='ADD').outputs[0]); m = b.fertig(b.misch(b.stufe(r, .03, 0, 0, .8), b.misch(b.stufe(n, .4, .65), tief, flach), '#dfeaf0'), .16, relief=n, relief_staerke=.15, relief_weit=.02, glanz=.5)
    else: m = b.fertig(c, .10 if art == 'wasser' else .22, relief=n, relief_staerke=.30 * welle, relief_weit=.05, team='haupt')
    ding(sc, [(gitter(np.array([[(x, yy, hoehe) for yy in np.linspace(-halb, halb, 9)] for x in np.linspace(-16, 16, 60)])), m)])
def holzbruecke(sc, X, saat=0, farben=('#6a533a', '#2a1e14'), gelaender=True):
    """Bohlenbrücke bündig mit dem Boden: Bohlen quer, Tragbalken, Pfosten mit Seil."""
    from .bauwerk import summe, stamm, balken
    rg = np.random.default_rng(saat); st = S.holz(*farben, 1., 0, .55); T = []; y = -1.62
    while y < 1.6: b = rg.uniform(.17, .25); T.append(kasten(2.06 * rg.uniform(.97, 1.05), b * .93, .08, .012).gedreht('z', rg.normal() * 1.2).gedreht('y', rg.normal() * .8).verschoben(rg.normal() * .03, y + b / 2, .02 + rg.normal() * .008)); y += b
    T += [balken((x, -1.75, -.09), (x, 1.75, -.09), .17) for x in (-.8, 0, .8)]; T += [stamm((x, yy, -.9), (x, yy, -.05), .10, 0, i) for i, (x, yy) in enumerate([(a, b) for a in (-.85, .85) for b in (-.5, .5)])]
    if gelaender: 
        for g in (-1, 1): P = [(g * 1.06, yy, .52) for yy in (-1.6, -.55, .55, 1.6)]; T += [stamm((a[0], a[1], -.2), (a[0] + rg.normal() * .02, a[1], .58), .055, .06, i) for i, a in enumerate(P)]; T += [rohr([a, (np.array(a) + b) / 2 - (0, 0, .13), b], .018, 6, 8) for a, b in zip(P, P[1:])]
    ding(sc, [(summe(T), st)], (X, 0, 0))
def steinbruecke(sc, X, saat=0, stoff=None):
    """Alte Steinbrücke: Platten, niedrige Brüstung mit Lücken."""
    from .bauwerk import summe
    rg = np.random.default_rng(saat); st = stoff or S.fels('#7a756a', '#38342c', .3, 1.2); T = [kasten(2.2, 3.5, .34, .03).verschoben(0, 0, -.20)]
    for i in range(6):
        for j in range(4): T.append(kasten(.56, .58, .10, .025).gedreht('z', rg.normal() * 1.5).verschoben(-.84 + j * .56 + (i % 2) * .02, -1.47 + i * .588, .0 + rg.normal() * .012))
    for g in (-1, 1):
        for i in range(8):
            if rg.uniform() > .14: T.append(kasten(.22, .42, .30 * rg.uniform(.8, 1.1), .03).gedreht('z', rg.normal() * 3).verschoben(g * 1.12, -1.55 + i * .443, .14))
        T += [kasten(.36, .36, .62, .04).verschoben(g * 1.14, e * 1.82, .16) for e in (-1, 1)]
    ding(sc, [(summe(T), st)], (X, 0, 0))
# ---------------------------------------------------------------- Licht und Bild
def licht(sc, sonne='#ffe0b8', st=4.2, himmel=('#8fa0b4', '#4a4238', .85), winkel=3., gegen=('#a9c4e8', .8)): B.himmel(sc, *himmel); B.sonne(sc, (-9, -7, 16), st, sonne, winkel); B.sonne(sc, (8, 9, 10), gegen[1], gegen[0], 30, False)
def arenabild(sc, ziel, name, proben=32, faktor=1., belichtung=1., nachher=None):
    """Rendert das Bodenbild (1792×2608 × faktor) → <name>.webp und <name>_m.webp (R Wasser, B Glut)."""
    t0 = time.time(); b, h = int(BREIT * PPF * faktor), int(2608 * faktor); c = B.kamera(sc, BREIT, b, h, (0, 0, 0), EL_FELD, fern=80); sc.cycles.samples = proben; rgba, m = B.rendere(sc, name); s, a = B.entwickeln(rgba, belichtung, 1.14, 1.0, .5); s = s * a[..., None]
    if nachher is not None: s = nachher(s)
    os.makedirs(ziel, exist_ok=True); im = Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8)); im.save(f'{ziel}/{name}.webp', quality=80, method=6); Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((b // 2, h // 2), Image.BOX).save(f'{ziel}/{name}_m.webp', quality=70, method=6); print(f'{name}: {im.size}, {time.time() - t0:.0f} s', flush=True)
# ---------------------------------------------------------------- Gemälde: dieselbe Arena als Landschaft (Hintergrund des Heerlagers)
def _sr(x): return np.array([int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def _wolken(h, b, saat, skala=(2.2, 5.), stufen=5):
    """Wolkenfeld 0..1, nach oben gestreckt wie unter flachem Blickwinkel."""
    y, x = np.mgrid[0:h, 0:b] / h; t = 1 / (np.clip(1.08 - y * 1.0, .12, 2)); p = np.stack([x * skala[0] * (.6 + .5 * t), t * skala[1], x * 0], -1).reshape(-1, 3); q = fraktal(p, 1., stufen, saat).reshape(h, b); return np.clip(q * .9 + .5, 0, 1)
def _bergkette(b, saat, hoch, rauheit=1.):
    x = np.linspace(0, 1, b); p = np.stack([x * 3.2, x * 0 + saat, x * 0], -1); q = fraktal(p, 1., 6, saat).reshape(-1); z = np.abs(fraktal(p * 1.7, 1., 5, saat + 4).reshape(-1)); return hoch * (.55 + .5 * q * rauheit + .35 * (1 - 2 * z) * rauheit)
def gemaelde(sc, ziel, name, auge=(-3.2, -21., 6.2), blick=(.8, 4., 1.6), brenn=34, himmel=('#3a4654', '#c9b48c'), wolken=('#20262c', '#e2cfa4', .55), berge=(('#6d7468', .10), ('#4c5348', .055)), dunst=('#a89c80', 14., 34., .85), sonne=None, proben=48, faktor=1., belichtung=1., feind='#7a2018', eigen='#223c5e', saat=0, malen=1., nachher=None):
    """Hochformat 864×1536: Blick des Hauptmanns über die Furt. Vor dem Aufruf die Szene bauen (bau(sc)) und Türme aufstellen (burgen(sc)).
    auge, blick: Kamera und Blickpunkt in Feldern. himmel: oben, am Horizont. wolken: Schatten, Licht, Deckung. berge: ferne Ketten (Farbe, Höhe als Anteil der Bildhöhe).
    dunst: Farbe, Beginn, Tiefe (Felder), Stärke. sonne: None oder (x, y, radius, farbe, kraft) im Bild 0..1 – ein Schein hinter den Wolken. feind/eigen: Farbe der Banner jenseits/diesseits des Flusses.
    Das Menü verdeckt das untere Drittel und dunkelt es ab: Wichtiges (Furt, Brücken, feindliche Burg, Himmel) gehört in die oberen zwei Drittel, der Horizont liegt bei etwa 30 % der Bildhöhe."""
    from .malerei import stich; from scipy.ndimage import gaussian_filter
    for w in bpy.data.materials:   # die Wassermaske ist nur fürs Bodenbild da – hier würde sie als Bannertuch eingefärbt
        for k in w.node_tree.nodes if w.name.startswith('wasser') else ():
            if k.type == 'OUTPUT_AOV': k.inputs[0].default_value = (0., 0., k.inputs[0].default_value[2], 1.)
    t0 = time.time(); b, h = int(864 * faktor), int(1536 * faktor); c = bpy.data.cameras.new('g'); c.lens = brenn; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 400; o = bpy.data.objects.new('g', c); sc.collection.objects.link(o); sc.camera = o; A = Vector(auge); d = A - Vector(blick); o.location = A; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); sc.render.resolution_x, sc.render.resolution_y = b, h; sc.render.resolution_percentage = 100; sc.cycles.samples = proben
    sc.view_layers[0].use_pass_mist = True; ms = sc.world.mist_settings; ms.start = dunst[1]; ms.depth = dunst[2]; ms.falloff = 'QUADRATIC'; p = os.path.join(B.TMP, f'gem_{name}_{os.getpid()}.exr'); sc.render.filepath = p; bpy.ops.render.render(write_still=True); rgba, m = B.lies(p); import OpenEXR; f = OpenEXR.File(p, separate_channels=True); mi = next(np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items() if 'Mist' in k); os.remove(p)
    s, a = B.entwickeln(rgba, belichtung, 1.2, 1., .5); m = np.clip(m, 0, 1); y, x = np.mgrid[0:h, 0:b] / np.array([h, b])[:, None, None]
    # Teamtuch: was jenseits des Flusses hängt, ist rot. Die Trennlinie ist die Bildzeile der Flussmitte
    v = Vector((blick[0], 0, 0)) - A; q = o.rotation_quaternion.inverted() @ v; fl = .5 - (q.y / -q.z) * brenn / 36; lum = s / .693; T = np.where((y < fl)[..., None], _sr(feind), _sr(eigen)); s = s * (1 - m[..., :1] - m[..., 1:2]) + lum * T * m[..., :1] + lum * T * .5 * m[..., 1:2]
    # Himmel, Schein, Berge
    v = Vector((-d.x, -d.y, 0)).normalized() * 1000 + A * 0; q = o.rotation_quaternion.inverted() @ v; hz = .5 - (q.y / -q.z) * brenn / 36; k = np.clip(y / max(hz, .05), 0, 1.2)[..., None]; H = _sr(himmel[0]) * (1 - k ** 1.4) + _sr(himmel[1]) * k ** 1.4; w = _wolken(h, b, saat + 3); w2 = _wolken(h, b, saat + 3 + 1, (2.6, 6.)); de = np.clip((w - (1 - wolken[2])) / .42, 0, 1)[..., None]; li = np.clip((w - np.concatenate([np.repeat(w[:1], int(.02 * h), 0), w[:h - int(.02 * h)]])) * 5 + .45 + (w2 - .5) * .5, 0, 1)[..., None]
    if sonne: r = np.hypot((x - sonne[0]) * b / h, y - sonne[1]) / sonne[2]; sch = (np.exp(-r * 1.6) * sonne[4])[..., None]; li = np.clip(li + sch * .5, 0, 1.3); H = H + _sr(sonne[3]) * sch
    H = H * (1 - de * .9) + (_sr(wolken[0]) * (1 - li) + _sr(wolken[1]) * li) * de * .9
    if sonne: H = H + _sr(sonne[3]) * sch * .35
    for i, (fa, ho) in enumerate(berge):
        kante = hz + .012 - _bergkette(b, saat * 5 + i * 11 + 2, ho); t = np.clip((y - kante[None]) * h / 1.5, 0, 1)[..., None]; tief = np.clip((y - kante[None]) / ho, 0, 1)[..., None]; H = H * (1 - t) + (_sr(fa) * (1 - tief * .6) + _sr(dunst[0]) * tief * .6) * t
    n = np.clip(mi * dunst[3], 0, .96)[..., None]; n = n * (.8 + .4 * _wolken(h, b, saat + 9, (1.2, 2.4), 3)[..., None]); n = np.clip(n, 0, .97); s = s * (1 - n) + _sr(dunst[0]) * n; r = s * a[..., None] + H * (1 - a[..., None]); gl = gaussian_filter(np.clip(r - .8, 0, 1) + m[..., 2:3] * r * .5, (9 * faktor, 9 * faktor, 0)); r = r + gl * .7
    if nachher: r = nachher(r, x, y)
    vi = 1 - .5 * np.clip(np.hypot((x - .5) * 1.1, (y - .42) * .9) - .35, 0, 1)[..., None]; r = np.clip(r * vi, 0, 1); g = (r @ np.array([.3, .59, .11]))[..., None]; r = np.clip(g + (r - g) * .88, 0, 1); r = stich(r, saat, malen, a * (1 - n[..., 0]) * .8, .75, .45, .9) if malen else r
    os.makedirs(ziel, exist_ok=True); im = Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)); im.save(f'{ziel}/{name}.webp', quality=80, method=6); print(f'Gemälde {name}: {im.size}, {time.time() - t0:.0f} s', flush=True)
def burgen(sc, feind=True, eigen=False, zustand='heil', haupt=True):
    """Türme an ihre Plätze stellen (nur fürs Gemälde – das Bodenbild bleibt leer)."""
    import importlib
    for name, orte_ in (('aussenturm', [(x, 9.5) for x in (-5.5, 5.5)] * feind + [(x, -9.5) for x in (-5.5, 5.5)] * eigen), ('hauptturm', ([(0, 13)] * feind + [(0, -13)] * eigen) if haupt else [])):
        if not orte_: continue
        try: e = importlib.import_module('figuren.' + name).bau()
        except ModuleNotFoundError: continue
        M = [_netz(g, st) for g, st in e.koerper(zustand)]
        for (x, y) in orte_: [sc.collection.objects.link(_ob(me, (x, y, 0), 0 if y > 0 else 180)) for me in M]
