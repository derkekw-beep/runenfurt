"""Figuren: Gerippe, Maße, Haltung (Vorwärtskinematik), Haut (duale Quaternionen), Kleidung aus dem Körper.
Achsen: Figur schaut nach -Y, links ist +X, oben +Z. Winkel in Grad."""
import os, numpy as np
from .netz import *
from .vorbereiten_ketten import KETTE, NAMEN, MANN, FRAU, KNOCHEN
HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IX = {n: i for i, n in enumerate(NAMEN)}; ELTERN = dict(KETTE)
KINDER = {n: [k for k, p in KETTE if p == n] for n in NAMEN}

# ---------------------------------------------------------------- Teile
class Teil:
    """Ein Stück der Figur. netz.w: Gewichte (N, Knochen). fein: Unterteilungen beim Rendern (0–2). schwung: wie stark Stoff nachschwingt."""
    def __init__(s, name, netz, stoff, fein=0, glatt=True, kante=35, schwung=None, team=None):
        s.name, s.netz, s.stoff, s.fein, s.glatt, s.kante, s.schwung = name, netz, stoff, fein, glatt, kante, schwung; s.ob = None

def quat(R):
    """Drehmatrizen (N,3,3) → Quaternionen (w,x,y,z)."""
    R = np.asarray(R).reshape(-1, 3, 3); q = np.empty((len(R), 4)); t = R[:, 0, 0] + R[:, 1, 1] + R[:, 2, 2]
    for i, (m, tt) in enumerate(zip(R, t)):
        if tt > 0: s = np.sqrt(tt + 1) * 2; q[i] = (.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s)
        else:
            a = int(np.argmax(np.diag(m))); b, c = (a + 1) % 3, (a + 2) % 3; s = np.sqrt(max(1e-12, 1 + m[a, a] - m[b, b] - m[c, c])) * 2; q[i, 0] = (m[c, b] - m[b, c]) / s; q[i, 1 + a] = .25 * s; q[i, 1 + b] = (m[b, a] + m[a, b]) / s; q[i, 1 + c] = (m[c, a] + m[a, c]) / s
    return q
def qmal(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)
def haut(v, w, R, t):
    """Duale-Quaternionen-Haut: Punkte v, Gewichte w (N,B), je Knochen Drehung R und Versatz t (x → R x + t)."""
    q = quat(R); q[(q @ q[0]) < 0] *= -1; d = .5 * qmal(np.c_[np.zeros(len(t)), t], q)
    haupt = w.argmax(1); vz = np.where((q[haupt] @ q.T) < 0, -1., 1.); W = w * vz; a = W @ q; b = W @ d; n = np.linalg.norm(a, axis=1, keepdims=True); a /= n; b /= n
    tr = 2 * qmal(b, a * np.array([1, -1, -1, -1]))[:, 1:]; u, s = a[:, 1:], a[:, :1]; return v + 2 * np.cross(u, np.cross(u, v) + s * v) + tr

