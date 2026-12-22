"""Gemeinsames der Feldherren-Porträts: fein unterteilter Kopf mit Bildhauerei (Lider, Falten, Narben) und gemalter Haut, Augen mit Blick,
echte Haarkurven (Bart, Zopf, Pelz), fallendes Tuch, Kettengeflecht aus Ringen, geschmiedete Platten.
Alles entsteht in der fertigen Haltung: Ein Porträt bewegt sich nicht. Gerechnet wird es von feldherren.py."""

from scipy import sparse
from scipy.spatial import cKDTree

from figuren.teile_a import *

LEER = Netz(np.zeros((0, 3)), [])


# ---------------------------------------------------------------- Netze verfeinern
def catmull(v, f, runden=1):
    """Catmull-Clark. v darf weitere Spalten tragen (Gewichte …), f: Liste von Flächen oder Feld (M, 4). → (v, Feld aus Vierecken)"""
    for _ in range(runden):
        zahl = np.full(len(f), 4) if isinstance(f, np.ndarray) else np.array([len(q) for q in f])
        ecke = f.ravel() if isinstance(f, np.ndarray) else np.array([i for q in f for i in q], int)
        n, nf, ne = len(v), len(f), len(ecke)
        ab = np.r_[0, np.cumsum(zahl)[:-1]]
        fl, lauf = np.repeat(np.arange(nf), zahl), np.arange(ne)
        nach = np.where(lauf + 1 == np.repeat(ab + zahl, zahl), np.repeat(ab, zahl), lauf + 1)
        vor = np.empty(ne, int)
        vor[nach] = lauf
        e = np.sort(np.stack([ecke, ecke[nach]], 1), 1)
        _, erste, ix, mal = np.unique(e[:, 0] * n + e[:, 1], return_index=True, return_inverse=True, return_counts=True)
        E, m, ix, eins = e[erste], len(erste), ix.ravel(), np.ones(ne)
        teilt = lambda M: sparse.diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M
        flaeche = teilt(sparse.csr_matrix((eins, (fl, ecke)), (nf, n))) @ v
        mitte = v[E].mean(1)
        rand = mal == 1
        kante = np.where(rand[:, None], mitte, 0.5 * mitte + 0.5 * (teilt(sparse.csr_matrix((eins, (ix, fl)), (m, nf))) @ flaeche))
        an_f = sparse.csr_matrix((eins, (ecke, fl)), (n, nf))
        an_k = sparse.csr_matrix((np.ones(2 * m), (E.ravel(), np.repeat(np.arange(m), 2))), (n, m))
        grad = np.maximum(np.asarray(an_k.sum(1)).ravel(), 1)[:, None]
        innen = (teilt(an_f) @ flaeche + 2 * (teilt(an_k) @ mitte) + (grad - 3) * v) / grad
        am = an_k @ sparse.diags(rand.astype(float))
        am_rand = np.asarray(am.sum(1)).ravel() > 0
        punkt = np.where(am_rand[:, None], 0.5 * v + 0.25 * (am @ mitte), innen)
        f = np.stack([ecke, n + ix, n + m + fl, n + ix[vor]], 1)
        v = np.vstack([punkt, kante, flaeche])
    return v, f


def feld(n):
    """Flächenliste eines reinen Vierecksnetzes als Feld (M, 4)."""
    return np.array(n.f, int).reshape(-1, 4)


def feiner(n, runden=1):
    """Netz mit Gewichten unterteilen."""
    v, F = catmull(n.v if n.w is None else np.hstack([n.v, n.w]), n.f, runden)
    return Netz(v[:, :3], F, None if n.w is None else v[:, 3:])


def punktnormalen(v, F):
    q = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]])
    n = np.zeros_like(v)
    for i in range(3):
        n[:, i] = np.bincount(F.ravel(), np.repeat(q[:, i], 4), len(v))
    return norm(n)


# ---------------------------------------------------------------- Das fertige Modell
class Ding:
    """Ein Teil des Bildes in Weltlage. ruhe: Lage fürs Stoffmuster, farbe: gemalte Farbe je Punkt (sRGB), je/radius: Haarkurven."""

    def __init__(s, name, v, f, stoff, ruhe=None, farbe=None, glatt=True, kante=40, fein=0, je=0, radius=None):
        s.name, s.v, s.f, s.stoff, s.ruhe, s.farbe = name, v, f, stoff, v if ruhe is None else ruhe, farbe
        s.glatt, s.kante, s.fein, s.je, s.radius = glatt, kante, fein, je, radius


class Bueste:
    """Mensch in einer Haltung, zerlegt in Rumpf und fein unterteilten Kopf. Reihenfolge: Bueste(...) → kopf formen und malen → posieren() →
    kleiden, Haare wachsen lassen. dinge: alles, was gerendert wird."""

    def __init__(s, art, haltung, masse=None, hoehe=1.8, kopf_fein=2, ausschnitt=0.075):
        s.fig, s.haltung, s.dinge = Mensch(art, hoehe, masse), haltung, []
        s.f, s.nach = hoehe / 1.8, None
        s.R, s.t = s.fig.stell(haltung)
        k1 = feiner(s.fig.koerper, 1)
        k1 = k1.teil(k1.v[:, 2] > 0.42 * hoehe)
        F, grenze = feld(k1), s.fig.G['hals'][0][2] - ausschnitt * s.f
        oben = (k1.w[:, [IX[n] for n in ('kopf', 'kiefer', 'hals', 'brust', 'schluessel.L', 'schluessel.R')]].sum(1) > 0.5) & (k1.v[:, 2] > grenze)
        im_kopf = oben[F].all(1)
        s.leib = _flaechen(k1, F[~im_kopf])
        s.kopf = Kopf(s, feiner(_flaechen(k1, F[im_kopf]), kopf_fein))

    def lage(s, v, w):
        """Punkte der Ruhelage in die Haltung bringen. nach(v, w, p) → p darf sie danach noch verformen (schief verheilter Arm)."""
        p = haut(v, w, s.R, s.t)
        return s.nach(v, w, p) if s.nach else p

    def dazu(s, name, netz, stoff, **kw):
        """Netz in Weltlage aufnehmen."""
        d = Ding(name, netz.v, netz.f, stoff, **kw)
        s.dinge.append(d)
        return d

    def vom_koerper(s, name, netz, stoff, **kw):
        """Netz in Ruhelage mit Gewichten (fig.huelle, fig.rock …) in die Haltung bringen und aufnehmen."""
        d = Ding(name, s.lage(netz.v, netz.w), netz.f, stoff, ruhe=netz.v, **kw)
        s.dinge.append(d)
        return d

    def von_figur(s, ab=0):
        """Alles, was inzwischen an der Kit-Figur hängt (hemd, schulterplatte, gib …), übernehmen."""
        for T in s.fig.teile[ab:]:
            s.dinge.append(Ding(T.name, s.lage(T.netz.v, T.netz.w), T.netz.f, T.stoff, ruhe=T.netz.v, glatt=T.glatt, kante=T.kante, fein=T.fein))
        s.fig.teile = s.fig.teile[:ab]

    def hindernis(s, namen=()):
        """Punkte und Normalen, an denen Haar und Tuch aufliegen: Kopf, Leib und die genannten Teile."""
        V, N = [], []
        V += [s.kopf.p, s.leib_p]
        N += [s.kopf.n, Netz(s.leib_p, s.leib.f).normalen()]
        for d in s.dinge:
            if d.name in namen:
                V.append(d.v)
                N.append(Netz(d.v, d.f).normalen())
        return Hindernis(np.vstack(V), np.vstack(N))

    def posieren(s, stoff, leibstoff=None, leibfarbe=None):
        """Kopf, Augen und Leib in die Haltung bringen. leibfarbe: Farbe der übrigen Haut (Hände)."""
        k = s.kopf
        k.abschliessen()
        s.leib_p = s.lage(s.leib.v, s.leib.w)
        s.dinge.append(Ding('kopf', k.p, k.F, stoff, ruhe=k.v, farbe=k.farbe, kante=0))
        for g, seite in ((1, 'l'), (-1, 'r')):
            if k.blickstoff.get(g):
                e = k.augen[g]
                s.dinge.append(Ding('auge_' + seite, s.lage(e.v, e.w), e.f, k.blickstoff[g], ruhe=e.v, kante=0, fein=1))
        if leibstoff is not None:
            fa = leibfarbe(s.leib.v) if callable(leibfarbe) else np.tile(srgb(leibfarbe), (len(s.leib.v), 1))
            s.dinge.append(Ding('leib', s.leib_p, s.leib.f, leibstoff, ruhe=s.leib.v, farbe=fa, kante=0, fein=1))
        return s


