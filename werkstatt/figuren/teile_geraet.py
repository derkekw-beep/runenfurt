"""Gemeinsames der Belagerungsgeräte: bewegliche Geräte mit Bedienung, Räder, Seile, Schanzkörbe, Fahnen, Trümmer, Bolzen, Winden, Knechte.
Maße wie beim Bauwerk (1 Einheit = 1 Feld, Schauseite -Y); Menschen sind in Metern gebaut und werden beim Zusammenstellen verkleinert (MENSCH)."""
from kit import *
from kit.bauwerk import *
from kit.figur import Teil
from figuren.teile_c import steppstoff, setze, nur_haut, HAENDE

MENSCH = .62                                                     # Felder je Meter für die Bedienung
EICHE = ('#64492f', '#24160c')
KOHLE = ('#2c2521', '#0b0807')


# ---------------------------------------------------------------- Bewegliche Geräte
class Geraet:
    """Gerät ohne Gerippe. stuecke: [(Netz, Stoff[, bewegung])]; bewegung(h) → (Drehmatrix, Versatz) oder fertige Punkte, h ist ein Wörterbuch."""
    def __init__(s, stuecke, hoch=1.):
        s.h = hoch
        s.teile = [Teil(f'g{i}', q[0], q[1]) for i, q in enumerate(stuecke)]
        s.bewegung = [q[2] if len(q) > 2 else None for q in stuecke]

    def punkte(s, h, phase=0.):
        r = []
        for T, bew in zip(s.teile, s.bewegung):
            m = bew(h) if bew else None
            r.append(T.netz.v.copy() if m is None else m if not isinstance(m, tuple) else T.netz.v @ np.asarray(m[0]).T + np.asarray(m[1], float))
        return r


class Mannschaft:
    """Gerät und Bedienung als ein Oberteil. glieder: [(figur, maßstab, drehung, (x, y, z))]; die Haltung ist die Liste der Haltungen aller Glieder."""
    def __init__(s, *glieder):
        s.glieder = glieder
        s.teile = [T for g in glieder for T in g[0].teile]
        s.h = glieder[0][0].h

    def punkte(s, hs, phase=0.):
        r = []
        for (fig, k, dreh, ort), h in zip(s.glieder, hs):
            M = rot('z', dreh).T * k
            r += [v @ M + np.asarray(ort, float) for v in fig.punkte(h, phase)]
        return r


def um(punkt, achse, grad, dazu=(0, 0, 0)):
    """Drehung um einen festen Punkt, danach Versatz → (R, t) für Geraet."""
    R, p = rot(achse, grad), np.asarray(punkt, float)
    return R, p - R @ p + np.asarray(dazu, float)


def nach(a, b):
    """Erst Bewegung a, dann b."""
    return b[0] @ a[0], b[0] @ np.asarray(a[1], float) + b[1]


WEG = (np.zeros((3, 3)), (0, 0, -1.))                             # Teil ist in diesem Bild nicht da


def gestellt(fig, h, phase=0.):
    """Ein bewegliches Ding in fester Haltung als [(Netz, Stoff)] – für Kartenbilder."""
    return [(Netz(v, T.netz.f), T.stoff) for T, v in zip(fig.teile, fig.punkte(h, phase))]


def versetzt(teile, ort=(0, 0, 0), dreh=0, k=1.):
    """[(Netz, Stoff)] vergrößern, um z drehen und verschieben."""
    return [(n.skaliert(k).gedreht('z', dreh).verschoben(*ort), st) for n, st in teile]


class Buehne:
    """Stellt ein Bauwerk samt Bedienung in eine Kartenszene: alles gemeinsam um k vergrößert, um z gedreht, nach ort verschoben."""
    def __init__(s, k=1 / MENSCH, dreh=0, ort=(0, 0, 0)): s.k, s.dreh, s.ort = k, dreh, np.asarray(ort, float)

    def teile(s, teile): return versetzt(teile, s.ort, s.dreh, s.k)

    def figur(s, fig, h, stand=(0, 0, 0), blick=0, k=MENSCH):
        """Eintrag für gruppe; stand, blick und k wie im Bauwerk."""
        return fig, h, tuple(rot('z', s.dreh) @ np.asarray(stand, float) * s.k + s.ort), blick + s.dreh, k * s.k


