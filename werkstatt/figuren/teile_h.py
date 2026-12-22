"""Gemeinsames der Flieger: faltbare Schwingen mit Fingerknochen, Werkstoffe für Flughaut und Feuer, Köpfe, Krallen, Kämme,
Decken und Panzer auf Körperflächen, Flug- und Sturzbewegungen. Maße in Feldern (1 = ein Feld), Blick nach -Y, links = +X."""

from kit import *
from kit.bauwerk import summe
from scipy.spatial import cKDTree

HOCH = v3(0, 0, 1)


# ---------------------------------------------------------------- Werkstoffe
@S._merk
def membran(farbe='#6f5c44', dunkel='#2b221a', team=False, licht=0.35, loch=0.0, skala=1.0, bemalt=None):
    """Dünne Flughaut: Flecken, Adern, Falten; Gegenlicht scheint durch. loch 0..1: Löcher und Fraß. team: ganz in dunkler Teamfarbe.
    bemalt (innen, aussen): abgewetzte Kriegsfarbe in Teamfarbe zwischen diesen Abständen vom Rumpf."""
    b = S.Bau('membran')
    n = b.rausch(5 * skala, 5, 0.62)
    fein = b.stufe(b.rausch(34 * skala, 3), 0.52, 0.75)
    wirr = b.n(
        'ShaderNodeVectorMath',
        {
            0: b.ort(),
            1: b.n(
                'ShaderNodeVectorMath',
                {0: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 9 * skala}).outputs[1], 1: (0.10, 0.10, 0.10)},
                operation='MULTIPLY',
            ).outputs[0],
        },
        operation='ADD',
    ).outputs[0]
    ader = b.stufe(b.zellen(8 * skala, 'DISTANCE_TO_EDGE', 0, wirr), 0.05, 0.0)

    def farben(hell, tief, schwarz):
        c = b.misch(b.stufe(n, 0.34, 0.70), hell, tief)
        c = b.misch(b.math('MULTIPLY', ader, 0.55), c, tief)
        return b.misch(b.math('MULTIPLY', fein, 0.35), c, schwarz)

    grau = ('#a6a6a6', '#505050', '#3a3a3a')
    maske = None
    if bemalt:
        x = b.math('ABSOLUTE', b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs[0])
        x = b.math('ADD', x, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(7 * skala, 5, 0.7), 0.5), 0.22))
        i, a = bemalt
        band = b.math('MULTIPLY', b.stufe(x, i, i + 0.03), b.stufe(x, a + 0.03, a))
        maske = b.math('MULTIPLY', band, b.stufe(b.rausch(26 * skala, 4, 0.7), 0.70, 0.56))
        c = b.misch(maske, farben(farbe, dunkel, '#1a100c'), farben(*grau))
    else:
        c = farben(*grau) if team else farben(farbe, dunkel, '#1a100c')
    loecher = (
        b.stufe(
            b.math('ADD', b.math('MULTIPLY', b.rausch(6.5 * skala, 3, 0.55, 0.5), 0.75), b.math('MULTIPLY', b.rausch(24 * skala, 3), 0.25)),
            0.30 + 0.22 * loch,
            0.315 + 0.22 * loch,
        )
        if loch
        else None
    )
    m = b.fertig(
        c, 0.62, relief=b.math('ADD', b.math('MULTIPLY', ader, 0.8), n), relief_staerke=0.4, relief_weit=0.01, team='haupt' if team else None
    )
    p = b.aus.inputs[0].links[0].from_socket
    mix = b.n('ShaderNodeMixShader', {0: licht, 1: p, 2: b.n('ShaderNodeBsdfTranslucent', {'Color': c}).outputs[0]}).outputs[0]
    if loch:
        mix = b.n('ShaderNodeMixShader', {0: loecher, 1: b.n('ShaderNodeBsdfTransparent').outputs[0], 2: mix}).outputs[0]
    b.t.links.new(mix, b.aus.inputs[0])
    if bemalt:
        b.setz(next(k for k in b.t.nodes if k.type == 'OUTPUT_AOV'), 0, b.n('ShaderNodeCombineColor', {0: maske, 1: 0.0, 2: 0.0}).outputs[0])
    return m


@S._merk
def drachenhaut(farbe='#5e4a30', hell='#8c7650', dunkel='#1d150d', skala=52.0, rauh=0.52, kamm=1.0):
    """Schuppenhaut aus kleinen gewölbten Schuppen: jede eigen getönt, in der Fuge dunkel, auf den Rücken der Schuppen abgewetzt."""
    b = S.Bau('drachenhaut')
    p = b.n('ShaderNodeMapping', {0: b.ort(), 3: (1.0, 0.72, 1.0)}).outputs[0]
    v = b.zellen(skala, 'DISTANCE_TO_EDGE', 0, p, 0.75)
    z = b.n('ShaderNodeSeparateColor', {0: b.zellen(skala, 'F1', 1, p, 0.75)}).outputs[0]
    n = b.rausch(4.5, 5, 0.62)
    c = b.misch(b.stufe(b.math('ADD', n, b.math('MULTIPLY', b.math('SUBTRACT', z, 0.5), 0.30)), 0.36, 0.68), farbe, hell)
    c = b.misch(b.math('MULTIPLY', b.stufe(b.rausch(15, 4, 0.65), 0.52, 0.72), 0.55), c, dunkel)
    c = b.misch(b.stufe(v, 0.10, 0.0), c, dunkel)
    c = S._schmutz(b, c, '#120d09', 0.75, 0.09)
    return b.fertig(c, rauh, relief=b.stufe(v, 0, 0.30), relief_staerke=0.55 * kamm, relief_weit=0.010)


@S._merk
def feuer(farbe='#e8480c', kern='#ffb44a', staerke=2.6, skala=7.0, dicht=0.85):
    """Flamme: innen hell und dicht, zum Rand hin durchsichtig und ausgefranst."""
    b = S.Bau('feuer')
    f = b.n('ShaderNodeLayerWeight', {'Blend': 0.5}).outputs['Facing']
    n = b.rausch(skala, 5, 0.65, 0.8)
    mitte = b.math('SUBTRACT', 1.0, f)
    a = b.stufe(b.math('ADD', b.math('MULTIPLY', mitte, 0.9), b.math('MULTIPLY', b.math('SUBTRACT', n, 0.5), 1.1)), 0.10, 0.75, 0.0, dicht)
    c = b.misch(b.stufe(b.math('ADD', b.math('MULTIPLY', mitte, 0.6), b.math('MULTIPLY', n, 0.5)), 0.35, 0.85), farbe, kern)
    return b.fertig('#080302', 0.9, glut=b.math('MULTIPLY', b.math('ADD', mitte, 0.25), staerke), glutfarbe=c, alpha=a)


