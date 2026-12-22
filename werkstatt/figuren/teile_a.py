"""Gemeinsames der Ritterschaft (Gruppe A): Plattenteile, Zöpfe, Hängendes, zerschlissener Stoff,
Sterben mit der Waffe in der Hand."""
from kit import *


def summe(netze):
    """Verbindet mehrere Netze; Gewichte bleiben erhalten, wenn alle welche haben."""
    netze = list(netze)
    r = netze[0]
    for n in netze[1:]:
        r = r + n
    return r


def vorn(fig, hoehe, ab=0.):
    """Punkt vorn auf der Körpermitte in der Höhe hoehe (Anteil der Körpergröße), ab Meter davor."""
    r = fig._bund(fig.z(hoehe), np.radians(np.linspace(-20, 20, 9)))[4]
    return v3(0, -r - ab * fig.h / 1.8, fig.z(hoehe))


def haut_weg(fig, maske):
    """Nimmt verdeckte Haut fort, damit sie nirgends durch Kleidung oder Schuhe sticht (nach dem Anziehen aufrufen)."""
    n = fig.koerper.teil(~np.asarray(maske, bool))
    fig.t_haut.netz = Netz(n.v, n.f, n.w)


def fuesse(fig):
    """Maske der Füße (stecken immer in Stiefeln)."""
    return (fig.g('fuss.L', 'fuss.R', 'zeh.L', 'zeh.R') > .3) | (fig.koerper.v[:, 2] < .10 * fig.h)


def auf_rumpf(netz, winkel, z, k=5):
    """Punkte auf der Außenseite eines Rumpfstücks beim Winkel (Grad, 0 = vorn, 90 = links) und der Höhe z (m) → (Punkte, Normalen)."""
    from scipy.spatial import cKDTree
    n = len(netz.v) // 2
    v, a = netz.v[:n], netz.normalen()[:n]
    w = np.arctan2(v[:, 0], -v[:, 1])
    lage = np.stack([np.sin(w) * .2, -np.cos(w) * .2, v[:, 2]], 1)
    w, z = np.broadcast_arrays(np.radians(np.asarray(winkel, float)), np.asarray(z, float))
    d, i = cKDTree(lage).query(np.stack([np.sin(w) * .2, -np.cos(w) * .2, z], -1).reshape(-1, 3), k)
    g = 1 / np.maximum(d, 1e-4) ** 2
    g /= g.sum(1, keepdims=True)
    r = (np.hypot(v[i, 0], v[i, 1]) * g).sum(1)
    return np.stack([np.sin(w.ravel()) * r, -np.cos(w.ravel()) * r, z.ravel()], 1), norm((a[i] * g[..., None]).sum(1))


# ---------------------------------------------------------------- Platten
def _huelllinie(t, y):
    """Untere konvexe Hülle von y über t (überspannt Mulden), ausgewertet an allen t."""
    o, h = np.argsort(t), []
    for i in o:
        while len(h) > 1 and (y[h[-1]] - y[h[-2]]) * (t[i] - t[h[-2]]) >= (y[i] - y[h[-2]]) * (t[h[-1]] - t[h[-2]]):
            h.pop()
        h.append(i)
    return np.interp(t, t[h], y[h])