# ---------------------------------------------------------------- Haltung
class Haltung:
    """Winkel je Knochen (nacheinander angewandt, in Körperachsen) + Lage der Wurzel."""
    def __init__(s, basis=None): s.r = {k: list(v) for k, v in basis.r.items()} if basis else {}; s.ort = np.array(basis.ort, float) if basis else np.zeros(3); s.boden = basis.boden if basis else True; s.extra = dict(basis.extra) if basis else {}; s.ik = {k: dict(v) for k, v in basis.ik.items()} if basis else {}
    def dreh(s, k, achse, grad): s.r.setdefault(k, []).append((achse, grad)); return s
    def setz(s, k): s.r[k] = []; return s
    # Kürzel (seite 'L' oder 'R'); Winkel sind für beide Seiten gleich gemeint: vor = nach vorn, seit = vom Körper weg, ein = Drehung nach innen
    def arm(s, q, vor=0, seit=8, ein=0, beuge=15, hand=(0, 0, 0), neu=True):
        g = 1 if q == 'L' else -1
        if neu: s.setz('oarm.' + q); s.setz('uarm.' + q); s.setz('hand.' + q)
        s.dreh('oarm.' + q, 'z', -g * ein).dreh('oarm.' + q, 'y', -g * seit).dreh('oarm.' + q, 'x', -vor); s.dreh('uarm.' + q, 'x', -beuge)
        s.dreh('hand.' + q, 'z', -g * hand[1]).dreh('hand.' + q, 'x', -hand[0]).dreh('hand.' + q, 'y', -g * hand[2]); return s
    def bein(s, q, vor=0, seit=4, ein=0, knie=6, fuss=0, neu=True):
        g = 1 if q == 'L' else -1
        if neu: s.setz('oschenkel.' + q); s.setz('uschenkel.' + q); s.setz('fuss.' + q)
        s.dreh('oschenkel.' + q, 'z', -g * ein).dreh('oschenkel.' + q, 'y', -g * seit).dreh('oschenkel.' + q, 'x', -vor); s.dreh('uschenkel.' + q, 'x', knie); s.dreh('fuss.' + q, 'x', -fuss + vor - knie).dreh('fuss.' + q, 'y', g * seit * .8); return s
    def rumpf(s, vor=0, neig=0, dreh=0, bauch=None):
        """beugt Bauch und Brust gemeinsam"""
        for k, a in (('bauch', .45), ('brust', .55)): s.setz(k); s.dreh(k, 'z', dreh * a).dreh(k, 'y', neig * a).dreh(k, 'x', vor * a)
        return s
    def kopf(s, vor=0, neig=0, dreh=0): 
        for k, a in (('hals', .4), ('kopf', .6)): s.setz(k); s.dreh(k, 'z', dreh * a).dreh(k, 'y', neig * a).dreh(k, 'x', vor * a)
        return s
    def faust(s, q, zu=1., daum=1.):
        """Finger krümmen (0 offen … 1 Faust um einen Stiel)."""
        g = 1 if q == 'L' else -1
        for k, a in (('fingA', 62), ('fingB', 88), ('fingC', 50)): s.setz(k + '.' + q); s.dreh(k + '.' + q, 'y', g * a * zu)
        s.setz('daumA.' + q); s.dreh('daumA.' + q, 'z', -g * 0 * daum).dreh('daumA.' + q, 'y', g * 38 * daum); s.setz('daumB.' + q); s.dreh('daumB.' + q, 'y', g * 40 * daum); return s
    def greif(s, q, ort, stiel=(0, -.3, 1), rahmen='brust', pol=None):
        """Faust an einen Ort legen (umgekehrte Kinematik). ort: von der eigenen Schulter aus, in Armlängen (x nach außen, y negativ = vorn, z oben).
        stiel: Richtung, in die der Waffenstiel (Daumenseite) zeigt – x nach außen. rahmen 'brust' dreht mit dem Rumpf, 'welt' nicht. pol: wohin der Ellbogen zeigt (x nach außen)."""
        s.ik[q] = dict(art='ort', ort=np.array(ort, float), stiel=norm(np.array(stiel, float)), rahmen=rahmen, pol=np.array(pol if pol is not None else (.7, .5, -1), float)); return s
    def mitgreifen(s, q, d, pol=None):
        """Zweite Hand an den Stiel der anderen: d Meter weiter oben (+) oder unten (-) am Stiel."""
        s.ik[q] = dict(art='waffe', d=float(d), pol=np.array(pol if pol is not None else (.7, .2, -1), float)); return s
    def frei(s, q): s.ik.pop(q, None); return s
    def wurzel(s, x=0, y=0, z=0): s.ort = np.array([x, y, z], float); return s
