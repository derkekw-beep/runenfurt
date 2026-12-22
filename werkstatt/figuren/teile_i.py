"""Gemeinsames der Gruppe I (Barbaren, Zwerge und Kriegsgerät): Bemalung, Mähnen und Bärte, Felle, Zwergenleib, Fallendes und Hängendes, Gerät mit Bedienung."""
from types import SimpleNamespace

from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from kit import *
from figuren import teile_a as _a
from figuren.teile_a import (summe, vorn, haut_weg, fuesse, riemen, zopf, kopfgewicht, haarkappe, fell, haengend, sterben, straenge, horn, auf_rumpf)
from figuren.teile_b import wolfskopf, ohr, zotteln
from figuren.teile_c import beweglich, fuehre, waffenlage, haube, setze, aufsetzen, brauen, koerperpunkt, wadenwickel, schulterkragen, tasche, HAENDE
from figuren.teile_g import finger_eng, geballt, fass_an, drapiert, gib_fest, aufliegen

RUMPF = ('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R')


# ---------------------------------------------------------------- Haut und Haar
def bemalt(stoff, muster, farbe='#1c1715', deckt=.86):
    """Farbe auf der Haut: Kopie des Werkstoffs, über den ein Muster gestrichen ist. muster(b, x, y, z) → Deckung 0..1 aus der Ruhelage (Meter);
    b ist der Knotenbauer (S.Bau). Risse und Abrieb kommen von selbst dazu."""
    m = stoff.copy()
    b = S.Bau.__new__(S.Bau)
    b.m, b.t = m, m.node_tree
    haut_ = next(k for k in b.t.nodes if k.bl_idname == 'ShaderNodeBsdfPrincipled')
    x, y, z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs
    abrieb = b.stufe(b.math('ADD', b.math('MULTIPLY', b.rausch(34, 5, .7), .6), b.math('MULTIPLY', b.rausch(150, 2), .4)), .66, .50)
    alt = haut_.inputs['Base Color'].links[0].from_socket
    b.setz(haut_, 'Base Color', b.misch(b.math('MULTIPLY', b.math('MULTIPLY', muster(b, x, y, z), abrieb), deckt), alt, farbe))
    return m


def band(b, wert, mitte, halb, weich_=.004, zittern=.010):
    """Deckung eines Pinselstrichs: 1, wo wert (Meter) näher als halb an mitte liegt; der Rand zittert wie von Hand gemalt."""
    w = b.math('ADD', wert, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(22, 3), .5), zittern * 2))
    return b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', w, mitte)), halb + weich_, halb - weich_)


def kopfraum(fig):
    """Alle Hautpunkte in halben Kopfmaßen um die Kopfmitte → (x, y, z)."""
    m, h = kopfmass(fig)
    return ((fig.koerper.v - m) / h).T