def kuerass(fig, st, ab=.026, grat=.012, frei=.35, zu=30, oben=0., name='kuerass'):
    """Geschmiedeter Brust- und Rückenpanzer: glatte, gewölbte Schale, die Mulden überspannt, mit Mittelgrat.
    frei: Anteil des Bauchs, der unbedeckt bleibt (0 = Panzer reicht bis zur Hüfte)."""
    v, f = fig.koerper.v, fig.h / 1.8
    zb, zt = fig.G['bauch'][0][2], fig.G['brust'][0][2]
    m = fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R') > .55
    m &= (v[:, 2] < fig.G['hals'][0][2] + (oben - .012) * fig.h) & (v[:, 2] > zb + frei * (zt - zb))

    def zug(p):
        r = p.copy()
        ix = np.where((r[:, 1] < -.03 * f) & (np.abs(r[:, 0]) < .17 * f))[0]
        for _ in range(2):
            for achse, breite in ((2, .022 * f), (0, .022 * f)):          # erst waagerecht, dann senkrecht überspannen
                fach = np.round(r[ix, achse] / breite)
                for k in np.unique(fach):
                    j = ix[fach == k]
                    if len(j) > 3:
                        r[j, 1] = _huelllinie(r[j, 2 - achse], r[j, 1])
        weich_ = Netz(r, schale.f).geglaettet(6).v
        r[ix, 1] = np.minimum(weich_[ix, 1], p[ix, 1])                    # nie enger als die Schale darunter
        r[:, 1] -= glattstufe(.02 * f, -.06 * f, r[:, 1]) * grat * f * np.exp(-(r[:, 0] / (.055 * f)) ** 2)
        return r
    schale = fig.koerper.teil(m)
    return fig.teil(name, fig.huelle(m, ab, .012, zu, zug), st, fein=1)


def reifen(fig, st, oben=.60, unten=.47, n=4, weite=.06, bogen=(-180, 180), ab=.032, beine=.5, nu=44,
           name='reifen', rand=None):
    """Übereinandergreifende Blechstreifen um Hüfte oder Oberschenkel (Bauchreifen, Beintaschen)."""
    f = fig.h / 1.7
    z0, z1, w = fig.z(oben), fig.z(unten), np.radians(np.linspace(*bogen, nu))
    r0 = fig._bund(z0, w, ab * f)
    r1 = np.maximum.reduce([fig._bund(z, w, ab * f) for z in np.linspace(z0, max(z1, fig.z(.45)), 4)])
    raender = []
    for i in range(n):
        a, b, P = i / n, (i + 1.22) / n, []
        for t, aus in ((a, 0.), ((a + b) / 2, .004), (b - .1 / n, .010), (b, .013)):
            r = r0 + (r1 - r0) * glattstufe(0, .5, t) + (weite * t + aus) * f
            P.append(np.stack([np.sin(w) * r, -np.cos(w) * r, np.full(nu, z0 + (z1 - z0) * t)], 1))
        N = gitter(np.stack(P, 1))
        N.f = [t[::-1] for t in N.f]
        N = N.verdickt(.007 * f)
        N.w = fig._rockgewicht(N.v, z0, z1, beine)
        fig.teil(f'{name}{i}', N, st)
        if rand is not None:
            k = rohr(P[-1], .006 * f, 6)
            k.w = fig._rockgewicht(k.v, z0, z1, beine)
            raender.append(k)
    if raender:
        fig.teil(name + '_rand', summe(raender), rand)


def buckel(fig, st, gelenk='knie', r=.062, fluegel=.05, seiten='LR'):
    """Kniebuckel oder Ellbogenkachel mit seitlichem Flügel."""
    f = fig.h / 1.8
    ob, un = ('oschenkel.', 'uschenkel.') if gelenk == 'knie' else ('oarm.', 'uarm.')
    for q in seiten:
        g = 1 if q == 'L' else -1
        p, b = fig.G[un + q][0], r * f
        richtung = v3(g * .12, -1, .05) if gelenk == 'knie' else v3(g * .75, .65, .1)
        k = drehteil([(1.12, -.55), (1.10, -.1), (.94, .32), (.62, .66), (.24, .86), (0, .92)], 20, deckel=False)
        k = k.verdickt(.10).skaliert(b, b * 1.25, b)
        k = k.matrix(ausrichten((0, 0, 1), richtung), p + norm(richtung) * .010 * f)
        if fluegel:
            w = np.linspace(0, TAU, 14, endpoint=False)
            scheibe = umriss(np.stack([np.cos(w), np.sin(w) * 1.25], 1) * fluegel * f, .010 * f, .004 * f)
            k = k + scheibe.gedreht('z', 90).verschoben(p + v3(g * r * 1.12, .008, 0) * f)
        fig.starr(f'buckel_{gelenk}{q}', k, {ob + q: .5, un + q: .5}, st)