def _flaechen(n, F):
    """Teilnetz aus den Flächen F."""
    ix, neu = np.unique(F, return_inverse=True)
    return Netz(n.v[ix], neu.reshape(F.shape), n.w[ix])


def srgb(h):
    return np.array([int(h.lstrip('#')[i : i + 2], 16) / 255 for i in (0, 2, 4)])


# ---------------------------------------------------------------- Kopf: formen und malen
class Kopf:
    """Der Kopf in Ruhelage. q: halbe Kopfmaße um die Kopfmitte, vorn −y. Wahre Stellen: Braue (±.45, −.95, .25), Auge (±.46, −.79, .06),
    Nasenwurzel (0, −.98, .06), Nasenspitze (0, −1.22, −.24), Nasenflügel (±.2, −1, −.3), Mund (±.4, −1.05, −.54), Kinn (0, −1.03, −.82),
    Jochbein (±.7, −.7, −.1), Kieferwinkel (±.85, −.1, −.6), Ohr (±1.1, .05, −.1), Haaransatz z .65."""

    def __init__(s, b, n):
        s.b, s.v, s.w, s.F = b, n.v, n.w, feld(n)
        s.m, s.h = kopfmass(b.fig)
        s.tief = np.zeros(len(s.v))
        s.farbe = np.tile(srgb('#b98a6a'), (len(s.v), 1))
        s.blickstoff = {}
        e = b.fig.augen
        s.augen = {g: _haelfte(e, g) for g in (1, -1)}
        s.augmitte = {g: (n_.v.min(0) + n_.v.max(0)) / 2 for g, n_ in s.augen.items()}
        s.augr = np.ptp(s.augen[1].v, axis=0).max() / 2

    @property
    def q(s):
        return (s.v - s.m) / s.h

    # -------- Formen
    def zug(s, ort, radien, weg, spiegel=True):
        """Zieht eine weiche Umgebung (halbe Kopfmaße)."""
        for g in (1, -1) if ort[0] and spiegel else (1,):
            d = (s.q - np.array(ort) * (g, 1, 1)) / np.array(radien)
            s.v = s.v + np.exp(-2.2 * (d * d).sum(1))[:, None] * np.array(weg) * (g, 1, 1) * s.h
        return s

    def breiter(s, z, k):
        """Breite je Höhe: z Stützstellen, k Faktoren."""
        s.v[:, 0] *= np.interp(s.q[:, 2], z, k)
        return s

    def lider(s, oben=0.3, unten=0.1, seite=(1, -1), aussen=0.0):
        """Lider schließen (0 … 1 zu). Sie gleiten dabei über den Augapfel. aussen: äußerer Winkel sinkt."""
        for g in seite:
            d = s.v - s.augmitte[g]
            r = np.linalg.norm(d, axis=1)
            hoch = np.degrees(np.arctan2(d[:, 2], -d[:, 1]))
            nah = glattstufe(1.9, 1.15, r / s.augr) * (d[:, 1] < 0)
            quer = np.clip(np.abs(d[:, 0]) / s.augr, 0, 1.4)
            zu = -34 * oben * glattstufe(88, 34, hoch) * (hoch > 3) * np.clip(1 - 0.45 * quer**2, 0, 1)
            zu = zu + 30 * unten * glattstufe(-85, -34, hoch) * (hoch < -1) * np.clip(1 - 0.45 * quer**2, 0, 1)
            w = np.radians(zu * nah)
            y, z = d[:, 1].copy(), d[:, 2].copy()
            d[:, 1], d[:, 2] = y * np.cos(w) + z * np.sin(w), z * np.cos(w) - y * np.sin(w)
            d[:, 2] -= aussen * s.augr * nah * np.clip(d[:, 0] * g / s.augr, 0, 1.2)
            s.v = s.augmitte[g] + d
        return s

    def lippen(s, zu=1.0, schmal=0.0):
        """Mund schließen (das Grundgesicht hat einen offenen Spalt); schmal: zieht das Lippenrot ein."""
        x, y, z = s.q.T
        wo = np.exp(-((x / 0.46) ** 4)) * (y < -0.6)
        d = z + 0.5545
        s.v[:, 2] -= np.sign(d) * np.exp(-((d / 0.055) ** 2)) * wo * 0.0095 * zu * s.h[2]
        s.v[:, 2] -= d * np.exp(-((d / 0.12) ** 2)) * wo * 0.55 * schmal * s.h[2]
        s.v[:, 1] += np.exp(-((d / 0.085) ** 2)) * wo * 0.06 * schmal * s.h[1]
        return s

    def linie(s, punkte, n=60):
        """Kurve durch (x, z) in halben Kopfmaßen auf die Vorderseite des Gesichts legen → Punkte in Metern."""
        P = kurve(np.asarray(punkte, float), n)
        q = s.q
        vorn_ = np.where(q[:, 1] < 0.35)[0]
        baum = cKDTree(q[vorn_][:, [0, 2]])
        d, i = baum.query(P, 12)
        y = np.array([q[vorn_[j], 1].min() for j in i])
        y = np.convolve(np.r_[y[:2][::-1], y, y[-2:][::-1]], np.ones(5) / 5, 'valid')
        return np.stack([P[:, 0], y, P[:, 1]], 1) * s.h + s.m

    def abstand(s, punkte, n=60):
        """→ (Abstand jedes Punkts zur Linie in m, Lage 0..1 entlang der Linie, Seite: + oberhalb/außen)."""
        P = s.linie(punkte, n)
        d, i = cKDTree(P).query(s.v)
        T = norm(np.gradient(P, axis=0))
        quer = np.cross(T[i], np.array([0, -1.0, 0]))
        return d, i / (n - 1), ((s.v - P[i]) * quer).sum(1)

    def falte(s, punkte, tief=1.2, breit=2.0, wulst=0.5, spiegel=True, spitz=0.3, seite=0):
        """Furche entlang einer Linie aus (x, z): tief und breit in Millimetern, wulst: Aufwerfung daneben – beidseits (seite 0),
        nur rechts (1) oder links (-1) der Laufrichtung, vom Betrachter aus gesehen."""
        N, b = punktnormalen(s.v, s.F), breit * 0.001 * s.b.f
        ges, weg = np.zeros(len(s.v)), np.zeros(len(s.v))
        for g in (1, -1) if spiegel else (1,):
            d, t, quer = s.abstand([(x * g, z) for x, z in punkte])
            ende = glattstufe(0, spitz, t) * glattstufe(1, 1 - spitz, t)
            rinne = np.exp(-((d / b) ** 2)) * ende
            huegel = np.exp(-(((d - 2.4 * b) / (1.5 * b)) ** 2)) * ende
            if seite:
                huegel = huegel * glattstufe(-0.4 * b, 0.8 * b, quer * g * seite)
            ges += rinne * tief
            weg += (wulst * huegel - rinne) * tief
        s.v = s.v + N * (weg * 0.001 * s.b.f)[:, None]
        s.tief += ges
        return s

    def beulen(s, staerke=0.6, skala=9.0, saat=0, wo=1.0):
        """Unebenheit in Millimetern: nichts an einem gelebten Gesicht ist glatt."""
        s.v = s.v + punktnormalen(s.v, s.F) * (fraktal(s.q, skala, 3, saat) * staerke * 0.001 * s.b.f * wo)[:, None]
        return s

    def runzeln(s, wo, staerke=0.5, dichte=(5, 5, 26), saat=3):
        """Feine, quer verlaufende Runzeln, wo(q) → 0..1."""
        r = np.abs(fraktal(s.q * np.array(dichte), 1.0, 3, saat))
        r = glattstufe(0.16, 0, r) * wo(s.q)
        s.v = s.v - punktnormalen(s.v, s.F) * (r * staerke * 0.001 * s.b.f)[:, None]
        s.tief += r * staerke
        return s

    # -------- Malen
    def fleck(s, ort, radien, spiegel=True):
        """Weiche Maske um einen Ort."""
        r = 0
        for g in (1, -1) if ort[0] and spiegel else (1,):
            d = (s.q - np.array(ort) * (g, 1, 1)) / np.array(radien)
            r = np.maximum(r, np.exp(-1.6 * (d * d).sum(1)))
        return r

    def strich(s, punkte, breit, spiegel=False, rauh=0.0, saat=0):
        """Maske entlang einer Linie, breit in Millimetern (Zahl oder Liste je Stützstelle), rauh: ausgefranst wie mit dem Finger gemalt."""
        r = 0
        for g in (1, -1) if spiegel else (1,):
            d, t, _ = s.abstand([(x * g, z) for x, z in punkte])
            b = np.interp(t, np.linspace(0, 1, np.size(breit)), np.atleast_1d(breit)) * 0.001 * s.b.f / 2
            b = b * (1 + rauh * fraktal(s.q, 14, 3, saat))
            r = np.maximum(r, glattstufe(1.25, 0.75, d / np.maximum(b, 1e-5)))
        return r

    def malen(s, maske, farbe, deckung=1.0):
        a = np.clip(np.broadcast_to(maske, len(s.v)) * deckung, 0, 1)[:, None]
        s.farbe = s.farbe * (1 - a) + srgb(farbe) * a
        return s

    def grundton(s, haut_='#b98a6a', rot='#9a5442', gelb='#b89868', schatten='#5a3e34', lippe='#8a4e42', roete=0.55, ringe=0.4, stoppeln=0.0):
        """Lebendige Haut: Nase, Wangen, Ohren durchblutet, Stirn gelblich, um die Augen dunkler, Lippen; stoppeln: bläulicher Bartschatten."""
        q, F = s.q, s.fleck
        s.farbe[:] = srgb(haut_)
        s.malen(glattstufe(0.35, 0.8, q[:, 2]), gelb, 0.35)
        for ort, r, k in (
            ((0, -1.2, -0.24), (0.26, 0.35, 0.20), 1.0),
            ((0.55, -0.8, -0.18), (0.30, 0.4, 0.22), 0.8),
            ((1.12, 0.05, -0.1), (0.25, 0.4, 0.4), 0.9),
            ((0, -1.05, -0.86), (0.3, 0.4, 0.14), 0.5),
        ):
            s.malen(F(ort, r), rot, roete * k)
        s.malen(glattstufe(0.1, 0.5, fraktal(q, 3.1, 4, 5)), rot, roete * 0.45)
        s.malen(glattstufe(0.15, 0.5, fraktal(q, 7.0, 4, 8)), schatten, 0.16)
        s.malen(np.maximum(F((0.46, -0.85, -0.04), (0.27, 0.3, 0.13)), F((0.40, -0.9, 0.13), (0.28, 0.3, 0.10))), schatten, ringe)
        if stoppeln:
            wo = glattstufe(-0.24, -0.46, q[:, 2]) * glattstufe(0.15, -0.1, q[:, 1]) * glattstufe(-1.25, -0.95, q[:, 2])
            s.malen(np.maximum(wo * 0.9, F((0.0, -1.1, -0.42), (0.38, 0.3, 0.09))), '#4a4644', stoppeln)
        o, u = (
            s.strich([(-0.40, -0.555), (-0.12, -0.47), (0, -0.50), (0.12, -0.47), (0.40, -0.555)], 5.5),
            s.strich([(-0.36, -0.565), (0, -0.62), (0.36, -0.565)], 8.0),
        )
        s.malen(np.maximum(o, u), lippe, 0.72)
        return s

    def furchen_dunkeln(s, farbe='#3a221a', k=0.5):
        """Schmutz und Schatten in allem, was falte() und runzeln() eingegraben haben."""
        return s.malen(np.clip(s.tief, 0, 1.6) / 1.6, farbe, k)

    # -------- Augen
    def blick(s, iris='#5a6a70', weiss='#b9ab98', nach=(0, 0), rot=0.35, seiten=(1, -1), pupille=0.40, **kw):
        """Blickrichtung in Grad (links +, hoch +), für beide Augen."""
        a, b = np.radians(nach)
        d = v3(np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b))
        for g in seiten:
            s.blickstoff[g] = augapfel(tuple(s.augmitte[g]), tuple(d), iris, weiss, rot, pupille, **kw)
        return s

    def abschliessen(s):
        s.p = s.b.lage(s.v, s.w)
        s.n = punktnormalen(s.p, s.F)
        k = IX['kopf']
        s.R, s.t = s.b.R[k], s.b.t[k]
        s.q0 = s.q
        return s

    def ort(s, x, y, z):
        """Ort in halben Kopfmaßen → Weltlage (mit dem Kopf bewegt)."""
        return s.R @ (np.array([x, y, z], float) * s.h + s.m) + s.t

    def richtung(s, d):
        return np.asarray(d, float) @ s.R.T

    def aufsetzen(s, netz):
        """Netz in halben Kopfmaßen (Einheitskopf wie bei kit helm) → Weltlage."""
        n = netz.kopie()
        n.v = (n.v * s.h + s.m) @ s.R.T + s.t
        return n