def maehne(fig, st, laenge=.34, n=420, dicke=.0085, bis=80, stirn=.60, wild=.35, voll=.10, saat=5, name='maehne', nacken=.9):
    """Wilde lange Mähne: Büschel wachsen vom Scheitel über den Schädel, stehen ab und fallen auf Schultern und Rücken.
    bis: wie weit nach vorn sie an den Seiten reicht (Grad von hinten), voll: Abstand vom Schädel (halbe Kopfmaße), wild: Unordnung."""
    m, h = kopfmass(fig)
    f, rg = fig.h / 1.8, np.random.default_rng(saat)
    wurzel = norm(rg.normal(size=(n * 6, 3)) * (1, 1, .8) + (0, .15, .75))                        # Wurzeln überall auf der Schädeldecke
    haarig = (wurzel[:, 2] > .15) & ((wurzel[:, 1] > -.10) | (wurzel[:, 2] > stirn + .12))
    start = wurzel[haarig][:n]
    n = len(start)
    a = np.arctan2(start[:, 0] + rg.normal(size=n) * .12, start[:, 1])
    a = np.clip(a, -np.radians(bis), np.radians(bis)) + rg.normal(size=n) * .10
    ziel = norm(np.stack([np.sin(a), np.cos(a), -.22 - .25 * rg.uniform(0, 1, n)], 1))
    w = np.arccos(np.clip((start * ziel).sum(1), -1, .999))[:, None]
    lage = 1.05 + voll * rg.uniform(0, 1.6, n)[:, None]
    kappe = haarkappe(fig, st, .012, stirn, name + '_kappe').netz
    k = len(kappe.v) // 2
    schaedel, sno, sbaum, P = kappe.v[:k], kappe.normalen()[:k], cKDTree(kappe.v[:k]), []
    for t in np.linspace(0, 1, 5):
        q = (np.sin((1 - t) * w) * start + np.sin(t * w) * ziel) / np.sin(w) * lage * h + m
        i = sbaum.query(q)[1]
        tief = ((q - schaedel[i]) * sno[i]).sum(1)
        P.append(q + sno[i] * np.maximum(dicke * f * .3 + (lage[:, 0] - 1.05) * h[0] * .5 - tief, 0)[:, None])
    ende, L = P[-1], laenge * f * rg.uniform(.55, 1.1, n)
    aus = norm(np.stack([np.sin(a), np.cos(a), 0 * a], 1))
    ph, wl = rg.uniform(0, TAU, (n, 2)), wild * .06 * f
    v = fig.koerper.v[fig.g(*RUMPF, 'oarm.L', 'oarm.R') > .5]
    baum, no = cKDTree(v), fig.koerper.normalen()[fig.g(*RUMPF, 'oarm.L', 'oarm.R') > .5]
    for t in np.linspace(0, 1, 7)[1:]:
        q = ende + aus * (.05 * f * np.sin(t * 2.4) * (1 + wild * rg.uniform(0, 1, (n, 1))))
        q[:, 2] -= L * t
        q[:, 0] += wl * np.sin(ph[:, 0] + t * 5) * t
        q[:, 1] += wl * np.cos(ph[:, 1] + t * 5) * t
        d, i = baum.query(q)
        tief = ((q - v[i]) * no[i]).sum(1)
        q += no[i] * np.maximum(.022 * f + .02 * f * rg.uniform(0, 1, n) - tief, 0)[:, None] * (d < .12 * f)[:, None]
        P.append(q)
    P = np.stack(P, 1)
    P[:, 1:-1] = (P[:, :-2] + 2 * P[:, 1:-1] + P[:, 2:]) / 4
    N = straenge(P, dicke * f * np.interp(np.linspace(0, 1, P.shape[1]), [0, .15, .7, 1], [.7, 1.1, .95, .12]))
    return fig.teil(name, kopfgewicht(fig, N, nacken, .22), st, kante=0)