def stulpen(fig, st, innen=.043, aussen=.075, laenge=.16, seiten='LR'):
    """Ausladende Stulpen von Panzerhandschuhen."""
    f = fig.h / 1.8
    profil = [(innen * 1.02, -.012), (innen, .02), (innen * 1.12, laenge * .4), (aussen, laenge)]
    for q in seiten:
        a, b = fig.G['uarm.' + q]
        n = drehteil(profil, 22, deckel=False).verdickt(.007).skaliert(f)
        fig.starr('stulpe_' + q, n.matrix(ausrichten((0, 0, 1), a - b), b), 'uarm.' + q, st)


def halsberge(fig, st, r=.098, hoch=.10, weit=.150, tief=.055, senk=0.):
    """Eiserner Halskragen, liegt auf Brust und Schultern auf."""
    f, m = fig.h / 1.8, fig.G['hals'][0]
    profil = [(weit, -tief), (weit * .92, -tief * .55), (r * 1.12, 0), (r, .025), (r * 1.02, hoch * .85), (r * 1.10, hoch)]
    n = drehteil(profil, 34, deckel=False).verdickt(.009).skaliert(f, f * 1.10, f)
    return fig.starr('halsberge', n.verschoben(m[0], m[1] - .012 * f, m[2] + senk * f), {'brust': .85, 'hals': .15}, st)


def riemen(fig, name, punkte, st, breite=.020, ab=.014, knochen=('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R', 'hals'), n=36):
    """Lederriemen, der dem Körper folgt. punkte: ungefährer Verlauf in Metern bei 1,8 m Körpergröße; ab: Abstand von der Haut."""
    from scipy.spatial import cKDTree
    f = fig.h / 1.8
    ix = np.where(fig.g(*knochen) > .5)[0]
    haut, a = fig.koerper.v[ix], fig.koerper.normalen()[ix]
    P = kurve(np.asarray(punkte, float) * f, n)
    d, i = cKDTree(haut).query(P, 6)
    P = (haut[i] + a[i] * ab * f).mean(1)
    for _ in range(4):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    aus = norm(a[i].mean(1))
    T = norm(np.gradient(P, axis=0))
    q = norm(np.cross(T, aus)) * breite * f / 2
    band = gitter(np.stack([P - q, P + aus * .002 * f, P + q], 1))
    if (band.normalen() * np.repeat(aus, 3, 0)).sum() < 0:
        band.f = [t[::-1] for t in band.f]
    return fig.teil(name, fig.mit_gewicht(band.verdickt(.006 * f), 3), st)


def nieten(punkte, r=.009):
    return summe(kugel(r, 7, 5, p) for p in punkte)


# ---------------------------------------------------------------- Horn, Haar, Stoff, Hängendes
def horn(punkte, radien, n=12, laengs=34, rillen=.05, dichte=11.):
    """Gewachsenes Horn mit Wachstumsringen."""
    t = np.linspace(0, 1, laengs)
    r = np.interp(t, np.linspace(0, 1, len(radien)), radien) * (1 + rillen * np.sin(t * TAU * dichte) * (1 - t))
    return rohr(kurve(punkte, laengs), r, n)


def zopf(punkte, r=.016, windungen=7, n=70, spitz=.45):
    """Dreisträhniger Zopf entlang einer Kurve."""
    P, t = kurve(punkte, n), np.linspace(0, 1, n)
    T = norm(np.gradient(P, axis=0))
    u = norm(np.cross(T, v3(.2, 1, .1)))
    w, d = np.cross(T, u), r * (1 - (1 - spitz) * t ** 2)
    straehnen = []
    for i in range(3):
        q = t * TAU * windungen + i * TAU / 3
        weg = u * (np.sin(q) * d)[:, None] + w * (np.sin(2 * q) * d * .5)[:, None]
        straehnen.append(rohr(P + weg, d * .68, 7))
    return summe(straehnen)


def kopfgewicht(fig, netz, von=1.05, uebergang=.18):
    """Haar, Bart, Schleier: oben fest am Kopf, unten fließend an der Brust."""
    m, h = kopfmass(fig)
    t = .85 * np.clip((m[2] - von * h[2] - netz.v[:, 2]) / (uebergang * fig.h / 1.8), 0, 1)
    n = netz.kopie()
    n.w = fig.w_starr(len(n.v), 'kopf')
    n.w[:, IX['kopf']], n.w[:, IX['brust']] = 1 - t, t
    return n