def lampe(ort, ziel, groesse=1.2, staerke=6., farbe='#ffd9b0'):
    """Leuchtende Fläche außerhalb des Bildes: zusätzliches Licht für Kartenszenen, die hoch über dem Boden spielen. → (Netz, Stoff)"""
    k = groesse / 2
    n = Netz([(-k, -k, 0), (k, -k, 0), (k, k, 0), (-k, k, 0)], [(0, 1, 2, 3)])
    return n.matrix(ausrichten((0, 0, 1), np.asarray(ziel, float) - ort), ort), S.glut(farbe, farbe, staerke)


@S._merk
def schattenstoff(rx, ry, x0, y0, dicht):
    b = S.Bau('schatten')
    p = b.n('ShaderNodeMapping', {0: b.ort(), 1: (-x0 / rx, -y0 / ry, 0), 3: (1 / rx, 1 / ry, 0)}).outputs[0]
    r = b.n('ShaderNodeVectorMath', {0: p}, operation='LENGTH').outputs['Value']
    return b.fertig('#000000', 1., alpha=b.math('MULTIPLY', b.stufe(r, 1., .15), dicht))


def schatten(rx, ry, ort=(0, 0), z=.012, dicht=.62):
    """Weicher Schatten unter einem drehbaren Oberteil (das Bauwerk selbst bekommt von ihm keinen)."""
    x, y = ort
    return gitter(np.array([[(x + rx * u, y + ry * v, z) for v in (-1, 1)] for u in (-1, 1)])), schattenstoff(rx, ry, x, y, dicht)


# ---------------------------------------------------------------- Holz, Seil, Eisen
def gezimmert(netze, farbe=EICHE, alt=.35):
    """Hölzer nach ihrer Hauptrichtung sortiert, damit die Maserung längs läuft. → [(Netz, Stoff)]"""
    richtungen = {}
    for n in netze:
        richtungen.setdefault(int(np.argmax(np.ptp(n.v, axis=0))), []).append(n)
    return [(summe(l), S.holz(*farbe, achse=a, alt=alt)) for a, l in richtungen.items()]


def rad(r=.36, b=.09, speichen=8, saat=0):
    """Schweres Speichenrad um den Ursprung, Achse in x. → (Holz, Eisen)"""
    rg = np.random.default_rng(saat)
    felge = drehteil([(r * .78, -b / 2), (r * .96, -b / 2), (r * .96, b / 2), (r * .78, b / 2), (r * .78, -b / 2)], 30, deckel=False)
    nabe = zylinder((0, 0, -b * .95), (0, 0, b * .95), r * .20, r * .17, 14, .012)
    sp = [zylinder((r * .14, 0, 0), (r * .82, 0, 0), b * .24, b * .30, 7).skaliert(1, 1, 1.3).gedreht('z', i * 360 / speichen + rg.normal()) for i in range(speichen)]
    reif = drehteil([(r * .955, -b * .54), (r, -b * .54), (r, b * .54), (r * .955, b * .54)], 30, deckel=False)
    naegel = summe([kugel(b * .10, 6, 4, (r, 0, 0)).gedreht('z', i * 45 + 20) for i in range(8)])
    kappe = drehteil([(r * .13, b * .80), (r * .19, b * .84), (r * .15, b * 1.12), (0, b * 1.16)], 12, deckel=False)
    dreh = lambda n: n.gedreht('y', 90)
    return dreh(felge + nabe + summe(sp)), dreh(reif + naegel + kappe + kappe.skaliert(1, 1, -1))


def scheibenrad(r=.18, b=.09):
    """Volles Bohlenrad mit Eisenreif, Achse in x. → (Holz, Eisen)"""
    holz = summe([kasten(2 * np.sqrt(r * r - y * y) * .98, r * .62, b, .008).verschoben(0, y, 0) for y in (-r * .62, 0, r * .62)])
    eisen = drehteil([(r * .93, -b * .5), (r, -b * .5), (r, b * .5), (r * .93, b * .5)], 24, deckel=False) + zylinder((0, 0, -b * .75), (0, 0, b * .75), r * .22, None, 10, .006)
    return holz.gedreht('y', 90), eisen.gedreht('y', 90)