def vollbart(fig, st, laenge=.16, n=420, dicke=.0058, breit=1., spitz=.35, schnauz=.09, saat=0, name='bart', voll=.02):
    """Dichter Bart: Strähnen von Wangen und Kinn, die nach unten zur Mitte zusammenlaufen; dazu ein hängender Schnauzer."""
    m, h = kopfmass(fig)
    f, rg = fig.h / 1.8, np.random.default_rng(saat)
    x, y, z = kopfraum(fig)
    a = fig.koerper.normalen()
    da = (z < -.50) & (y < .10) & (z > -1.30) & (np.abs(x) < 1.02) & ~((np.abs(x) < .30) & (z > -.86) & (y < -.6)) & (fig.g('kopf', 'kiefer', 'hals') > .5)
    fig.teil(name + '_grund', fig.huelle(da, .010, .005, 3), st, fein=1)
    i = rg.choice(np.where(da)[0], n)
    p = fig.koerper.v[i] + rg.normal(size=(n, 3)) * .003 * f
    P, L = [p], laenge * f * rg.uniform(.6, 1.1, n)
    r = norm(a[i] * .8 + (0, -.35, -.6))
    for t in np.linspace(0, 1, 7)[1:]:
        q = p + r * (L * np.minimum(t, .45))[:, None] + (a[i] * voll * f) * np.sin(np.pi * t)[..., None]
        q[:, 2] -= L * t ** 1.4 * .85
        q[:, 0] = m[0] + (q[:, 0] - m[0]) * (1 + .15 * (breit - 1) - spitz * t ** 1.5)
        q[:, 1] -= .02 * f * np.sin(np.pi * t)
        P.append(q + rg.normal(size=(n, 3)) * .006 * f * t)
    N = straenge(np.stack(P, 1), dicke * f * np.array([.9, 1.1, 1.1, 1., .85, .55, .1]))
    fig.teil(name, kopfgewicht(fig, N, 1.25, .30), st, kante=0)
    if schnauz:
        k = 46
        g = np.repeat([1, -1], k)
        t0 = rg.uniform(0, 1, 2 * k)
        nase = fig.koerper.v[fig.g('kopf', 'kiefer') > .5]
        q = nase[(np.abs((nase[:, 2] - m[2]) / h[2] + .60) < .06) & (np.abs(nase[:, 0]) < .4 * h[0])]
        y0 = q[:, 1].min()
        S0 = np.stack([g * (.04 + .22 * t0) * h[0], y0 + .10 * t0 * h[1] - .002 * f, m[2] - (.56 + .05 * rg.uniform(0, 1, 2 * k)) * h[2]], 1)
        P = []
        for t in np.linspace(0, 1, 6):
            seit = g * (.30 + .10 * t0) * h[0] * np.sin(t * 1.5)
            vor = np.full(2 * k, -.012 * f * np.sin(np.pi * t) + .10 * h[1] * t)
            ab = np.full(2 * k, -(.10 * t + .55 * t ** 2) * schnauz / .09 * h[2])
            P.append(S0 + np.stack([seit, vor, ab], 1) + rg.normal(size=(2 * k, 3)) * .0025 * f * t)
        N = straenge(np.stack(P, 1), dicke * f * np.array([.8, 1.1, 1.05, .9, .6, .1]))
        fig.teil(name + '_schnauz', kopfgewicht(fig, N, 1.3, .3), st, kante=0)


def fellstiefel(fig, leder, pelz, von=.40, bis=.90, n=420, laenge=.075, dicke=.0095, schnuere=(.18, .42, .66)):
    """Lederschuhe, darüber mit Riemen umschnürtes Fell um die Waden. von/bis: Anteil des Unterschenkels."""
    f = fig.h / 1.8
    stiefel(fig, leder, .45, .014)
    masken = 0
    for q in 'LR':
        k = 'uschenkel.' + q
        t = fig.laengs(k)
        m = (fig.g(k) > .4) & (t > von) & (t < bis)
        masken = masken + m
        fig.teil('wadenpelz.' + q, fig.huelle(m, .026, .010, 6), pelz)
        a, b = fig.G[k]
        r = np.percentile(np.linalg.norm(np.cross(fig.koerper.v[m] - a, richt(a, b)), axis=1), 75) + .034 * f
        L = np.linalg.norm(b - a)
        ringe = summe(ring(r * (1 - .10 * s), .0075 * f, 20, 6, 1.7).verschoben(0, 0, L * (von + (bis - von) * s)) for s in schnuere)
        fig.starr('schnuere.' + q, ringe.matrix(ausrichten((0, 0, 1), b - a), a), k, leder)
    quelle = Netz(fig.koerper.v + fig.koerper.normalen() * .024 * f, fig.koerper.f, fig.koerper.w)
    fell(fig, pelz, quelle, laenge, dicke, n, (0, 0, -1), masken, 5, .35, .45, 'wadenfell')


# ---------------------------------------------------------------- Bewegliches
def zerfetzt(netz, ab, saat=0, menge=.18, skala=9.):
    """Löcher und Risse unterhalb der Höhe ab, ohne schwebende Reste."""
    return ohne_inseln(_a.zerfetzt(netz, ab, saat, menge, skala))