def mantel(fig, st, oben=.84, unten=.06, breite=.46, weite=.85, tiefe=.12, abstand=.05, wulst=.024, risse=None, wind=.045,
           saat=2, name='mantel', nu=60, nv=28, **kw):
    """Umhang mit gerolltem Kragen, der hinter der Rüstung herfällt. abstand: Zugabe hinter Hüftblechen (m), risse: (ab Höhe, Menge)."""
    f = fig.h / 1.8
    n = fig.umhang(oben, unten, breite, weite, tiefe, saat=saat, nu=nu, nv=nv, **kw)
    n.v[:, 1] += abstand * f * glattstufe(fig.z(oben), fig.z(oben - .16), n.v[:, 2])
    rand = n.v[np.arange(nu) * nv]
    if risse:
        n = zerfetzt(n, fig.z(risse[0]), saat, risse[1])
    fig.teil(name, n, st, schwung=wehen(wind))
    if wulst:
        k = rohr(rand + (0, -.010 * f, 0), wulst * f, 9).genarbt(.007 * f, 16, saat)
        fig.starr(name + '_wulst', k, 'brust', st)


def haarkappe(fig, st, ab=.008, stirn=.50, name='haarkappe'):
    """Grundfläche unter den Strähnen, damit keine Kopfhaut durchscheint. stirn: Haaransatz (halbe Kopfhöhen)."""
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    x, y, z = q.T
    maske = (fig.g('kopf', 'hals') > .5) & (z > -.55) & ((z > stirn) | (y > -.10 - .35 * np.clip(z, 0, 1)))
    maske &= ~((np.abs(x) > .80) & (z < .12) & (y < .30))   # Ohren bleiben frei
    return fig.teil(name, fig.huelle(maske, ab, .004, 3), st, fein=1)


def straenge(P, r):
    """Viele dünne, dreikantige Strähnen auf einmal. P: (Anzahl, Punkte, 3), r: Halbmesser je Punkt."""
    N, n = P.shape[:2]
    T = norm(np.gradient(P, axis=1))
    u = norm(np.cross(T, np.array([.31, .52, .80])))
    w, q = np.cross(T, u), np.arange(3) * TAU / 3
    V = P[:, :, None] + (np.cos(q)[:, None] * u[:, :, None] + np.sin(q)[:, None] * w[:, :, None]) * np.asarray(r)[None, :, None, None]
    basis = (np.arange(N)[:, None] * n + np.arange(n - 1)).reshape(-1, 1, 1) * 3 + np.arange(3)[None, :, None]
    i = basis[..., 0]
    j = i - np.arange(3) + (np.arange(3) + 1) % 3
    return Netz(V.reshape(-1, 3), np.stack([i, j, j + 3, i + 3], -1).reshape(-1, 4))