@S._merk
def glutriss(kruste='#241c19', hell='#4a3e38', skala=4.0, breit=0.035, menge=0.5, staerke=2.6, fleck=2.2, durchschein=0.0):
    """Erkaltetes Lavagestein: dunkle, rissige Kruste; nur in einigen Rissen (menge 0..1, Flecken der Größe fleck) glimmt es noch tiefrot bis orange.
    durchschein: Anteil Gegenlicht für dünne Krustenhaut."""
    b = S.Bau('lava')
    p = b.n(
        'ShaderNodeVectorMath',
        {
            0: b.ort(),
            1: b.n(
                'ShaderNodeVectorMath',
                {0: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': skala * 1.1, 'Detail': 5.0}).outputs[1], 1: (0.45, 0.45, 0.45)},
                operation='MULTIPLY',
            ).outputs[0],
        },
        operation='ADD',
    ).outputs[0]
    v = b.zellen(skala, 'DISTANCE_TO_EDGE', 0, p)
    n = b.rausch(15, 6, 0.66)
    wo = b.stufe(b.rausch(fleck, 3, 0.5), 0.64 - 0.30 * menge, 0.78 - 0.30 * menge)
    riss = b.math('MULTIPLY', b.stufe(v, breit, 0.0), wo)
    c = b.misch(b.stufe(n, 0.34, 0.70), kruste, hell)
    c = b.misch(b.math('MULTIPLY', b.kante(0.012), 0.4), c, '#7d6f66')
    c = b.misch(b.stufe(v, breit * 0.9, 0.0), c, '#0a0605')
    c = b.misch(b.math('MULTIPLY', b.stufe(v, breit * 4, breit), b.math('MULTIPLY', wo, 0.6)), c, '#4a1408')
    c = S._schmutz(b, c, '#0c0807', 0.7, 0.08)
    farbe = b.misch(b.stufe(riss, 0.20, 0.75), '#a81402', '#f04a08')
    farbe = b.misch(b.stufe(riss, 0.75, 1.0), farbe, '#ff9a34')
    m = b.fertig(
        c,
        0.88,
        relief=b.math('ADD', b.math('MULTIPLY', b.stufe(v, 0.0, breit * 3), 1.2), b.math('MULTIPLY', n, 0.8)),
        relief_staerke=0.7,
        relief_weit=0.02,
        glut=b.math('MULTIPLY', b.math('POWER', riss, 1.4), staerke),
        glutfarbe=farbe,
    )
    if durchschein:
        q = b.aus.inputs[0].links[0].from_socket
        b.t.links.new(
            b.n('ShaderNodeMixShader', {0: durchschein, 1: q, 2: b.n('ShaderNodeBsdfTranslucent', {'Color': '#7a2a12'}).outputs[0]}).outputs[0],
            b.aus.inputs[0],
        )
    return m


# ---------------------------------------------------------------- Flächen entlang einer Körperachse
class Achse:
    """Mittellinie eines Körpers in der Ebene x = 0. Rechnet die Haut in (Länge 0..1, Winkel, Radius) um: Grundlage für Decken, Kragen, Bauchschilde, Panzer.
    Winkel: 0 = oben, 90 = links (+X), 180 = unten."""

    def __init__(s, netz, punkte, weit=0.4, n=120):
        s.q = netz
        s.C = kurve(punkte, n)
        T = norm(np.gradient(s.C, axis=0))
        s.X = v3(1, 0, 0)
        s.U = np.cross(T, s.X)
        s.T = T
        s.n = n
        s.L = np.linalg.norm(np.diff(s.C, axis=0), axis=1).sum()
        _, i = cKDTree(s.C).query(netz.v)
        d = netz.v - s.C[i]
        x, u = d[:, 0], (d * s.U[i]).sum(1)
        r = np.hypot(x, u)
        laengs = np.abs((d * T[i]).sum(1))
        m = (r < weit) & (laengs < 0.06)
        s.r = r[m]
        a = np.arctan2(x, u)[m]
        q = np.stack([i[m] / (n - 1) * s.L, a * s.r.mean()], 1)
        um = TAU * s.r.mean()
        s.rm = s.r.mean()
        s.baum = cKDTree(np.vstack([q, q + (0, um), q - (0, um)]))

    def punkte(s, t, w, ab=0.0):
        """Punkte über der Haut: t Längen 0..1, w Winkel in Grad (gleich geformte Felder), ab Abstand."""
        t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float))
        a = np.radians(w)
        _, j = s.baum.query(np.stack([t * s.L, a * s.rm], -1), 6)
        r = s.r[j % len(s.r)].max(-1)
        x = t * (s.n - 1)
        i = np.clip(x.astype(int), 0, s.n - 2)
        f = (x - i)[..., None]
        C = s.C[i] * (1 - f) + s.C[i + 1] * f
        U = norm(s.U[i] * (1 - f) + s.U[i + 1] * f)
        return C + (r + ab)[..., None] * (np.cos(a)[..., None] * U + np.sin(a)[..., None] * s.X)

    def feld(s, t0, t1, w0, w1, ab=0.012, nt=10, nw=20, dicke=0.006, glatt=2, falten=0.0, zahl=5, zipfel=0.0, saat=1):
        """Tuch oder Blech auf der Haut von t0..t1 und w0..w1. falten: Wellen zum Saum (|w| groß), zipfel: ausgefranster Saum (Grad). ab: Zahl oder (vorn, hinten) für schuppig überlappende Schienen."""
        rg = np.random.default_rng(saat)
        T = np.linspace(t0, t1, nt)
        u = np.linspace(-1, 1, nw)
        W = np.zeros((nt, nw))
        m, h = (w0 + w1) / 2, (w1 - w0) / 2
        for i in range(nt):
            W[i] = m + h * u * (1 + zipfel / max(1, abs(h)) * (np.sin(i * 2.4 + saat) * 0.5 + rg.uniform(-0.5, 0.5)))
        P = s.punkte(T[:, None], W, np.linspace(*ab, nt)[:, None] if np.ndim(ab) else ab)
        for _ in range(glatt):
            Q = P.copy()
            Q[1:-1] = (P[:-2] + P[2:]) / 2
            P = P * 0.5 + Q * 0.5
            Q = P.copy()
            Q[:, 1:-1] = (P[:, :-2] + P[:, 2:]) / 2
            P = P * 0.5 + Q * 0.5
        N = gitter(P)
        a = N.normalen()
        aus = np.repeat((P - P.mean((0, 1)))[None], 1, 0).reshape(-1, 3)
        if (a * aus).sum() < 0:
            N.f = [f[::-1] for f in N.f]
            a = -a
        if falten:
            k = (np.abs(u) ** 1.5)[None] * np.sin(np.linspace(0, zahl * np.pi, nt) + saat)[:, None]
            N.v += a * (k * falten).reshape(-1, 1)
        return N.verdickt(dicke)

    def ring(s, t, breite=0.05, dicke=0.012, ab=0.008, nw=56, nt=4):
        """Geschlossener Kragen oder Gurt um den Körper."""
        P = s.punkte(np.linspace(t - breite / 2 / s.L, t + breite / 2 / s.L, nt)[None], (np.arange(nw) / nw * 360)[:, None], ab)
        P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        N = gitter(P, True)
        a = N.normalen()
        c = N.v.mean(0)
        if (a * (N.v - c)).sum() < 0:
            N.f = [f[::-1] for f in N.f]
        return N.verdickt(-dicke)