def _haelfte(n, g):
    return n.teil(n.v[:, 0] * g > 0)


# ---------------------------------------------------------------- Haare
class Hindernis:
    """Punktwolke mit Normalen: hält Haar und Tuch draußen."""

    def __init__(s, v, n):
        s.v, s.n, s.baum = v, n, cKDTree(v)

    def hinaus(s, p, abstand=0.001, weit=0.05):
        d, i = s.baum.query(p)
        tief = ((p - s.v[i]) * s.n[i]).sum(1)
        return np.where((d < weit) & (tief < abstand), abstand - tief, 0)[:, None] * s.n[i]


def saat_auf(v, F, dichte, n, rg):
    """n zufällige Orte auf einem Vierecksnetz, gewichtet mit Fläche × dichte je Punkt → (Ecken, Anteile)."""
    a = np.linalg.norm(np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]]), axis=1) * dichte[F].mean(1)
    i = rg.choice(len(F), n, p=a / a.sum())
    x, y = rg.uniform(size=(2, n))
    return F[i], np.stack([(1 - x) * (1 - y), x * (1 - y), x * y, (1 - x) * y], 1)


def wachsen(wurzel, richtung, laenge, schritte=10, schwer=0.5, krause=0.10, wellen=1.2, bueschel=0, zu=0.7, hindernis=None, luft=0.0015, saat=0):
    """Haare ab wurzel (N, 3) in Anfangsrichtung (N, 3) wachsen lassen → (N, schritte, 3). schwer: wie stark sie nach unten sinken,
    krause: Unruhe (Anteil der Länge), bueschel: Zahl der Büschel, zu denen die Spitzen zusammenlaufen (zu 0..1)."""
    rg = np.random.default_rng(saat)
    N = len(wurzel)
    L = np.broadcast_to(np.asarray(laenge, float), N) * rg.uniform(0.82, 1.12, N)
    d, p, P = norm(richtung), wurzel.copy(), [wurzel]
    st = (L / (schritte - 1))[:, None]
    for i in range(1, schritte):
        d = norm(d + np.array([0, 0, -1.0]) * schwer * 1.6 / schritte * (0.4 + i / schritte))
        q = p + d * st
        if hindernis is not None:
            q = q + hindernis.hinaus(q, luft)
            d = norm(d * 0.35 + norm(q - p) * 0.65)
        p = q
        P.append(p)
    P = np.stack(P, 1)
    t = np.linspace(0, 1, schritte)
    if bueschel:
        z = rg.choice(N, bueschel, replace=False)
        _, j = cKDTree(wurzel[z]).query(wurzel)
        ziel = P[z[j]] + (wurzel - wurzel[z[j]])[:, None] * (0.75 * (1 - t) + 0.16)[None, :, None]
        a = (zu * t**0.8)[None, :, None]
        P = P * (1 - a) + ziel * a
    if krause:
        ph = rg.uniform(0, TAU, (N, 1, 3))
        fr = rg.uniform(0.6, 1.5, (N, 1, 1)) * wellen * TAU
        P = P + np.sin(fr * t[None, :, None] + ph) * (t**0.8)[None, :, None] * krause * L[:, None, None] * 0.35
        P = P + rg.normal(size=(N, 1, 3)) * (t**1.4)[None, :, None] * krause * L[:, None, None] * 0.30
    return P


