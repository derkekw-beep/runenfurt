"""Gemeinsames der Arenen 1 bis 7: Felswände, Ruinen, Grabmale, Basalt, Säulen, Nebel – und das Licht und Wetter ihrer Gemälde.
Maß wie in kit/arena.py: 1 Einheit = 1 Feld, das Spielfeld liegt bei X ±9, Y ±16."""
import numpy as np
import bpy
from scipy.ndimage import gaussian_filter
from kit import *
from kit.arena import *
from kit.arena import _netz, _ob, _wolken
from kit.bauwerk import summe, balken


# ---------------------------------------------------------------- Aufstellen und Licht
form = _netz          # form(Netz, Stoff) → ein Netz, das sich beliebig oft zeigen lässt …


def zeige(sc, netz, ort, dreh=0., k=1., kipp=(0, 0)):
    """… und zeige stellt es auf: Ort, Drehung in Grad, Größe, Neigung in Grad."""
    sc.collection.objects.link(_ob(netz, ort, dreh, k, kipp))


def aufstellen(sc, teile, plaetze_):
    """teile [(Netz, Stoff)] einmal anlegen und an mehreren Orten (x, y, z, dreh, groesse) zeigen."""
    netze = [_netz(g, st) for g, st in teile]
    for x, y, z, dreh, k in plaetze_:
        for me in netze:
            zeige(sc, me, (x, y, z), dreh, k)