def gekaemmt(fig, st, n=380, stirn=.50, ab=.010, dicke=.0060, ziel=(0, 1.05, -.75), schritte=9, weit=.026, haengen=0, saat=0):
    """Glatt nach hinten gestrichenes Haar, das dem Schädel folgt. ziel: Punkt am Nacken (halbe Kopfmaße), auf den die Strähnen
    zulaufen; haengen: Schritte, die danach frei herabfallen."""
    from scipy.spatial import cKDTree
    f, rg, (m, h) = fig.h / 1.8, np.random.default_rng(saat), kopfmass(fig)
    kappe = haarkappe(fig, st, ab, stirn).netz
    k = len(kappe.v) // 2
    v, a = kappe.v[:k], kappe.normalen()[:k]
    baum, nacken = cKDTree(v), m + np.array(ziel) * h + rg.normal(size=(n, 3)) * .022 * f
    p, hoehe, weg = v[rg.choice(k, n)], rg.uniform(.001, .006, (n, 1)) * f, []
    for i in range(schritte + haengen):
        if i < schritte:
            d, j = baum.query(p, 5)
            g = 1 / np.maximum(d, 1e-4)
            g = (g / g.sum(1, keepdims=True))[..., None]
            nah = np.linalg.norm(nacken - p, axis=1, keepdims=True) > .03 * f
            auf = (v[j] * g).sum(1) + norm((a[j] * g).sum(1)) * hoehe
            p = np.where(nah | (haengen == 0), auf, p)
        weg.append(p)
        fallend = np.array([0, .10, -1.]) + rg.normal(size=(n, 3)) * .22
        am_ziel = np.linalg.norm(nacken - p, axis=1, keepdims=True) < .03 * f
        richtung = norm(nacken - p) if i < schritte and not haengen else np.where(am_ziel | (i >= schritte), fallend, norm(nacken - p))
        p = p + richtung * weit * f * np.minimum(1, np.linalg.norm(nacken - p, axis=1, keepdims=True) / (weit * f) if i < schritte and not haengen else 1)
    t = np.linspace(0, 1, len(weg))
    N = straenge(np.stack(weg, 1), dicke * f * np.interp(t, [0, .1, .75, 1], [.5, 1, .9, .15]))
    return fig.teil('straehnen', kopfgewicht(fig, N, 1.0, .20), st, kante=0)


def fell(fig, st, quelle, laenge=.07, dicke=.0085, n=1200, richtung=(0, 0, -1), wo=None, saat=0, krause=.35, stehen=.6, name='fell'):
    """Zotteln auf einem Netz mit Gewichten. richtung: Vektor oder fn(Punkte) → Vektoren, wo: Maske der Punkte, laenge/dicke in m bei 1,8 m Größe."""
    f, rg, a = fig.h / 1.8, np.random.default_rng(saat), quelle.normalen()
    d = np.ones(len(quelle.v)) if wo is None else np.asarray(wo, float)
    i = rg.choice(len(quelle.v), n, p=d / d.sum())
    r = richtung(quelle.v[i]) if callable(richtung) else np.tile(richtung, (n, 1)).astype(float)
    wurzel = quelle.v[i] - a[i] * .004 * f + rg.normal(size=(n, 3)) * .006 * f
    N = R.straehnen(wurzel, norm(a[i] * stehen + r), laenge * f, dicke * f, 4, 3, krause, .35, saat)
    V = N.v.reshape(n, 4, 3, 3)                                  # Büschel laufen spitz zu
    mitte = V.mean(2, keepdims=True)
    N.v = (mitte + (V - mitte) * np.array([1.5, 1.35, .95, .5])[None, :, None, None]).reshape(-1, 3)
    N.w = np.repeat(quelle.w[i], 12, 0)
    return fig.teil(name, N, st, kante=0)