def misch(a, b, t):
    """Zwischenhaltung: Winkel gleich aufgebauter Haltungen werden gemischt."""
    h = Haltung(a); h.ort = a.ort * (1 - t) + b.ort * t; h.boden = a.boden if t < .5 else b.boden
    for k in set(a.r) | set(b.r):
        x, y = a.r.get(k, []), b.r.get(k, [])
        if len(x) == len(y) and all(p[0] == q[0] if isinstance(p[0], str) and isinstance(q[0], str) else True for p, q in zip(x, y)): h.r[k] = [(p[0], p[1] * (1 - t) + q[1] * t) for p, q in zip(x, y)]
        elif not x: h.r[k] = [(p[0], p[1] * t) for p in y]
        elif not y: h.r[k] = [(p[0], p[1] * (1 - t)) for p in x]
        else: h.r[k] = [(p[0], p[1] * (1 - t)) for p in x] + [(p[0], p[1] * t) for p in y]
    h.ik = {}
    for q in set(a.ik) | set(b.ik):
        x, y = a.ik.get(q), b.ik.get(q)
        if x and y and x['art'] == y['art'] and x.get('rahmen') == y.get('rahmen'):
            z = dict(x); z['pol'] = x['pol'] * (1 - t) + y['pol'] * t
            if x['art'] == 'ort': z['ort'] = x['ort'] * (1 - t) + y['ort'] * t; st = x['stiel'] * (1 - t) + y['stiel'] * t; z['stiel'] = norm(st) if np.linalg.norm(st) > .05 else y['stiel']
            else: z['d'] = x['d'] * (1 - t) + y['d'] * t
            h.ik[q] = z
        else: h.ik[q] = dict((x or y) if (t < .5 or not y) and x else y) if (x and t < .5) or (y and t >= .5) else None
    h.ik = {q: v for q, v in h.ik.items() if v}
    h.extra = {k: a.extra.get(k, 0) * (1 - t) + b.extra.get(k, 0) * t for k in set(a.extra) | set(b.extra)}; return h