def faellt(fig, staerke=.03, ab=.026):
    """Schwung für Röcke und Bahnen: liegt auf den Beinen auf (teile_a.faellt) und sinkt nie unter den Boden."""
    fn = _a.faellt(fig, staerke, ab)

    def g(ruhe, v, h, phase):
        d = fn(ruhe, v, h, phase)
        d[:, 2] += np.maximum(.012 + .010 * np.sin(ruhe[:, 0] * 40) - (v + d)[:, 2], 0)
        return d
    return g


def liegt(fig, ruhe, art='hinten', rechts=None, links=None, fuesse=0, sink=.03):
    """Tod wie teile_a.sterben, aber der Leib liegt in jedem Bild wirklich auf dem Boden."""
    fall = sterben(fig, ruhe, art, rechts, links)

    def seitlich(t):
        """Auf der linken Seite: Knie angezogen, der untere Arm liegt vor dem Leib."""
        k = fall(t)
        ende = Haltung(k).bein('L', vor=22, seit=-4, knie=38).bein('R', vor=48, seit=-10, knie=70)
        if links is None:
            ende.arm('L', vor=105, seit=2, beuge=30)
        return misch(k, ende, k.extra['fall'])
    return aufliegen(fig, seitlich if art == 'seite' else fall, sink, fuesse)


def mund_auf(h, grad=16):
    """Kiefer öffnen (Brüllen)."""
    return h.setz('kiefer').dreh('kiefer', 'x', grad)


def zottelfell(fig, st, quelle, laenge, dicke, n, richtung, wo, saat, name, stehen=.45, krause=.18):
    """Anliegendes, gestrichenes Fell auf einem Netz: die Büschel folgen der Fläche und sitzen überall gleich dicht, auch auf großen Maschen. wo: Maske der Punkte."""
    f, rg = fig.h / 1.8, np.random.default_rng(saat)
    t = np.array([(q[0], q[i], q[i + 1]) for q in quelle.f for i in range(1, len(q) - 1) if all(wo[j] for j in q)])
    v = quelle.v[t]
    flaeche = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)
    i, b = rg.choice(len(t), 4 * n, p=flaeche / flaeche.sum()), rg.dirichlet((1, 1, 1), 4 * n)
    streu = lambda x: (x[t[i]] * b[:, :, None]).sum(1)
    boden = SimpleNamespace(v=streu(quelle.v), w=streu(quelle.w), normalen=lambda: norm(streu(quelle.normalen())))
    netz = zotteln(boden, laenge * f, dicke * f, n, richtung, None, saat, krause, stehen, 4)
    return fig.teil(name, netz, st, kante=0)


