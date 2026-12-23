"""Gebäude und Türme: Bauteile (Mauerwerk, Zinnen, Dächer, Balken, Fahnen, Fackeln, Trümmer) und das Rendern ihrer Bilder.
Maß: 1 Einheit = 1 Feld. Das Gebäude steht um den Ursprung auf z = 0, die Schauseite zeigt nach -Y (zum Betrachter)."""
import os, json, math, time, numpy as np, bpy
from PIL import Image
from .netz import *
from . import bild as B, stoff as S
EL_BAU = math.radians(50)      # Blickwinkel der Gebäudebilder (engine/sprites.js: BAU_EL)
PPU_BAU = 72
LEER = lambda: Netz(np.zeros((0, 3)), [])
class Bauwerk:
    """koerper(zustand) → [(Netz, Stoff)] für 'heil', 'schaden' (rissig, angebrannt, Teile fehlen) und 'truemmer' (flacher Schutthaufen, höchstens ein Drittel so hoch).
    oben: drehbares oder bewegtes Oberteil als Einheit-ähnliches Ding Oben(...), sonst None. feuer: Orte (x, y, z), an denen es im Zustand 'schaden' brennt und raucht.
    hoehe: Oberkante in Feldern (für den Lebensbalken). licht: Orte dauernder Flammen (Fackeln, Feuerschalen) [(x, y, z, groesse)]."""
    def __init__(s, koerper, hoehe, oben=None, feuer=(), licht=(), karte=None): s.koerper, s.hoehe, s.oben, s.feuer, s.licht, s.karte = koerper, hoehe, oben, feuer, licht, karte or {}
class Oben:
    """Oberteil: fig (Mensch, Wesen, Verbund oder Ding), anims Name → (Bilder, fn(t) → Haltung) mit mindestens 'idle' und meist 'strike' (dazu 'auf': auftauchen), sitz: Ort auf dem Gebäude, k: Maßstab (Felder je Meter; Menschen .72), dirs 8 (zielt) oder 1 (dreht sich nicht mit)."""
    def __init__(s, fig, anims, sitz=(0, 0, 0), k=1., dirs=8): s.fig, s.anims, s.sitz, s.k, s.dirs = fig, anims, np.asarray(sitz, float), k, dirs
class Ding:
    """Bewegliches Gerät ohne Gerippe: teile [(name, Netz, Stoff, gruppe)], bewegung(gruppe, h) → (R, t). h ist, was die anims liefern (Zahl oder Wörterbuch)."""
    def __init__(s, teile, bewegung=None, h=1.):
        from .figur import Teil
        s.teile = []; s.grp = []; s.bew = bewegung; s.h = h
        for n, z, st, *g in teile: s.teile.append(Teil(n, z, st)); s.grp.append(g[0] if g else 'fest')
    def punkte(s, h, phase=0.):
        r = []
        for T, g in zip(s.teile, s.grp): M = s.bew(g, h) if s.bew and g != 'fest' else None; r.append(T.netz.v.copy() if M is None else T.netz.v @ np.asarray(M[0]).T + np.asarray(M[1], float))
        return r
# ---------------------------------------------------------------- Bauteile
def summe(l): 
    n = LEER(); v = []; f = []; k = 0
    for x in l: v.append(x.v); f += [tuple(i + k for i in t) for t in x.f]; k += len(x.v)
    return Netz(np.vstack(v), f) if v else n
def rundmauer(r, h, lage=.22, block=.42, dicke=.22, saat=0, z0=0., verj=0., fehlt=None, tuer=None, rauh=.012):
    """Runde Mauer aus einzelnen Quadern. verj: Verjüngung je Feld Höhe; fehlt(winkel, z) → True lässt Steine weg; tuer: (winkel, breite, hoehe) in Grad/Feldern spart eine Öffnung aus."""
    rg = np.random.default_rng(saat); T = []
    for j in range(int(round(h / lage))):
        z = z0 + (j + .5) * lage; R = r - verj * (z - z0); n = max(6, int(round(TAU * R / block))); dv = (j % 2) * .5
        for i in range(n):
            a = (i + dv + rg.uniform(-.06, .06)) / n * TAU; g = np.degrees(a) % 360
            if fehlt and fehlt(g, z): continue
            if tuer and abs((g - tuer[0] + 180) % 360 - 180) < np.degrees(tuer[1] / 2 / R) and z < z0 + tuer[2]: continue
            b = TAU * R / n * .97; k = kasten(b, dicke * rg.uniform(.9, 1.1), lage * .97, .028); k.v += rg.normal(size=k.v.shape) * rauh; T.append(k.gedreht('x', rg.normal() * 1.2).verschoben(0, R - dicke / 2 + rg.normal() * .014, z).gedreht('z', np.degrees(a) - 90))
    return summe(T)
