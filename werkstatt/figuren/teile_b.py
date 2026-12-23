"""Gemeinsames der Gruppe B (Reiter und Bestien): Tierkörper aus Muskelformen, Pferd, Gangarten, Reiter im Sattel,
schwingende Ketten, Fell für Menschenleiber."""
from kit import *

LEER = Netz(np.zeros((0, 3)), [])


# ---------------------------------------------------------------- Körper aus Muskeln
def ellipsoid(p, mitte, radien, M=None):
    """Abstand zu einem Ellipsoid (auch flach und gedreht brauchbar)."""
    q = p - np.asarray(mitte, np.float32)
    if M is not None:
        q = q @ np.asarray(M, np.float32)
    r = np.asarray(radien, np.float32)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


class Muskeln:
    """Sammlung von Formen (Schläuche, Ellipsoide, Schnitte), jede mit eigener Weichheit k.
    M/ort legen einen örtlichen Rahmen fest, z. B. für Köpfe: örtliche Punkte p werden zu ort + mass·M p; mass vergrößert alles."""

    def __init__(s, M=None, ort=(0, 0, 0), mass=1.):
        s.M, s.ort, s.formen, s.mass = np.eye(3) if M is None else np.asarray(M, float), np.asarray(ort, float), [], mass

    def _rein(s, knochen, art, daten, k, paar):
        s.formen.append((knochen, art, daten, k))
        if paar or knochen.endswith('.L'):
            sp = np.array([-1, 1, 1.])
            if art == 'zug':
                neu = (daten[0] * sp, daten[1])
            else:
                m, r, M = daten
                neu = (m * sp, r, np.diag(sp) @ M)
            s.formen.append((knochen[:-2] + '.R' if knochen.endswith('.L') else knochen, art, neu, k))
        return s

    def kapsel(s, knochen, a, b, ra, rb=None, k=.04, paar=False):
        return s.zug(knochen, [a, b], [ra, ra if rb is None else rb], k, paar)

    def zug(s, knochen, punkte, radien, k=.03, paar=False):
        """Schlauch durch mehrere Punkte mit wechselnder Dicke (Gliedmaßen, Hals)."""
        P = s.ort + s.mass * np.asarray(punkte, float) @ s.M.T
        return s._rein(knochen, 'zug', (P, s.mass * np.asarray(radien, float)), k * s.mass, paar)

    def kugel(s, knochen, mitte, radien, k=.05, dreh=None, paar=False, art='kugel'):
        r = np.broadcast_to(np.asarray(radien, float), 3) * s.mass
        M = s.M @ (np.eye(3) if dreh is None else rot(*dreh))
        return s._rein(knochen, art, (s.ort + s.mass * s.M @ np.array(mitte, float), r, M), k * s.mass, paar)

    def schnitt(s, knochen, mitte, radien, k=.01, dreh=None, paar=False):
        return s.kugel(knochen, mitte, radien, k, dreh, paar, 'ab')

    @staticmethod
    def _d(f, p):
        if f[1] == 'zug':
            P, r = f[2]
            d = sdf_kapsel(p, P[0], P[1], r[0], r[1])
            for i in range(1, len(P) - 1):
                d = np.minimum(d, sdf_kapsel(p, P[i], P[i + 1], r[i], r[i + 1]))
            return d
        return ellipsoid(p, *f[2])

    @staticmethod
    def _kasten(f):
        if f[1] == 'zug':
            P, r = f[2]
            return (P - r[:, None]).min(0), (P + r[:, None]).max(0)
        m, r, M = f[2]
        e = np.sqrt(((M * r) ** 2).sum(1))
        return m - e, m + e

    def sdf(s, p, ohne=()):
        """Abstand beliebiger Punkte zur fertigen Oberfläche. ohne: Knochen, deren Formen nicht zählen."""
        D = np.full(p.shape[:-1], 9.)
        for f in (f for f in s.formen if f[0] not in ohne):
            d = s._d(f, p)
            D = weich_weg(D, d, f[3]) if f[1] == 'ab' else weich(D, d, f[3])
        return D

    def netz(s, feinheit=.016, glatt=2):
        """Oberfläche als Netz; jede Form wird nur in ihrer Umgebung ausgewertet."""
        from skimage.measure import marching_cubes
        voll = [s._kasten(f) for f in s.formen if f[1] != 'ab']
        lo = np.min([a for a, b in voll], 0) - .05
        hi = np.max([b for a, b in voll], 0) + .05
        n = np.ceil((hi - lo) / feinheit).astype(int) + 1
        ax = [lo[i] + feinheit * np.arange(n[i]) for i in range(3)]
        D = np.full(n, .5, np.float32)
        for f in s.formen:
            a, b = s._kasten(f)
            rand = max(f[3] * 1.2, feinheit * 2.5)
            i0 = np.clip(np.floor((a - rand - lo) / feinheit).astype(int), 0, n - 1)
            i1 = np.clip(np.ceil((b + rand - lo) / feinheit).astype(int) + 1, 1, n)
            sl = tuple(slice(x, y) for x, y in zip(i0, i1))
            P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1).astype(np.float32)
            d = s._d(f, P).astype(np.float32)
            D[sl] = weich_weg(D[sl], d, f[3]) if f[1] == 'ab' else weich(D[sl], d, f[3])
        v, fl, _, _ = marching_cubes(D, 0., spacing=(feinheit,) * 3)
        N = Netz(v + lo, fl[:, ::-1]).geglaettet(glatt)
        if (N.normalen() * (N.v - N.v.mean(0))).sum() < 0:
            N.f = [t[::-1] for t in N.f]
        return N

    def gewichte(s, v, ix, streuung=.045):
        """Zu welchem Knochen gehört ein Punkt? ix: Name → Spalte."""
        voll = [f for f in s.formen if f[1] != 'ab']
        D = np.stack([np.maximum(s._d(f, v), 0) for f in voll], 1)
        D -= D.min(1, keepdims=True)
        W = np.exp(-2 * D / streuung)
        w = np.zeros((len(v), len(ix)), np.float32)
        for i, f in enumerate(voll):
            w[:, ix[f[0]]] = np.maximum(w[:, ix[f[0]]], W[:, i])
        w[w < .03] = 0
        return w / w.sum(1, keepdims=True)