def licht_neu(sc, richtung, farbe, staerke, himmel, winkel=3., gegen=None):
    """Fürs Gemälde: das Licht des Bodenbilds weg, neues aus eigener Richtung. himmel: (oben, unten, Stärke); gegen: (Richtung, Farbe, Stärke)."""
    for o in [o for o in sc.collection.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    B.himmel(sc, *himmel)
    B.sonne(sc, richtung, staerke, farbe, winkel)
    if gegen:
        B.sonne(sc, gegen[0], gegen[2], gegen[1], 30, False)


def lampe(sc, ort, farbe, watt, radius=.2):
    """Punktlicht für Feuer, Öfen und Laternen."""
    l = bpy.data.lights.new('lampe', 'POINT')
    l.energy, l.color, l.shadow_soft_size = watt, S.hexf(farbe)[:3], radius
    o = bpy.data.objects.new('lampe', l)
    o.location = ort
    sc.collection.objects.link(o)


def abseits(bruecken=1.5, breit=.35):
    """Streumaske für Uferkies und Schilf: am Wasser, aber nicht an den Brücken."""
    return lambda X, Y: (np.abs(np.abs(Y) - 1.25) < breit) * (np.abs(np.abs(X) - 5.5) > bruecken)


def windgras(farben=('#4a553a', '#8f9468'), hoch=.4, halme=26, breit=.013, weit=.2, n=5, wind=(1., .25), schwer=1.):
    """Grasbüschel, die sich alle im selben Wind legen; mit streue_im_wind aufstellen, damit die Richtung bleibt."""
    from kit.ruestung import straehnen
    r = []
    for i in range(n):
        rg = np.random.default_rng(i + 3)
        a, q = rg.uniform(0, TAU, halme), np.sqrt(rg.uniform(0, 1, halme)) * weit
        w = np.stack([np.cos(a) * q, np.sin(a) * q, a * 0 - .02], 1)
        d = norm(np.stack([np.full(halme, wind[0] * .75), np.full(halme, wind[1] * .75), np.ones(halme)], 1) + rg.normal(size=(halme, 3)) * .22)
        r.append([(straehnen(w, d, hoch, breit, 5, 3, .25 * schwer, schwer, i), S.haar(*farben))])
    return r


def streue_im_wind(sc, varianten, orte_, groesse=(.8, 1.2), saat=0, dreh=16):
    """Wie streue, aber fast gleich ausgerichtet."""
    rg = np.random.default_rng(saat)
    M = [[_netz(g, st) for g, st in v] for v in varianten]
    for p in np.asarray(orte_):
        d, k = rg.normal() * dreh, rg.uniform(*groesse)
        for me in M[int(rg.integers(len(M)))]:
            zeige(sc, me, p, d, k)


def ruhig(X, Y):
    """1 im offenen Feld: nicht auf Wegen, Turmplätzen oder am Fluss."""
    return (1 - wege(X, Y, 1.6)) * (1 - plaetze(X, Y, 2.1, 2.9)) * (np.abs(Y) > 1.35)


# ---------------------------------------------------------------- Werkstoffe
def schichtfels(farbe='#6b5a4c', dunkel='#2c231d', hell='#94816c', skala=1., rauheit=.88, baenke=3.):
    """Gewachsener Fels mit waagrechten Schichten; für große Wände und Klippen."""
    b = S.Bau('schichtfels')
    z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs[2]
    hoehe = b.math('ADD', z, b.math('MULTIPLY', b.rausch(.45 * skala, 3), 1.4))
    band = b.rausch(1., 5, .72, 0, b.n('ShaderNodeCombineXYZ', {2: b.math('MULTIPLY', hoehe, baenke * skala)}))
    grob, mittel, fein = b.rausch(1.3 * skala, 8, .66), b.rausch(4.2 * skala, 8, .72, .4), b.rausch(16 * skala, 6, .75)
    c = b.misch(b.stufe(grob, .34, .68), farbe, dunkel)
    c = b.misch(b.stufe(band, .50, .66, 0, .75), c, hell)
    c = b.misch(b.stufe(band, .46, .34, 0, .70), c, dunkel)
    c = b.misch(b.stufe(mittel, .52, .40, 0, .65), c, dunkel)
    c = b.misch(b.stufe(fein, .5, .75, 0, .45), c, hell)
    c = b.misch(b.stufe(b.hoehlung(.5), .85, .25, 0, .85), c, '#0e0b09')
    relief = b.math('ADD', b.math('MULTIPLY', grob, 1.2), b.math('ADD', b.math('MULTIPLY', band, .8), b.math('ADD', mittel, b.math('MULTIPLY', fein, .35))))
    return b.fertig(c, rauheit, relief=relief, relief_staerke=1., relief_weit=.14)


def marmor(farbe='#a9a69e', ader='#4c4a48', schmutz='#3a352c', rauheit=.55):
    """Alter Marmor: geädert, vom Regen dunkel gestreift."""
    b = S.Bau('marmor')
    wirbel = b.n('ShaderNodeVectorMath', {0: b.ort(), 1: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 1.6}).outputs[1]}, operation='ADD').outputs[0]
    n = b.rausch(1.7, 7, .62, .8, wirbel)
    adern = b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', n, .5)), .030, .0)
    lauf = b.rausch(1., 4, .6, 0, b.n('ShaderNodeMapping', {0: b.ort(), 3: (7, 7, .8)}).outputs[0])
    c = b.misch(b.stufe(b.rausch(1.1, 4), .35, .7, 0, .5), farbe, '#7b7872')
    c = b.misch(b.math('MULTIPLY', adern, .65), c, ader)
    c = b.misch(b.stufe(lauf, .50, .72, 0, .60), c, schmutz)
    c = b.misch(b.stufe(b.hoehlung(.10), .8, .2, 0, .85), c, '#15120e')
    c = b.misch(b.math('MULTIPLY', b.kante(.012), .5), c, '#d6d3ca')
    return b.fertig(c, rauheit, relief=b.math('ADD', n, b.rausch(22, 4)), relief_staerke=.3, relief_weit=.012)


def nebelstoff(farbe='#a9b5b0', dicht=.6, skala=.22, saum=(.7, 3.6)):
    """Halb durchsichtiger Dunst, der nur außerhalb des Spielfelds steht (saum: Beginn und volle Dichte in Feldern Abstand)."""
    b = S.Bau('nebel')
    p = b.n('ShaderNodeNewGeometry').outputs['Position']
    x = b.n('ShaderNodeSeparateXYZ', {0: p})
    weg = b.math('MAXIMUM', b.math('SUBTRACT', b.math('ABSOLUTE', x.outputs[0]), 9.), b.math('SUBTRACT', b.math('ABSOLUTE', x.outputs[1]), 16.))
    a = b.math('MULTIPLY', b.stufe(weg, *saum), b.stufe(b.rausch(skala, 5, .6, .5, p), .44, .74))
    return b.fertig(farbe, 1., alpha=b.math('MULTIPLY', a, dicht))