def geheftet(w, netz, quelle=None):
    return w.gewichte_von(netz, quelle)


def aufsetzen(w, name, stuecke, stoff, quelle=None, **kw):
    """Viele starre Stücke [(Netz, Ort)] auf die Haut setzen: jedes übernimmt als Ganzes die Gewichte der Haut an seinem Ort."""
    q = quelle or w.netz
    b = cKDTree(q.v)
    r = []
    for n, o in stuecke:
        _, i = b.query(np.asarray(o, float))
        n = n.kopie()
        n.w = np.repeat(q.w[i][None], len(n.v), 0)
        r.append(n)
    N = Netz(np.vstack([n.v for n in r]), [], np.vstack([n.w for n in r]))
    k = 0
    for n in r:
        N.f += [tuple(i + k for i in f) for f in n.f]
        k += len(n.v)
    return w.teil(name, N, stoff, **kw)


def beidseits(w, name, netz, stoff, **kw):
    """Netz mit Gewichten links anbringen und nach rechts spiegeln."""
    w.teil(name + '.L', netz, stoff, **kw)
    q = netz.gespiegelt()
    W = np.zeros_like(netz.w)
    for a, i in w.ix.items():
        b = a[:-2] + {'.L': '.R', '.R': '.L'}[a[-2:]] if a[-2:] in ('.L', '.R') else a
        W[:, w.ix[b]] = netz.w[:, i]
    q.w = W
    return w.teil(name + '.R', q, stoff, **kw)


def spiegel(netz):
    return netz + netz.gespiegelt()


# ---------------------------------------------------------------- Formen
def strang(w, namen, punkte, radien):
    """Kapselkette: Knochen namen[i] liegt zwischen punkte[i] und punkte[i+1]; radien je Punkt."""
    for n, a, b, ra, rb in zip(namen, punkte, punkte[1:], radien, radien[1:]):
        w.form(n, 'kapsel', a, b, ra, rb)


def kette(namen, punkte, eltern=None):
    """Knochenliste für Wesen aus aufeinanderfolgenden Punkten."""
    r = []
    for n, a, b in zip(namen, punkte, punkte[1:]):
        r.append((n, eltern, a, b))
        eltern = n
    return r


def haut_aus(w, name, stoff, formen, **kw):
    """Eigenes, feineres Netz (Kopf, Kiefer) aus eigenen Formen, ohne die Körperhaut zu verdrängen."""
    alt, q = w.formen, getattr(w, 'netz', None)
    w.formen = []
    for f in formen:
        w.form(*f[:2], *f[2:], spiegel=abs(f[2][0]) > 1e-6 and not f[0].endswith(('.L', '.R')))
    t = w.koerper(name, stoff, **kw)
    w.formen = alt
    if q is not None:
        w.netz = q
    return t


def horn(punkte, r, rillen=0, n=10, laengs=26, spitz=0.04):
    """Horn oder Dorn entlang einer Kurve, mit Wachstumsringen."""
    t = np.linspace(0, 1, laengs)
    rr = r * (1 - t) ** 0.75 * (1 + (0.10 * np.sin(t * rillen * TAU) if rillen else 0)) + r * spitz * (1 - t)
    return rohr(punkte, rr, n, laengs)


def kralle(ort, richtung, lang, r, krumm=0.5, n=7, unten=(0, 0, -1)):
    """Krumme Kralle: beginnt in richtung und biegt sich nach unten."""
    o = np.asarray(ort, float)
    d = norm(np.asarray(richtung, float))
    u = np.asarray(unten, float)
    return rohr(
        [o - d * r * 0.6, o + d * lang * 0.45 + u * lang * 0.02, o + d * lang * (1 - krumm * 0.35) + u * lang * krumm], [r, r * 0.72, r * 0.08], n, 8
    )


def zacke(hoehe, laenge, dicke=0.02, neig=0.6):
    """Rückenstachel: flache, nach hinten geneigte Platte. Fuß am Ursprung, Höhe in z, nach hinten = +y."""
    return umriss(
        [
            (-laenge * 0.5, -hoehe * 0.12),
            (laenge * 0.5, -hoehe * 0.12),
            (laenge * 0.5 * (1 + neig * 0.4), hoehe * 0.35),
            (neig * hoehe + laenge * 0.15, hoehe),
            (laenge * -0.12, hoehe * 0.5),
        ],
        dicke,
        dicke * 0.35,
    ).gedreht('z', 90)


def zahnreihe(kurve_, richtung, n, lang, r, saat=0, biss=(0, 0, 0)):
    """Zähne entlang einer Kurve; vorn die längeren."""
    rg = np.random.default_rng(saat)
    K = kurve(kurve_, n)
    return summe(
        [
            zylinder(
                p,
                p + (np.asarray(richtung, float) + np.asarray(biss, float) * t) * lang * rg.uniform(0.6, 1.15) * (1.25 - 0.55 * t),
                r * (1.1 - 0.3 * t),
                r * 0.08,
                6,
            )
            for p, t in zip(K, np.linspace(0, 1, n))
        ]
    )