def haar_ding(b, name, P, stoff, dick=0.00035, spitz=0.25):
    """Haare (N, k, 3) als Kurven aufnehmen; dick: Halbmesser an der Wurzel in m."""
    N, k = P.shape[:2]
    r = np.tile(np.interp(np.linspace(0, 1, k), [0, 0.55, 1], [1, 0.85, spitz]) * dick * b.f, N)
    s = Ding(name, P.reshape(-1, 3), None, stoff, je=k, radius=r)
    b.dinge.append(s)
    return s


def kopfhaar(b, name, stoff, n, dichte, laenge, richtung, stehen=0.35, dick=0.00035, saat=0, hindernis=None, **kw):
    """Haar auf dem Kopf. dichte(q), laenge(q) oder Zahl (m), richtung(q) → Vektoren im Kopfrahmen (x links, y hinten, z oben)."""
    k, rg = b.kopf, np.random.default_rng(saat)
    d = np.clip(dichte(k.q0), 0, 1)
    F, a = saat_auf(k.p, k.F, d, n, rg)
    ort = lambda x: (x[F] * a[..., None]).sum(1)
    q, p, nn = ort(k.q0), ort(k.p), norm(ort(k.n))
    r = richtung(q) if callable(richtung) else np.tile(richtung, (n, 1))
    r = norm(norm(k.richtung(r)) + nn * stehen)
    L = laenge(q) if callable(laenge) else laenge
    P = wachsen(p, r, np.asarray(L) * b.f, hindernis=hindernis, saat=saat, **kw)
    return haar_ding(b, name, P, stoff, dick)


def pelz_auf(b, name, v, f, stoff, n, laenge, richtung, stehen=0.5, dick=0.0005, wo=None, saat=0, schritte=6, **kw):
    """Fell auf einem beliebigen Vierecksnetz in Weltlage. richtung: Vektor oder fn(p) → Vektoren; wo: Dichte je Punkt."""
    rg, F = np.random.default_rng(saat), np.asarray(f)
    nn = punktnormalen(v, F)
    F_, a = saat_auf(v, F, np.ones(len(v)) if wo is None else wo, n, rg)
    p, m = (v[F_] * a[..., None]).sum(1), norm((nn[F_] * a[..., None]).sum(1))
    r = richtung(p) if callable(richtung) else np.tile(richtung, (n, 1))
    P = wachsen(p, norm(norm(r) + m * stehen + rg.normal(size=(n, 3)) * 0.15), laenge * b.f, schritte, saat=saat, **kw)
    return haar_ding(b, name, P, stoff, dick)


def flechtzopf(b, name, punkte, stoff, r=0.012, windungen=6, n=1500, k=60, spitz=0.55, dick=0.0004, saat=0, lose=0.05, quaste=0.03):
    """Dreisträhniger Zopf aus einzelnen Haaren entlang einer Kurve (Weltlage), mit abstehenden Härchen und offener Quaste."""
    rg = np.random.default_rng(saat)
    r = r * b.f
    P, t = kurve(punkte, k), np.linspace(0, 1, k)
    T = norm(np.gradient(P, axis=0))
    u = norm(np.cross(T, v3(0.15, 1, 0.1)))
    w = np.cross(T, u)
    strang = rg.integers(0, 3, n)
    a, c = rg.uniform(0, TAU, n), np.sqrt(rg.uniform(0, 1, n))
    ph = t[None] * TAU * windungen + strang[:, None] * TAU / 3
    dicke = r * (1 - (1 - spitz) * t**1.5)[None]
    x = np.sin(ph) * dicke * 0.95 + np.cos(a)[:, None] * c[:, None] * dicke * 0.62
    y = np.sin(2 * ph) * dicke * 0.55 + np.sin(a)[:, None] * c[:, None] * dicke * 0.55
    ende = glattstufe(1 - quaste / max(1e-6, np.linalg.norm(np.diff(P, axis=0), axis=1).sum()), 1, t)[None]
    x, y = x * (1 + 1.2 * ende * np.cos(a)[:, None] * c[:, None]), y * (1 + 1.2 * ende)
    H = P[None] + u[None] * x[..., None] + w[None] * y[..., None]
    wild = (rg.uniform(size=n) < lose)[:, None, None]
    H = H + wild * np.cumsum(rg.normal(size=(n, k, 3)), 1) * 0.0006
    return haar_ding(b, name, H, stoff, dick, 0.7)


# -------- Haarbereiche: fn(q) → Dichte 0..1
def bartwuchs(q, wange=0.0, hals=-1.05):
    """Vollbart: Kiefer, Kinn und Hals; Lippen bleiben frei. wange: wie weit er auf die Wangen steigt."""
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    grenze = np.interp(x, [0, 0.30, 0.46, 0.62, 0.85, 1.02], [-0.69, -0.68, -0.50, -0.36, -0.22, 0.02]) + wange
    return glattstufe(0.03, -0.05, z - grenze) * glattstufe(0.22, 0.08, y) * glattstufe(hals - 0.06, hals + 0.06, z) * ((y < -0.35) | (z > -0.95))


def schnauzbart(q):
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    unten = np.interp(x, [0, 0.25, 0.5], [-0.475, -0.485, -0.56])
    return glattstufe(-0.31, -0.35, z) * (z > unten) * glattstufe(0.52, 0.44, x) * (y < -0.75)


def brauenwuchs(q, z0=0.25):
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    linie = np.interp(x, [0.10, 0.22, 0.50, 0.72, 0.88], [-0.05, -0.02, 0.04, 0.0, -0.10]) + z0
    return (
        np.exp(-(((z - linie) / np.interp(x, [0.1, 0.3, 0.85], [0.055, 0.055, 0.025])) ** 2))
        * (x > 0.09)
        * (x < 0.88)
        * (y < -0.45)
        * glattstufe(0.88, 0.6, x)
    )


def haupthaar(q, ansatz=0.64, ecken=0.20, nacken=-0.55):
    """Kopfhaar. ansatz: Höhe des Haaransatzes in der Mitte, ecken: Geheimratsecken."""
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    stirn = ansatz + ecken * np.exp(-(((x - 0.55) / 0.22) ** 2)) - 0.9 * glattstufe(0.72, 0.98, x)
    vorn_ = glattstufe(-0.03, 0.05, z - stirn) * glattstufe(-0.95, -0.6, y + 0.4 * (z > 0.5))
    hinten = (y > -0.22) & (z > nacken)
    frei = (x > 0.86) & (z < 0.16) & (y > -0.24) & (y < 0.32)
    return np.where(y < -0.22, vorn_, hinten * 1.0) * ~frei