def nebel(sc, hoehen=(.5, 1.1), **k):
    """Dunstschleier in mehreren Höhen über dem Rand der Arena."""
    st = nebelstoff(**k)
    for i, z in enumerate(hoehen):
        ding(sc, [(kasten(30, 52, .001).verschoben(i * 3.1, 0, 0), st)], (-i * 3.1, 0, z))


# ---------------------------------------------------------------- Fels
def felswand(bahn, hoch=3., saat=0, schritt=.18, tief=.8, lehne=.28, krone=2.5):
    """Zerklüftete Felswand entlang eines Linienzugs [(x, y), …]. Die Schauseite liegt rechts der Laufrichtung, die Krone läuft nach links aus."""
    P = kurve([(*p, 0) for p in bahn], 400)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(8, int(s[-1] / schritt)))
    mitte = np.stack([np.interp(t, s, P[:, i]) for i in (0, 1)] + [t * 0], 1)
    lauf = norm(np.gradient(mitte, axis=0))
    hinten = np.stack([-lauf[:, 1], lauf[:, 0], t * 0], 1)
    h = hoch * np.clip(1 + .75 * fraktal(np.stack([t, t * 0, t * 0], 1), .30, 4, saat), .35, 1.6)
    zeilen = []
    for v in np.linspace(-.12, 1, max(6, int(hoch / schritt))):
        p = mitte + [0, 0, 1] * (h * v)[:, None]
        stufe = (h * v) / .95 + .8 * rauschen(p, .35, saat + 3)
        absatz = np.floor(stufe) + glattstufe(.75, 1., stufe % 1)
        kluft = np.abs(fraktal(p * (1, 1, .28), .75, 4, saat + 5)) * 1.6
        schicht = rauschen(p * (.25, .25, 3.2), 1., saat + 8) * .10
        brocken = np.round(rauschen(p * (1, 1, 1.6), 1.1, saat + 12) * 3) / 3 * .30
        weg = lehne * absatz * .95 + tief * (kluft - .5) + schicht + brocken * tief + .10 * fraktal(p, 3.2, 3, saat + 9)
        zeilen.append(p + hinten * weg[:, None])
    rand = zeilen[-1]
    for k in np.linspace(0, 1, 9)[1:]:
        p = rand + hinten * krone * k
        zeilen.append(p + [0, 0, 1] * ((.35 * fraktal(p, .9, 4, saat + 2) + .25 * k) * hoch * .35)[:, None])
    return gitter(np.stack(zeilen, 1))


def menhir(hoch=1.8, breit=.5, saat=0, dicke=.6):
    """Aufrecht gesetzter Stein, roh gespalten, oben schief."""
    s = stein((breit, breit * dicke, hoch * .62), saat, .75, 26).genarbt(.05 * breit, 2.4 / breit, saat)
    rg = np.random.default_rng(saat)
    s.v[:, 0] += s.v[:, 2] * rg.normal() * .10
    s.v[:, 2] += s.v[:, 0] * rg.uniform(-.5, .5) * (s.v[:, 2] > 0)
    return s.verschoben(0, 0, hoch * .42)


def felszahn(r=1., hoch=3., saat=0, n=26):
    """Freistehende, nach oben schmaler werdende Felsnadel."""
    a = np.linspace(0, TAU, n, endpoint=False)
    zeilen = []
    for v in np.linspace(-.05, 1, 22):
        q = np.stack([np.cos(a), np.sin(a), a * 0 + v * hoch / r * .5], 1)
        R = r * (1 - v) ** .55 * (1 + .55 * fraktal(q, .9, 4, saat)) + .02
        zeilen.append(np.stack([np.cos(a) * R + .3 * r * v * np.sin(saat), np.sin(a) * R, a * 0 + hoch * v], 1))
    return gitter(np.stack(zeilen, 1), True, False, True)