def pelzkragen(fig, st, breit=.24, tief=.12, ab=.030, laenge=.080, n=1300, dicke=.0085, saat=0, name='pelz', offen=0.):
    """Schwerer Fellkragen über Schultern und Nacken. breit: halbe Breite (m), tief: wie weit er auf Brust und Rücken reicht (m),
    offen: Spalt vorn (m)."""
    v, f, hals = fig.koerper.v, fig.h / 1.8, fig.G['hals'][0]
    maske = fig.g('brust', 'schluessel.L', 'schluessel.R', 'hals', 'oarm.L', 'oarm.R') > .5
    maske &= (np.abs(v[:, 0]) < breit * f) & (v[:, 2] > hals[2] - tief * f) & (v[:, 2] < hals[2] + .055 * f)
    if offen:
        maske &= ~((v[:, 1] < hals[1]) & (np.abs(v[:, 0]) < offen * f))
    grund = fig.huelle(maske, ab, .012, 8)
    fig.teil(name, grund, st, fein=1)

    def nach_aussen(p):
        return norm((p - hals) * (1, 1, 0)) + (0, 0, -.55)
    fell(fig, st, grund, laenge, dicke, n, nach_aussen, np.arange(len(grund.v)) < len(grund.v) // 2, saat, name=name + '_haare')


def zerfetzt(netz, ab, saat=0, menge=.18, skala=9.):
    """Löcher und Risse im Stoff unterhalb der Höhe ab."""
    v = netz.v
    tief = np.clip((ab - v[:, 2]) / max(.05, ab - v[:, 2].min()), 0, 1)
    return netz.teil(fraktal(v * (1, .3, .55), skala, 3, saat) < .62 - menge * 2 * tief)


def faellt(fig, staerke=.03, ab=.026):
    """Schwung für Röcke, Schürzen und Waffenröcke: weht wie wehen(), liegt aber auf den Beinen auf, statt sie durchstechen zu lassen.
    ab: Abstand des Stoffs von der Haut (m)."""
    f, weht, glieder = fig.h / 1.8, wehen(staerke), []
    for k in ('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R'):
        a, b = fig.G[k]
        v = fig.koerper.v[fig.g(k) > .6]
        t = np.clip((v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(v - a - t[:, None] * (b - a), axis=1)
        glieder.append((k, np.percentile(d[t < .35], 75) + ab * f, np.percentile(d[t > .65], 75) + ab * f))

    def fn(ruhe, v, h, phase):
        neu = v + weht(ruhe, v, h, phase)
        aussen = (np.arange(len(v)) < len(v) // 2) * .006 * f
        for k, r0, r1 in glieder:
            a, b = fig.punkt(k, fig.G[k][0]), fig.punkt(k, fig.G[k][1])
            t = np.clip((neu - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            p = a + t[:, None] * (b - a)
            d = np.maximum(np.linalg.norm(neu - p, axis=1), 1e-5)
            r = r0 + (r1 - r0) * t + aussen
            neu = np.where((d < r)[:, None], p + (neu - p) * (r / d)[:, None], neu)
        return neu - v
    return fn


def haengend(ausschlag=9., boden=.02, anker=8):
    """Schwung für Dinge an Ketten: hängt lotrecht unter dem Aufhängepunkt (Mitte der ersten Punkte) und pendelt.
    Ist die Hand zu tief, legt sich die Kette nach vorn auf den Boden."""
    def fn(ruhe, v, h, phase):
        a, weg = v[:anker].mean(0), ruhe - ruhe[:anker].mean(0)
        lang = -weg[:, 2].min()
        kipp = np.degrees(np.arccos(np.clip((a[2] - boden) / lang, .10, 1)))
        R = rot('x', ausschlag * np.sin(TAU * phase) * (kipp == 0) - kipp) @ rot('y', ausschlag * .5 * np.cos(TAU * phase) * (kipp == 0))
        neu = a + weg @ R.T
        neu[:, 2] = np.maximum(neu[:, 2], boden * .3)
        return neu - v
    return fn


# ---------------------------------------------------------------- Bewegung
def sterben(fig, ruhe, art='hinten', rechts=None, links=None, tief=0.):
    """Umfallen; die Waffe bleibt in der Hand und liegt am Ende flach am Boden.
    rechts/links: (Ort, Stielrichtung) der Hand am Ende, im Weltrahmen von der Schulter aus in Armlängen
    (x nach außen, y positiv = Richtung Rücken). tief: senkt den liegenden Körper (m)."""
    fall, ziele = A.fallen(ruhe, art), {}
    fig.stell(ruhe)
    for q, ziel in (('R', rechts), ('L', links)):
        if ziel is None:
            continue
        c, M = fig.griff(q)
        s = np.array([1 if q == 'L' else -1, 1, 1.])
        lang = sum(np.linalg.norm(np.subtract(*fig.G[k + q])) for k in ('oarm.', 'uarm.'))
        ziele[q] = (c - fig.P['oarm.' + q]) / lang * s, M[:, 2] * s, np.array(ziel[0], float), norm(np.array(ziel[1], float))

    def fn(t):
        k, a = fall(t), A.weg(np.clip(t / .85, 0, 1))
        for q, (o0, s0, o1, s1) in ziele.items():
            k.greif(q, o0 * (1 - a) + o1 * a, s0 * (1 - a) + s1 * a + (0, 0, .02), rahmen='welt', pol=(.6, .3, .3)).faust(q)
        k.ort = k.ort - np.array([0, 0, tief * k.extra['fall']])
        return k
    return fn