def brauen(b, stoff, n=700, laenge=0.011, z0=0.25, saat=5, wild=0.25, dick=0.00028):
    return kopfhaar(
        b,
        'brauen',
        stoff,
        n,
        lambda q: brauenwuchs(q, z0),
        laenge,
        lambda q: np.stack([np.sign(q[:, 0]) * 1.0, q[:, 0] * 0 - 0.15, 0.35 - np.abs(q[:, 0]) * 0.7], 1),
        stehen=0.45,
        dick=dick,
        saat=saat,
        schritte=6,
        schwer=0.2,
        krause=wild,
    )


# ---------------------------------------------------------------- Tuch
def tuchfall(P, fest=None, hindernis=None, schritte=140, runden=10, abstand=0.004, schwer=0.0011, biegung=0.12, halt=0.55):
    """Lässt ein Tuch (nu, nv, 3) fallen, bis es liegt (Lagen und Abstände, Punkt für Punkt gelöst). fest: Punkte, die bleiben.
    Die Maße des Stoffs gibt das Anfangsgitter vor. halt: Reibung auf dem Hindernis."""
    x = P.astype(float).copy()
    alt = x.copy()
    fest = np.zeros(x.shape[:2], bool) if fest is None else fest
    frei = (~fest).astype(float)[..., None]
    paare = []
    for du, dv, k in ((1, 0, 1.0), (0, 1, 1.0), (1, 1, 0.5), (1, -1, 0.5), (2, 0, biegung), (0, 2, biegung)):
        a = (slice(0, -du or None), slice(max(0, -dv), -dv if dv > 0 else None))
        c = (slice(du, None), slice(max(0, dv), dv if dv < 0 else None))
        L = np.linalg.norm(P[a] - P[c], axis=-1, keepdims=True)
        achse = 0 if du else 1
        lauf = np.arange(L.shape[achse]).reshape((-1, 1, 1) if achse == 0 else (1, -1, 1)) // max(du, dv if dv > 0 else 0, 1)
        for teil in (0, 1):
            paare.append((a, c, L, k * (lauf % 2 == teil)))
    for i in range(schritte):
        v = (x - alt) * 0.965
        alt = x.copy()
        x = x + (v + np.array([0, 0, -schwer])) * frei
        for _ in range(runden):
            for a, c, L, k in paare:
                d = x[c] - x[a]
                l = np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)
                wa, wc = frei[a], frei[c]
                z = d * ((l - L) / l * k / np.maximum(wa + wc, 1))
                x[a] += z * wa
                x[c] -= z * wc
        if hindernis is not None:
            h = hindernis.hinaus(x.reshape(-1, 3), abstand, 0.09).reshape(x.shape)
            liegt = (np.abs(h).sum(-1, keepdims=True) > 0) * halt
            x = x + h * frei
            alt = alt + (x - alt) * liegt * frei
    return x


def bahn(x, dicke=0.0025, fein=1, saum=0.0):
    """Gelegtes Tuch (nu, nv, 3) → Netz mit Dicke. saum: verdickter Rand."""
    n = gitter(x)
    v, F = catmull(n.v, n.f, fein)
    r = Netz(v, F).verdickt(dicke)
    if saum:
        rand = np.concatenate([x[:, 0], x[-1], x[::-1, -1], x[0, ::-1]])
        r = r + rohr(rand, saum, 6)
    return r


# ---------------------------------------------------------------- Kettengeflecht
def geflecht(v, f, wo, gross=0.0085, draht=0.0011, steil=0.9, saat=0, seg=11):
    """Echte Ringe auf einer Hülle (Weltlage), reihenweise abwechselnd geneigt. Die Reihen laufen um den Hals, an Armen und Rumpf waagerecht.
    wo(p) → Maske, steil: wie stark die Reihen auf den Schultern zum Hals steigen."""
    rg = np.random.default_rng(saat)
    for _ in range(3):
        F = np.asarray(f)
        if np.median(np.linalg.norm(v[F[:, 0]] - v[F[:, 2]], axis=1)) < gross * 0.7:
            break
        v, f = catmull(v, f, 1)
    F = np.asarray(f)
    c, a = v[F].mean(1), norm(punktnormalen(v, F)[F].mean(1))
    m = wo(c)
    c, a = c[m], a[m]
    hoehe = c[:, 2] - steil * np.hypot(c[:, 0], c[:, 1])
    reihe = np.floor(hoehe / (gross * 0.62)).astype(int)
    winkel, wahl = np.arctan2(c[:, 0], -c[:, 1]), []
    for r in np.unique(reihe):
        ix = np.where(reihe == r)[0]
        ix, da = ix[np.argsort(winkel[ix])], np.zeros((0, 3))
        for i in ix:
            if not len(da) or ((da[-60:] - c[i]) ** 2).sum(1).min() > (gross * 0.94) ** 2:
                da = np.vstack([da, c[i]])
                wahl.append(i)
    P, A, reihe = c[wahl], a[wahl], reihe[wahl] % 2
    hoch = norm(np.array([0, 0, 1.0]) - A * A[:, 2:3])
    quer = np.cross(hoch, A)
    kipp = np.where(reihe, 0.42, -0.42)[:, None] + rg.normal(size=(len(P), 1)) * 0.06
    ax1, ax2 = norm(quer + A * kipp), norm(hoch + rg.normal(size=(len(P), 3)) * 0.04)
    s, t = np.linspace(0, TAU, seg, endpoint=False), np.linspace(0, TAU, 5, endpoint=False)
    kreis = np.cos(s)[None, :, None] * ax1[:, None] + np.sin(s)[None, :, None] * ax2[:, None]
    achse = np.cross(ax1, ax2)[:, None]
    V = (
        P[:, None, None]
        + kreis[:, :, None] * (gross * 0.60 + draht * np.cos(t))[None, None, :, None]
        + achse[:, :, None] * (draht * np.sin(t))[None, None, :, None]
    )
    i, k = np.meshgrid(np.arange(seg), np.arange(5), indexing='ij')
    vier = np.stack([i * 5 + k, (i + 1) % seg * 5 + k, (i + 1) % seg * 5 + (k + 1) % 5, i * 5 + (k + 1) % 5], -1).reshape(-1, 4)
    return Netz(V.reshape(-1, 3), (vier[None] + np.arange(len(P))[:, None, None] * seg * 5).reshape(-1, 4))


# ---------------------------------------------------------------- Rüstung und Kleidung
def dellen(v, n, zahl=14, tief=0.004, weit=0.022, saat=0):
    """Schlagspuren im Blech: v und Normalen n → v."""
    rg = np.random.default_rng(saat)
    for i in rg.choice(len(v), zahl):
        d = np.linalg.norm(v - v[i], axis=1) / (weit * rg.uniform(0.5, 1.4))
        v = v - n * (np.exp(-d * d) * tief * rg.uniform(0.4, 1.2))[:, None]
    return v


def verbeult(d, **kw):
    """Ding aus Blech verbeulen."""
    d.v = dellen(d.v, Netz(d.v, d.f).normalen(), **kw)
    return d


def armachse(b, q):
    """Schulter und Oberarm in der Haltung: (Schulterpunkt, Achse zum Ellbogen, nach außen, nach vorn, Länge)."""
    k = 'oarm.' + q
    S_, E = b.fig.punkt(k, b.fig.G[k][0]), b.fig.punkt(k, b.fig.G[k][1])
    a = norm(E - S_)
    aus = b.fig.Gq['brust'] @ v3(1 if q == 'L' else -1, 0, 0.35)
    aus = norm(aus - a * (aus @ a))
    vor = np.cross(a, aus) * (1 if q == 'R' else -1)
    if vor @ (b.fig.Gq['brust'] @ v3(0, -1, 0)) < 0:
        vor = -vor
    return S_, a, aus, vor, np.linalg.norm(E - S_)