def wolfshaube(fig, pelz, haar, haare=620, laenge=.090, saat=2):
    """Abgezogener Wolfskopf als Haube: der Schädel liegt flach auf dem Scheitel, die Reißzähne des Oberkiefers stehen über die Stirn vor,
    die Augen sind leer; hinten geht der Kopf in den Pelz über."""
    m, h = kopfmass(fig)
    f = fig.h / 1.8
    M = rot('x', 9) @ np.stack([v3(-1, 0, 0), v3(0, -1, 0), v3(0, 0, 1)], 1)
    o, mass = m + v3(0, .62, .80) * h, 1.10 * f
    vor = len(fig.teile)
    wolfskopf(fig, M, o, mass, pelz, feinheit=.011, auge=('#1a130c', '#0c0906', 0.))
    weg = ('wolfskiefer', 'zunge', 'zaehne_unten', 'gaumen', 'wolfsaugen')
    neu = [t for t in fig.teile[vor:] if t.name not in weg and not t.name.startswith('wolfsohr')]
    fig.teile = fig.teile[:vor] + neu

    def zu(v):
        """Abgezogen, nicht lebendig: kürzere, schmale Schnauze mit deutlichem Absatz unter der Stirn."""
        q = (np.asarray(v, float) - o) @ M / mass
        vorn_ = glattstufe(.17, .27, q[..., 1])
        q = q * np.stack([1.04 - .20 * vorn_, .76 + 0 * vorn_, .96 - .10 * vorn_], -1)
        q[..., 2] -= .020 * vorn_ * (q[..., 2] > -.02) - .010 * np.exp(-((q[..., 1] - .125) / .03) ** 2) * (q[..., 2] > 0)
        return q * mass @ M.T + o
    for t in neu:
        t.netz = Netz(zu(t.netz.v), t.netz.f, t.netz.w)
        if t.name == 'wolfsnase':
            t.netz.v = t.netz.v.mean(0) + (t.netz.v - t.netz.v.mean(0)) * .72
    schaedel = next(t for t in neu if t.name == 'wolfsschaedel').netz
    ort = lambda *p: zu(o + mass * (M @ v3(*p)))
    lider = summe(kugel((.024, .010, .0075), 12, 7).gedreht('y', g * 24).gedreht('z', g * 62).skaliert(f).matrix(np.eye(3), ort(g * .057, .192, .030)) for g in (1, -1))
    fig.starr('leere_augen', lider, 'kopf', S.glatt('#0b0706', .5))
    for g in (1, -1):
        R_ = rot('z', g * 24) @ rot('y', -g * 20) @ rot('x', -14)
        fig.starr(f'wolfsohr{g}', ohr(.120, .046, .8).skaliert(f).matrix(R_, ort(g * .066, .030, .060)), 'kopf', pelz)
    n = haube(fig, pelz, .98, .02, .10, 0, .75, 'wolfsnacken', saat, .05).netz
    k = len(n.v) // 2
    y = (n.v[:, 1] - m[1]) / h[1]
    streich = lambda p: norm(np.stack([p[:, 0] - m[0], .8 * (p[:, 1] - m[1]) + .5 * h[1], -.9 * h[2] + 0 * p[:, 0]], 1))
    zottelfell(fig, haar, n, laenge * 1.15, .0115, int(haare * .55), streich, (np.arange(len(n.v)) < k) & (y > -.70), saat, 'nackenzotteln', .55)
    stirn = ((schaedel.v - o) @ M)[:, 1] < .17 * mass * .86
    zottelfell(fig, haar, schaedel, laenge * .70, .0090, int(haare * .38), (0, 1, -.35), stirn, saat + 1, 'stirnfell', .38)


def pelzumhang(fig, pelz, haar, oben=.845, unten=.52, weite=.10, haare=1100, laenge=.120, dicke=.0125, saat=4, tatzen=True, offen=70, name='pelzumhang', mitarm=.55):
    """Schweres Fell um die Schultern, hinten länger als vorn, über der Brust mit den Pfoten verknotet."""
    f = fig.h / 1.8
    n = schulterkragen(fig, pelz, oben, .70, weite, .050, 7, 0, .03, mitarm, name, .010, 60, 9, saat, offen).netz
    k = len(n.v) // 2
    aussen = np.arange(len(n.v)) < k
    zottelfell(fig, haar, n, laenge, dicke, int(haare * .55), lambda p: norm(p * (1, 1, 0)) * .5 + (0, 0, -1), aussen, saat, name + '_zotteln', .42)
    if unten < .70:
        r = fig.umhang(.80, unten, .40, .50, .10, 5, .02, .012, saat, .07, 30, 14)
        r.v[:, 1] += .055 * f
        fig.teil(name + '_ruecken', r, pelz, schwung=wehen(.02))
        k = len(r.v) // 2
        q = r.normalen()[:, 1] > .1
        zottelfell(fig, haar, r, laenge * 1.1, dicke, int(haare * .45), (0, .15, -1), q, saat + 1, name + '_rueckenzotteln', .40).schwung = wehen(.02)
    if tatzen:
        y0 = fig._bund(fig.z(.755), np.radians(np.linspace(-20, 20, 9)))[4]
        for g in (1, -1):
            P = np.array([(g * .185, -.045 * f - y0 * .45, fig.z(.815)), (g * .10, -y0 - .045 * f, fig.z(.775)), (g * .015, -y0 - .060 * f, fig.z(.752)), (-g * .055, -y0 - .060 * f, fig.z(.700)), (-g * .070, -y0 - .066 * f, fig.z(.672))])
            P[:, 0] *= f
            t = rohr(P, np.array([.030, .030, .025, .020, .026]) * f, 9, 22, 1.35)
            kralle = lambda j: [P[-1] + v3(j * a, b, c) * f for a, b, c in ((.011, -.004, -.018), (.014, -.014, -.045), (.014, -.008, -.066))]
            krall = summe(rohr(kralle(i - 1.5), [.0055 * f, .0045 * f, .0006], 6, 5) for i in range(4))
            t = fig.starr(f'pfote{g}', t.genarbt(.004 * f, 22), 'brust', pelz).netz
            fell(fig, haar, t, .045, .0060, 70, lambda p: norm(P[-1] - P[0]) + 0 * p, None, saat, .3, .4, f'pfotenfell{g}')
            fig.starr(f'pfotenkrallen{g}', krall, 'brust', S.knochen('#5a4c3a', '#2a2118'))