def seil(punkte, r=.012, laengs=None, drall=7.):
    """Gedrehtes Seil aus drei Litzen."""
    P = kurve(punkte, laengs or max(12, len(punkte) * 6))
    T = norm(np.gradient(P, axis=0))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = norm(np.cross(T, (.31, .43, .85)))
    w = np.cross(T, u)
    litze = lambda a: rohr(P + (np.cos(s / r / drall * TAU + a)[:, None] * u + np.sin(s / r / drall * TAU + a)[:, None] * w) * r * .55, r * .62, 5)
    return summe([litze(a) for a in (0, TAU / 3, 2 * TAU / 3)])


def wicklung(a, b, r, n=9, dick=.014):
    """Seil, das in n Windungen um die Strecke a–b gewickelt ist."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n * 14)
    P = np.stack([np.cos(t * n * TAU) * r, np.sin(t * n * TAU) * r, t * np.linalg.norm(b - a)], 1)
    return rohr(P, dick, 5).matrix(ausrichten((0, 0, 1), b - a), a)


def spannbuendel(a, b, r=.10, straenge=11, verdreht=1.4, dick=None):
    """Verdrilltes Sehnenbündel (Torsionsfeder) zwischen a und b, in der Mitte eingeschnürt."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 18)
    R = r * (1 - .28 * np.sin(np.pi * t))
    L = np.linalg.norm(b - a)
    d = dick or r * .30
    return summe([rohr(np.stack([np.cos(w + verdreht * t) * R, np.sin(w + verdreht * t) * R, t * L], 1), d, 6) for w in np.linspace(0, TAU, straenge, endpoint=False)]).matrix(ausrichten((0, 0, 1), b - a), a)


def niete(punkte, r=.014): return summe([kugel(r, 7, 5, p) for p in punkte])


def kettenstrang(punkte, glied=.045, dick=.010):
    """Eisenkette entlang einer Kurve."""
    P = kurve(punkte, 200)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(s[-1] / (glied * .78)))
    T = []
    for i in range(n):
        q = (i + .5) / n * s[-1]
        p = np.array([np.interp(q, s, P[:, j]) for j in range(3)])
        T.append(ring(glied * .36, dick, 10, 5).skaliert(1, .70, 1).skaliert(1.45, 1, 1).gedreht('x', 90 * (i % 2)).matrix(ausrichten((1, 0, 0), p - np.array([np.interp(q - 1e-3, s, P[:, j]) for j in range(3)])), p))
    return summe(T)


# ---------------------------------------------------------------- Boden und Stellung
def rundbohlen(r, z, br=.17, dicke=.07, saat=0, fehlt=(), dreh=0):
    """Runder Bohlenbelag. fehlt: Nummern weggebrochener Bohlen."""
    rg = np.random.default_rng(saat)
    n = int(round(2 * r / br))
    T = []
    for i in range(n):
        x = -r + (i + .5) * 2 * r / n
        l = 2 * np.sqrt(max(.01, r * r - x * x)) * rg.uniform(.97, 1.02)
        if i in fehlt:
            T.append(kasten(2 * r / n * .92, l * .32, dicke, .012).verschoben(x, -l * .32, z - dicke / 2))
            continue
        T.append(kasten(2 * r / n * .94, l, dicke, .012).gedreht('y', rg.normal() * 1.2).verschoben(x, rg.normal() * .012, z - dicke / 2 + rg.normal() * .006))
    return summe(T).gedreht('z', dreh)