def schulterstueck(b, q, stahl, rand, r=0.098, lagen=4, saat=0, hoch=0.012):
    """Geschiftete Schulter: große Kachel und übergreifende Folgen am Oberarm, gebördelte Ränder, Niete."""
    S_, a, aus, vor, _ = armachse(b, q)
    f = b.f
    S_ = S_ + (aus * 0.004 + v3(0, 0, hoch)) * f
    w = np.radians(np.linspace(-118, 118, 46))
    teile = [(-0.094, 0.036, 0)] + [(0.026 + 0.034 * i, 0.036 + 0.034 * (i + 1), i + 1) for i in range(lagen)]
    for z0, z1, i in teile:
        s_ = np.linspace(z0, z1, 16 if i == 0 else 7)
        rr = np.where(s_ < 0, np.sqrt(np.clip(1 - (s_ / -0.098) ** 2, 0, 1)), 1 - 0.9 * np.clip(s_, 0, 1)) * (
            r + 0.004 - 0.0035 * i
        ) + 0.005 * glattstufe(z1 - 0.012, z1, s_)
        P = np.stack(
            [
                S_ + f * (a * x + ry[:, None] * (np.cos(w)[:, None] * aus * 1.02 + np.sin(w)[:, None] * vor * 1.10))
                for x, ry in zip(s_, [np.full(46, y) for y in rr])
            ],
            1,
        )
        n = gitter(P)
        if ((n.v - S_) * n.normalen()).sum() < 0:
            n.f = [t[::-1] for t in n.f]
        n = n.verdickt(0.0035 * f)
        verbeult(b.dazu(f'schulter{q}{i}', n, stahl), zahl=5 if i else 9, tief=0.0035, saat=saat + i * 3 + (q == 'L') * 50)
        b.dazu(f'boerdel{q}{i}', rohr(P[:, -1], 0.0032 * f, 7), rand)
        b.dazu(f'niete{q}{i}', nieten([P[j, -1 - (3 if i else 4)] for j in (4, 14, 31, 41)], 0.0045 * f), rand)
    return b


def kragenrohr(b, name, punkte, quer=(0.034, 0.022), stoff=None, n=44, m=14, unruhe=0.004, saat=0, zu=False, drall=0):
    """Wulst entlang einer Linie in Ruhelage (Pelzkragen, Schal), zu: geschlossener Ring, drall: umlaufende Falten wie bei gewickeltem Tuch. → Ding in Weltlage."""
    P = kurve(np.asarray(punkte, float) * b.f, n)
    T = norm(np.gradient(P, axis=0))
    c = b.fig.G['hals'][0]
    aus = norm((P - c) * (1, 1, 0) + v3(0, 0, 0.35) * 0.12)
    aus = norm(aus - T * (aus * T).sum(1, keepdims=True))
    q = np.cross(T, aus)
    w, t = np.linspace(0, TAU, m, endpoint=False), np.linspace(0, 1, n)
    k = np.clip(np.minimum(t, 1 - t) * 9 + 9 * zu, 0.35, 1)[:, None, None] * b.f
    V = P[:, None] + k * (np.cos(w)[None, :, None] * q[:, None] * quer[0] + np.sin(w)[None, :, None] * aus[:, None] * quer[1])
    if drall:
        ph = 3 * w[None] + drall * TAU * t[:, None] + 2.2 * np.sin(TAU * 2 * t[:, None] + saat)
        V = V + (V - P[:, None]) * (0.20 * np.sin(ph) + 0.12 * np.sin(2.3 * ph + 1))[..., None]
    g = gitter(V, False, True)
    g.v += fraktal(g.v, 24, 3, saat)[:, None] * norm(g.v - np.repeat(P, m, 0)) * unruhe
    if ((g.v - np.repeat(P, m, 0)) * g.normalen()).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    g = b.fig.mit_gewicht(g, 4, ['brust', 'schluessel.L', 'schluessel.R'])
    return b.vom_koerper(name, g, stoff or S.fell(), kante=0)


def pelerine(b, r0=0.085, weit=0.55, von=-160, bis=160, nu=96, nv=44, senk=0.35, z=1.545, eng=1.0):
    """Anfangslage eines Umhangs: Kegel um den Hals, Winkel 0 = Rücken. → Gitter für tuchfall (Reihe v = 0 ist der Halsausschnitt)."""
    w, t = np.radians(np.linspace(von, bis, nu)), np.linspace(0, 1, nv)
    r = r0 + weit * t
    P = np.stack([np.sin(w)[:, None] * r * eng, np.cos(w)[:, None] * r * 0.92 + 0.012, z - senk * weit * t[None] ** 1.3 * np.ones((nu, 1))], -1) * b.f
    c = b.fig.G['hals'][0]
    return (P - c) @ b.fig.R['brust'].T + b.fig.punkt('brust', c)


def aufgelegt(b, breit, oben, unten, ab=0.03, quellen=(), nu=40, nv=60, falten=0.0, saat=0, seite=-1, dicke=0.004):
    """Stoff- oder Lederbahn, die vorn (seite −1) oder hinten (1) auf Leib und Kleidung liegt, mit sauberem Rand. breit: halbe Breite (m) je Höhe von oben
    nach unten, oben/unten: Höhe in m bei 1,8 m; quellen: Namen von Kit-Teilen (Ruhelage), über denen sie liegt."""
    fig = b.fig
    V = (
        np.vstack(
            [fig.koerper.v[fig.g('brust', 'bauch', 'huefte', 'schluessel.L', 'schluessel.R') > 0.5]]
            + [T.netz.v for T in fig.teile if T.name in quellen]
        )
        / b.f
    )
    V = V[V[:, 1] * seite > -0.02]
    t, u = np.linspace(0, 1, nv), np.linspace(-1, 1, nu)
    X = np.interp(t, np.linspace(0, 1, len(breit)), breit)[None] * u[:, None]
    Z = np.broadcast_to(oben + (unten - oben) * t, X.shape)
    d, i = cKDTree(V[:, [0, 2]]).query(np.stack([X, Z], -1), 14)
    Y = np.where(d < 0.035, V[i, 1] * seite, -1).max(-1)
    Y = np.where(Y < -0.5, np.nan, Y)
    Y = np.where(np.isnan(Y), np.nanmin(Y), Y)
    for achse in (0, 1):  # Stoff überspannt Mulden
        for _ in range(26):
            Q = np.pad(Y, 1, 'edge')
            Y = np.maximum(Y - 0.0004, (Q[2:, 1:-1] + Q[:-2, 1:-1] + Q[1:-1, 2:] + Q[1:-1, :-2]) / 4)
    welle = 0.6 * np.sin(u * 7 + saat)[:, None] + 0.4 * np.sin(u[:, None] * 13 + saat * 2 + 2.5 * t[None])
    Y = Y + ab + falten * welle * glattstufe(0, 0.6, t)[None]
    n = gitter(np.stack([X, Y * seite, Z], -1) * b.f)
    if n.normalen()[:, 1].mean() * seite < 0:
        n.f = [q[::-1] for q in n.f]
    return fig.mit_gewicht(n.verdickt(dicke * b.f), 4, ['brust', 'bauch', 'huefte'])


def kopfhuelle(b, maske, ab=0.004, glatt=14, dicke=0.002):
    """Eng anliegendes Tuch aus der Kopfoberfläche (Haube, Maske, Wimpel). maske: fn(q) → bool. → Netz in Weltlage"""
    k = b.kopf
    m = maske(k.q0)
    F = k.F[m[k.F].all(1)]
    ix, neu = np.unique(F, return_inverse=True)
    n = Netz(k.p[ix] + k.n[ix] * ab * b.f, neu.reshape(-1, 4)).geglaettet(glatt)
    n.v = n.v + np.maximum(ab * 0.5 * b.f - ((n.v - k.p[ix]) * k.n[ix]).sum(1), 0)[:, None] * k.n[ix]
    return n.verdickt(dicke * b.f)