def kamm(w, achse, t0, t1, n, hoch, stoff, quelle=None, dicke=0.018, neig=0.6, name='kamm', seite=0.0, winkel=0.0):
    """Reihe von Stacheln auf dem Rücken. hoch(t 0..1) → Höhe."""
    r = []
    for i, t in enumerate(np.linspace(t0, t1, n)):
        h = hoch((t - t0) / (t1 - t0))
        j = int(t * (achse.n - 1))
        o = achse.punkte(np.array([t]), np.array([winkel]), -0.004)[0]
        T, U = achse.T[j], achse.U[j]
        a = np.radians(winkel)
        aus = np.cos(a) * U + np.sin(a) * achse.X
        M = np.stack([np.cross(-T, aus), -T, aus], 1)
        r.append((zacke(h, h * 0.85, dicke, neig).matrix(M, o), o))
    return aufsetzen(w, name, r, stoff, quelle or achse.q, kante=30)


def schilde(w, achse, orte, stoff, name='schilde', lang=0.09, breit=0.07, dicke=0.014, heben=8, saat=0, quelle=None):
    """Große Einzelschuppen auf der Haut: orte = [(t, winkel, größe)], Spitze nach hinten."""
    rg = np.random.default_rng(saat)
    r = []
    for t, wi, g in orte:
        j = int(np.clip(t, 0, 1) * (achse.n - 1))
        o = achse.punkte(np.array([t]), np.array([wi]), 0.0)[0]
        a = np.radians(wi)
        aus = np.cos(a) * achse.U[j] + np.sin(a) * achse.X
        T = -achse.T[j]
        q = np.cross(aus, T)
        l, b = lang * g, breit * g
        P = umriss(
            [
                (-b * 0.42, -l * 0.35),
                (b * 0.42, -l * 0.35),
                (b * 0.5, l * 0.10),
                (b * 0.22, l * 0.48),
                (0, l * 0.66),
                (-b * 0.22, l * 0.48),
                (-b * 0.5, l * 0.10),
            ],
            dicke * g,
            dicke * 0.4 * g,
            lambda x, z: x * x * 3.2 / max(b, 0.01) * 0.5,
        )
        P = P.gedreht('x', heben + rg.uniform(-3, 3)).gedreht('y', rg.uniform(-5, 5))
        r.append((P.matrix(np.stack([-q, -aus, T], 1), o), o))
    return aufsetzen(w, name, r, stoff, quelle or achse.q, kante=30)


# ---------------------------------------------------------------- Schwingen
def schwingen(schulter, ellbogen, hand, finger, eltern='brust'):
    """Knochen einer faltbaren Schwinge: fl1 Oberarm, fl2 Unterarm, fi1 … Finger (fi1 = Flügelspitze)."""
    return [('fl1.L', eltern, schulter, ellbogen), ('fl2.L', 'fl1.L', ellbogen, hand)] + [
        (f'fi{i + 1}.L', 'fl2.L', hand, f) for i, f in enumerate(finger)
    ]


def flughaut(
    w,
    haut_,
    bein,
    ansatz,
    r=0.02,
    bucht=0.30,
    sack=0.10,
    bogen=0.09,
    vorn=0.30,
    nu=9,
    nv=13,
    dick=0.004,
    eltern='brust',
    hinten='huefte',
    daumen=1.0,
    arm=True,
    fransen=0.0,
    saat=0,
    kralle_=None,
):
    """Bespannt die Schwinge: Felder zwischen den Fingern, das große Feld am Rumpf und die Vorderhaut. ansatz: hinterster Punkt am Rumpf.
    bucht: Einbuchtung des Saums, sack: Durchhang, bogen: Biegung der Finger nach vorn, fransen: zerfetzter Saum."""
    G = w.G
    S0, E, H = G['fl1.L'][0], G['fl1.L'][1], G['fl2.L'][1]
    nf = sum(k.startswith('fi') and k.endswith('.L') for k in w.namen)
    F = [G[f'fi{i + 1}.L'][1] for i in range(nf)]
    A = np.asarray(ansatz, float)
    K = len(w.namen)
    rg = np.random.default_rng(saat)

    def eins(name):
        e = np.zeros(K)
        e[w.ix[name]] = 1
        return e

    f1, f2, br, hu = eins('fl1.L'), eins('fl2.L'), eins(eltern), eins(hinten)
    fw = [eins(f'fi{i + 1}.L') for i in range(nf)]
    t = np.linspace(0, 1, nv)

    def finger(i, t):
        d = F[i] - H
        L = np.linalg.norm(d)
        v = norm(np.cross(d, HOCH))
        return (
            H
            + np.multiply.outer(t, d)
            + np.multiply.outer(np.sin(np.pi * np.asarray(t) ** 0.85), (v * bogen * (1 - 0.25 * i) + HOCH * bogen * 0.35) * L)
        )

    def handnah(t):
        return glattstufe(0.0, 0.10, t)

    N = Netz(np.zeros((0, 3)), [], np.zeros((0, K)))

    def feld(P, W, breit):
        nonlocal N
        u = np.linspace(0, 1, len(P))[:, None]
        P[..., 2] -= sack * np.sin(np.pi * u) * np.sin(np.pi * np.minimum(1, t * 0.85 + 0.05))[None] * breit
        g = gitter(P)
        g.w = W.reshape(-1, K)
        N = N + g

    for i in range(nf - 1):
        u = np.linspace(0, 1, nu)
        P = np.zeros((nu, nv, 3))
        W = np.zeros((nu, nv, K))
        for a, x in enumerate(u):
            L = 1 - bucht * np.sin(np.pi * x) * (1 + (rg.uniform(-fransen, fransen) if 0 < a < nu - 1 else 0))
            s = t * (1 - (1 - L) * t**1.2)
            P[a] = finger(i, s) * (1 - x) + finger(i + 1, s) * x
            h = handnah(t)[:, None]
            W[a] = ((1 - x) * fw[i] + x * fw[i + 1]) * h + f2 * (1 - h)
        feld(P, W, np.linalg.norm(F[i] - F[i + 1]))
    m = 2 * nu - 1
    P = np.zeros((m, nv, 3))
    W = np.zeros((m, nv, K))
    fl = finger(nf - 1, t) - (H + np.multiply.outer(t, F[-1] - H))  # großes Feld: letzter Finger → Rumpf
    for a, x in enumerate(np.linspace(0, 1, m)):
        vorne = H + (E - H) * x * 2 if x < 0.5 else E + (S0 - E) * (x * 2 - 1)
        rueck = F[-1] * (1 - x) + A * x
        rueck = rueck + (vorne - rueck) * bucht * 0.85 * np.sin(np.pi * x) * (1 + (rg.uniform(-fransen, fransen) if 0 < a < m - 1 else 0))
        P[a] = vorne + np.multiply.outer(t, rueck - vorne) + fl * (1 - x) ** 2
        e = glattstufe(0.36, 0.62, x)
        s = glattstufe(0.86, 1.0, x)
        aw = (f2 * (1 - e) + f1 * e) * (1 - s) + br * s
        k = (1 - x) ** 1.5
        h = handnah(t)[:, None]
        W[a] = k * (fw[-1] * h + f2 * (1 - h)) + (1 - k) * ((1 - t)[:, None] * aw + t[:, None] * hu)
    feld(P, W, np.linalg.norm(F[-1] - A) * 0.7)
    P = np.zeros((m, 5, 3))
    W = np.zeros((m, 5, K))  # Vorderhaut zwischen Hals und Handgelenk
    for a, x in enumerate(np.linspace(0, 1, m)):
        armp = H + (E - H) * x * 2 if x < 0.5 else E + (S0 - E) * (x * 2 - 1)
        sehne = H * (1 - x) + S0 * x
        q = armp + (sehne - armp) * (1 - vorn * np.sin(np.pi * x))
        e = glattstufe(0.36, 0.62, x)
        s = glattstufe(0.8, 1.0, x)
        aw = (f2 * (1 - e) + f1 * e) * (1 - s) + br * s
        for j, y in enumerate(np.linspace(0, 1, 5)):
            P[a, j] = armp * (1 - y) + q * y
            W[a, j] = aw
    g = gitter(P)
    g.w = W.reshape(-1, K)
    N = N + g
    N.w = (N.w / N.w.sum(1, keepdims=True)).astype(np.float32)
    beidseits(w, 'flughaut', N.verdickt(dick), haut_, kante=0)
    B = Netz(np.zeros((0, 3)), [], np.zeros((0, K), np.float32))  # Fingerknochen mit Gelenkknoten
    for i in range(nf):
        k = 1 - 0.10 * i
        T = np.linspace(0, 1.015, 22)
        rr = (
            np.interp(
                T, [0, 0.06, 0.22, 0.40, 0.46, 0.52, 0.70, 0.76, 0.82, 1.015], np.array([0.95, 0.9, 0.52, 0.50, 0.70, 0.46, 0.36, 0.46, 0.30, 0.06])
            )
            * r
            * k
        )
        n = rohr(finger(i, T), rr, 7)
        n.w = np.repeat(fw[i][None], len(n.v), 0).astype(np.float32)
        B = B + n
    if arm:
        for a, b, ra, rb, e in ((S0, E, 1.5, 1.05, f1), (E, H, 1.15, 0.9, f2)):
            n = kapsel(a, b, r * ra, r * rb, 9, 4)
            n.w = np.repeat(e[None], len(n.v), 0).astype(np.float32)
            B = B + n
    beidseits(w, 'fingerknochen', B, bein)
    if daumen:
        d = norm(H - E)
        n = kralle(H + d * r * 0.6, d * 0.5 + v3(0, -1, 0.35), r * 4.2 * daumen, r * 0.62, 0.5)
        n.w = np.repeat(f2[None], len(n.v), 0).astype(np.float32)
        beidseits(w, 'daumen', n, kralle_ or S.glatt('#1c1612', 0.45))