def kalkhaar(fig, st, n=58, laenge=.17, dicke=.013, saat=1, name='kalkhaar'):
    """Mit Kalk gesteiftes Haar: verklebte Büschel, die vom Schädel steif nach hinten oben stehen, jedes in zwei, drei Spitzen zerfasert."""
    m, h = kopfmass(fig)
    f, rg = fig.h / 1.8, np.random.default_rng(saat)
    kappe = haarkappe(fig, st, .012, .56, name + '_kappe').netz
    k = len(kappe.v) // 2
    v, a = kappe.v[:k], kappe.normalen()[:k]
    q = (v - m) / h
    wahl = np.where((q[:, 2] > -.35) & (q[:, 1] > -1.05))[0]
    orte = [wahl[np.argmax(q[wahl, 2] - q[wahl, 1])]]                     # möglichst gleichmäßig über den Schädel verteilen
    for _ in range(n - 1):
        orte.append(wahl[np.argmax(np.min(np.linalg.norm(v[wahl][:, None] - v[orte][None], axis=2), 1))])
    stacheln = []
    for i in orte:
        r = norm(a[i] * .55 + (0, .80, .30) + rg.normal(size=3) * .14)
        L = laenge * f * rg.uniform(.55, 1.2) * (.45 + .55 * glattstufe(-.9, .5, q[i, 1]))
        for j in range(3):
            w = norm(r + rg.normal(size=3) * .20)
            P = [v[i] - a[i] * .010 * f, v[i] + r * L * .45, v[i] + r * L * .5 + w * L * rg.uniform(.35, .6) + (0, 0, -.03 * f)]
            stacheln.append(rohr(P, np.array([1.1, .85, .10]) * dicke * f, 5, 7, 1.2))
    return fig.starr(name, summe(stacheln).genarbt(.003 * f, 45, saat), 'kopf', st)


def vereinfacht(netz, zelle):
    """Gröberes Netz: alle Punkte einer Zelle (Kantenlänge in Metern) werden zu einem."""
    _, i, nr = np.unique(np.round(netz.v / zelle).astype(int), axis=0, return_index=True, return_inverse=True)
    nr = nr.ravel()
    v = np.zeros((len(i), 3))
    np.add.at(v, nr, netz.v)
    v /= np.bincount(nr)[:, None]
    f = []
    for t in netz.f:
        q = [k for j, k in enumerate(nr[list(t)]) if k != nr[t[j - 1]]]
        if len(set(q)) > 2:
            f.append(tuple(q))
    return Netz(v, f)