def schwaden(ort, hoch=0.6, zahl=4, weit=0.05, saat=0, farbe='#a8a69c', dicht=0.10):
    """Weihrauch: dünne, sich drehende Schleier. → [(Netz, Stoff)]"""
    rg, r, t = np.random.default_rng(saat), [], np.linspace(0, 1, 50)
    for i in range(zahl):
        a, c, w = rg.uniform(0, TAU), rg.uniform(4, 8), rg.uniform(0.5, 1.2) * weit
        P = np.array(ort) + np.stack([w * t**0.8 * np.sin(t * c + a), w * t * np.cos(t * c * 0.8 + a) * 0.6, t * hoch * rg.uniform(0.7, 1.1)], 1)
        q = np.stack([np.cos(t * 4 + a), np.sin(t * 4 + a) * 0.4, 0 * t], 1) * (0.004 + 0.035 * t * (1.15 - t))[:, None]
        r.append(gitter(np.stack([P + q * u for u in np.linspace(-1, 1, 7)])))
    return [(summe(r), S.geist(farbe, 0.30, dicht))]


def lamellen(b, breit, oben, unten, reihen=7, spalten=13, ab=0.03, quellen=(), saat=0):
    """Schuppenpanzer aus einzeln geschmiedeten Plättchen, die sich reihenweise überdecken. Maße wie aufgelegt(). → Netz in Ruhelage"""
    rg = np.random.default_rng(saat)
    grund = aufgelegt(b, breit, oben, unten, ab, quellen, 60, 60, dicke=0.001)
    P, W = grund.v[:3600].reshape(60, 60, 3), grund.w[:3600].reshape(60, 60, -1)
    r = LEER
    for i in range(reihen):
        for j in range(spalten + i % 2):
            u, t = (j + 0.5 - 0.5 * (i % 2)) / spalten, (i + 0.15) / reihen
            if not 0.015 < u < 0.985:
                continue
            a, c = int(u * 59), int(t * 59)
            quer = norm(P[min(a + 2, 59), c] - P[max(a - 2, 0), c])
            runter = norm(P[a, min(c + 2, 59)] - P[a, max(c - 2, 0)])
            aus = norm(np.cross(quer, runter))
            aus = aus if aus[1] < 0 else -aus
            b_, h_ = np.linalg.norm(P[59, c] - P[0, c]) / spalten * 1.06, np.linalg.norm(P[a, -1] - P[a, 0]) / reihen * 1.32
            w = np.linspace(np.pi, TAU, 9)
            um = [(-b_ / 2, 0)] + [(np.cos(x) * b_ / 2, -h_ * 0.72 + np.sin(x) * h_ * 0.28) for x in w] + [(b_ / 2, 0)]
            n = umriss(um, 0.0030, 0.0010, lambda x, z: -0.0045 * np.cos(x / b_ * np.pi) - 0.008 * np.clip(-z / h_, 0, 1))
            n = n + nieten([(-b_ * 0.2, -0.006, -h_ * 0.14), (b_ * 0.2, -0.006, -h_ * 0.14)], 0.0028)
            n = n.gedreht('y', rg.normal() * 2.5).matrix(np.stack([quer, -aus, -runter], 1), P[a, c] + aus * rg.uniform(0.001, 0.003))
            n.w = np.repeat(W[a, c][None], len(n.v), 0)
            r = n if r is LEER else r + n
    return r


def gliederkette(punkte, glied=0.022, draht=0.0028):
    """Kette aus einzelnen Gliedern entlang einer Kurve."""
    P = kurve(punkte, 240)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(s[-1] / (glied * 0.74)))
    ort_ = lambda x: np.array([np.interp(x, s, P[:, j]) for j in range(3)])
    r = []
    for i in range(n):
        x = (i + 0.5) / n * s[-1]
        r.append(
            ring(glied * 0.34, draht, 14, 6)
            .skaliert(1.5, 1, 1)
            .gedreht('x', 90 * (i % 2) + 20)
            .matrix(ausrichten((1, 0, 0), ort_(x + 1e-3) - ort_(x - 1e-3)), ort_(x))
        )
    return summe(r)


# ---------------------------------------------------------------- Kulissen (stehen hinter der Figur, y > .8)
def mauer(y=1.5, x=(-1.1, 1.1), z=(0.6, 2.6), hoch=0.21, saat=0):
    """Mauer aus behauenen Quadern mit ungleichen Längen, bestoßenen Kanten und tiefen Fugen."""
    rg, r = np.random.default_rng(saat), []
    zz = z[0]
    while zz < z[1]:
        h_ = hoch * rg.uniform(0.85, 1.2)
        xx = x[0] - rg.uniform(0, 0.3)
        while xx < x[1]:
            l = hoch * rg.uniform(1.2, 2.3)
            n = feiner(kasten(l - 0.012, 0.3, h_ - 0.012, 0.012), 2).genarbt(0.007, 5, int(rg.integers(99)))
            r.append(n.verschoben(xx + l / 2, y + rg.uniform(-0.012, 0.012), zz + h_ / 2))
            xx += l
        zz += h_
    return summe(r)


def fahne(unten, oben, weit=0.8, seite=1, saat=0, schritte=95, nu=34, nv=50):
    """Fahne an einer schrägen Stange: zwischen unten und oben angeschlagen, das Tuch (weit m lang, nach ±x)
    fällt in Falten herab. Wenige schritte: Es ist noch in Bewegung, wie im Wind."""
    u, t = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    unten, oben = np.asarray(unten, float), np.asarray(oben, float)
    P = unten + (oben - unten) * u[..., None] + np.array([seite * weit, 0, 0]) * t[..., None]
    P[..., 1] += 0.05 * t * np.sin(t * 7 + u * 2 + saat)
    fest = np.zeros((nu, nv), bool)
    fest[:, 0] = True
    return bahn(tuchfall(P, fest, None, schritte=schritte, runden=8, biegung=0.2), 0.004, 1)


def stange(a, b, r=0.018):
    return zylinder(a, b, r, r * 0.9, 12)


def tannen(orte, saat=0):
    """Verschneite Fichten als dunkle Umrisse in der Ferne: [(x, y, Höhe)] → (Äste, Stämme)."""
    rg, aeste, staemme = np.random.default_rng(saat), LEER, LEER
    for x, y, h_ in orte:
        n = 1500
        z = h_ * (0.06 + 0.94 * rg.uniform(0, 1, n) ** 0.8)
        a, weit = rg.uniform(0, TAU, n), (h_ - z) * 0.30 + 0.03
        wurzel = np.stack([x + 0 * z, y + 0 * z, z], 1)
        aeste = aeste + R.straehnen(wurzel, np.stack([np.cos(a), np.sin(a), 0 * a - 0.25], 1), weit, 0.020, 5, 3, 0.10, 0.45, saat)
        staemme = staemme + zylinder((x, y, -0.2), (x, y, h_), 0.055 * h_ / 3, 0.006, 8)
    return aeste, staemme


def flocken(n=260, saat=0, x=(-0.8, 0.8), y=(0.25, 2.0), z=(0.8, 2.3), r=(0.0016, 0.0042)):
    """Treibende Flocken oder Funken."""
    rg = np.random.default_rng(saat)
    ort = np.stack([rg.uniform(*x, n), rg.uniform(*y, n), rg.uniform(*z, n)], 1)
    k = kugel(1, 7, 5)
    g = rg.uniform(*r, n)
    v = (k.v[None] * g[:, None, None] * np.array([1, 1, 1.5]) + ort[:, None]).reshape(-1, 3)
    f = (feld(gitter(k.v.reshape(7, 5, 3), True))[None] + np.arange(n)[:, None, None] * 35).reshape(-1, 4)
    return Netz(v, f)


def staemme(orte, saat=0):
    """Alte Baumstämme: [(x, y, Halbmesser)] mit Rinde und Wurzelanlauf, sie wachsen aus dem Bild."""
    rg, r = np.random.default_rng(saat), LEER
    for x, y, d in orte:
        P = np.array([(x, y, -0.2), (x + rg.normal() * 0.05, y, 1.2), (x + rg.normal() * 0.12, y, 2.6), (x + rg.normal() * 0.2, y, 4.2)])
        n = rohr(P, [d * 1.35, d, d * 0.92, d * 0.85], 60, 90)
        w = np.arctan2(n.v[:, 1] - y, n.v[:, 0] - x)
        furche = np.abs(np.sin(w * 9 + 2.5 * fraktal(n.v * (1, 1, 0.35), 2.2, 3, saat)))
        n.v[:, :2] += norm((n.v - (x, y, 0)) * (1, 1, 0))[:, :2] * (d * 0.16 * (furche**0.6 - 0.6))[:, None]
        r = r + n
    return r