def schanzkorb(r=.21, h=.44, saat=0, bruch=0.):
    """Geflochtener Weidenkorb voll Erde und Steine. bruch 0..1: aufgerissen und ausgelaufen. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    n, a = 13, np.linspace(0, TAU, 79)
    hoch = lambda w: h * (1 - bruch * (.45 + .4 * np.sin(w + saat)))
    T = [rohr([(r * np.cos(w), r * np.sin(w), 0), (r * 1.02 * np.cos(w), r * 1.02 * np.sin(w), hoch(w) + rg.uniform(.02, .06))], .014, 6) for w in np.arange(n) / n * TAU]
    for j in range(int(h / .040)):
        z = .02 + j * .040
        R = r + .013 * np.cos(a * n / 2 + (j % 2) * np.pi)
        m = hoch(a) > z
        if m.sum() < 12:
            continue
        i = np.where(m)[0]
        stueck = np.split(i, np.where(np.diff(i) > 1)[0] + 1)
        T += [rohr(np.stack([np.cos(a[k]) * R[k], np.sin(a[k]) * R[k], z + .006 * np.sin(a[k] * 3 + j)], 1), .019, 5) for k in stueck if len(k) > 3]
    voll = h * (1 - .6 * bruch)
    erde = drehteil([(r * .95, 0), (r * .96, voll - .05), (r * .72, voll + .01), (r * .3, voll + .045), (0, voll + .05)], 20).genarbt(.02, 9, saat)
    st = summe([stein((.05, .045, .035), i, .5, 9).verschoben(rg.uniform(-.6, .6) * r, rg.uniform(-.6, .6) * r, voll + .035) for i in range(6)])
    t = [(summe(T).gedreht('z', rg.uniform(0, 90)), S.holz('#75603f', '#2f2114', 2., achse=0, alt=.5)), (erde, S.fels('#4d3d2b', '#241a10', .25, 2.5, .2)), (st, S.fels('#77726a', '#38352f'))]
    if bruch:
        t.append((stein((r * 1.5, r * 1.2, .10), saat, .8, 16).verschoben(0, -r * .9, .02), S.fels('#4d3d2b', '#241a10', .1, 2.5, .2)))
    return t


def flechtzaun(r, von, bis, h=.36, saat=0, luecke=None):
    """Zaun aus Weidengeflecht im Bogen um den Ursprung (Winkel in Grad, 270 = vorn), dazwischen angespitzte Pfähle; luecke: (von, bis) niedergetrampelt. → (Geflecht, Pfähle)"""
    rg = np.random.default_rng(saat)
    w = np.arange(von, bis + .1, 360 * .185 / (TAU * r))
    heil = lambda g: luecke is None or not (luecke[0] < g < luecke[1])
    ort = lambda g, k=1.: v3(np.cos(np.radians(g)) * r * k, np.sin(np.radians(g)) * r * k, 0)
    pf = [stamm(ort(g) - (0, 0, .1), ort(g, rg.uniform(1.0, 1.09)) + (0, 0, (h + rg.uniform(.10, .26)) * (1 if heil(g) else .35)), .046, .13, i, 8) for i, g in enumerate(w)]
    T = []
    for j in range(int(h / .068)):
        a = np.linspace(von - 2, bis + 2, 130)
        R = r * (1 + .02 * j * .068 / h) + .034 * np.cos(np.pi * (a - von) / (w[1] - w[0]) + (j % 2) * np.pi)
        z = .04 + j * .068 + .010 * np.sin(np.radians(a) * 9 + j)
        ok = np.array([heil(g) or j < 2 for g in a])
        for i in np.split(np.arange(130), np.where(np.diff(ok.astype(int)))[0] + 1):
            if ok[i[0]] and len(i) > 3:
                T.append(rohr(np.stack([np.cos(np.radians(a[i])) * R[i], np.sin(np.radians(a[i])) * R[i], z[i]], 1), .036, 6))
    return summe(T), summe(pf)


def wimpel(ort, h=1.4, b=.62, l=.40, richtung=0, saat=0, risse=.10):
    """Mast mit ausgefranster, schwer im Wind liegender Fahne in Teamfarbe. → [(Netz, Stoff)]"""
    x, y, z = ort
    rg = np.random.default_rng(saat)
    U, Tz = np.linspace(0, 1, 30), np.linspace(0, 1, 13)
    ausfransen = np.interp(Tz, np.linspace(0, 1, 9), rg.uniform(-risse, risse, 9)) - .30 * (1 - np.abs(Tz * 2 - 1)) ** 1.0
    g = np.array([[(u * b * (1 + a) + .02, .07 * (.25 + u) * np.sin(u * 7.5 + t * 1.6 + saat), h - .07 - l * t * (1 - .18 * u) - .13 * u ** 1.6 * b / .6) for t, a in zip(Tz, ausfransen)] for u in U])
    tuch = gitter(g).verdickt(.012).gedreht('z', richtung).verschoben(x, y, z)
    spitze = klinge(.15, .075, .03, .8, 6, verjuengung=1.).verschoben(x, y, z + h + .02) + kugel(.030, 9, 6, (x, y, z + h + .01))
    return [(stamm((x, y, z - .05), (x, y, z + h), .024, 0, saat, 8), S.holz('#4a3524', '#1b110a')), (spitze, S.eisen(rost=.6)), (tuch, S.tuch(team='haupt'))]


def lappen(ort, b=.5, l=.6, dreh=0, saat=0, rutsch=.10):
    """Zerknülltes Tuch in Teamfarbe, das über Trümmern liegt. → [(Netz, Stoff)]"""
    u, t = np.linspace(-.5, .5, 14), np.linspace(-.5, .5, 14)
    P = np.array([[(x * b, y * l, 0) for y in t] for x in u])
    q = P.reshape(-1, 3)
    q = q + np.stack([fraktal(q, 4, 2, saat) * .05, fraktal(q, 4, 2, saat + 5) * .05, np.abs(fraktal(q, 5, 3, saat + 9)) * rutsch + .02], 1)
    return [(gitter(q.reshape(14, 14, 3)).verdickt(.012).gedreht('z', dreh).verschoben(*ort), S.tuch(team='haupt'))]


def bruchholz(r, n=22, saat=0, hoch=.22, lang=(.35, 1.1), dick=(.06, .12), verkohlt=.45):
    """Haufen gebrochener, zum Teil verkohlter Balken und Bretter. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    heil, schwarz = [], []
    for i in range(n):
        a, q = rg.uniform(0, TAU), r * np.sqrt(rg.uniform(0, 1))
        L, d = rg.uniform(*lang), rg.uniform(*dick)
        k = kasten(d * rg.uniform(1, 2.2), L, d * .8, d * .12)
        ende = k.v[:, 1] > L * .4
        k.v[ende, 1] += rg.uniform(-.10, .10, ende.sum()) * L * .6
        k = k.gedreht('x', rg.uniform(-16, 16)).gedreht('y', rg.uniform(-25, 25)).gedreht('z', rg.uniform(0, 360)).verschoben(np.cos(a) * q, np.sin(a) * q, hoch * (1 - q / r) + d * .6 + .02)
        (schwarz if rg.uniform() < verkohlt else heil).append(k)
    return gezimmert(heil) + ([(summe(schwarz), S.holz(*KOHLE, alt=.15))] if schwarz else [])