def mauer(p, q, h, lage=.22, block=.44, dicke=.24, saat=0, z0=0., fehlt=None, tor=None, rauh=.012):
    """Gerade Mauer von p nach q (x, y). fehlt(t 0..1, z); tor: (t, breite, hoehe)."""
    rg = np.random.default_rng(saat); p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); w = np.degrees(np.arctan2(*(q - p)[::-1])); T = []
    for j in range(int(round(h / lage))):
        x = -(j % 2) * block / 2; z = z0 + (j + .5) * lage
        while x < L - .05:
            b = block * rg.uniform(.8, 1.2); a0, a1 = max(0, x), min(L, x + b); x += b; m = (a0 + a1) / 2
            if a1 - a0 < .06 or (fehlt and fehlt(m / L, z)) or (tor and abs(m - tor[0] * L) < tor[1] / 2 and z < z0 + tor[2]): continue
            k = kasten((a1 - a0) * .97, dicke * rg.uniform(.92, 1.08), lage * .97, .028); k.v += rg.normal(size=k.v.shape) * rauh; T.append(k.gedreht('x', rg.normal() * 1.).verschoben(m, rg.normal() * .014, z))
    return summe(T).gedreht('z', w).verschoben(p[0], p[1], 0)
def zinnen_rund(r, z, n=10, b=.34, h=.34, dicke=.24, saat=0, fehlt=()): rg = np.random.default_rng(saat); return summe([(lambda k: k.verschoben(0, r - dicke / 2, z + h / 2).gedreht('z', i / n * 360))(kasten(b, dicke, h * rg.uniform(.9, 1.08), .035)) for i in range(n) if i not in fehlt])
def zinnen(p, q, z, b=.34, h=.34, dicke=.26, saat=0, fehlt=()): p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); n = max(1, int(round(L / (b * 1.75)))); w = np.degrees(np.arctan2(*(q - p)[::-1])); return summe([kasten(b, dicke, h, .035).verschoben((i + .5) / n * L, 0, z + h / 2) for i in range(n) if i not in fehlt]).gedreht('z', w).verschoben(p[0], p[1], 0)
def boden_rund(r, z, dicke=.10, n=40): return drehteil([(r, z - dicke), (r, z)], n)
def bretter(b, t, z, br=.20, dicke=.06, saat=0, fehlt=()):
    """Bretterboden b × t in Höhe z (Bretter laufen in y)."""
    rg = np.random.default_rng(saat); n = max(1, int(round(b / br))); return summe([kasten(b / n * .94, t * rg.uniform(.95, 1.03), dicke, .012).verschoben(-b / 2 + (i + .5) * b / n, rg.normal() * .02, z + rg.normal() * .006) for i in range(n) if i not in fehlt])