class Tier(Wesen):
    """Wesen mit Muskelkörper. Liegt es am Boden (extra['fall'] > 0), trägt es der ganze Leib statt nur der Hufe."""

    def __init__(s, knochen, fuss):
        super().__init__(knochen)
        s.fuss, s.m, s.proben = fuss, Muskeln(), None

    def leib(s, name, stoff, feinheit=.018, glatt=2, rauh=0., rauh_skala=6., streuung=.045, nach=None, **kw):
        n = s.m.netz(feinheit, glatt)
        n.w = s.m.gewichte(n.v, s.ix, streuung)
        if rauh:
            n = n.genarbt(rauh, rauh_skala)
        if nach is not None:
            n.v = nach(n.v)
        s.netz, s.proben = n, n.teil(np.ones(len(n.v), bool))
        s.h = max(s.h, n.v[:, 2].max())
        i = np.random.default_rng(0).choice(len(n.v), 700)
        s.probe_v, s.probe_w = n.v[i], n.w[i]
        return s.teil(name, n, stoff, **kw)

    def stell(s, h):
        R, t = super().stell(h)
        f = h.extra.get('fall', 0.)
        if f > 0 and s.proben is not None:
            z = haut(s.probe_v, s.probe_w, R, t)[:, 2].min()
            hub = np.array([0, 0, -z * min(1., f * 2.5)])
            t = t + hub
            s.ts = {k: x + hub for k, x in s.ts.items()}
            s.P = {k: x + hub for k, x in s.P.items()}
        return R, t

    def auflegen(s, von, richtung, ab=.02, weit=.8, ohne=()):
        """Punkte, an denen Strahlen von außen (von + richtung·weit → von) auf den Leib treffen, ab Meter davor. ohne: Knochen, die nicht im Weg sein sollen."""
        von, d = np.asarray(von, float), norm(np.asarray(richtung, float))
        los = np.full(von.shape[:-1], weit)
        for _ in range(60):
            los = np.maximum(los - np.maximum(s.m.sdf(von + d * los[..., None], ohne) - ab, 0) * .8, 0)
        return von + d * los[..., None]

    def verdeckt(s, maske):
        """Haut, die immer unter Decken und Platten liegt, weglassen (spart Punkte)."""
        T = next(t for t in s.teile if t.name == 'haut')
        T.netz = T.netz.teil(~np.asarray(maske(T.netz.v)))

    def vom_leib(s, netz, k=4):
        return s.gewichte_von(netz, s.proben, k)

    def decke(s, spalten, saum, achse=1.15, ab=.03, nu=30, nv=22, falten=.02, wellen=7, zipfel=0., dicke=.010, saat=0, weite=.05, bis=None):
        """Decke über dem Leib, je Seite ein Blatt. spalten: Stützwerte [(y, Gier, Anfang), …] entlang des Blatts – Gier dreht die Bahn um Brust
        (negativ) oder Kruppe (positiv), Anfang ist der Winkel vom First, an dem sie beginnt (0 = über den Rücken geschlossen).
        Sie folgt dem Leib bis zur breitesten Stelle und hängt dann frei bis saum (Höhe, Zahl oder fn(0..1)). bis: endet schon bei diesem Winkel, liegt nur auf."""
        rg = np.random.default_rng(saat)
        U = np.linspace(0, 1, nu)
        K = np.array(spalten, float)
        Y, G_, H0 = (np.interp(U, np.linspace(0, 1, len(K)), K[:, i]) for i in range(3))
        G_, H0 = np.radians(G_), np.radians(H0)
        m = nv if bis else nv // 2
        ph = rg.uniform(0, TAU, 3)
        N = LEER
        for g in (1, -1):
            W = H0[:, None] + (np.radians(bis or 90) - H0[:, None]) * np.linspace(0, 1, m)[None]
            von = np.stack([0 * W, np.repeat(Y[:, None], m, 1), 0 * W + achse], -1)
            quer = np.stack([g * np.cos(G_), np.sin(G_), 0 * G_], -1)
            ri = quer[:, None] * np.sin(W)[..., None] + v3(0, 0, 1) * np.cos(W)[..., None]
            P = s.auflegen(von, ri, ab)
            if not bis:
                aus = ((P - von) * quer[:, None]).sum(-1)
                P = P + quer[:, None] * (np.maximum.accumulate(aus, 1) - aus)[..., None]
                unten = np.array([saum(u) if callable(saum) else saum for u in U])
                T = np.linspace(0, 1, nv - m + 1)[1:]
                rand = P[:, -1]
                w = np.sin(U * TAU * wellen + ph[0]) + .5 * np.sin(U * TAU * wellen * 1.7 + ph[1])
                Q = np.stack([rand + quer * (weite * t + falten * w * glattstufe(0, .7, t))[:, None] for t in T], 1)
                Q[..., 2] = rand[:, None, 2] + (unten - rand[:, 2])[:, None] * T[None]
                Q[..., 2] += zipfel * T[None] ** 5 * (rg.uniform(-.5, .5, nu) + .5 * np.sin(np.arange(nu) * 2.1 + ph[2]))[:, None]
                P = np.concatenate([P, Q], 1)
            n = gitter(P)
            mitte = P.reshape(-1, 3).mean(0) * (0, 1, 1)
            if (n.normalen() * (n.v - mitte)).sum() < 0:
                n.f = [t[::-1] for t in n.f]
            n = s.vom_leib(n, 6)
            if not bis:   # freier Teil: hängt an der breitesten Stelle und folgt dem Oberschenkel nur wenig
                w = n.w.reshape(nu, -1, len(s.namen))
                rand = np.stack([np.convolve(np.r_[[x[0]] * 3, x, [x[-1]] * 3], np.ones(7) / 7, 'valid') for x in w[:, m - 1].T], 1)
                bein = np.where((P[:, m - 1, 1] < 0)[:, None], s.w_starr(nu, 'vl1.' + ('L' if g > 0 else 'R')), s.w_starr(nu, 'hl1.' + ('L' if g > 0 else 'R')))
                for j in range(m - 3, w.shape[1]):
                    t = np.clip((j - m + 1) / (w.shape[1] - m), 0, 1) * .32
                    a = np.clip((j - m + 4) / 4, 0, 1)
                    w[:, j] = w[:, j] * (1 - a) + (rand * (1 - t) + bein * t) * a
                n.w = w.reshape(-1, len(s.namen))
            n = n.verdickt(dicke)
            N = N + n if len(N.v) else n
        return N

    def faltenwurf(s, netz, staerke=.03, oben=1.0, bein=.085):
        """Nachschwingen einer Decke: weht, weicht den Beinen aus und sinkt beim Sturz zu Boden. Für teil(…, schwung=…)."""
        hang = np.clip((oben - netz.v[:, 2]) / max(.05, oben - netz.v[:, 2].min()), 0, 1)
        g = np.sign(netz.v[:, 0])
        glieder = [k for k in s.namen if k[:3] in ('vl1', 'vl2', 'hl1', 'hl2', 'hl3')]

        def fn(ruhe, v, h, phase):
            H = s.R['huefte']
            u = v @ H   # im Rahmen des Leibs: Beine schieben den Stoff nach außen
            u[:, 1] += hang ** 1.5 * (h.extra.get('wind', 0.) + staerke * np.sin(TAU * phase - hang * 2.2 + ruhe[:, 1] * 5))
            u[:, 0] += hang ** 1.5 * staerke * .6 * np.sin(TAU * phase + ruhe[:, 1] * 7)
            for k in glieder:
                a, b = s.punkt(k, s.G[k][0]) @ H, s.punkt(k, s.G[k][1]) @ H
                r = bein * (1.25 if k[2] == '1' else 1.)
                seite = g == (1 if k.endswith('L') else -1)
                t = np.clip((u - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
                c = a + t[:, None] * (b - a)
                quer = np.linalg.norm(u[:, 1:] - c[:, 1:], axis=1)
                soll = np.where(quer < r * 2, c[:, 0] * g + r * np.cos(np.clip(quer / (r * 2), 0, 1) * np.pi / 2), -9)
                fehlt = np.where(seite, np.clip(soll - u[:, 0] * g, 0, .3), 0) * glattstufe(0, .3, hang)
                u[:, 0] += g * fehlt
            v = u @ H.T
            f = h.extra.get('fall', 0.)
            if f:
                v[:, 2] -= f * hang * .85 * np.maximum(v[:, 2] - .03, 0)
                v[:, 2] = np.maximum(v[:, 2], .01)
            return v
        return lambda ruhe, v, h, phase: fn(ruhe, v, h, phase) - v

    def schuppe(s, von, richtung, ab=.03, dicke=.010, wulst=.007, knochen=None, ohne=()):
        """Panzerplatte: Gitter von Strahlen (von, richtung mit Form (nu, nv, 3)) trifft den Leib. → (Platte, Randwulst); knochen: starr daran, sonst wie die Haut darunter."""
        P = s.auflegen(np.broadcast_to(von, np.shape(richtung)), richtung, ab, ohne=ohne)
        n = gitter(P)
        if (n.normalen() * np.asarray(richtung).reshape(-1, 3)).sum() < 0:
            n.f = [t[::-1] for t in n.f]
        K = np.concatenate([P[:, 0], P[-1, 1:], P[-2::-1, -1], P[0, -2::-1]])
        r = rohr(K, wulst, 6, deckel=False)
        if knochen:
            n.w, r.w = s.w_starr(len(n.v), knochen), s.w_starr(len(r.v), knochen)
        else:
            n, r = s.vom_leib(n, 6), s.vom_leib(r, 6)
        return n.verdickt(dicke), r

    def riemen(s, mitte, achse, breit=.03, ab=.03, dicke=.010, n=30):
        """Riemen rund um den Leib in der Ebene senkrecht zu achse."""
        d = norm(np.asarray(achse, float))
        hoch = norm(v3(0, 0, 1) - d * d[2])
        a = np.radians(np.linspace(0, 360, n + 1))[:, None]
        ri = (np.sin(a) * np.cross(hoch, d) + np.cos(a) * hoch)[:, None].repeat(2, 1)
        P = s.auflegen(np.asarray(mitte, float) + np.array([-breit, breit])[None, :, None] * d + 0 * ri, ri, ab)
        g = gitter(P)
        if (g.normalen() * (g.v - g.v.mean(0))).sum() < 0:
            g.f = [t[::-1] for t in g.f]
        return s.vom_leib(g, 6).verdickt(dicke)

    def halsplatten(s, stoff, rand, n=6, von=.06, bis=.95, winkel=105, ab=.022, spitz=.012):
        """Geschiebe über dem Mähnenkamm (hals1/hals2), jede Platte liegt über der nächsten."""
        A_, B_, C_ = s.G['hals1'][0], s.G['hals1'][1], s.G['hals2'][1]
        K = kurve([A_, B_, C_], 40)
        T = norm(np.gradient(K, axis=0))
        w = np.radians(np.linspace(-winkel, winkel, 15))
        for i in range(n):
            u = von + (bis - von) * np.array([i / n, (i + .55) / n, (i + 1.18) / n]).clip(0, 1)
            j = (u * 39).astype(int)
            hoch = norm(np.cross(v3(1, 0, 0), T[j]) * np.sign(np.cross(v3(1, 0, 0), T[j])[:, 2:]))
            ri = np.sin(w)[:, None, None] * v3(1, 0, 0) + np.cos(w)[:, None, None] * hoch[None]
            lage = ab + np.array([0, spitz * .6, spitz])[None] * 1.
            P = s.auflegen(np.broadcast_to(K[j][None], ri.shape), ri, 0) + ri * lage[..., None]
            q = gitter(P)
            if (q.normalen() * ri.reshape(-1, 3)).sum() < 0:
                q.f = [t[::-1] for t in q.f]
            t = glattstufe(.35, .65, u.mean())
            kn = {'hals1': 1 - t, 'hals2': t}
            s.starr(f'halsplatte{i}', q.verdickt(.008), kn, stoff)
            s.starr(f'halsrand{i}', rohr(P[:, -1], .007, 6), kn, rand)


def zotteln(q, laenge=.05, dicke=.007, n=1500, richtung=(0, 1, -.35), wo=None, saat=0, krause=.25, stehen=.5, glieder=4):
    """Haarbüschel auf einem Netz q mit Gewichten. laenge, wo, richtung: Zahl/Vektor oder fn(v)."""
    rg = np.random.default_rng(saat)
    a = q.normalen()
    d = np.ones(len(q.v)) if wo is None else np.clip(np.asarray(wo(q.v), float), 0, 1)
    i = rg.choice(len(q.v), n, p=d / d.sum())
    v, a = q.v[i], a[i]
    L = np.asarray(laenge(v), float) if callable(laenge) else np.full(n, float(laenge))
    r = np.asarray(richtung(v) if callable(richtung) else np.tile(richtung, (n, 1)), float)
    r = norm(r - a * (r * a).sum(1, keepdims=True) * .9)
    N = R.straehnen(v - a * .006, norm(a * stehen + r), 1., 1., glieder, 3, krause, .35, saat)
    # Länge und Dicke gelten je Büschel
    V = N.v.reshape(n, glieder, 3, 3)
    mitte = V.mean(2, keepdims=True)
    V = (mitte - v[:, None, None]) * L[:, None, None, None] + (V - mitte) * dicke * (.6 + .4 * L / max(L.max(), 1e-6))[:, None, None, None] + v[:, None, None]
    N.v = V.reshape(-1, 3)
    N.w = np.repeat(q.w[i], glieder * 3, 0)
    return N


def schnur(anfang, ende, laenge, richtung, dicke, n, saat=0, breit=.02, krause=.12, schwer=.7, glieder=7):
    """Mähne oder Schweif: Strähnen, deren Wurzeln auf der Linie anfang–ende (oder Kurve) sitzen."""
    rg = np.random.default_rng(saat)
    K = kurve(np.asarray(anfang, float), 60) if ende is None else kurve([anfang, ende], 60)
    i = rg.integers(0, 60, n)
    w = K[i] + rg.normal(size=(n, 3)) * breit * np.array([1, .4, .4])
    ri = np.asarray(richtung(w) if callable(richtung) else np.tile(richtung, (n, 1)), float)
    return R.straehnen(w, norm(ri + rg.normal(size=(n, 3)) * .18), laenge, dicke, glieder, 3, krause, schwer, saat)


# ---------------------------------------------------------------- Verwestes: offene Leiber, blanke Rippen
def rippen(w, ys, achse, neigung, dicke, tief=.004, bis=158, quer=lambda y: 1.):
    """Rippenbögen auf der heilen Oberfläche eines Tiers (vor dem Öffnen aufrufen). ys: Ansatz am Rückgrat, neigung: wie weit sie nach hinten schwingen."""
    a = np.radians(np.linspace(14, bis, 20))
    grenze = w.G['brust'][0][1]
    N = LEER
    for i, y in enumerate(ys):
        for g in (1, -1):
            von = np.stack([0 * a, y + neigung * np.sin(a) + neigung * .25 * (1 - np.cos(a)), 0 * a + achse], 1)
            P = w.auflegen(von, np.stack([g * np.sin(a), 0 * a, np.cos(a)], 1), -tief)
            n = rohr(P[:20 - max(0, i - len(ys) + 4) * 3], np.array([.75, 1., .9, .5]) * dicke * quer(y), 7, 24, 1.35).genarbt(dicke * .12, .5 / dicke)
            t = glattstufe(grenze - .13, grenze + .15, y)
            n.w = w.w_starr(len(n.v), {'brust': 1 - t, 'huefte': t})
            N = N + n if len(N.v) else n
    return N


def rand_dazu(n, maske):
    """Erweitert eine Punktmaske um eine Reihe Flächen, damit zwei Werkstoffe ohne Lücke aneinanderstoßen."""
    nah = np.zeros(len(n.v), bool)
    for f in n.f:
        if maske[f[0]] or maske[f[1]] or maske[f[2]]:
            nah[list(f)] = True
    return nah


def oeffnen(w, schnitte, feinheit, fleisch, k=.012, tief=.012):
    """Schneidet Ellipsoide [(mitte, radien), …] aus dem fertigen Leib; die Schnittflächen bekommen den Werkstoff fleisch. → das neue Gesamtnetz"""
    alt = len(w.m.formen)
    for c, r in schnitte:
        w.m.schnitt('brust', c, r, k)
    n = w.m.netz(feinheit, 1)
    n.w = w.m.gewichte(n.v, w.ix)
    offen = np.min([np.abs(ellipsoid(n.v, *f[2])) for f in w.m.formen[alt:]], 0) < tief
    offen &= n.w[:, [w.ix['brust'], w.ix['huefte'], w.ix['hals1' if 'hals1' in w.ix else 'hals']]].sum(1) > .5
    w.teil('fleisch', n.teil(rand_dazu(n, offen)), fleisch)
    haut_ = next(t for t in w.teile if t.name == 'haut')
    haut_.netz = n.teil(~offen)
    w.netz, w.proben, w.offen = n, n.teil(np.ones(len(n.v), bool)), offen
    return n


# ---------------------------------------------------------------- Pferd
def pferd(stoff, mager=0., feinheit=.021, hufe=None, maehne=None, schweif=True, behang=True, kopf=True):
    """Schweres Streitross, Widerrist 1,48 m. mager 0 = Kaltblut in vollem Futter, 1 = verhungerte Mähre."""
    w = Tier([('huefte', None, (0, .44, 1.22), (0, .04, 1.20)), ('brust', 'huefte', (0, .04, 1.20), (0, -.46, 1.16)),
              ('hals1', 'brust', (0, -.46, 1.20), (0, -.74, 1.52)), ('hals2', 'hals1', (0, -.74, 1.52), (0, -.93, 1.80)),
              ('kopf', 'hals2', (0, -.93, 1.80), (0, -1.27, 1.34)), ('kiefer', 'kopf', (0, -.98, 1.66), (0, -1.22, 1.32)),
              ('schweif1', 'huefte', (0, .80, 1.30), (0, .94, 1.00)), ('schweif2', 'schweif1', (0, .94, 1.00), (0, .98, .50)),
              ('vl1.L', 'brust', (.17, -.42, .98), (.165, -.42, .50)), ('vl2.L', 'vl1.L', (.165, -.42, .50), (.165, -.40, .17)),
              ('vl3.L', 'vl2.L', (.165, -.40, .17), (.165, -.49, .0)),
              ('hl1.L', 'huefte', (.16, .46, 1.16), (.19, .28, .84)), ('hl2.L', 'hl1.L', (.19, .28, .84), (.165, .70, .54)),
              ('hl3.L', 'hl2.L', (.165, .70, .54), (.165, .66, .17)), ('hl4.L', 'hl3.L', (.165, .66, .17), (.165, .57, .0))],
             ['vl3.L', 'vl3.R', 'hl4.L', 'hl4.R'])
    m, d = w.m, 1 - .30 * mager
    # Rumpf: Brustkorb, Bauch, Widerrist, Kruppe
    m.kugel('brust', (0, -.24, 1.13), (.255 * (1 - .12 * mager), .42, .345), .06)
    m.kugel('huefte', (0, .16, 1.13 + .04 * mager), (.285 * d, .44, .305 * (1 - .22 * mager)), .08)
    m.kugel('huefte', (0, .50, 1.20), (.235 * d, .30, .27), .08)
    m.kapsel('brust', (0, -.36, 1.40), (0, -.10, 1.38), .075, .07, .07)
    m.kapsel('huefte', (0, .10, 1.37 - .02 * mager), (0, .62, 1.38), .085 * d, .07, .06)
    m.kugel('brust', (.105, -.545, 1.03), (.115, .13, .17), .07, paar=True)     # Brustmuskel
    m.kugel('brust', (0, -.46, .92), (.15, .22, .14), .07)
    # Schulterblatt, Oberarm, Keule
    m.kugel('brust', (.185, -.42, 1.15), (.085 * d, .15, .27), .05, ('x', -18), paar=True)
    m.kugel('vl1.L', (.185, -.40, .92), (.085 * d, .135, .15), .05)
    m.kugel('hl1.L', (.165, .46, 1.10), (.125 * d, .235, .27), .06, ('x', 14))
    m.kugel('hl1.L', (.185, .33, .90), (.095 * d, .13, .17), .05, ('x', -24))
    m.kugel('hl1.L', (.150, .66, 1.02), (.095 * d, .12, .20), .05, ('x', -10))
    if mager:   # Hüfthöcker und Sitzbein stehen vor
        m.kapsel('huefte', (.13, .30, 1.36), (.20, .27, 1.30), .035, .045, .05, paar=True)
        m.kugel('huefte', (.10, .82, 1.20), (.04, .05, .05), .05, paar=True)
        m.schnitt('huefte', (.30, .24, 1.10), (.10, .10, .17), .08, paar=True)
    # Vorderbein: Unterarm, Karpus, Röhre mit Sehne, Fessel
    s = 1 - .22 * mager
    m.zug('vl1.L', [(.175, -.40, .88), (.170, -.41, .70), (.165, -.425, .56)], [.098 * s, .072 * s, .050 * s], .03)
    m.zug('vl2.L', [(.165, -.425, .54), (.165, -.425, .46), (.165, -.415, .36), (.165, -.405, .22)], [.054 * s, .048 * s, .036 * s, .036 * s], .02)
    m.kapsel('vl2.L', (.165, -.380, .42), (.165, -.370, .22), .020 * s, .020 * s, .02)
    m.zug('vl3.L', [(.165, -.400, .18), (.165, -.440, .09)], [.050 * s, .046 * s], .02)
    # Hinterbein: Knie, Unterschenkel, Sprunggelenk mit Fersenhöcker, Röhre, Fessel
    m.zug('hl2.L', [(.185, .30, .86), (.180, .46, .73), (.168, .64, .58)], [.108 * s, .082 * s, .050 * s], .04)
    m.zug('hl3.L', [(.165, .685, .55), (.165, .675, .44), (.165, .665, .32), (.165, .660, .20)], [.054 * s, .046 * s, .037 * s, .037 * s], .02)
    m.kapsel('hl3.L', (.165, .745, .600), (.165, .705, .40), .026 * s, .018 * s, .025)
    m.kapsel('hl2.L', (.168, .60, .70), (.165, .745, .600), .022 * s, .022 * s, .03)   # Achillessehne
    m.zug('hl4.L', [(.165, .655, .18), (.165, .615, .09)], [.051 * s, .046 * s], .02)
    # Hals: breiter Ansatz, Kamm, Kehle
    h = 1 - .25 * mager
    m.zug('hals1', [(0, -.40, 1.24), (0, -.60, 1.38), (0, -.74, 1.52)], [.215 * h, .185 * h, .150 * h], .07)
    m.zug('hals2', [(0, -.74, 1.52), (0, -.85, 1.66), (0, -.92, 1.76)], [.150 * h, .122 * h, .100 * h], .05)
    m.zug('hals1', [(0, -.34, 1.42), (0, -.54, 1.60), (0, -.70, 1.74)], [.060, .058, .052], .07)
    m.zug('hals2', [(0, -.70, 1.74), (0, -.80, 1.82), (0, -.89, 1.86)], [.052, .050, .050], .06)
    w.kopf_M, w.kopf_ort = kopfrahmen(w.G['kopf'])
    if kopf:
        pferdekopf(m, w.kopf_M, w.kopf_ort)
    w.leib('haut', stoff, feinheit, 2)
    if kopf:
        M, o = w.kopf_M, w.kopf_ort
        w.starr('pferdeauge', sum((kugel(.024, 10, 8, o + M @ v3(g * .076, .190, .040)) for g in (1, -1)), LEER), 'kopf', S.glatt('#0d0806', .12))
        w.starr('nuestern', sum((kugel((.010, .020, .014), 8, 6).matrix(M, o + M @ v3(g * .050, .560, .030)) for g in (1, -1)), LEER), 'kopf', S.glatt('#080504', .9))
    if hufe is None:
        hufe = S.fels('#3a332b', '#17130f', skala=3.)
    for k, y in (('vl3', -.470), ('hl4', .585)):
        huf = drehteil([(.082, 0), (.086, .012), (.066, .085), (.050, .100)], 18).skaliert(.95, 1.12, 1).verformt(lambda v: v + np.stack([0 * v[:, 0], .30 * v[:, 2], 0 * v[:, 2]], 1))
        w.paar('huf_' + k, huf.verschoben(.165, y, 0), k, hufe)
    if behang:   # Kötenbehang
        for k, von in (('vl3', (.165, -.385, .19)), ('hl4', (.165, .675, .19))):
            q = w.netz.teil(np.linalg.norm((w.netz.v - np.array(von)) * (1, 1, .8), axis=1) < .085)
            n = zotteln(q, .15, .017, 100, (0, .25, -1), saat=3, stehen=.14, krause=.12, glieder=4)
            w.teil('behang_' + k, n, maehne or S.haar('#1a130e', '#3a2c20'))
            sp = n.gespiegelt()
            sp.w = w.w_starr(len(sp.v), k + '.R')
            n.w = w.w_starr(len(n.v), k + '.L')
            w.teil('behang_r_' + k, sp, maehne or S.haar('#1a130e', '#3a2c20'))
    if schweif:
        n = schnur((0, .80, 1.31), (0, .86, 1.16), .72, (0, .55, -.25), .013, 170, 5, .022, .05, .95, 8)
        t = glattstufe(1.15, .75, n.v[:, 2])
        n.w = w.w_starr(len(n.v), 'schweif1')
        n.w[:, w.ix['schweif1']] = 1 - t
        n.w[:, w.ix['schweif2']] = t
        w.teil('schweif', n, maehne or S.haar('#1a130e', '#3a2c20'), schwung=wehen(.06, richtung=(.3, 1, 0)), kante=0)
    return w


def kopfrahmen(knochen):
    """Örtlicher Rahmen eines Tierkopfs: x links, y zur Schnauze hin, z zur Stirnseite."""
    a, b = knochen
    y = norm(b - a)
    x = v3(1, 0, 0)
    return np.stack([x, y, np.cross(x, y) * (-1 if np.cross(x, y)[1] > 0 else 1)], 1), a


def pferdekopf(m, M, ort, kk='kopf', ku='kiefer'):
    """Formen des Pferdekopfs im Rahmen kopfrahmen (Länge 0,58)."""
    q = Muskeln(M, ort)
    q.kugel(kk, (0, .09, -.01), (.088, .125, .105), .04)
    q.zug(kk, [(0, .10, .030), (0, .30, .020), (0, .47, .000)], [.078, .060, .050], .03)
    q.kugel(kk, (0, .535, -.010), (.062, .070, .058), .03)
    q.kugel(kk, (.040, .545, .020), (.026, .038, .028), .02, paar=True)
    q.kugel(kk, (.062, .175, .046), (.026, .042, .026), .025, paar=True)
    q.kapsel(kk, (.070, .20, .004), (.052, .37, -.004), .016, .009, .02, paar=True)
    q.kugel(ku, (0, .175, -.090), (.066, .115, .080), .03)
    q.zug(ku, [(0, .22, -.125), (0, .36, -.092), (0, .49, -.078)], [.044, .033, .033], .025)
    q.kugel(ku, (0, .520, -.080), (.038, .036, .026), .015)
    q.schnitt(kk, (0, .56, -.056), (.09, .115, .0045), .004)
    m.formen += q.formen


def ohr(lang=.16, breit=.045, hohl=.6):
    """Spitzes, gehöhltes Tierohr: Ansatz im Ursprung, Spitze +z, Öffnung -y."""
    U, T = np.linspace(-1, 1, 9), np.linspace(0, 1, 9)
    b = breit * np.sin(np.pi * np.clip(T * .82 + .20, 0, 1)) ** .8
    P = np.array([[(u * bb * (1 - hohl * .3 * u * u), -hohl * bb * (u * u) * 1.1 + .02 * t, t * lang) for t, bb in zip(T, b)] for u in U])
    return gitter(P).verdickt(-.006)


def sattel(w, leder, beschlag, y0=-.27, y1=.21, first=1.40):
    """Kriegssattel mit hohem Vorder- und Hinterzwiesel, Gurt und Steigbügelriemen (an 'brust')."""
    blatt = w.decke([(y0 + .02, 0, 0), (y1 - .02, 0, 0)], 1.0, 1.15, .055, 12, 14, 0, 1, bis=96, dicke=.018)
    w.teil('sattelblatt', blatt, leder)
    for n, y, hoch, kipp in (('vorn', y0, .20, 10), ('hinten', y1, .26, -14)):
        a = np.radians(np.linspace(-64, 64, 15))
        aussen = np.stack([np.sin(a) * .30, 0 * a, np.cos(a) * (.16 + hoch) + .02], 1)
        innen = np.stack([np.sin(a) * .27, 0 * a, np.cos(a) * .10 - .06], 1)
        P = np.stack([innen, (innen * .45 + aussen * .55) + (0, .015 if y > 0 else -.015, 0), aussen], 1)
        z = gitter(P)
        if (z.normalen()[:, 1]).sum() * (1 if y > 0 else -1) < 0:
            z.f = [t[::-1] for t in z.f]
        w.starr('zwiesel_' + n, z.verdickt(.03).gedreht('x', kipp).verschoben(0, y, first - .02), 'brust', leder)
        w.starr('zwieselrand_' + n, rohr(aussen, .016, 8).gedreht('x', kipp).verschoben(0, y, first - .02), 'brust', beschlag)
    a = np.radians(np.linspace(0, 360, 31))[:, None]
    ri = np.stack([np.sin(a), 0 * a, np.cos(a)], -1)
    P = w.auflegen(np.array([[(0, y0 + .13 + b, 1.12) for b in (-.03, .03)]]), np.repeat(ri, 2, 1), .046)
    g = gitter(P)
    if (g.normalen() * (g.v - (0, 0, 1.12))).sum() < 0:
        g.f = [t[::-1] for t in g.f]
    w.starr('sattelgurt', g.verdickt(.010), 'brust', leder)


def zaumzeug(w, leder, beschlag):
    """Halfter um den Pferdekopf und Zügel bis vor den Sattel."""
    M, o = w.kopf_M, w.kopf_ort
    for i, (y, ab) in enumerate(((.02, .016), (.40, .014))):
        a = np.radians(np.linspace(0, 360, 25))[:, None]
        ri = np.sin(a)[..., None] * M[:, 0] + np.cos(a)[..., None] * M[:, 2]
        von = np.array([[o + M @ v3(0, y + b, -.045) for b in (-.013, .013)]])
        g = gitter(w.auflegen(von, np.repeat(ri, 2, 1), ab, .20))
        if (g.normalen() * (g.v - (o + M @ v3(0, y, -.045)))).sum() < 0:
            g.f = [t[::-1] for t in g.f]
        w.starr(f'halfter{i}', g.verdickt(.006), 'kopf', leder)
    for g in (1, -1):
        p = [o + M @ v3(g * .080, .02, -.05), o + M @ v3(g * .075, .20, -.05), o + M @ v3(g * .055, .41, -.05)]
        w.starr(f'backen{g}', rohr(p, .010, 6, 8, 1.6), 'kopf', leder)
        w.starr(f'gebiss{g}', ring(.030, .007, 14, 6).gedreht('y', 90).verschoben(*(o + M @ v3(g * .060, .455, -.050))), 'kopf', beschlag)
        n = rohr([o + M @ v3(g * .066, .455, -.05), (g * .20, -.92, 1.36), (g * .19, -.62, 1.52), (g * .07, -.36, 1.66)], .009, 6, 22, 1.5)
        n = w.vom_leib(n, 5)
        n.w[:4], n.w[:24] = w.w_starr(4, 'kopf'), np.maximum(n.w[:24], w.w_starr(24, 'kopf') * .8)
        n.w /= n.w.sum(1, keepdims=True)
        w.teil(f'zuegel{g}', n, leder)


# ---------------------------------------------------------------- Wolfskopf (Reitwolf und Werwolf)
def wolfskopf(fig, M, ort, mass, fell, leib=None, feinheit=.008, auge=('#c89020', '#6a4a20', 1.2)):
    """Kopf eines Wolfs: Schädel, loser Unterkiefer an 'kiefer', Fangzähne, Zunge, Ohren. Rahmen: x links, y Schnauze, z Stirn; Länge 0,42·mass.
    leib: Muskeln des Körpers – dann verwächst der Schädel damit, sonst entsteht ein eigenes Netz (Rückgabe)."""
    q = Muskeln(M, ort, mass)
    q.kugel('kopf', (0, .07, .000), (.094, .125, .088), .03)
    q.zug('kopf', [(0, .16, .010), (0, .266, -.006), (0, .366, -.014)], [.076, .060, .048], .03)
    q.zug('kopf', [(0, .15, .052), (0, .257, .030), (0, .366, .014)], [.039, .031, .028], .02)
    q.kugel('kopf', (.062, .115, -.030), (.046, .085, .055), .03, paar=True)
    q.kugel('kopf', (.043, .160, .054), (.028, .045, .017), .015, ('y', 24), paar=True)
    q.zug('kopf', [(.052, .19, -.022), (.042, .291, -.034), (.026, .362, -.034)], [.027, .024, .021], .015, paar=True)
    q.schnitt('kopf', (.056, .188, .030), (.017, .022, .012), .008, paar=True)
    q.schnitt('kopf', (0, .308, -.076), (.038, .135, .026), .006)
    ku = Muskeln(M, ort, mass)
    ku.zug('kiefer', [(.052, .11, -.062), (.036, .249, -.080), (.016, .350, -.070)], [.032, .027, .022], .02, paar=True)
    ku.zug('kiefer', [(0, .195, -.096), (0, .333, -.080)], [.028, .021], .02)
    pt = lambda x, y, z: np.asarray(ort) + mass * (M @ v3(x, y, z))
    netz = None
    if leib is not None:
        leib.formen += q.formen
    else:
        netz = q.netz(feinheit * mass, 1)
        fig.starr('wolfsschaedel', netz, 'kopf', fell)
    fig.starr('wolfskiefer', ku.netz(feinheit * mass, 1), 'kiefer', fell)
    nass, zahn = S.glatt('#0c0908', .25), S.knochen('#d3c49c', '#8a7040')
    schlund = S.haut('#6a2a24', '#4a1a18', '#1c0807', .5, .7, falten=.4, glanz=.4)
    fig.starr('wolfsnase', kugel((.030, .022, .022), 12, 8).matrix(M * mass, pt(0, .403, .008)), 'kopf', nass)
    fig.starr('gaumen', kugel((.030, .128, .010), 12, 8).matrix(M * mass, pt(0, .268, -.046)), 'kopf', schlund)
    zunge = rohr([pt(0, .13, -.060), pt(0, .24, -.056), pt(0, .320, -.050), pt(0, .356, -.056)], np.array([.022, .021, .017, .008]) * mass, 8, 12, 1.5, auf=M[:, 2])
    fig.starr('zunge', zunge, 'kiefer', schlund)
    fig.starr('wolfsaugen', sum((kugel(.0135 * mass, 10, 8, pt(g * .049, .186, .031)) for g in (1, -1)), LEER), 'kopf', S.glut(auge[0], '#ffe0a0', auge[2]))

    def zaehne(y0, y1, x0, x1, z, r, fang, hoch):
        n = LEER
        for g in (1, -1):
            n = n + rohr([pt(g * fang[0], fang[1], z), pt(g * (fang[0] + .004), fang[1] + .004, z + r * hoch * .6), pt(g * fang[0], fang[1] - .006, z + r * hoch)], np.array([.0095, .0075, .0008]) * mass, 7, 7)
            for i in range(6):
                t = i / 5
                p = v3(g * (x0 + (x1 - x0) * t), y0 + (y1 - y0) * t, z)
                n = n + zylinder(pt(*p), pt(p[0], p[1], z + r * (.020 + .008 * (i < 2))), .0085 * mass, .001, 6)
            for i in range(3):
                n = n + zylinder(pt(g * (.004 + .007 * i), fang[1] + .016 - .003 * i, z), pt(g * (.004 + .007 * i), fang[1] + .018 - .003 * i, z + r * .015), .0045 * mass, .001, 5)
        return n
    fig.starr('zaehne_oben', zaehne(.198, .324, .050, .034, -.046, -1, (.030, .355), .062), 'kopf', zahn)
    fig.starr('zaehne_unten', zaehne(.18, .306, .044, .028, -.062, 1, (.022, .342), .054), 'kiefer', zahn)
    for g in (1, -1):
        o = ohr(.135, .046, .75).skaliert(mass)
        fig.starr(f'wolfsohr{g}', o.gedreht('y', g * 20).gedreht('z', g * 16).matrix(M @ np.stack([v3(1, 0, 0), v3(0, -1, 0), v3(0, 0, 1)], 1) @ rot('x', -28), pt(g * .056, .015, .062)), 'kopf', fell)
    return netz


# ---------------------------------------------------------------- Gangarten der Vierbeiner
GANG = {   # Auftritt der Beine im Kreis (0..1) und Anteil der Stützzeit
    'schritt': (dict(hlL=0., vlL=.22, hlR=.5, vlR=.72), .62), 'trab': (dict(vlL=0., hlR=.03, vlR=.5, hlL=.53), .44),
    'galopp': (dict(hlL=0., hlR=.10, vlL=.36, vlR=.50), .27), 'sprung': (dict(hlL=0., hlR=.06, vlL=.44, vlR=.52), .26)}


def beinlauf(p, stuetz, vor, zurueck):
    """→ (Schwungwinkel, Beugung 0..1, Zeit in der Stützphase oder None)"""
    p = p % 1
    if p < stuetz:
        u = p / stuetz
        return vor - (vor + zurueck) * u, 0., u
    u = (p - stuetz) / (1 - stuetz)
    return -zurueck + (vor + zurueck) * (u * u * (3 - 2 * u)), np.sin(np.pi * min(1, u * 1.12) ** .85) if u < .9 else 0., None


def gang(w, ruhe, art='trab', vorn=(24, 22), hinten=(22, 24), heben=(70, 60), nicken=4, wippen=.03, ruecken=0., hub=0., wind=.05, zusatz=None):
    """Lauf eines Vierbeiners. vorn/hinten: Winkel vor und zurück; heben: Beugung vorn/hinten; ruecken: Beugen und Strecken des Rückens;
    hub: Flugphase in Metern; zusatz(h, t) ergänzt. Hinterbeine mit drei (hl1–3) oder vier Gliedern (hl1–4)."""
    ph, stuetz = GANG[art]
    vier = 'hl4.L' in w.ix

    def roh(t):
        k = Haltung(ruhe)
        for q in 'LR':
            a, b, st = beinlauf(t - ph['vl' + q], stuetz, *vorn)
            k.dreh('vl1.' + q, 'x', -a - heben[0] * .38 * b).dreh('vl2.' + q, 'x', heben[0] * b)
            k.dreh('vl3.' + q, 'x', a * .9 + 25 * max(0, st - .75) * 4 if st is not None else heben[0] * .45 * b)
            a, b, st = beinlauf(t - ph['hl' + q], stuetz, *hinten)
            k.dreh('hl1.' + q, 'x', -a * .85 - heben[1] * .45 * b).dreh('hl2.' + q, 'x', heben[1] * b - a * .10)
            fuss = a * .9 + 30 * max(0, st - .75) * 4 if st is not None else heben[1] * .5 * b
            if vier:
                k.dreh('hl3.' + q, 'x', -heben[1] * .85 * b).dreh('hl4.' + q, 'x', fuss)
            else:
                k.dreh('hl3.' + q, 'x', fuss - heben[1] * .5 * b)
        f = TAU * t
        if ruecken:
            k.dreh('huefte', 'x', ruecken * np.sin(f + .5)).dreh('brust', 'x', -ruecken * .9 * np.sin(f + 1.1))
            k.dreh('hals1' if 'hals1' in w.ix else 'hals', 'x', -ruecken * .5 * np.sin(f + .2))
        s = np.sin(f - .4) if art in ('galopp', 'sprung') else np.sin(2 * f)
        k.dreh('hals1' if 'hals1' in w.ix else 'hals', 'x', nicken * s).dreh('kopf', 'x', -nicken * .5 * s)
        if 'schweif1' in w.ix and art == 'galopp':
            k.dreh('schweif1', 'x', 34 + 8 * np.sin(f)).dreh('schweif2', 'x', -8)
        k.extra['wind'] = wind
        if zusatz:
            zusatz(k, t)
        return k
    # Höhe des Leibs über den Kreis glätten, damit er nicht ruckt
    n, H = 24, []
    for i in range(n):
        w.stell(roh(i / n))
        H.append(w.P['huefte'][2] - w.G['huefte'][0][2])
    F = np.fft.rfft(H)
    F[4:] = 0
    H = np.fft.irfft(F, n)

    def fn(t):
        k = roh(t)
        k.boden = False
        z = np.interp((t % 1) * n, np.arange(n + 1), np.r_[H, H[:1]])
        if art in ('galopp', 'sprung'):
            z += hub * max(0, np.sin(TAU * (t - ph['vlR'] - stuetz * .8 + .05) / 1.)) ** 1.5
        k.ort = k.ort + np.array([0, 0, z + wippen * (abs(np.sin(TAU * t)) if art == 'trab' else 0)])
        return k
    return fn


def sturz(w, h, seite=1, hals='hals1'):
    """Tod eines Vierbeiners: vorn einknicken, auf die Seite rollen, Hals und Kopf schlagen auf."""
    vier = 'hl4.L' in w.ix

    def fn(t):
        k = Haltung(h)
        a = A.weg(np.clip(t / .4, 0, 1))
        b = A.weg(np.clip((t - .22) / .6, 0, 1))
        for q, g in (('L', 1), ('R', -1)):
            unten = 1 if g == seite else .6
            k.dreh('vl1.' + q, 'x', -34 * a * unten + 10 * b).dreh('vl2.' + q, 'x', 95 * a - 45 * b * unten).dreh('vl3.' + q, 'x', 40 * a)
            k.dreh('hl1.' + q, 'x', -26 * a + 12 * b * unten).dreh('hl2.' + q, 'x', 40 * a - 10 * b).dreh('hl3.' + q, 'x', -30 * a)
            if vier:
                k.dreh('hl4.' + q, 'x', 25 * a)
            k.dreh('vl1.' + q, 'y', -g * 8 * b).dreh('hl1.' + q, 'y', -g * 6 * b)
        k.dreh('huefte', 'x', 9 * a * (1 - b)).dreh('huefte', 'y', seite * 86 * b).dreh('huefte', 'z', seite * 10 * b)
        k.dreh(hals, 'x', 26 * a * (1 - b) + 16 * b).dreh(hals, 'y', seite * 10 * b).dreh('kopf', 'x', -14 * b)
        k.extra['fall'] = b
        return k
    return fn


# ---------------------------------------------------------------- Reiter, Zügel, Ketten
class Gespann:
    """Reiter auf einem Tier. sitz: Versatz des Reiters im Ruhebild, knochen: trägt den Sattel. anhang: [Haengt, …] an der Hand des Reiters.
    Haltung: Gemeinsam(tier, reiter); extra['ab'] der Reiterhaltung löst ihn 0..1 vom Sattel (Sturz), extra['ax','ay','az','adreh'] legen fest, wo er landet."""

    def __init__(s, tier, reiter, sitz, knochen='brust', anhang=(), hoehe=None):
        s.tier, s.reiter, s.sitz, s.knochen, s.anhang = tier, reiter, np.asarray(sitz, float), knochen, list(anhang)
        s.teile = tier.teile + reiter.teile + [T for a in s.anhang for T in a.teile]
        s.h = hoehe or reiter.h + sitz[2]

    def punkte(s, h, phase=0.):
        ht, hr = h.glied
        r = s.tier.punkte(ht, phase)
        R0, t0 = s.tier.R[s.knochen], s.tier.ts[s.knochen]
        t0 = R0 @ s.sitz + t0
        ab = hr.extra.get('ab', 0.)
        if ab:
            e = hr.extra
            ziel = v3(e.get('ax', 0), e.get('ay', 0), e.get('az', 0))
            Rz = rot('z', e.get('adreh', 0))
            U, _, V = np.linalg.svd(R0 * (1 - ab) + Rz * ab)
            R0 = U @ np.diag([1, 1, np.linalg.det(U @ V)]) @ V
            t0 = t0 * (1 - ab) + ziel * ab + v3(0, 0, e.get('bogen', 0.) * 4 * ab * (1 - ab))
            U_, u_ = s.reiter.stell(hr)   # am Ende trägt ihn der Boden, nicht der Sattel
            v = haut(s.reiter.koerper.v[::17], s.reiter.koerper.w[::17], U_, u_) @ R0.T + t0
            t0 = t0 - v3(0, 0, v[:, 2].min()) * ab ** 3
        s.rahmen = R0, t0
        r += [v @ R0.T + t0 for v in s.reiter.punkte(hr, phase)]
        for a in s.anhang:
            r += a.punkte(s.reiter, hr, phase, R0, t0)
        return [np.maximum(v, (-9, -9, 0)) for v in r]   # Mantel und Schweif schleifen auf dem Boden statt darunter


class Haengt:
    """Etwas, das von der Hand (oder dem Ende eines Stiels) in eine eigene Richtung schwingt: Flegelkugel, Bola, Kette.
    teile: [(Name, Netz, Stoff)] mit Aufhängung im Ursprung, hängend nach -z. ort: Aufhängepunkt im Rahmen des Griffs (z = Stiel).
    Richtung aus extra[name+'x'/'y'/'z'] im Rahmen des Reiters (Vorgabe: nach unten); extra[name+'weg'] = 1 lässt es verschwinden."""

    def __init__(s, name, teile, q='R', ort=(0, 0, 0)):
        s.name, s.q, s.ort, s.teile = name, q, np.asarray(ort, float), [F_Teil(n, z, st) for n, z, st in teile]

    def punkte(s, fig, h, phase, R0=np.eye(3), t0=np.zeros(3)):
        c, M = fig.griff(s.q)
        e, n = h.extra, s.name
        d = v3(e.get(n + 'x', 0.), e.get(n + 'y', 0.), e.get(n + 'z', -1.))
        A_ = ausrichten((0, 0, -1), d) @ rot('z', e.get(n + 'dreh', 0.))
        k = 1 - min(1., e.get(n + 'weg', 0.))
        return [((T.netz.v * k) @ A_.T + c + M @ s.ort) @ R0.T + t0 for T in s.teile]


class Wimpel(Haengt):
    """Tuch am Schaft: Die Kante folgt dem Stiel, die Bahn weht in die Richtung aus schwung(...), egal wie die Waffe gehalten wird.
    Netz: y = Ort entlang des Stiels, z = -Abstand vom Stiel, x = quer."""

    def punkte(s, fig, h, phase, R0=np.eye(3), t0=np.zeros(3)):
        c, M = fig.griff(s.q)
        e, n = h.extra, s.name
        W = ausrichten((0, 0, -1), v3(e.get(n + 'x', 0.), e.get(n + 'y', 0.), e.get(n + 'z', -1.)))
        r = []
        for T in s.teile:
            v = T.netz.v
            frei = v * (1, 0, 1)
            frei[:, 0] += .05 * np.sin(14 * v[:, 2] + TAU * phase) * np.minimum(1, -2.5 * v[:, 2])
            r.append((frei @ W.T + v[:, 1:2] * M[:, 2] + c + M @ s.ort) @ R0.T + t0)
        return r


def F_Teil(name, netz, stoff):
    from kit.figur import Teil
    return Teil(name, netz, stoff)


def schwung(h, name, richtung, **mehr):
    """Richtung eines Haengt in eine Haltung schreiben."""
    d = norm(np.asarray(richtung, float))
    h.extra.update({name + 'x': d[0], name + 'y': d[1], name + 'z': d[2], **{name + k: v for k, v in mehr.items()}})
    return h


def reitsitz(vor=58, seit=30, knie=72, innen=16, fuss=0, **k):
    """Grundhaltung im Sattel; Arme setzt die Figur."""
    h = Haltung()
    h.boden = False
    for q, g in (('L', 1), ('R', -1)):
        h.bein(q, vor=vor, seit=seit, knie=knie, ein=-12)
        h.dreh('uschenkel.' + q, 'y', g * innen)
        h.setz('fuss.' + q).dreh('fuss.' + q, 'x', -vor + knie + 14 + fuss).dreh('fuss.' + q, 'z', -g * 8)
    return h


def mit_reiter(tier_fn, reiter_fn):
    return lambda t: Gemeinsam(tier_fn(t), reiter_fn(t))


def liegend(seit=(46, 58), stiel=(.35, -1, 0), waffe=True):
    """Rücklings am Boden, Waffe flach neben der Hand."""
    h = Haltung().dreh('huefte', 'x', -86).rumpf(-6, dreh=8).kopf(-10, dreh=34)
    h.bein('L', vor=16, seit=16, knie=34).bein('R', vor=4, seit=10, knie=8).arm('L', vor=-6, seit=seit[0], beuge=30).arm('R', vor=0, seit=seit[1], beuge=14)
    if waffe:
        h.greif('R', (.72, .02, -.10), stiel, 'welt', (.2, 1, 0))
    return h.faust('L', .4, .3).faust('R', .8, .8)


def abwurf(h, ort, dreh=60, hub=.25, ende=None, wann=(.12, .72)):
    """Der Reiter stürzt aus dem Sattel und bleibt neben dem Tier liegen. ort: Landepunkt (x, y) seiner Hüfte."""
    ende = ende or liegend()
    wanken = Haltung(h).rumpf(-16, neig=10, dreh=14).kopf(-24, dreh=16)

    def fn(t):
        u = A.weg(np.clip((t - wann[0]) / (wann[1] - wann[0]), 0, 1))
        k = misch(h, wanken, A.weg(t / .3)) if t < .3 else misch(wanken, ende, A.weg(min(1, (t - .3) / .45)))
        k.boden = False
        k.extra.update(ab=u, ax=ort[0], ay=ort[1], az=0., adreh=dreh, bogen=hub)
        return k
    return fn


# ---------------------------------------------------------------- Fell und Rüstung für Menschenleiber
def strick(netz, hoehe, dicke=.013, ab=.004, n=72, rand=.035):
    """Strick, der straff um ein Netz liegt und dessen Gewichte übernimmt, damit er in jeder Haltung daran bleibt."""
    v = netz.v
    band = np.abs(v[:, 2] - hoehe) < rand
    v, w = v[band], netz.w[band]
    mitte = v.mean(0)
    winkel, weit = np.arctan2(v[:, 0] - mitte[0], v[:, 1] - mitte[1]), np.hypot(*(v - mitte)[:, :2].T)
    a = np.linspace(0, TAU, n, endpoint=False)
    nah = np.exp(-((winkel - a[:, None] + np.pi) % TAU - np.pi) ** 2 / .012)
    r = (nah * weit).sum(1) / nah.sum(1) + ab + dicke * .6
    ort = np.stack([mitte[0] + np.sin(a) * r, mitte[1] + np.cos(a) * r, np.full(n, hoehe) + .008 * np.sin(2 * a)], 1)
    aussen = np.stack([np.sin(a), np.cos(a), 0 * a], 1)
    b = np.linspace(0, TAU, 9, endpoint=False)
    dreh = b + 9 * a[:, None]   # zwei Litzen, umeinander gedreht
    dick = dicke * (.80 + .28 * np.abs(np.cos(dreh)))
    ring_ = gitter(ort[:, None] + dick[..., None] * (np.cos(b)[None, :, None] * aussen[:, None] + np.sin(b)[None, :, None] * v3(0, 0, 1)), True, True)
    ring_.w = np.repeat(nah @ w / nah.sum(1, keepdims=True), len(b), 0)
    return ring_


def kopflos(fig, stoff, fein=1, unter=.35):
    """Körper ohne Kopf (Tierkopf kommt darauf): ersetzt die Haut."""
    m = fig.g('kopf', 'kiefer') < unter
    t = fig.t_haut
    t.netz, t.stoff, t.fein = fig.koerper.teil(m), stoff, fein
    return t


def nur_sichtbar(fig, *knochen, grenze=.3):
    """Lässt von der Haut nur die Teile übrig, die nicht unter Kleidung liegen, und nimmt die Schuhsohlen weg (spart Punkte)."""
    fig.teile = [t for t in fig.teile if not t.name.startswith('sohle')]
    m = fig.g(*knochen) > grenze
    fig.t_haut.netz = fig.koerper.teil(m)


def zehenstand(fn, heben=56):
    """Macht aus Menschenbeinen Tierläufe: Ferse hoch, Last auf Ballen oder Huf. Umhüllt eine Bewegung fn(t) → Haltung."""
    def g(t):
        k = fn(t)
        for q in 'LR':
            k.dreh('fuss.' + q, 'x', heben).dreh('zeh.' + q, 'x', -heben + 6)
        return k
    return g


def spitzen(fig, knochen, anzahl):
    """Fingerkuppen oder Zehenspitzen: → [(Ort, Richtung), …] in Ruhelage."""
    q = knochen[-1]
    a, b = fig.G[knochen]
    d = richt(a, b)
    v = fig.koerper.v[fig.g(knochen) > .5]
    daumen = fig.G['daumB.' + q][1] - fig.G['hand.' + q][0] if knochen.startswith('fing') else v3(1 if q == 'L' else -1, 0, 0)
    quer = norm(daumen - d * (daumen @ d))
    t = (v - a) @ quer
    kanten = np.quantile(t, np.linspace(0, 1, anzahl + 1))
    r = []
    for x, y in zip(kanten, kanten[1:]):
        u = v[(t >= x) & (t <= y)]
        l = (u - a) @ d
        r.append((u[l > l.max() - .006 * fig.h].mean(0), d))
    return r


def krallen(fig, stoff, finger=.085, zehen=.06, dicke=.011):
    """Lange Krallen an Händen und Füßen eines Menschenleibs."""
    f = fig.h / 1.8
    for q in 'LR':
        innen = norm(fig.Q0['hand.' + q].T @ v3(-1 if q == 'L' else 1, 0, 0))
        N = sum((rohr([p - d * .012 * f, p + d * finger * .45 * f, p + d * finger * .85 * f + innen * finger * .35 * f], np.array([1., .8, .05]) * dicke * f, 7, 8) for p, d in spitzen(fig, 'fingC.' + q, 4)), LEER)
        fig.starr('krallen_' + q, N, 'fingC.' + q, stoff)
        N = sum((rohr([p - d * .012 * f, p + d * finger * .4 * f, p + d * finger * .7 * f + innen * finger * .25 * f], np.array([1., .8, .05]) * dicke * f, 7, 8) for p, d in spitzen(fig, 'daumB.' + q, 1)), LEER)
        fig.starr('daumkralle_' + q, N, 'daumB.' + q, stoff)
        if zehen:
            N = sum((rohr([p - d * .01 * f, p + d * zehen * .5 * f + v3(0, 0, .01 * f), p + d * zehen * f - v3(0, 0, .015 * f)], np.array([1., .8, .05]) * dicke * f, 7, 8) for p, d in spitzen(fig, 'zeh.' + q, 4)), LEER)
            fig.starr('zehkrallen_' + q, N, 'zeh.' + q, stoff)


def halswulst(fig, kopf_ort, r0, r1, stoff):
    """Verbindet den Menschenhals mit einem Tierschädel."""
    a = fig.G['hals'][0]
    P = kurve([a - v3(0, 0, .02), (a + np.asarray(kopf_ort)) / 2 + v3(0, .02, 0), kopf_ort], 10)
    n = rohr(P, [r0, (r0 + r1) / 2, r1], 18)
    t = np.repeat(glattstufe(.2, .9, np.linspace(0, 1, 10))[None], 18, 0).ravel()
    t = np.r_[t, 0, 1][:len(n.v)]
    n.w = fig.w_starr(len(n.v), 'hals')
    n.w[:, IX['hals']], n.w[:, IX['kopf']] = 1 - t, t
    fig.teil('halswulst', n, stoff)
    return n


def umfallen(fig, *schritte):
    """Tod eines Menschenleibs: schritte [(Zeit, Haltung), …]; der Körper wird stets vom tiefsten Punkt getragen, nicht nur von den Füßen."""
    n = fig.t_haut.netz
    v, w = n.v[::9], n.w[::9]
    lauf = A.folge(*schritte)

    def fn(t):
        k = lauf(t)
        k.boden = False
        R_, t_ = fig.stell(k)
        k.ort = k.ort - np.array([0, 0, haut(v, w, R_, t_)[:, 2].min() * 1.8 / fig.h])
        return k
    return fn