def basaltsaeulen(maske, hoehe, r=.27, saat=0, bereich=(-15, 15, -26, 26), z0=-.4, wirr=.06):
    """Sechseckige Basaltsäulen dicht an dicht, wo maske(x, y) gilt; hoehe(x, y) → Oberkante."""
    rg = np.random.default_rng(saat)
    dx, dy = r * 1.5 * 1.03, r * np.sqrt(3) * 1.03
    T = []
    for i in range(int((bereich[1] - bereich[0]) / dx)):
        for j in range(int((bereich[3] - bereich[2]) / dy)):
            x, y = bereich[0] + i * dx, bereich[2] + (j + (i % 2) * .5) * dy
            if not maske(x, y):
                continue
            h = float(hoehe(x, y)) + rg.normal() * wirr
            s = zylinder((0, 0, z0), (0, 0, h), r * .985, r * .955, 6, .02)
            s.v[:, :2] += rg.normal(size=(len(s.v), 2)) * r * .02
            T.append(s.verschoben(x, y, 0))
    return summe(T)


# ---------------------------------------------------------------- Mauern und Bauten
def ruinenwand(p, q, hoch, saat=0, fenster=(), zerfall=.5, lage=.26, block=.54, dicke=.30):
    """Mauer aus Quadern mit ausgebrochener Krone. fenster: [(Mitte in Feldern ab p, Breite, unten, oben)], oben spitzbogig."""
    from kit.bauwerk import mauer
    L = float(np.hypot(q[0] - p[0], q[1] - p[1]))
    t = np.linspace(0, 1, 80)
    krone = hoch * (1 - zerfall * np.clip(.35 + 1.1 * fraktal(np.stack([t * L, t * 0, t * 0], 1), .55, 4, saat), 0, 1.3))

    def fehlt(u, z):
        if z > np.interp(u, t, krone):
            return True
        for m, b, unten, oben in fenster:
            bogen = max(0., (z - (oben - b)) / b)
            if unten < z < oben and abs(u * L - m) < b / 2 * np.sqrt(max(0., 1 - bogen ** 2)):
                return True
        return False
    return mauer(p, q, hoch, lage, block, dicke, saat, fehlt=fehlt, rauh=.018)


def hausruine(b=3.4, t=2.8, hoch=2.4, saat=0, stoff=None, holz=None):
    """Ausgebranntes Haus: vier Mauern mit Fensterlöchern, verkohlte Balken, Schutt im Inneren. → [(Netz, Stoff)]"""
    from kit.bauwerk import quaderschutt
    rg = np.random.default_rng(saat)
    stoff = stoff or S.fels('#7d7a74', '#35322d', .12, 1.2)
    holz = holz or S.holz('#2c241d', '#0d0a08', 1., 0, .15)
    ecken = [(-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2)]
    M = []
    for i in range(4):
        L = b if i % 2 == 0 else t
        loch = [(L * u, .52, .75, 1.75) for u in ((.28, .72) if L > 3 else (.5,))]
        M.append(ruinenwand(ecken[i], ecken[(i + 1) % 4], hoch, saat * 7 + i, loch, rg.uniform(.35, .8)))
    M.append(quaderschutt(min(b, t) * .5, 26, saat, .35))
    H = []
    for i in range(5):
        x = rg.uniform(-b * .4, b * .4)
        H.append(balken((x, -t * .45, rg.uniform(.1, hoch * .9)), (x + rg.normal() * .5, t * .45, rg.uniform(.1, hoch * .8)), .14))
    return [(summe(M), stoff), (summe(H), holz)]


def saeule(hoch=3., r=.26, saat=0, bruch=True):
    """Kannelierte Säule auf quadratischem Sockel; bruch: oben abgebrochen statt mit Kapitell."""
    n = 40
    a = np.linspace(0, TAU, n, endpoint=False)
    rille = 1 - .055 * (np.arange(n) % 2)
    zeilen = []
    for v in np.linspace(0, 1, 14):
        R = r * (1 - .14 * v) * rille
        z = np.full(n, .34 + v * (hoch - .34))
        if bruch and v > .9:
            z += (v - .9) * 10 * r * (1.1 * np.cos(a - saat) + .5 * rauschen(np.stack([np.cos(a), np.sin(a), a * 0], 1), 2., saat))
        zeilen.append(np.stack([np.cos(a) * R, np.sin(a) * R, z], 1))
    T = [gitter(np.stack(zeilen, 1), True, False, True), kasten(r * 3, r * 3, .20, .03, (0, 0, .10)),
         drehteil([(r * 1.35, .18), (r * 1.42, .25), (r * 1.25, .32), (r * 1.05, .38)], 28)]
    if not bruch:
        T += [drehteil([(r * .86, hoch - .02), (r * 1.15, hoch + .10), (r * 1.3, hoch + .14)], 28), kasten(r * 2.9, r * 2.9, .16, .03, (0, 0, hoch + .21))]
    return summe(T)