# ---------------------------------------------------------------- Bewegungen
def schwinge(k, hoch=0.0, ellbogen=0.0, finger=0.0, falten=0.0, seiten='LR', zurueck=0.0, nf=4):
    """Stellt beide (oder eine) Schwingen: hoch = Anheben an der Schulter, ellbogen/finger = Knick nach oben, falten = Zusammenlegen, zurueck = nach hinten schwenken (Grad)."""
    for q in seiten:
        g = 1 if q == 'L' else -1
        k.dreh('fl1.' + q, 'z', g * (falten * 0.40 + zurueck)).dreh('fl1.' + q, 'y', -g * hoch)
        k.dreh('fl2.' + q, 'z', -g * falten * 0.75).dreh('fl2.' + q, 'y', -g * ellbogen)
        for i in range(nf):
            k.dreh(f'fi{i + 1}.{q}', 'z', g * falten * (1.45 - 0.85 * i / max(1, nf - 1))).dreh(f'fi{i + 1}.{q}', 'y', -g * finger * (1 - 0.12 * i))
    return k


def fliegen(h, hub=36, heben=8, falten=30, wippen=0.05, nach=0.8, mit=(), nf=4, zurueck=0.0, dazu=None):
    """Flügelschlag im Kreis: kraftvoll nach unten gespannt, beim Aufschlag eingezogen; Unterarm und Finger folgen verzögert.
    mit: [(Knochen, Achse, Ausschlag, Verzug)] schwingt mit (Schwanz, Hals, Beine). dazu(k, t): Zusätze."""

    def fn(t):
        k = Haltung(h)
        f = TAU * t
        auf = max(0.0, -np.sin(f))
        schwinge(k, heben + hub * np.cos(f), hub * 0.38 * np.cos(f - nach), hub * 0.30 * np.cos(f - nach * 1.8), falten * auf, zurueck=zurueck, nf=nf)
        k.ort = k.ort + v3(0, 0, -wippen * np.cos(f - 0.5))
        for n, a, g, p in mit:
            k.dreh(n, a, g * np.sin(f - p))
        if dazu:
            dazu(k, t)
        return k

    return fn


def ablauf(*schritte):
    return A.folge(*schritte)


def sturz(w, h, liegen, dreh=None):
    """Tod eines Fliegers: kippt aus der Luft weg und liegt am Ende flach und schlaff am Boden (liegen: fertige Haltung). Der tiefste Punkt bleibt auf dem Boden."""

    def fn(t):
        b = t * t * (3 - 2 * t)
        k = misch(h, liegen, b)
        if dreh:
            k.dreh(*dreh[:2], dreh[2] * np.sin(np.pi * b))
        z = min(v[:, 2].min() for v in w.punkte(k))
        k.ort = k.ort - v3(0, 0, z * min(1, b * 1.6))
        return k

    return fn


def drache_liegt(rolle=16, hals=(40, 30), kruemm=(34, 26), schwanz=-10, ringel=24, glieder=4, beine=('vl', 'hl'), wurzel='huefte'):
    """Toter Drache: auf dem Bauch, Beine weggespreizt, Hals und Schwanz schlaff zur Seite gelegt, eine Schwinge ausgebreitet, die andere eingeknickt."""
    k = Haltung().dreh(wurzel, 'y', rolle)
    for i, (v, z) in enumerate(zip(hals, kruemm)):
        k.dreh(f'hals{i + 1}', 'x', v).dreh(f'hals{i + 1}', 'z', z)
    k.dreh('kopf', 'z', 16).dreh('kopf', 'y', 38).dreh('kopf', 'x', -8).dreh('kiefer', 'x', 18).dreh('schwanz1', 'x', schwanz)
    for i in range(2, glieder + 1):
        k.dreh(f'schwanz{i}', 'z', ringel)
    for b in beine:
        for q, g in (('L', 1), ('R', -1)):
            k.dreh(f'{b}1.{q}', 'y', -g * 62).dreh(f'{b}2.{q}', 'y', -g * 14).dreh(f'{b}3.{q}', 'x', -20)
    schwinge(k, rolle - 24, 6, 6, 6, 'L')
    return schwinge(k, -rolle - 22, 4, 8, 46, 'R')