def blaetter(orte, gross=0.035, saat=0):
    """Einzelne Laubblätter an den gegebenen Orten, zufällig gedreht."""
    rg = np.random.default_rng(saat)
    u, t = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 7), indexing='ij')
    b = np.sin(np.pi * t**0.8) * 0.32
    k = gitter(np.stack([u * b, 0.12 * np.abs(u) * b - 0.10 * t * t, t], -1))
    v, f = [], feld(k)
    for i, p in enumerate(orte):
        M = rot('z', rg.uniform(0, 360)) @ rot('x', rg.uniform(20, 160)) @ rot('y', rg.uniform(-40, 40))
        v.append(k.v * gross * rg.uniform(0.6, 1.3) @ M.T + p)
    return Netz(np.vstack(v), (f[None] + (np.arange(len(orte)) * len(k.v))[:, None, None]).reshape(-1, 4))


# ---------------------------------------------------------------- Werkstoffe
def hautstoff(rauh=0.52, poren=0.35, unter=0.14, glanz=0.0):
    """Haut mit gemalter Farbe (Attribut 'farbe'): Poren, wechselnder Glanz, etwas Licht unter der Oberfläche."""
    b = S.Bau('portraethaut')
    c = b.n('ShaderNodeAttribute', attribute_name='farbe').outputs['Color']
    f, p = b.rausch(60, 4, 0.6), b.zellen(420)
    c = b.misch(b.math('MULTIPLY', b.stufe(f, 0.42, 0.75), 0.22), c, b.misch(0.55, c, '#3a221a'))
    r = b.math('ADD', rauh - 0.08, b.math('MULTIPLY', f, 0.18))
    return b.fertig(
        c,
        r,
        haut=unter,
        relief=b.math('ADD', b.math('MULTIPLY', p, 0.5), b.math('MULTIPLY', f, 1.1)),
        relief_staerke=poren,
        relief_weit=0.0022,
        glanz=glanz,
    )


def bemalt(rauh=0.6, metall=0.0, relief=0.3, skala=30.0):
    """Beliebige Fläche mit gemalter Farbe je Punkt."""
    b = S.Bau('bemalt')
    c = b.n('ShaderNodeAttribute', attribute_name='farbe').outputs['Color']
    f = b.rausch(skala, 5, 0.62)
    return b.fertig(
        b.misch(b.math('MULTIPLY', b.stufe(f, 0.45, 0.8), 0.4), c, '#1a120c'), rauh, metall, relief=f, relief_staerke=relief, relief_weit=0.004
    )


def gebraucht(haut_, rot, dreck, saat=0, staub=None):
    """Farbe für Hände und Unterarme: fn(Punkte) → fleckige, schmutzige Arbeitshaut."""

    def fn(v):
        n, m, d = fraktal(v, 24, 3, saat), fraktal(v, 38, 3, saat + 4), fraktal(v, 30, 4, saat + 9)
        f = np.tile(srgb(haut_), (len(v), 1))
        for w, c, k in ((n, rot, 0.5), (m, dreck, 0.4)) + (((d, staub, 0.5),) if staub else ()):
            a = (glattstufe(-0.25, 0.55, w) * k)[:, None]
            f = f * (1 - a) + srgb(c) * a
        return f

    return fn


def altleder(farbe='#5e4029', dunkel='#24150b', hell='#8f6f4c', rauh=0.55, skala=1.0):
    """Dickes, speckiges Leder: Flecken, Schrammen, blanke Stellen – ohne kleinteiliges Muster."""
    b = S.Bau('altleder')
    n, f = b.rausch(7 * skala, 5, 0.6), b.rausch(34 * skala, 4, 0.6)
    ritz = b.rausch(1.0, 3, 0.6, 0.6, b.n('ShaderNodeMapping', {0: b.ort(), 2: (0.3, 0.5, 0.4), 3: (90 * skala, 90 * skala, 9 * skala)}).outputs[0])
    c = b.misch(b.stufe(n, 0.34, 0.68), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(ritz, 0.60, 0.72), 0.5), c, hell)
    c = b.misch(b.math('MULTIPLY', b.stufe(f, 0.5, 0.75), 0.45), c, dunkel)
    return b.fertig(
        c,
        b.math('ADD', rauh - 0.1, b.math('MULTIPLY', n, 0.25)),
        relief=b.math('ADD', n, b.math('MULTIPLY', ritz, 0.35)),
        relief_staerke=0.35,
        relief_weit=0.004,
    )


def augapfel(mitte, blick, iris, weiss, rot=0.35, pupille=0.40, schein=0.0, rand='#0d0b0a'):
    """Auge mit Blickrichtung: gestrahlte Iris mit dunklem Rand, Pupille, gerötetes Weiß; schein: Trübung (blind, blass)."""
    b = S.Bau('augapfel')
    d = b.n(
        'ShaderNodeVectorMath', {0: b.n('ShaderNodeVectorMath', {0: b.ort(), 1: mitte}, operation='SUBTRACT').outputs[0]}, operation='NORMALIZE'
    ).outputs[0]
    vor = b.n('ShaderNodeVectorMath', {0: d, 1: blick}, operation='DOT_PRODUCT').outputs['Value']
    w = b.math('ARCCOSINE', b.math('MINIMUM', vor, 0.99999))  # Winkel zur Blickachse
    adern = b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', b.rausch(330, 4, 0.65, 2.0), 0.5)), 0.05, 0)
    c = b.misch(b.math('MULTIPLY', b.math('MULTIPLY', adern, b.stufe(w, 0.5, 1.1)), rot), weiss, '#8a3a2c')
    c = b.misch(b.math('MULTIPLY', b.stufe(w, 0.7, 1.25), 0.65), c, '#6a4438')
    strahl = b.rausch(
        1.0,
        4,
        0.6,
        0.3,
        b.n(
            'ShaderNodeVectorMath', {0: b.n('ShaderNodeVectorMath', {0: d, 1: blick}, operation='CROSS_PRODUCT').outputs[0]}, operation='NORMALIZE'
        ).outputs[0],
    )
    farbe = b.misch(b.stufe(strahl, 0.3, 0.7), iris, b.misch(0.55, iris, '#d8cba8'))
    farbe = b.misch(b.stufe(w, 0.33, 0.49), farbe, rand)  # Rand der Iris
    c = b.misch(b.stufe(w, 0.52, 0.47), c, farbe)
    c = b.misch(b.stufe(w, pupille * 0.5 + 0.02, pupille * 0.5 - 0.02), c, '#030303')
    if schein:
        c = b.misch(b.math('MULTIPLY', b.stufe(w, 0.6, 0.3), schein), c, '#b8bcb4')
    return b.fertig(c, 0.10, glanz=0.5)


def haarstoff(farbe='#6a5a48', hell='#a89a84', dunkel='#2a2018', rauh=0.42, bunt=1.0):
    """Haarkurven: jedes Haar ein eigener Ton, an der Wurzel dunkel, zur Spitze heller."""
    b = S.Bau('haarkurve')
    i = b.n('ShaderNodeHairInfo')
    z, t = i.outputs['Random'], i.outputs['Intercept']
    c = b.misch(b.stufe(z, 0.35, 0.95, 0, bunt), farbe, hell)
    c = b.misch(b.stufe(z, 0.22, 0.0, 0, 0.8 * bunt), c, dunkel)
    c = b.misch(b.stufe(t, 0.45, 0.0, 0, 0.8), c, dunkel)
    return b.fertig(c, rauh)