def grabmal(art='platte', saat=0):
    """Verwitterte Grabmale: 'platte', 'spitz', 'kreuz', 'pfeiler', 'ringkreuz'. Schauseite −Y, etwa 1 Feld hoch."""
    rg = np.random.default_rng(saat)
    if art in ('platte', 'spitz'):
        b, h = rg.uniform(.27, .36), rg.uniform(.75, 1.05)
        w = np.linspace(0, np.pi, 11)
        if art == 'platte':
            oben = [(b * np.cos(q), h - b * .8 + b * .8 * np.sin(q)) for q in w]
        else:
            oben = [(b, h * .72), (b * .55, h * .90), (0, h), (-b * .55, h * .90), (-b, h * .72)]
        g = umriss([(-b, -.15), (b, -.15)] + oben, .15, .03)
        return summe([g, kasten(b * 2.5, .34, .14, .03)])
    if art == 'pfeiler':
        g = Netz(*(lambda k: (k.v * np.c_[1 - .22 * (k.v[:, 2] + .7) / 1.4, 1 - .22 * (k.v[:, 2] + .7) / 1.4, np.ones(len(k.v))], k.f))(kasten(.38, .38, 1.4, .03)))
        return summe([g.verschoben(0, 0, .78), kasten(.62, .62, .18, .03, (0, 0, .08)), zylinder((0, 0, 1.46), (0, 0, 1.68), .22, .02, 4).gedreht('z', 45)])
    T = [kasten(.17, .15, 1.35, .025, (0, 0, .60)), kasten(.74, .14, .17, .025, (0, 0, .92)), kasten(.50, .36, .20, .03, (0, 0, .06))]
    if art == 'ringkreuz':
        T.append(ring(.24, .040, 24, 6).gedreht('x', 90).verschoben(0, 0, .92))
    return summe(T)