def zeigbar(name, mitte=None):
    """Schwung-Funktion: Teil ist nur zu sehen, wenn h.extra[name] > 0 (Feuer aus dem Maul, Blitze); schrumpft sonst auf einen Punkt."""

    def fn(ruhe, v, h, phase):
        k = float(np.clip(h.extra.get(name, 0.0), 0, 1.6))
        i = np.argmin(np.linalg.norm(ruhe - (ruhe.mean(0) if mitte is None else np.asarray(mitte, float)), axis=1))
        return (v[i] - v) * (1 - k)

    return fn


def flammenstoss(ort, richtung, lang=0.6, r=0.10, saat=0, zungen=5):
    """Feuerstrahl aus dem Maul: mehrere ineinanderliegende, ausgefranste Zungen."""
    rg = np.random.default_rng(saat)
    o = np.asarray(ort, float)
    d = norm(np.asarray(richtung, float))
    r_ = []
    for i in range(zungen):
        k = 1 - 0.13 * i
        s = rg.normal(size=3) * r * 0.35
        P = [o, o + d * lang * 0.35 * k + s * 0.3, o + d * lang * 0.75 * k + s, o + d * lang * k + s * 1.8 + HOCH * r * 0.5]
        n = rohr(P, [r * 0.22, r * 0.75 * k, r * k, r * 0.75 * k, r * 0.05], 12, 18)
        r_.append(n.genarbt(r * 0.28, 3.2 / max(r, 0.02) * 0.35, saat + i))
    return summe(r_)


# ---------------------------------------------------------------- Drachenkopf
def drachenkopf(
    w,
    m,
    k,
    haut_,
    breit=1.0,
    hoch=1.0,
    schnauze=1.0,
    braue=1.0,
    augen=None,
    zahn=None,
    maul=None,
    fein=70,
    rauh=0.004,
    zaehne=11,
    auge=0.032,
    name='kopf',
    loecher=(),
    zunge=True,
):
    """Echsenschädel mit eigenem Unterkiefer (Knochen 'kopf', 'kiefer'). m: Halsansatz, k: Länge. loecher: [(x, y, z, r)] weitere Höhlen (Schädel). Gibt ort(x, y, z) zurück: Kopfmaße → Lage (y: 0 Nacken … -1 Schnauze)."""

    def o(x, y, z):
        y = y if y > -0.42 else -0.42 + (y + 0.42) * schnauze
        return tuple(np.asarray(m, float) + k * v3(x * breit, y, z * hoch))

    r = lambda x, y=None, z=None: k * x if y is None else (k * x * breit, k * y, k * z * hoch)
    q = (breit + hoch) / 2
    f = [
        ('kopf', 'kugel', o(0, -0.20, 0.05), r(0.185, 0.24, 0.165)),
        ('kopf', 'kugel', o(0, -0.44, 0.035), r(0.145, 0.20, 0.125)),
        ('kopf', 'kugel', o(0, -0.68, 0.0), r(0.110, 0.22, 0.088)),
        ('kopf', 'kugel', o(0, -0.88, -0.012), r(0.088, 0.12, 0.074)),
        ('kopf', 'kapsel', o(0.105, -0.50, 0.125), o(0.165, -0.17, 0.175), r(0.030) * braue, r(0.050) * braue),
        ('kopf', 'kugel', o(0.055, -0.90, 0.052), r(0.042, 0.055, 0.036)),
        ('kopf', 'kapsel', o(0.108, -0.30, -0.045), o(0.062, -0.93, -0.055), r(0.036), r(0.030)),
        ('kopf', 'kugel', o(0.150, -0.17, -0.045), r(0.085, 0.15, 0.115)),
        ('kopf', 'kapsel', o(0, -0.30, 0.155), o(0, -0.84, 0.060), r(0.034), r(0.022)),
        ('kopf', 'kapsel', o(0.12, -0.24, -0.01), o(0.10, -0.62, 0.0), r(0.05), r(0.03)),
    ]
    f += [
        ('kopf', 'ab', o(0.150, -0.375, 0.085), r(0.046)),
        ('kopf', 'ab', o(0.066, -0.965, 0.055), r(0.020)),
        ('kopf', 'ab', o(0, -0.62, -0.115), r(0.080, 0.36, 0.052)),
    ] + [('kopf', 'ab', o(*l[:3]), r(l[3])) for l in loecher]
    haut_aus(w, name, haut_, f, weichheit=0.045 * k * q, feinheit=k / fein, rauh=rauh * k, rauh_skala=16 / k, glatt=1, streuung=0.05 * k)
    u = [
        ('kiefer', 'kapsel', o(0.120, -0.14, -0.115), o(0.070, -0.60, -0.130), r(0.055), r(0.036)),
        ('kiefer', 'kapsel', o(0.070, -0.60, -0.130), o(0.040, -0.87, -0.112), r(0.036), r(0.030)),
        ('kiefer', 'kugel', o(0, -0.86, -0.125), r(0.062, 0.070, 0.038)),
        ('kiefer', 'kapsel', o(0, -0.16, -0.140), o(0, -0.80, -0.142), r(0.060), r(0.030)),
    ]
    haut_aus(w, name + '_kiefer', haut_, u, weichheit=0.035 * k * q, feinheit=k / fein, rauh=rauh * k, rauh_skala=16 / k, glatt=1, streuung=0.05 * k)
    zahn = zahn or S.knochen('#d8c9a4')
    d = r(0.020)
    ob = spiegel(
        zahnreihe(
            [o(0.036, -0.945, -0.075), o(0.072, -0.80, -0.078), o(0.092, -0.58, -0.075), o(0.112, -0.36, -0.075)],
            (0, -0.12, -1),
            zaehne,
            r(0.085),
            d,
            1,
        )
    )
    un = spiegel(
        zahnreihe(
            [o(0.030, -0.880, -0.100), o(0.052, -0.74, -0.100), o(0.078, -0.56, -0.098), o(0.105, -0.34, -0.095)],
            (0.10, -0.10, 1),
            zaehne - 1,
            r(0.070),
            d * 0.9,
            2,
        )
    )
    w.starr(name + '_zaehne', ob, 'kopf', zahn)
    w.starr(name + '_zaehne_u', un, 'kiefer', zahn)
    rachen = maul or S.haut('#6a2a24', '#8a3a30', '#2a0e0c', falten=0.6)
    if zunge:
        w.starr(name + '_rachen', kugel(r(0.105, 0.26, 0.055), 14, 10, o(0, -0.30, -0.075)), 'kopf', rachen)
        w.starr(
            name + '_zunge',
            rohr([o(0, -0.22, -0.115), o(0, -0.50, -0.098), o(0, -0.76, -0.090)], [r(0.050), r(0.042), r(0.008)], 8, 12, 1.5),
            'kiefer',
            rachen,
        )
    if auge:
        e = np.asarray(o(0.146, -0.380, 0.085))
        a = r(auge)
        w.starr(name + '_auge', spiegel(kugel(a, 12, 8, e)), 'kopf', augen or S.glut('#b8701a', '#e8b050', 1.3, 20.0))
        w.starr(
            name + '_pupille', spiegel(kugel((a * 0.30, a * 0.22, a * 0.85), 8, 6, e + v3(0.78, -0.30, 0.12) * a)), 'kopf', S.glatt('#050302', 0.3)
        )
    return o