# ---------------------------------------------------------------- Mensch und Gerippe
def richt(a, b): return norm(np.asarray(b, float) - np.asarray(a, float))
class Mensch:
    """art: 'mann' | 'frau' | 'skelett'. masse: je Knochengruppe Zahl oder (Länge, Dicke[, Tiefe]).
    Gruppen: huefte bauch brust hals kopf kiefer schluessel oarm uarm hand finger daum oschenkel uschenkel fuss zeh (mit .L/.R für eine Seite)."""
    def __init__(s, art='mann', hoehe=None, masse=None, haut=None, formen=None, fein=1):
        d = np.load(f'{HIER}/basis/{art}.npz'); s.art = art; s.sets = d['sets']; v = d['v'].astype(float); f = [tuple(int(i) for i in t if i >= 0) for t in d['f']]; w = d['w'].astype(np.float32); w /= w.sum(1, keepdims=True)
        ev, ef = d['auge_v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['auge_f']]
        G = {k: (np.array(a, float), np.array(b, float)) for k, (a, b) in {'mann': MANN, 'frau': FRAU, 'skelett': KNOCHEN}[art].items()}
        ew = np.zeros((len(ev), len(NAMEN)), np.float32); ew[:, IX['kopf']] = 1; n0 = len(v)
        V, G = s._massen(np.vstack([v, ev]), np.vstack([w, ew]), G, masse or {}); z0 = V[:, 2].min(); V[:, 2] -= z0; G = {k: (a - (0, 0, z0), b - (0, 0, z0)) for k, (a, b) in G.items()}
        if hoehe: k = hoehe / V[:, 2].max(); V *= k; G = {q: (a * k, b * k) for q, (a, b) in G.items()}; s.k = k
        else: s.k = 1.
        s.G = G; s.teile = []; s.h = V[:, 2].max(); s.koerper = Netz(V[:n0], f, w); s.augen = Netz(V[n0:], ef, ew) if len(ev) else None
        if formen: s.koerper.v = formen(s, s.koerper.v)
        s._null()
        if haut is not None: s.t_haut = Teil('haut', s.koerper, haut, fein); s.teile.append(s.t_haut)
    def _massen(s, v, w, G, masse):
        def m(k):
            b = k.split('.')[0]; g = {'fingA': 'finger', 'fingB': 'finger', 'fingC': 'finger', 'daumA': 'daum', 'daumB': 'daum'}.get(b, b); x = masse.get(k, masse.get(g, 1.))
            if g in ('finger', 'daum', 'zeh') and g not in masse and k not in masse: x = masse.get({'zeh': 'fuss'}.get(g, 'hand') + k[len(b):], masse.get({'zeh': 'fuss'}.get(g, 'hand'), 1.))
            if g == 'kiefer' and g not in masse: x = masse.get('kopf', 1.)
            x = (x, x, x) if np.isscalar(x) else (x[0], x[1], x[2] if len(x) > 2 else x[1]); return np.array(x, float)
        N, T = {}, {}
        for k, p in KETTE:
            a, b = G[k]; z = richt(a, b); q = v3(0, 1, 0) if abs(z[1]) < .8 else v3(0, 0, 1); x = norm(np.cross(q, z)); y = np.cross(z, x); B = np.stack([x, y, z], 1); l, d1, d2 = m(k); M = B @ np.diag([d1, d2, l]) @ B.T
            a2 = T[p](a) if p else a.copy(); T[k] = (lambda M, a, a2: lambda x: (x - a) @ M.T + a2)(M, a, a2); N[k] = (a2, T[k](b))
        r = np.zeros_like(v)
        for k in NAMEN:
            i = w[:, IX[k]] > 1e-4
            if i.any(): r[i] += w[i, IX[k]][:, None] * T[k](v[i])
        return r, N
    def _null(s):
        """Q0: Drehung je Knochen von der Ruhelage in die Nullhaltung (Arme hängen, Handflächen nach innen, Beine senkrecht)."""
        s.Q0 = {k: np.eye(3) for k in NAMEN}; G = s.G
        for q, g in (('.L', 1), ('.R', -1)):
            R = ausrichten(richt(*G['oarm' + q]), (0, 0, -1)); s.Q0['oarm' + q] = R
            U = ausrichten(richt(*G['uarm' + q]), (0, 0, -1)); 
            s.Q0['uarm' + q] = U; hz = richt(*G['hand' + q]); H = ausrichten(hz, (0, 0, -1))
            # Daumen soll nach vorn zeigen (Handfläche zum Körper)
            d = H @ (G['daumB' + q][1] - G['hand' + q][0]); w = np.degrees(np.arctan2(d[0], -d[1])); H = rot('z', -w + 0) @ H
            s.Q0['hand' + q] = H
            for k in ('fingA', 'fingB', 'fingC', 'daumA', 'daumB'): s.Q0[k + q] = H
            B = ausrichten(richt(G['oschenkel' + q][0], G['oschenkel' + q][1]), (0, 0, -1)); s.Q0['oschenkel' + q] = B
            s.Q0['uschenkel' + q] = ausrichten(richt(*G['uschenkel' + q]), (0, 0, -1)); f = richt(*G['fuss' + q]); w = np.degrees(np.arctan2(f[0], -f[1])); s.Q0['fuss' + q] = s.Q0['zeh' + q] = rot('z', -w + g * 8)
    # -------- Kinematik
    def stell(s, h):
        """→ (R, t) je Knochen; x → R x + t in Figurenkoordinaten."""
        R, P, Gq = {}, {}, {}
        for k, p in KETTE:
            D = np.eye(3)
            for a, w in h.r.get(k, []): D = rot(a, w) @ D
            Gq[k] = (Gq[p] if p else np.eye(3)) @ D; R[k] = Gq[k] @ s.Q0[k]; P[k] = P[p] + R[p] @ (s.G[k][0] - s.G[p][0]) if p else s.G[k][0].copy()
        for q in sorted(h.ik, key=lambda q: h.ik[q]['art'] == 'waffe'): s._ik(q, h.ik[q], h, R, P, Gq)
        t = {k: P[k] - R[k] @ s.G[k][0] for k in NAMEN}; ver = h.ort * s.h / 1.8
        if h.boden:
            z = min(min((R[k + q] @ s.G[k + q][i] + t[k + q])[2] - s.G[k + q][i][2] for i in (0, 1)) for k in ('fuss', 'zeh') for q in ('.L', '.R')); ver = ver - (0, 0, z)
        s.R, s.P, s.Gq = R, {k: P[k] + ver for k in P}, Gq; s.ts = {k: t[k] + ver for k in t}; return np.stack([R[k] for k in NAMEN]), np.stack([s.ts[k] for k in NAMEN])
    B0 = np.stack([v3(0, 0, -1), v3(1, 0, 0), v3(0, -1, 0)], 1)
    def _griff_ruhe(s, q): k = 'hand.' + q; g = 1 if q == 'L' else -1; return s.G[k][1] + s.Q0[k].T @ v3(-g * .030 * s._hk(), 0, .012)
    def _ik(s, q, z, h, R, P, Gq):
        g = 1 if q == 'L' else -1; o, u, k = 'oarm.' + q, 'uarm.' + q, 'hand.' + q; S = P[o]; l1 = np.linalg.norm(s.G[u][0] - s.G[o][0]); l2 = np.linalg.norm(s.G[k][0] - s.G[u][0]); cr = s._griff_ruhe(q) - s.G[k][0]; F = Gq['brust'] if z.get('rahmen', 'brust') == 'brust' else np.eye(3); spg = np.array([g, 1, 1.])
        if z['art'] == 'waffe':
            a = 'R' if q == 'L' else 'L'; ka = 'hand.' + a; w = Gq[ka] @ v3(0, -1, 0); ziel = P[ka] + R[ka] @ (s._griff_ruhe(a) - s.G[ka][0]) + w * z['d'] * s.h / 1.8
        else: w = F @ (z['stiel'] * spg); ziel = S + F @ (z['ort'] * spg) * (l1 + l2)
        d = ziel - S; d = d - w * (d @ w); d = norm(d) if np.linalg.norm(d) > 1e-3 else norm(np.cross(w, v3(1, 0, 0))); f = norm(.75 * d + .25 * norm(Gq['brust'] @ v3(-g * .3, -1, 0) - w * (w @ (Gq['brust'] @ v3(-g * .3, -1, 0))))); f = norm(f - w * (f @ w)); GH = np.stack([f, np.cross(w, f), w], 1) @ s.B0.T
        W = ziel - GH @ s.Q0[k] @ cr; e = W - S; L = np.linalg.norm(e); mx = (l1 + l2) * .995
        if L > mx: W = S + e / L * mx; e = W - S; L = mx
        L = max(L, abs(l1 - l2) + .01); n = e / np.linalg.norm(e); a_ = np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1); pol = F @ (z['pol'] * spg); pol = pol - n * (pol @ n); pol = norm(pol) if np.linalg.norm(pol) > 1e-3 else norm(np.cross(n, v3(1, 0, 0))); E = S + n * l1 * a_ + pol * l1 * np.sqrt(max(0, 1 - a_ * a_))
        Gq[o] = ausrichten(Gq['brust'] @ v3(0, 0, -1), E - S) @ Gq['brust']; Gq[u] = ausrichten(Gq[o] @ v3(0, 0, -1), W - E) @ Gq[o]; Gq[k] = GH; P[u] = E; P[k] = S + (e if L >= mx * .999 else W - S)
        for b in (o, u, k): R[b] = Gq[b] @ s.Q0[b]
        for b, p in KETTE:
            if b.endswith('.' + q) and b.split('.')[0] in ('fingA', 'fingB', 'fingC', 'daumA', 'daumB'):
                D = np.eye(3)
                for a, w_ in h.r.get(b, []): D = rot(a, w_) @ D
                Gq[b] = Gq[p] @ D; R[b] = Gq[b] @ s.Q0[b]; P[b] = P[p] + R[p] @ (s.G[b][0] - s.G[p][0])
    def punkt(s, knochen, x): return s.R[knochen] @ np.asarray(x, float) + s.ts[knochen]
    def ende(s, knochen): return s.punkt(knochen, s.G[knochen][1])
    def griff(s, q, h=None):
        """Mitte der Faust und Drehmatrix eines Stiels darin (z = Stielrichtung nach oben/vorn, x = Schneide)."""
        if h is not None: s.stell(h)
        k = 'hand.' + q; g = 1 if q == 'L' else -1; a, b = s.G[k]; L = np.linalg.norm(b - a); m = s.Q0[k].T; c = b + m @ v3(-g * .030 * s._hk(), 0, .012); return s.punkt(k, c), s.Gq[k] @ np.stack([v3(0, 0, -1), v3(1, 0, 0), v3(0, -1, 0)], 1)
    def _hk(s): a, b = s.G['hand.L']; return np.linalg.norm(b - a) / .105
    # -------- Teile anbringen
    def teil(s, name, netz, stoff, **kw):
        if netz.w is None: raise ValueError(f'{name}: ohne Gewichte – nimm starr() oder mit_gewicht()')
        t = Teil(name, netz, stoff, **kw); s.teile.append(t); return t
    def starr(s, name, netz, knochen, stoff, **kw): n = netz.kopie(); n.w = s.w_starr(len(n.v), knochen); return s.teil(name, n, stoff, **kw)
    def w_starr(s, n, knochen):
        w = np.zeros((n, len(NAMEN)), np.float32)
        for k, a in (knochen.items() if isinstance(knochen, dict) else [(knochen, 1.)]): w[:, IX[k]] = a
        return w
    def halte(s, name, netz, q, stoff, h=None, dreh=0, kipp=0, schieb=(0, 0, 0), **kw):
        """Waffe in die Faust: netz steht mit dem Griffpunkt im Ursprung, Stiel entlang z, Schneide ±x. dreh: um den Stiel, kipp: Neigung nach vorn."""
        ruhe = Haltung(); ruhe.boden = False; c, M = s.griff(q, ruhe); k = 'hand.' + q; M = M @ rot('y', kipp) @ rot('z', dreh); w = (netz.v + np.asarray(schieb, float)) @ M.T + c; n = netz.kopie(); n.v = (w - s.ts[k]) @ s.R[k]; return s.starr(name, n, k, stoff, **kw)
    def an_pose(s, name, netz, knochen, stoff, h, **kw):
        """netz ist in der Haltung h an seinem Platz (Figurenkoordinaten); es hängt danach starr am Knochen."""
        s.stell(h); n = netz.kopie(); n.v = (n.v - s.ts[knochen]) @ s.R[knochen]; return s.starr(name, n, knochen, stoff, **kw)
    def mit_gewicht(s, netz, k=4, knochen=None):
        """Gewichte vom nächsten Punkt des Körpers übernehmen."""
        from scipy.spatial import cKDTree
        d, i = cKDTree(s.koerper.v).query(netz.v, k); g = 1 / np.maximum(d, 1e-4) ** 2; g /= g.sum(1, keepdims=True); n = netz.kopie(); n.w = (s.koerper.w[i] * g[..., None]).sum(1).astype(np.float32)
        if knochen: m = np.zeros(len(NAMEN), bool); m[[IX[x] for x in knochen]] = True; n.w[:, ~m] = 0; e = n.w.sum(1) < 1e-4; n.w[e, IX[knochen[0]]] = 1; n.w /= n.w.sum(1, keepdims=True)
        return n
    # -------- Bereiche des Körpers
    def g(s, *knochen): return s.koerper.w[:, [IX[k] for k in knochen]].sum(1)
    def laengs(s, k, v=None):
        """Lage entlang des Knochens: 0 am Anfang, 1 am Ende."""
        a, b = s.G[k]; v = s.koerper.v if v is None else v; return (v - a) @ (b - a) / ((b - a) @ (b - a))
    def z(s, anteil): return anteil * s.h
    def huelle(s, maske, abstand=.012, dicke=.006, glatt=6, zug=None, fein_rand=True):
        """Kleidungsstück aus der Körperoberfläche. maske: Punkte, abstand: Zahl oder je Punkt (Körperfeld), glatt: Runden (nimmt der Haut die Muskeln)."""
        f = s.h / 1.7; a = s.koerper.normalen(); ab = np.broadcast_to(np.asarray(abstand, float), len(s.koerper.v)) * f; n = Netz(s.koerper.v + a * ab[:, None], s.koerper.f, s.koerper.w).teil(maske); n0 = n
        if glatt:
            n = n.geglaettet(glatt); org = s.koerper.v[n0.herkunft]; no = a[n0.herkunft]; tief = ((n.v - org) * no).sum(1); fehlt = np.maximum(ab[n0.herkunft] * .55 - tief, 0); n.v += no * fehlt[:, None]
        if zug is not None: n.v = zug(n.v)
        r = n.verdickt(dicke * f); r.herkunft = np.r_[n0.herkunft, n0.herkunft]; return r
    # -------- Röcke, Umhänge, Gürtel
    def _bund(s, z, winkel, ab=.0):
        """Körperumriss auf Höhe z (nur Rumpf und Beine): Radius je Winkel (0 = vorn, 90 = links)."""
        w = s.g('huefte', 'bauch', 'brust', 'oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R') > .5; v = s.koerper.v[w]; b = np.abs(v[:, 2] - z) < .035 * s.h / 1.7; v = v[b]; a = np.degrees(np.arctan2(v[:, 0], -v[:, 1])); r = np.hypot(v[:, 0], v[:, 1]); 
        o = np.array([max([rr for aa, rr in zip(a, r) if abs((aa - t + 180) % 360 - 180) < 16] or [r.mean() if len(r) else .1]) for t in np.degrees(winkel)]); return np.convolve(np.r_[o[-3:], o, o[:3]], np.ones(5) / 5, 'same')[3:-3] + ab
    def rock(s, oben, unten, weite=.12, falten=9, tiefe=.018, ab=.012, bogen=(0, 360), saum=None, nu=72, nv=16, dicke=.006, saat=1, beine=.75, zipfel=0., schlitz=None):
        """Rock, Robe, Waffenrock. oben/unten: Höhe als Anteil der Körpergröße. weite: Zugabe am Saum. zipfel: ausgefranster Saum. schlitz: Winkel, an dem er offen ist."""
        f = s.h / 1.7; z0, z1 = s.z(oben), s.z(unten); voll = bogen == (0, 360) and schlitz is None; a0, a1 = (schlitz, schlitz + 360) if schlitz is not None else bogen; A = np.radians(np.linspace(a0, a1, nu, endpoint=not voll)); rg = np.random.default_rng(saat); T = np.linspace(0, 1, nv); ph = rg.uniform(0, TAU, 4); P = np.zeros((nu, nv, 3)); huefte = np.maximum.reduce([s._bund(zz, A) for zz in np.linspace(z0, max(z1, s.z(.42)), 5)])
        r0 = s._bund(z0, A, ab * f)
        for j, t in enumerate(T):
            basis = np.maximum(r0, r0 + (huefte + ab * f - r0) * glattstufe(0, .22, t)); fa = np.sin(A * falten + ph[0] + .8 * np.sin(A * 2 + ph[1])) * .6 + np.sin(A * (falten * 1.7) + ph[2]) * .4; r = basis + weite * f * t ** 1.25 + fa * tiefe * f * glattstufe(.05, .8, t) * (1 + .5 * t)
            zu = zipfel * f * t ** 6 * (np.sin(A * 23 + ph[3]) * .5 + rg.uniform(-.5, .5, nu)) if zipfel else 0; P[:, j] = np.stack([np.sin(A) * r, -np.cos(A) * r, np.full(nu, z0 + (z1 - z0) * t) + zu], 1)
        n = gitter(P, voll); n.f = [q[::-1] for q in n.f]; n = Netz(n.v, n.f, s._rockgewicht(n.v, z0, z1, beine)); return n.verdickt(dicke * f)
    def _rockgewicht(s, v, z0, z1, beine=.75):
        w = np.zeros((len(v), len(NAMEN)), np.float32); knie = s.G['uschenkel.L'][0][2]; hz = s.G['oschenkel.L'][0][2]; t = np.clip((hz - v[:, 2]) / max(.05, hz - knie), 0, 1); b = beine * glattstufe(0, 1, t); br = s.G['oschenkel.L'][0][0] * 1.6; l = glattstufe(-br, br, v[:, 0]); u = glattstufe(knie * 1.1, knie * .45, v[:, 2]) * .55
        w[:, IX['oschenkel.L']] = b * l * (1 - u); w[:, IX['uschenkel.L']] = b * l * u; w[:, IX['oschenkel.R']] = b * (1 - l) * (1 - u); w[:, IX['uschenkel.R']] = b * (1 - l) * u; ob = glattstufe(s.G['bauch'][0][2], s.G['brust'][0][2], v[:, 2]); w[:, IX['huefte']] = (1 - b) * (1 - ob); w[:, IX['brust']] = (1 - b) * ob; return w
    def umhang(s, oben=.80, unten=.10, breite=.34, weite=.55, tiefe=.10, falten=6, ftiefe=.03, dicke=.006, saat=2, zipfel=0., nu=44, nv=18, kragen=True):
        """Umhang vom Schultergürtel nach hinten unten."""
        f = s.h / 1.7; z0, z1 = s.z(oben), s.z(unten); U = np.linspace(-1, 1, nu); T = np.linspace(0, 1, nv); rg = np.random.default_rng(saat); ph = rg.uniform(0, TAU, 3); P = np.zeros((nu, nv, 3)); m = s.g('brust', 'schluessel.L', 'schluessel.R') > .5; hint = s.koerper.v[m, 1].max() + .02 * f
        for j, t in enumerate(T):
            b = (breite + (weite - breite) * t ** .8) * f / 2; bog = .10 * f * (1 - t) ** 2 * (1 - U ** 2) * 0 ; y = hint + tiefe * f * t ** 1.3 + ftiefe * f * glattstufe(0, .5, t) * (np.sin(U * np.pi * falten + ph[0]) * .7 + np.sin(U * np.pi * falten * 1.8 + ph[1]) * .3) - (.16 * f * np.abs(U) ** 3 * (1 - .75 * t)); zz = z0 + (z1 - z0) * t + .03 * f * (1 - np.abs(U) ** 2) * (1 - t)
            if zipfel: zz = zz + zipfel * f * t ** 5 * (np.sin(U * 19 + ph[2]) * .5 + rg.uniform(-.5, .5, nu))
            P[:, j] = np.stack([U * b, y, np.broadcast_to(zz, nu)], 1)
        n = gitter(P); w = np.zeros((len(n.v), len(NAMEN)), np.float32); t = np.tile(T, nu); b = glattstufe(.35, 1, t) * .45; l = glattstufe(-.2 * f, .2 * f, n.v[:, 0]); w[:, IX['brust']] = (1 - b) * (1 - glattstufe(.2, .7, t)); w[:, IX['huefte']] = (1 - b) * glattstufe(.2, .7, t); w[:, IX['oschenkel.L']] = b * l; w[:, IX['oschenkel.R']] = b * (1 - l); n.w = w; return n.verdickt(dicke * f)
    def guertel(s, hoehe, breite=.045, dicke=.012, ab=.012, n=48, knochen=None):
        f = s.h / 1.7; z = s.z(hoehe); A = np.linspace(0, TAU, n, endpoint=False); r = s._bund(z, A, ab * f); b, d = breite * f / 2, dicke * f; P = np.zeros((n, 6, 3))
        for j, (dr, dz) in enumerate(((0, -b), (d, -b * .85), (d * 1.15, 0), (d, b * .85), (0, b), (-d * .5, 0))): P[:, j] = np.stack([np.sin(A) * (r + dr), -np.cos(A) * (r + dr), np.full(n, z + dz)], 1)
        k = gitter(P, True, True); k.f = [q[::-1] for q in k.f]; return s.mit_gewicht(k, 3, knochen or ['huefte', 'bauch', 'brust'])
    # -------- Ausgabe
    def punkte(s, h, phase=0.):
        """Alle Teile in Haltung h: Liste von Punktfeldern."""
        R, t = s.stell(h); r = []
        for T in s.teile:
            v = haut(T.netz.v, T.netz.w, R, t)
            if T.schwung: v = v + T.schwung(T.netz.v, v, h, phase)
            r.append(v)
        return r
def wehen(staerke=.04, oben=None, unten=0., wellen=2.2, richtung=(0, 1, 0)):
    """Nachschwingen für Stoffe: unten mehr als oben. h.extra['wind'] schiebt zusätzlich (Meter am Saum)."""
    d = np.asarray(richtung, float)
    def fn(ruhe, v, h, phase):
        zo = ruhe[:, 2].max() if oben is None else oben; t = np.clip((zo - ruhe[:, 2]) / max(.05, zo - ruhe[:, 2].min()), 0, 1) ** 1.5; w = h.extra.get('wind', 0.); return (t * (w + staerke * np.sin(TAU * phase - t * wellen + ruhe[:, 0] * 5)))[:, None] * d
    return fn