def brandfleck(ort, r=.5, saat=0):
    """Rußige, verbrannte Erde: flache Kuppe, die nach außen im Erdfleck des Gebäudes verschwindet."""
    return dreck(r * 1.3, saat, .115, 44).verschoben(ort[0], ort[1], 0), S.fels('#16120f', '#080605', 0., 3., .3)


def kugelhaufen(r=.075, lagen=3, saat=0):
    """Pyramide aus Eisenkugeln, Mitte im Ursprung."""
    T = []
    for e in range(lagen):
        n = lagen - e
        for i in range(n):
            for j in range(n - i):
                T.append(kugel(r, 14, 10, ((i + j / 2 - (n - 1) / 2 + (n - 1) / 6) * 2 * r, (j - (n - 1) / 3) * r * 1.732, r + e * r * 1.63)))
    return summe(T).gedreht('z', saat * 37)


# ---------------------------------------------------------------- Geschoss, Winde
def speerbolzen(l=.9, r=.017):
    """Schwerer Ballistenbolzen: Spitze nach -y bei -l, Fuß im Ursprung. → (Schaft, Spitze, Federn)"""
    schaft = zylinder((0, 0, 0), (0, -l * .84, 0), r, r * .85, 9)
    spitze = summe([klinge(l * .24, r * 5.2, r * 1.3, .8, 5, verjuengung=1.).gedreht('z', w) for w in (0, 90)]).verschoben(0, 0, l * .78) + zylinder((0, 0, l * .70), (0, 0, l * .82), r * 1.25, r * 1.5, 9)
    federn = summe([umriss([(r * .6, -.02), (r * 3.2, -.05), (r * 3.4, l * .14), (r * .6, l * .22)], .006, .002).gedreht('z', w) for w in (60, 180, 300)]).verschoben(0, 0, l * .04)
    return schaft, spitze.gedreht('x', 90), federn.gedreht('x', 90)