def kleiner_schaedel(k=1., zelle=.013):
    """Menschenschädel mit wenigen Punkten, Mitte im Ursprung, schaut nach -y."""
    d = np.load(HIER + '/basis/schaedel.npz')
    n = vereinfacht(Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']]), zelle)
    n.v -= n.v.mean(0)
    return n.skaliert(k)


def loest_sich(ursprung, M, ort, bogen=.0, von=.05, bis=.80):
    """Schwung für Getragenes, das beim Sterben (extra 'fall') vom Leib fällt und neben ihm liegen bleibt.
    ursprung: Mitte in der Ruhelage, M/ort: Lage am Ende in Figurenkoordinaten, bogen: wie hoch es dabei springt."""
    ursprung, M, ort = np.asarray(ursprung, float), np.asarray(M, float), np.asarray(ort, float)

    def fn(ruhe, v, h, phase):
        b = glattstufe(von, bis, h.extra.get('fall', 0.))
        if b <= 0:
            return np.zeros_like(v)
        lokal = ruhe - ursprung
        A_, _, _, _ = np.linalg.lstsq(np.c_[lokal, np.ones(len(lokal))], v, rcond=None)   # jetzige Lage am Körper
        U, _, V = np.linalg.svd(A_[:3].T * (1 - b) + M * b)
        R_ = U @ np.diag([1, 1, np.linalg.det(U @ V)]) @ V
        return lokal @ R_.T + A_[3] * (1 - b) + ort * b + v3(0, 0, bogen * 4 * b * (1 - b)) - v
    return fn


def perlenkette(fig, name, punkte, r, st, unterlage, ab=.0, weit=2.05, gross=(), knochen=('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R', 'hals')):
    """Holzperlen auf einer Schnur, die auf Haut und Kleidung (unterlage: Netze) aufliegt. punkte: Verlauf in Metern bei 1,8 m Größe, gross: {Nummer: Faktor}."""
    f = fig.h / 1.8
    P = kurve(np.asarray(punkte, float) * f, 240)
    v = np.vstack([n.v for n in unterlage])
    no = np.vstack([n.normalen() for n in unterlage])
    baum = cKDTree(v)
    for _ in range(3):
        d, i = baum.query(P, 8)
        aus = norm(no[i].mean(1))
        aus = aus * np.sign((aus * (P - (0, .02 * f, 0)) * (1, 1, 0)).sum(1))[:, None]
        hoch = ((v[i] - P[:, None]) * aus[:, None]).sum(2).max(1)
        P = P + aus * (hoch + (r + ab) * f)[:, None]
        for _ in range(6):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(s[-1] / (r * weit * f))
    orte = np.stack([np.interp((np.arange(n) + .5) / n * s[-1], s, P[:, k]) for k in range(3)], 1)
    rg = np.random.default_rng(n)
    perlen = summe(kugel(np.array([1, 1, .92]) * r * f * dict(gross).get(i, 1.) * rg.uniform(.93, 1.05), 10, 7, q) for i, q in enumerate(orte))
    fig.teil(name + '_schnur', fig.mit_gewicht(rohr(P[::6], .0045 * f, 5, 60), 3, knochen), S.tuch('#2a211a', '#120d0a'))
    return fig.teil(name, fig.mit_gewicht(perlen, 3, knochen), st)


def strick(fig, name, hoehe, st, r=.014, ab=.05, n=2):
    """Gedrehter Strick um den Leib; gibt den Knotenort vorn zurück."""
    f = fig.h / 1.8
    w = np.linspace(0, TAU, 40)
    q = fig._bund(fig.z(hoehe), w, ab * f)
    N = summe(zopf(np.stack([np.sin(w) * q, -np.cos(w) * q, fig.z(hoehe) + ((i - (n - 1) / 2) * r * 2.1 + .006 * np.sin(w * 2 + i)) * f], 1), r * f, 34, 220, 1.) for i in range(n))
    fig.teil(name, fig.mit_gewicht(N, 3, ['huefte', 'bauch']), st)
    return v3(0, -q[0], fig.z(hoehe))


# ---------------------------------------------------------------- Zwerge
def zwerg(hoehe=1.34, haut=None, gesicht=None, dick=1., fein=1):
    """Zwerg: Schädel eines ausgewachsenen Mannes auf einem Leib wie ein Fass, kurze Säulenbeine, Pranken."""
    zuege = gesicht or Gesicht().nase(.38, 1.0, .05).braue(1.2, .5).wangen(.35, .7).alt(.45).kinn(.1, .6)
    fig = Mensch('mann', hoehe=hoehe, haut=haut or S.haut('#a87a62', '#97523f', '#4a2f24', .65, .8, falten=.6), formen=zuege, fein=fein, masse={
        'kopf': 1.42, 'hals': (.42, 1.85), 'schluessel': (1.30, 1.55), 'oarm': (.92, 1.72 * dick), 'uarm': (.92, 1.72 * dick), 'hand': 1.72,
        'brust': (.95, 1.52 * dick, 1.58 * dick), 'bauch': (.85, 1.56 * dick, 1.72 * dick), 'huefte': (.95, 1.48 * dick, 1.45 * dick),
        'oschenkel': (.60, 1.55), 'uschenkel': (.60, 1.65), 'fuss': 1.62})
    finger_eng(fig, .3)
    return fig


def pendelt(fig, knochen, ort, grad=12, boden=.03):
    """Schwung für Hängendes aus mehreren Teilen (Lampe, Kessel): hängt lotrecht unter dem Punkt ort (Ruhelage, Meter) und schaukelt; am Boden bleibt es liegen."""
    ort = np.asarray(ort, float)

    def fn(ruhe, v, h, phase):
        fall = h.extra.get('fall', 0.)
        S_ = rot('x', grad * np.sin(TAU * phase) * (1 - fall)) @ rot('y', grad * .6 * np.sin(TAU * phase + 1.3) * (1 - fall))
        neu = fig.punkt(knochen, ort) + (ruhe - ort) @ S_.T
        neu[:, 2] += max(0., boden - neu[:, 2].min())
        return neu - v
    return fn


# ---------------------------------------------------------------- Gerät und Bedienung
class Gespann:
    """Karren, Geschütz und Mann als eine Figur. glieder: [(Figur oder Geraet, Maßstab)]; Haltung ist die Liste [(haltung, Drehmatrix, Ort)] in gleicher Reihenfolge (Meter)."""
    def __init__(s, hoehe, *glieder):
        s.h, s.glieder = hoehe, glieder
        s.teile = [T for g in glieder for T in g[0].teile]

    def punkte(s, hs, phase=0.):
        return [v * k @ np.asarray(M).T + np.asarray(t, float) for (fig, k), (h, M, t) in zip(s.glieder, hs) for v in fig.punkte(h, phase)]


def geschoben(M, t, drehpunkt=(0, 0, 0)):
    """Drehung M um einen Punkt, danach Versatz t → (M, Ort)."""
    p = np.asarray(drehpunkt, float)
    return M, p - M @ p + np.asarray(t, float)


def ohne_inseln(netz, mindestens=.04):
    """Entfernt lose Fetzen, die beim Zerreißen übrig bleiben (kleiner als der Anteil mindestens an allen Punkten)."""
    n = len(netz.v)
    kante = np.array([(t[i - 1], t[i]) for t in netz.f for i in range(len(t))])
    gruppe = connected_components(coo_matrix((np.ones(len(kante)), (kante[:, 0], kante[:, 1])), (n, n)), False)[1]
    return netz.teil(np.bincount(gruppe)[gruppe] >= mindestens * n)


def neu_gegriffen(fig, q, teile, k, dreh):
    """Dieselbe Waffe, um ihren Stiel gedreht in der Faust (für Kartenbilder, damit das Blatt dem Betrachter die Breitseite zeigt)."""
    namen = {t[0] for t in teile}
    fig.teile = [t for t in fig.teile if t.name not in namen]
    gib_fest(fig, q, teile, k, dreh)