def balken(a, b, d=.12, saat=0): a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); k = kasten(d, d, L, d * .16); k = Netz(np.vstack([k.v]), k.f); return k.matrix(ausrichten((0, 0, 1), b - a), (a + b) / 2)
def stamm(a, b, r=.09, spitz=0., saat=0, n=9):
    """Rundholz von a nach b; spitz: Länge der angespitzten Kuppe (Palisade)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = norm(b - a); L = np.linalg.norm(b - a); P = [a + d * t for t in np.linspace(0, L - spitz, 6)] + ([b] if spitz else []); k = rohr(P, r if not spitz else [r] * 5 + [r * .95, .006], n); return k.genarbt(r * .10, 5., saat)
def palisade(punkte, h=1., r=.09, saat=0, fehlt=(), schief=3.):
    """Zaun aus angespitzten Stämmen entlang eines Linienzugs (x, y)."""
    rg = np.random.default_rng(saat); P = kurve([(*p, 0) for p in punkte], 200); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(s[-1] / (r * 1.95)); T = []
    for i in range(n):
        if i in fehlt: continue
        t = (i + .5) / n * s[-1]; p = np.array([np.interp(t, s, P[:, j]) for j in range(3)]); hh = h * rg.uniform(.88, 1.1); T.append(stamm(p - (0, 0, .1), p + (rg.normal() * .01 * schief, rg.normal() * .01 * schief, hh), r * rg.uniform(.88, 1.08), .22, i))
    return summe(T)
def ziegeldach(b, t, z0, hoch, ueber=.15, schindel=(.17, .20), saat=0, fehlt=None, art='sattel', r=None):
    """Schindeldach. art 'sattel' (First in x, b × t) oder 'kegel' (Radius r, Spitze in der Mitte). fehlt(u, v) → True lässt Schindeln weg (u entlang, v von unten 0 bis First 1)."""
    rg = np.random.default_rng(saat); sb, sh = schindel; T = []
    if art == 'kegel':
        L = np.hypot(r, hoch); n = int(L / (sh * .62)); w = np.degrees(np.arctan2(hoch, r))
        for j in range(n):
            v = j / n; R = r * (1 - v); m = max(5, int(TAU * R / sb))
            for i in range(m):
                a = (i + (j % 2) * .5) / m * 360
                if fehlt and fehlt(a / 360, v): continue
                k = kasten(TAU * R / m * .95, .035, sh, .008); T.append(k.gedreht('x', rg.normal() * 2.).gedreht('y', rg.normal() * 2.5).gedreht('x', -(90 - w)).verschoben(0, -R + .02, z0 + hoch * v + sh * .3).gedreht('z', a))
        return summe(T)
    L = np.hypot(t / 2 + ueber, hoch); n = int(L / (sh * .62)); w = np.degrees(np.arctan2(hoch, t / 2 + ueber)); B_ = b + 2 * ueber; m = int(B_ / sb)
    for s in (0, 180):
        for j in range(n):
            v = j / n
            for i in range(m):
                u = (i + (j % 2) * .5) / m
                if fehlt and fehlt(u if not s else 1 - u, v): continue
                k = kasten(B_ / m * .95, .035, sh, .008); T.append(k.gedreht('x', rg.normal() * 2.).gedreht('y', rg.normal() * 2.5).gedreht('x', -(90 - w)).verschoben(-B_ / 2 + (u + .25 / m) * B_, -(t / 2 + ueber) * (1 - v) + .02, z0 + hoch * v + sh * .3).gedreht('z', s))
    return summe(T)
def strohdach(r, z0, hoch, saat=0, n=2600, fehlt=None):
    """Struppiges Kegeldach aus Stroh: [Kern, Halme] – Kern mit S.haar/S.holz, Halme mit S.haar belegen."""
    from .ruestung import straehnen
    rg = np.random.default_rng(saat); a = rg.uniform(0, TAU, n); v = np.sqrt(rg.uniform(0, 1, n)); R = r * v; w = np.stack([np.cos(a) * R, np.sin(a) * R, z0 + hoch * (1 - v)], 1); d = norm(np.stack([np.cos(a) * r, np.sin(a) * r, np.full(n, -hoch)], 1)); m = np.ones(n, bool) if fehlt is None else ~np.array([bool(fehlt(x, y)) for x, y in zip(a / TAU, 1 - v)]); return [drehteil([(r * .97, z0), (r * .5, z0 + hoch * .48), (.0, z0 + hoch * .97)], 30), straehnen(w[m], d[m], .32, .014, 4, 3, .25, .3, saat)]
def fahne(ort, h=1.3, b=.62, l=.42, richtung=0, saat=0, spitz=True):
    """Mast mit Banner in Teamfarbe. → [(Netz, Stoff)]"""
    x, y, z = ort; u = np.linspace(0, 1, 16); g = np.array([[(t * b, np.sin(t * 7 + saat) * .055 * (.3 + t), z + h - .06 - l * s * (1 - (.45 * t if spitz else 0)) - (l * .22 * t if spitz else 0)) for s in np.linspace(0, 1, 9)] for t in u]); return [(zylinder((x, y, z), (x, y, z + h), .026, .020, 8), S.holz('#4a3524')), (kugel(.045, 10, 8, (x, y, z + h + .03)), S.bronze()), (gitter(g).verdickt(.012).gedreht('z', richtung).verschoben(x, y, 0), S.tuch(team='haupt'))]
def banner(ort, b=.5, l=1., winkel=0, zipfel=True, saat=0):
    """Herabhängendes Wandbanner in Teamfarbe vor einer Fläche (ort = Mitte oben, winkel um z). → [(Netz, Stoff)]"""
    u = np.linspace(-.5, .5, 11); g = np.array([[(s * b, -.03 - .025 * np.sin(s * 9 + t * 3 + saat) - .02 * t, -t * l - (.16 * l * (1 - abs(s) * 2) * (t > .99) if zipfel else 0)) for t in np.linspace(0, 1, 12)] for s in u]); st = zylinder((-b * .6, -.04, .02), (b * .6, -.04, .02), .022, None, 8); return [(gitter(g).verdickt(.014).gedreht('z', winkel).verschoben(*ort), S.tuch(team='haupt')), (st.gedreht('z', winkel).verschoben(*ort), S.holz('#3a2a1c'))]
def fackel(ort, k=1.): x, y, z = ort; return [(zylinder((x, y, z), (x, y, z + .28 * k), .022 * k, .032 * k, 8), S.holz('#3a2a1c')), (drehteil([(.035 * k, .26 * k), (.055 * k, .30 * k), (.05 * k, .36 * k)], 10).verschoben(x, y, z), S.schwarzstahl()), (stein((.045 * k, .045 * k, .085 * k), 3, 0, 10).verschoben(x, y, z + .40 * k), S.glut('#ff7a1a', '#ffe08a', 9.))]
def steine(mitte, r, n=20, g=(.08, .24), saat=0, hoch=.35, flach=.75):
    """Geröll- oder Trümmerhaufen: kantige Brocken, zur Mitte höher."""
    rg = np.random.default_rng(saat); T = []
    for i in range(n): a = rg.uniform(0, TAU); q = r * np.sqrt(rg.uniform(0, 1)); s = rg.uniform(*g); T.append(stein((s, s * rg.uniform(.7, 1.1), s * flach), int(rg.integers(999)), .5, 11).gedreht('z', rg.uniform(0, 360)).gedreht('x', rg.uniform(-30, 30)).verschoben(mitte[0] + np.cos(a) * q, mitte[1] + np.sin(a) * q, hoch * (1 - q / r) + s * .3))
    return summe(T)
def quaderschutt(r, n=30, saat=0, hoch=.5, mass=(.42, .22, .22)):
    """Herumliegende behauene Quader einer eingestürzten Mauer."""
    rg = np.random.default_rng(saat); T = []
    for i in range(n): a = rg.uniform(0, TAU); q = r * np.sqrt(rg.uniform(0, 1)); k = kasten(*(np.array(mass) * rg.uniform(.6, 1.05)), .03); k.v += rg.normal(size=k.v.shape) * .012; T.append(k.gedreht('x', rg.uniform(-40, 40)).gedreht('y', rg.uniform(-35, 35)).gedreht('z', rg.uniform(0, 360)).verschoben(np.cos(a) * q, np.sin(a) * q, hoch * (1 - (q / r) ** 1.4) + .08))
    return summe(T)
def dreck(r, saat=0, hoch=.06, n=54):
    """Flacher, ausgefranster Erdfleck unter dem Gebäude – läuft am Rand auf 0 aus, damit das Gebäude im Boden sitzt."""
    a = np.linspace(0, TAU, n, endpoint=False); f = 1 + .16 * fraktal(np.stack([np.cos(a), np.sin(a), a * 0], 1), 1.6, 3, saat); R = np.linspace(.02, 1, 9); g = np.array([[(np.cos(t) * r * f[i] * q, np.sin(t) * r * f[i] * q, hoch * (1 - q ** 3) - .012 * (q > .95)) for q in R] for i, t in enumerate(a)]); N = gitter(g, True); N.v[:, 2] += np.clip(1 - np.hypot(N.v[:, 0], N.v[:, 1]) / r, 0, 1) * fraktal(N.v, 3., 3, saat) * .03; N.v[:, 2] = np.maximum(N.v[:, 2], -.01); return N
# ---------------------------------------------------------------- Rendern
def _objekte(teile, sammlung):
    obs = []
    for i, (g, st) in enumerate(teile):
        me = bpy.data.meshes.new('b'); me.from_pydata(g.v.tolist(), [], g.f); me.validate(); a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT')
        if len(me.vertices) == len(g.v): a.data.foreach_set('vector', g.v.astype(np.float32).ravel())
        me.materials.append(st); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); o = bpy.data.objects.new('b', me); sammlung.objects.link(o); obs.append(o)
    return obs
def _schnitt(rgba, m, ppu, cx, cy):
    """→ (Bild rgba 0..255, Maske, ox, oy): zugeschnitten, mit feiner dunkler Kontur."""
    from scipy.ndimage import maximum_filter, gaussian_filter; from .malerei import nachziehen
    s, a = B.entwickeln(rgba); m = np.clip(m, 0, 1); grund = min(.5, float(np.percentile(np.r_[a[0], a[:, 0], a[:, -1]], 80)) + .03); a = np.clip((a - grund) / (1 - grund), 0, 1); a = np.where(a < .75, a * np.clip((a.shape[1] - 1 - np.arange(a.shape[1])) / 40, 0, 1), a); fest = np.clip((a - .75) / .25, 0, 1); r = np.clip(gaussian_filter(maximum_filter(fest, 3), .55) - fest, 0, 1) * .55; al = np.maximum(a, a + r * (1 - a)); q = a / np.maximum(al, 1e-4); s = s * q[..., None] + np.array([.035, .03, .03]) * (1 - q)[..., None]; from scipy.ndimage import median_filter; al = np.where(maximum_filter(median_filter(al, 3), 5) > .03, al, 0); idx = np.argwhere(al > .03)   # ohne verirrte Einzelpunkte
    if not len(idx): return np.zeros((2, 2, 4), np.uint8), np.zeros((2, 2, 3), np.uint8), 0., 0.
    (r0, c0), (r1, c1) = idx.min(0), idx.max(0) + 1; im = np.dstack([nachziehen(s[r0:r1, c0:c1], al[r0:r1, c0:c1]), al[r0:r1, c0:c1]]); return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), (m[r0:r1, c0:c1] * 255 + .5).astype(np.uint8), c0 - cx, cy - r1
ERDE = lambda: S.fels('#4a4031', '#29231a', 0., 2.5, .3)
def baubild(name, e, ziel, proben=32, faeden=0, breite=1024, nur=None, roh=False):
    """Rendert Zustände und Oberteil eines Bauwerks → <name>.webp, _m.webp, .json (Feld 'bau'). roh=True: nur die Bilder zurückgeben (Vorschau)."""
    t0 = time.time(); sc = bpy.context.scene; sc.cycles.samples = proben; sc.render.use_persistent_data = True; B.sparsam(sc); ppu = PPU_BAU
    if faeden: sc.render.threads_mode = 'FIXED'; sc.render.threads = faeden
    B.licht_figur(sc, gegen=False); R = {}; W = 7.6; sx = .6; cam = B.kamera(sc, W, round(W * ppu), round(W * ppu), (sx, 0, 1.1), EL_BAU); cx = (W / 2 - sx) * ppu;   # nach rechts versetzt: dorthin fallen die Schatten
    cy = W * ppu / 2 + 1.1 * math.cos(EL_BAU) * ppu
    me = bpy.data.meshes.new('grund'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); gr = bpy.data.objects.new('grund', me); sc.collection.objects.link(gr); gr.is_shadow_catcher = True
    for z in ('heil', 'schaden', 'truemmer'):
        if nur and z not in nur: continue
        col = bpy.data.collections.new(z); sc.collection.children.link(col); _objekte(e.koerper(z), col); R[z] = _schnitt(*B.rendere(sc, name), ppu, cx, cy); [bpy.data.objects.remove(o) for o in list(col.objects)]; bpy.data.collections.remove(col)
    info_o = None
    if e.oben and (not nur or 'oben' in nur):
        O = e.oben; col = bpy.data.collections.new('koerper'); sc.collection.children.link(col)
        for o in _objekte(e.koerper('heil'), col): o.is_holdout = True
        gr.hide_render = True; c2 = bpy.data.collections.new('oben'); sc.collection.children.link(c2); B.anlegen(O.fig, c2, 1); per = 0; an = {}
        for a, (n, fn) in O.anims.items(): an[a] = {'start': per, 'n': n, 'loop': a in ('idle', 'walk')}; per += n
        for d in range(O.dirs):
            Rd = rot('z', d * 45)
            for a, (n, fn) in O.anims.items():
                for i in range(n):
                    if roh and (i != n // 2 or d not in (0, 1, 3, 5)): continue
                    t = i / n if an[a]['loop'] else (i + .55) / n
                    P = [v * O.k @ Rd.T + O.sitz for v in O.fig.punkte(fn(t), t)]; V = np.vstack(P); xx = (V[:, 0] - sx) / W + .5; yy = ((V[:, 2] - 1.1) * math.cos(EL_BAU) + V[:, 1] * math.sin(EL_BAU)) / W + .5; sc.render.use_border = True; sc.render.border_min_x, sc.render.border_max_x = max(0, xx.min() - .02), min(1, xx.max() + .02); sc.render.border_min_y, sc.render.border_max_y = max(0, yy.min() - .02), min(1, yy.max() + .02)   # nur den Ausschnitt um das Oberteil rechnen
                    for T, v in zip(O.fig.teile, P): T.ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); T.ob.data.update()
                    R[('oben', d, a, i)] = _schnitt(*B.rendere(sc, name), ppu, cx, cy)
        info_o = {'dirs': O.dirs, 'per': per, 'anims': an, 'sitz': [round(float(c), 2) for c in O.sitz]}
    sc.render.use_border = False
    if roh: return R
    reihe = [z for z in ('heil', 'schaden', 'truemmer')]; k0 = len(reihe)
    if info_o: info_o['base'] = k0; reihe += [('oben', d, a, i) for d in range(e.oben.dirs) for a, (n, fn) in e.oben.anims.items() for i in range(n)]
    pos = {}; x = y = 2; zh = 0
    for key in sorted(reihe, key=lambda q: -R[q][0].shape[0]):
        h, w = R[key][0].shape[:2]
        if x + w + 2 > breite: x = 2; y += zh + 3; zh = 0
        pos[key] = (x, y); x += w + 3; zh = max(zh, h)
    H = (y + zh + 5) // 4 * 4; A = np.zeros((H, breite, 4), np.uint8); M = np.zeros((H, breite, 3), np.uint8)
    for key, (x, y) in pos.items(): im, mm = R[key][:2]; A[y:y + im.shape[0], x:x + im.shape[1]] = im; M[y:y + im.shape[0], x:x + im.shape[1]] = mm
    os.makedirs(ziel, exist_ok=True); Image.fromarray(A, 'RGBA').save(f'{ziel}/{name}.webp', quality=86, method=6, alpha_quality=92); Image.fromarray(M).resize((breite // 2, H // 2), Image.BOX).save(f'{ziel}/{name}_m.webp', quality=75, method=6)
    json.dump({'name': name, 'size': [breite, H], 'ppu': ppu, 'dirs': 1, 'per': 1, 'h': round(e.hoehe, 3), 'hold': 'idle', 'stride': 1, 'anims': {'idle': {'start': 0, 'n': 1, 'loop': True}}, 'bau': {'heil': 0, 'schaden': 1, 'truemmer': 2, 'oben': info_o, 'feuer': [list(map(float, f)) for f in e.feuer], 'licht': [list(map(float, f)) for f in e.licht]},
        'frames': [[*pos[q], R[q][0].shape[1], R[q][0].shape[0], round(float(R[q][2]), 1), round(float(R[q][3]), 1)] for q in reihe]}, open(f'{ziel}/{name}.json', 'w'), separators=(',', ':')); print(f'{name}: {breite}x{H}, {len(reihe)} Bilder, {time.time() - t0:.0f} s', flush=True)
def vorschau(name, e, ziel, proben=20, faeden=0, team=(.10, .20, .38)):
    """Alle Zustände und einige Blickrichtungen des Oberteils auf Wiesengrund, doppelt vergrößert."""
    t0 = time.time(); R = baubild(name, e, None, proben, faeden, roh=True); f = []
    def legen(bg, key):
        im, mm, ox, oy = R[key]; s = im[..., :3] / 255.; a = im[..., 3:] / 255.; m = mm / 255.; l = s / .693; t = np.array(team); s = s * (1 - m[..., :1]) + l * t * m[..., :1]; s = s * (1 - m[..., 1:2]) + l * t * .5 * m[..., 1:2]; h, w = im.shape[:2]; x = int(230 + ox); y = int(330 - oy - h); y0 = max(0, -y); h = min(h, 460 - y); s = s[:h]; a = a[:h]; bg[y + y0:y + h, x:x + w] = s[y0:] * a[y0:] + bg[y + y0:y + h, x:x + w] * (1 - a[y0:])
    ob = [k for k in R if isinstance(k, tuple)]
    for z, d in [('heil', 0), ('heil', 1), ('heil', 3), ('heil', 5), ('schaden', 0), ('truemmer', None)]:
        if not ob and d in (1, 3, 5): continue
        bg = np.ones((460, 460, 3)) * np.array([.30, .30, .22]); legen(bg, z)
        if ob and d is not None: q = [k for k in ob if k[1] == d]; legen(bg, q[-1 if d else 0] if q else ob[0])
        f.append(bg)
    im = np.concatenate(f, 1); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); im.save(ziel, quality=92); print(f'{ziel} {im.size} {time.time() - t0:.0f} s', flush=True)