def haspel(b=.5, r=.045, speichen=4, arm=.17, seiten=(1, -1)):
    """Winde quer in x um den Ursprung: Welle mit aufgewickeltem Seil und Griffstangen an den Enden. → (Holz, Eisen, Seil)"""
    welle = zylinder((-b / 2 - .06, 0, 0), (b / 2 + .06, 0, 0), r * .75, None, 12)
    stangen = summe([zylinder((g * (b / 2 + .04), 0, 0), (g * (b / 2 + .04), arm * np.cos(w), arm * np.sin(w)), .016, .020, 8) for g in seiten for w in np.linspace(0, TAU, speichen, endpoint=False)])
    eisen = summe([zylinder((g * b / 2 - .012, 0, 0), (g * b / 2 + .012, 0, 0), r * 1.9, None, 16, .004) for g in (1, -1)])
    return welle + stangen, eisen, wicklung((-b * .30, 0, 0), (b * .30, 0, 0), r * .95, 12, .013)


# ---------------------------------------------------------------- Bedienung
def knecht(kopf='kessel', wams=('#7d6b50', '#3f3222'), schuerze=False):
    """Geschützknecht: gesteppter Wams, Waffenrock in Teamfarbe, derbe Stiefel. kopf: 'kessel' (Eisenhut) oder 'bund' (speckige Leinenhaube)."""
    fig = Mensch('mann', hoehe=1.8, haut=S.haut('#a87f66', dreck=.85, falten=.35), formen=hagergesicht().alt(.5),
                 masse={'kopf': 1.14, 'hand': 1.34, 'hals': (.8, 1.3), 'brust': (1., 1.16, 1.18), 'bauch': (1., 1.15, 1.2), 'oarm': (1., 1.25), 'uarm': (1., 1.25), 'oschenkel': (.95, 1.12), 'uschenkel': (.95, 1.15), 'fuss': 1.2})
    fig.teil('augen', fig.augen, S.auge('#5a5a4a'))
    haare(fig, S.haar('#3a2c20', '#6a543c'), .05, .0045, 420, 'unten', 'bart', krause=.5)
    hose(fig, S.tuch('#4a4034', '#241d15', boden=.35), .020, 1.9, 7)
    stiefel(fig, S.leder('#38271b', boden=.16), .52, stulpe=.05)
    hemd(fig, steppstoff(*wams), .026, 1.72, .44, .012, 6)
    rock = S.tuch(team='haupt') if not schuerze else S.leder('#6b4a30', '#2a190e')
    fig.teil('rock', fig.rock(.70, .34, weite=.08, falten=8, ab=.040, tiefe=.018, zipfel=.03, nu=72, nv=18), rock, schwung=wehen(.03))
    brust = (fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R') > .5) & (fig.koerper.v[:, 2] < fig.z(.835)) & (np.abs(fig.koerper.v[:, 0]) < .15)
    fig.teil('latz', fig.huelle(brust, .040, .007, 9), S.tuch(team='haupt'), fein=1)
    fig.teil('gurt', fig.guertel(.60, .050, ab=.056), S.leder('#2f1f14'))
    if kopf == 'kessel':
        helm(fig, 'kessel', S.eisen(rost=.6), S.leder(), 1.16)
    else:
        m, h = kopfmass(fig)
        kappe = drehteil([(1.10, -.10), (1.12, .10), (1.03, .50), (.78, .84), (.40, 1.03), (0, 1.08)], 28, deckel=False).verdickt(.07)
        klappen = summe([umriss([(-.36, -.75), (.30, -.70), (.42, .1), (-.42, .1)], .08, .03).gedreht('z', g * 90).verschoben(g * 1.06, .10, 0) for g in (1, -1)])
        fig.starr('kappe', (kappe + klappen).skaliert(*(h * 1.10)).verschoben(*m), 'kopf', S.tuch('#93866a', '#463b29'))
    nur_haut(fig, 'kopf', 'kiefer', 'hals', *HAENDE)
    return fig