def rachenfeuer(w, o, k, name='feuer', farbe='#e8480c', lang=1.05, r=0.15, kern='#ffb44a', staerke=2.6, saat=0):
    """Feuer, das nur bei h.extra['feuer'] > 0 aus dem Maul schlägt."""
    s = np.asarray(o(0, -0.55, -0.09))
    N = flammenstoss(s, (0, -1, -0.12), lang * k, r * k, saat)
    w.starr(name, N, 'kopf', feuer(farbe, kern, staerke, 5.0 / k), kante=0, schwung=zeigbar('feuer', s))


# ---------------------------------------------------------------- Gargoyles
def fratze(w, m, k, stoff, breit=1.0, schnauze=1.0, braue=1.0, kiefer=1.0, augen=None, zahn=None, fein=46, hauer=1.0):
    """Steinerne Teufelsfratze (Knochen 'kopf', 'kiefer'): tiefe Augenhöhlen, gerunzelte Schnauze, breiter Kiefer mit Hauern. m: Schädelmitte, k: Kopfhöhe."""
    m = np.asarray(m, float)

    def o(x, y, z):
        return tuple(m + k * v3(x * breit, y * (1 if y > -0.4 else 0.4 / abs(y) + (1 - 0.4 / abs(y)) * schnauze), z))

    def r(*a):
        return k * a[0] if len(a) == 1 else tuple(k * np.array(a) * (breit, 1, 1))

    f = [
        ('kopf', 'kugel', o(0, 0.02, 0.12), r(0.40, 0.44, 0.38)),
        ('kopf', 'kugel', o(0, -0.24, 0.02), r(0.32, 0.30, 0.28)),
        ('kopf', 'kugel', o(0, -0.48, -0.06), r(0.23, 0.24, 0.17)),
        ('kopf', 'kugel', o(0, -0.70, 0.02), r(0.10, 0.09, 0.08)),
        ('kopf', 'kapsel', o(0.07, -0.46, 0.17), o(0.38, -0.24, 0.30), r(0.085) * braue, r(0.075) * braue),
        ('kopf', 'kugel', o(0.30, -0.24, -0.10), r(0.14, 0.20, 0.13)),
        ('kopf', 'kapsel', o(0.09, -0.62, 0.06), o(0.26, -0.46, -0.06), r(0.045), r(0.040)),
        ('kopf', 'kapsel', o(0.07, -0.54, 0.14), o(0.20, -0.46, 0.06), r(0.035), r(0.030)),
        ('kopf', 'kapsel', o(0.20, -0.52, -0.16), o(0.30, -0.26, -0.18), r(0.055), r(0.06)),
        ('kopf', 'kapsel', o(0, -0.40, 0.24), o(0, 0.10, 0.50), r(0.06), r(0.05)),
        ('kopf', 'ab', o(0.200, -0.50, 0.085), r(0.085)),
        ('kopf', 'ab', o(0.050, -0.775, 0.02), r(0.030)),
        ('kopf', 'ab', o(0, -0.46, -0.26), r(0.24, 0.30, 0.075)),
    ]
    haut_aus(w, 'kopf', stoff, f, weichheit=0.07 * k, feinheit=k / fein, rauh=0.018 * k, rauh_skala=9 / k, glatt=1, streuung=0.05 * k)
    u = [
        ('kiefer', 'kapsel', o(0.28, -0.06, -0.26), o(0.14, -0.50, -0.34), r(0.11) * kiefer, r(0.085) * kiefer),
        ('kiefer', 'kugel', o(0, -0.58, -0.36), r(0.17, 0.11, 0.10)),
        ('kiefer', 'kapsel', o(0, -0.10, -0.32), o(0, -0.50, -0.38), r(0.12), r(0.07)),
        ('kiefer', 'kapsel', o(0.03, -0.62, -0.42), o(0.05, -0.64, -0.52), r(0.04), r(0.02)),
    ]
    haut_aus(w, 'kiefer', stoff, u, weichheit=0.06 * k, feinheit=k / fein, rauh=0.018 * k, rauh_skala=9 / k, glatt=1, streuung=0.05 * k)
    zahn = zahn or S.fels('#a59c8a', '#5a5244', 0.0, 6.0)
    w.starr(
        'hauer',
        spiegel(rohr([o(0.17, -0.56, -0.28), o(0.20, -0.62, -0.16), o(0.20, -0.62, 0.02 * hauer)], [r(0.045), r(0.038), r(0.004)], 7, 9)),
        'kiefer',
        zahn,
    )
    w.starr(
        'zaehne_o',
        spiegel(zahnreihe([o(0.04, -0.66, -0.18), o(0.16, -0.56, -0.20), o(0.26, -0.32, -0.20)], (0, -0.1, -1), 6, r(0.10), r(0.030), 3)),
        'kopf',
        zahn,
    )
    w.starr('zaehne_u', spiegel(zahnreihe([o(0.04, -0.62, -0.30), o(0.24, -0.30, -0.28)], (0, -0.1, 1), 5, r(0.08), r(0.026), 4)), 'kiefer', zahn)
    w.starr('auge', spiegel(kugel(r(0.048), 10, 8, o(0.205, -0.455, 0.085))), 'kopf', augen or S.glut('#c8440c', '#ffa040', 2.6, 20.0))
    return o