# ---------------------------------------------------------------- Wetter und Himmel der Gemälde (für die Angabe nachher)
def _hex(f): return np.array([int(f[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def ohne_naht(r):
    """Die obersten zwei Hundertstel des Himmels tragen eine Naht im Wolkenlicht; hier werden sie aus den Zeilen darunter gespiegelt."""
    n = int(.02 * r.shape[0]) + 2
    r = r.copy()
    r[:n] = r[n:2 * n][::-1]
    return r


def nebelband(r, x, y, mitte, breit, farbe, dicht=.6, saat=0):
    """Waagrechte Nebelbank um die Bildzeile mitte (0 oben, 1 unten)."""
    h, b = r.shape[:2]
    w = _wolken(h, b, saat + 40, (1.1, 5.), 5)
    n = np.exp(-((y - mitte - (w - .5) * breit * .9) / breit) ** 2) * np.clip(w * 1.5 - .1, 0, 1) * dicht
    return r * (1 - n[..., None]) + _hex(farbe) * n[..., None]


def lichtbahnen(r, x, y, ort, farbe, staerke=.35, saat=0, weit=2.2):
    """Strahlen, die von der Sonne bei ort (x, y im Bild) durch Dunst und Wipfel nach unten fallen."""
    h, b = r.shape[:2]
    u, v = (x - ort[0]) * b / h, y - ort[1]
    w = np.arctan2(u, np.maximum(v, 1e-3))
    n = fraktal(np.stack([w.ravel() * 5.5, w.ravel() * 0, w.ravel() * 0], 1), 1., 4, saat).reshape(w.shape)
    s = np.clip(n * 1.7 + .30, 0, 1) * np.exp(-np.hypot(u, v) * weit) * glattstufe(-.01, .06, v) * staerke
    return r + (_hex(farbe) * (1.15 - r)) * s[..., None]


def rauchsaeule(r, x, y, ort, farbe, hoch=.25, breit=.012, wind=.12, dicht=.75, saat=0, schein=None):
    """Rauch, der bei ort (x, y im Bild) aufsteigt und vom Wind verzogen wird. schein: Farbe der Glut am Fuß."""
    q = np.clip((ort[1] - y) / hoch, 0, 1.4)
    p = np.stack([x * 9 - q * wind * 9, y * 9 * 1.78, x * 0], -1).reshape(-1, 3)
    n = fraktal(p, 1.6, 5, saat).reshape(x.shape)
    mitte = ort[0] + wind * q ** 1.5 + n * .02 * (.4 + q * 2)
    b = breit * (1 + 6 * q ** 1.1)
    a = np.exp(-((x - mitte) / b) ** 2) * glattstufe(1.3, .35, q) * glattstufe(ort[1] + .002, ort[1] - .022, y) * np.clip(.75 + n * .9, 0, 1) * dicht
    licht_ = np.clip(.5 + (x - mitte) / b * -.35 + n * .6, 0, 1)[..., None]
    c = _hex(farbe) * (.55 + .8 * licht_)
    if schein:
        c = c + _hex(schein) * (np.exp(-q * 7) * .9)[..., None]
    return r * (1 - a[..., None]) + c * a[..., None]


def regen(r, x, y, staerke=.10, neigung=.22, saat=0, farbe='#b8c6d2'):
    """Schräge Regenschnüre über das ganze Bild, in Schwaden."""
    h, b = r.shape[:2]
    rg = np.random.default_rng(saat)
    lang = max(6, int(h * .022))
    n = gaussian_filter(rg.normal(size=(h, b)), h / 2600)
    s = np.zeros_like(n)
    for i in range(-lang, lang + 1):
        s += np.roll(np.roll(n, i, 0), int(round(-i * neigung)), 1) * (1 - abs(i) / (lang + 1))
    s /= s.std()
    schwade = np.clip(_wolken(h, b, saat + 5, (2., 2.), 3) * 1.6 - .3, 0, 1)
    a = np.clip((s - .9) * .5, 0, 1) * schwade * staerke * 4
    return r * (1 - a[..., None]) + _hex(farbe) * a[..., None]


def mondscheibe(r, x, y, ort, radius, farbe='#e9eefb'):
    """Malt die Mondscheibe mit ihren Meeren über den hellsten Schein der Angabe sonne; was davorsteht, bleibt davor."""
    h, b = r.shape[:2]
    u, v = (x - ort[0]) * b / h / radius, (y - ort[1]) / radius
    d = np.hypot(u, v)
    frei = glattstufe(.92, 1.05, r.min(-1)) * glattstufe(1.02, .97, d)
    n = fraktal(np.stack([u, v, u * 0], -1).reshape(-1, 3), 1.3, 5, 7).reshape(d.shape)
    t = np.clip(.90 - .30 * glattstufe(.0, .35, n) + .10 * n - .10 * d ** 4, 0, 1)
    c = _hex(farbe) * t[..., None]
    return r * (1 - frei[..., None]) + c * frei[..., None]


def kraeftiger(r, satt=1.2, kontrast=1.1, mitte=.42):
    """Mehr Farbe und Zeichnung – der Stich nimmt beides wieder etwas zurück."""
    g = (r @ np.array([.3, .59, .11]))[..., None]
    return np.clip((g + (r - g) * satt - mitte) * kontrast + mitte, 0, 1.6)


def tonung(r, schatten, licht_, staerke=.35):
    """Zieht Tiefen und Lichter zu eigenen Farben: hält das Gemälde in einer Farbwelt zusammen."""
    l = (r @ np.array([.3, .59, .11]))[..., None]
    ziel = _hex(schatten) * (1 - l) + _hex(licht_) * l
    ziel = ziel * l / np.maximum((ziel @ np.array([.3, .59, .11]))[..., None], 1e-3)
    return r * (1 - staerke) + ziel * staerke


def fichten(r, x, y, baeume, farbe, licht_, fuss=None, saat=0, sonne=None):
    """Malt Fichten als Schattenriss: baeume [(x, Fußzeile, Höhe, Breite)] im Bild 0..1. licht_: Farbe der hellen Zweige, fuss: Dunst, in dem die Stämme stehen; sonne: (x, Farbe), von dort streift Licht die Zweigspitzen."""
    h, b = r.shape[:2]
    for i, (x0, y0, hoch, breit) in enumerate(baeume):
        t = (y0 - y) / hoch
        u = (x - x0 - .010 * np.sin(t * 3 + i) * breit * 4) / breit
        z = (t > -.1) & (t < 1.03) & (np.abs(u) < 1.4)
        if not z.any():
            continue
        t_, u_ = t[z], u[z]
        p = np.stack([u_ * 2.2 + i * 7, t_ * hoch / breit * 2.2, u_ * 0], 1)
        n, f = fraktal(p, 1.3, 4, saat + i), fraktal(np.stack([x[z] * 70 - np.abs(u_) * 3, y[z] * 210, u_ * 0], 1), 1., 3, saat + i + 50)
        etage = t_ * (10.5 + i % 4) + np.abs(u_) * 1.5 + n * .55
        saege = etage % 1                                   # hängende Astkränze: außen ausgefranst, unter jedem Kranz dunkel
        w = np.clip(1 - t_, 0, 1) ** .92 * (.48 + .58 * (1 - saege) ** 1.1 + .26 * f + .16 * n)
        a = glattstufe(.05, -.05, np.abs(u_) - w) * glattstufe(.03, .09, t_ + f * .02)
        a = np.maximum(a, (np.abs(u_) < .035) * (t_ > -.06) * (t_ < .5))
        hell = np.clip(.75 * (1 - saege) ** 2 + .9 * f + .08, 0, 1)
        c = _hex(farbe) * (1 - hell[:, None]) + _hex(licht_) * hell[:, None]
        if sonne:
            streif = glattstufe(.45, 1.05, u_ * np.sign(sonne[0] - x0) / np.maximum(w, .03)) * np.clip(1.1 * (1 - saege) + .6 * f, 0, 1) * glattstufe(.05, .45, t_)
            c = c + (_hex(sonne[1]) - c) * (streif * .6)[:, None]
        if fuss:
            d = (glattstufe(.55, -.05, t_) * .75)[:, None]
            c = c * (1 - d) + _hex(fuss) * d
        r[z] = r[z] * (1 - a[:, None]) + c * a[:, None]
    return r


def morgendunst(r, x, y):
    """Moosgrund: die Sonne steigt hinter der feindlichen Burg über den Wald, Nebel liegt auf Fluss und Wiese, vorn stehen die Fichten schwarz."""
    r = ohne_naht(r)
    rg = np.random.default_rng(12)
    fern = [(q + rg.normal() * .006, .405 + rg.normal() * .004, rg.uniform(.10, .175), rg.uniform(.022, .034)) for q in (.265, .295, .325, .352, .385, .69, .715, .742, .925, .95, .985)]
    r = fichten(r, x, y, fern, '#8f7c50', '#c7a868', '#dcbd80', 3)
    r = nebelband(r, x, y, .372, .026, '#efd090', .75, 1)
    r = fichten(r, x, y, [(.045, .445, .26, .050), (.955, .455, .28, .050), (.915, .440, .19, .036)], '#4a4a30', '#8a8250', '#c9ac74', 9, (.40, '#eccb86'))
    r = nebelband(r, x, y, .468, .018, '#d6ba84', .55, 6)
    r = lichtbahnen(r, x, y, (.40, .235), '#ffe2a6', .34, 4, 1.8)
    r = fichten(r, x, y, [(.985, .97, .80, .165), (.035, 1.02, .94, .180)], '#14170d', '#5a5e34', None, 21, (.40, '#8a7038'))
    vorn = (glattstufe(.50, .95, y) * .45)[..., None]
    r = r * (1 - vorn) + r * _hex('#6f7458') * vorn
    return kraeftiger(tonung(r, '#1f2419', '#f8cf86', .42), 1.30, 1.10)