def ohrform(l, b, dicke=0.008):
    """Spitzes, muschelförmig gehöhltes Ohr (Fledermaus, Gargoyle): Fuß im Ursprung, Höhe in z, Öffnung nach -y."""
    U, T = np.linspace(-1, 1, 11), np.linspace(0, 1, 10)
    P = np.zeros((11, 10, 3))
    for j, t in enumerate(T):
        br = b / 2 * (0.62 + 0.9 * t - 1.52 * t**2.2)
        P[:, j] = np.stack([U * br, -0.55 * br * np.abs(U) ** 1.6 + 0.06 * l * t * t, np.full(11, t * l)], 1)
    return gitter(P).verdickt(dicke)


def finger(ort, richtung, k=1.0, n=3, spreiz=0.5, krumm=0.6, stoff_radius=0.013):
    """Krallenhand: n Finger aus zwei Gliedern mit langen Krallen. → (Finger, Krallen)"""
    o = np.asarray(ort, float)
    d = norm(np.asarray(richtung, float))
    s = norm(np.cross(d, HOCH)) if abs(d[2]) < 0.95 else v3(1, 0, 0)
    u = np.cross(s, d)
    f, c = [], []
    for i in range(n):
        x = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        q = norm(d + s * x * spreiz)
        a = o + s * x * 0.022 * k
        b = a + q * 0.050 * k
        e = b + norm(q - u * krumm) * 0.040 * k
        r = stoff_radius * k
        f.append(rohr([a, b, e], [r, r * 0.95, r * 0.8], 7, 9))
        g = norm(q * 0.5 - u * (krumm + 0.5))
        c.append(rohr([e - g * 0.006 * k, e + g * 0.022 * k, e + norm(g - q * 0.5) * 0.055 * k], [r * 0.85, r * 0.6, r * 0.06], 6, 7))
    return summe(f), summe(c)


def schurz(oben, breite, lang, saat=0, zipfel=0.25, nu=13, nv=9):
    """Herabhängender, zerfetzter Lappen: oben = Mitte der Oberkante, hängt entlang -z, Falten in y."""
    rg = np.random.default_rng(saat)
    o = np.asarray(oben, float)
    P = np.zeros((nu, nv, 3))
    L = lang * (1 - zipfel * rg.uniform(0, 1, nu))
    for i, x in enumerate(np.linspace(-1, 1, nu)):
        t = np.linspace(0, 1, nv)
        P[i] = o + np.stack([x * breite / 2 * (1 + 0.12 * t), 0.012 * np.sin(x * 7 + saat) * t, -L[i] * t], 1)
    return gitter(P).verdickt(0.005)


# ---------------------------------------------------------------- Federn
@S._merk
def glutfeder(mitte=(0, 0, 0), von=0.1, bis=0.6, farbe='#33231d', dunkel='#120c0a', staerke=3.2, radial=False, team=False):
    """Feder, die zur Spitze hin von Asche in Glut übergeht. Maß: Abstand von mitte (radial, |x|) oder Weg nach hinten (y)."""
    b = S.Bau('feder')
    x = b.n('ShaderNodeSeparateXYZ', {0: b.ort()})
    ax = b.math('ABSOLUTE', x.outputs[0])
    if radial:
        dx, dy, dz = b.math('SUBTRACT', ax, mitte[0]), b.math('SUBTRACT', x.outputs[1], mitte[1]), b.math('SUBTRACT', x.outputs[2], mitte[2])
        d = b.math('SQRT', b.math('ADD', b.math('ADD', b.math('MULTIPLY', dx, dx), b.math('MULTIPLY', dy, dy)), b.math('MULTIPLY', dz, dz)))
    else:
        d = b.math('SUBTRACT', x.outputs[1], mitte[1])
    n = b.rausch(9, 5, 0.65)
    fein = b.rausch(60, 4, 0.7)
    c = b.misch(b.stufe(n, 0.35, 0.70), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(fein, 0.50, 0.72), 0.5), c, '#c8c8c8' if team else '#6a4c3c')
    c = S._schmutz(b, c, '#0a0706', 0.7, 0.05)
    if von is None:
        return b.fertig(c, 0.72, relief=fein, relief_staerke=0.45, relief_weit=0.005, team='haupt' if team else None)
    t = b.stufe(
        b.math(
            'ADD',
            d,
            b.math('MULTIPLY', b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', n, 0.6), b.math('MULTIPLY', fein, 0.4)), 0.5), (bis - von) * 1.1),
        ),
        von,
        bis,
    )
    g = b.misch(b.stufe(t, 0.15, 0.60), '#a01602', '#ee5208')
    g = b.misch(b.stufe(t, 0.62, 1.0), g, '#ffa038')
    return b.fertig(
        c, 0.72, relief=fein, relief_staerke=0.45, relief_weit=0.005, glut=b.math('MULTIPLY', b.math('MULTIPLY', t, t), staerke), glutfarbe=g
    )


def feder(l, br, krumm=0.10, spitz=0.5, nu=5, nv=9, wurf=0.0):
    """Eine Feder: Kiel entlang +z, Breite in x, gewölbt, Spitze biegt nach -y. wurf: seitlicher Schwung."""
    P = np.zeros((nu, nv, 3))
    for j, t in enumerate(np.linspace(0, 1, nv)):
        h = br / 2 * min(1, 0.30 + 2.6 * t) * (1 - max(0, (t - 0.62) / 0.38) ** (1.2 + spitz)) + 0.0008
        for i, x in enumerate(np.linspace(-1, 1, nu)):
            P[i, j] = (x * h + wurf * l * t * t, krumm * l * t * t * -1 + 0.22 * h * x * x, t * l - 0.10 * h * abs(x))
    return gitter(P).verdickt(0.0022)


def lage(p, d, normale):
    """Drehmatrix: Feder liegt entlang d, Oberseite zeigt nach normale."""
    d = norm(np.asarray(d, float))
    n = np.asarray(normale, float)
    n = norm(n - d * (n @ d))
    return np.stack([np.cross(-n, d), -n, d], 1), np.asarray(p, float)


def aufsetzhoehe(fig, h, boden=0.0, k=1.0):
    """Höhe, in der eine Figur (Maßstab k) in Haltung h mit dem tiefsten Punkt auf boden sitzt – für Kartenbilder."""
    return boden - k * min(v[:, 2].min() for v in fig.punkte(h))
