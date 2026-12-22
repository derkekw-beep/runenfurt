"""Truhen: jede Belohnungstruhe geschlossen und offen, gerendert mit durchsichtigem Grund.
Aufruf: python truhen.py bild [name …]   rechnet in voller Güte nach ui/truhen/<name>.webp (448×448) und <name>_o.webp (576×576)
        python truhen.py zeig [name …]   schnelle Vorschau nach $AUS/<name>.png (zu, offen, daneben in Spielgröße)
        python truhen.py blatt           Übersicht aller fertigen Bilder aus ui/truhen nach $AUS/blatt.png
Umgebung: FAEDEN, PROBEN, AUS. Beide Bilder einer Truhe haben denselben Maßstab, dieselbe Mitte und stehen gleich weit über dem unteren Rand
(50 bzw. 62 Bildpunkte wie bisher im Verhältnis), damit sie sich beim Öffnen deckungsgleich ablösen."""
import math
import os
import sys
import time
import numpy as np
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, 'figuren')]
AUS = os.environ.get('AUS') or '/tmp/claude-0/s/912902530416/scratchpad/look/truhen'
ZIEL = os.path.join(HIER, '..', 'ui', 'truhen')
PX, PX_OFFEN, RAND, RAND_OFFEN = 448, 576, 50, 62   # Bildkanten und Abstand der Truhe vom unteren Bildrand
DREH = -32                                          # Schauseite nach links vorn gedreht, rechts sieht man die Stirnseite
BLICK = math.radians(27)                            # Blickwinkel von oben
WEIT = 1.46                                         # Breite des geschlossenen Bilds in Truhenmaßen
if __name__ == '__main__' and sys.argv[1:2] != ['blatt']:
    import bpy
    from mathutils import Matrix
    from kit import bild as B
    from teile_truhen import *


class Truhe:
    """Sammelt die Teile einer Truhe. fest: Unterteil; deckel: klappt um die Hinterkante (angel = y, z); zu/offen: nur im jeweiligen Bild; inhalt() → Teile."""
    def __init__(s, b, t, h, gross=1., winkel=104, schein='#ffac58', kraft=11.):
        s.b, s.t, s.h, s.gross, s.winkel, s.schein, s.kraft = b, t, h, gross, winkel, schein, kraft
        s.fest, s.deckel, s.zu, s.offen, s.angel = [], [], [], [], (t / 2, h)
        s.inhalt = lambda: []
        s.schatten = [(0, 0, b, t)]          # Rechtecke (x, y, b, t), unter denen der Boden dunkel ist
        s.schatten_offen = []
        s.lampe = (0, -.16, h + .32)


# ---------------------------------------------------------------- Bausteine
def rahmenwand(b, t, h, reihen, dicke, z0=0., saat=0):
    """Vier Bretterwände → (Netz mit Faser in x, Netz mit Faser in y)."""
    vorn = summe([wand(b, h, reihen, dicke, saat).verschoben(0, -t / 2 + dicke / 2, z0), wand(b, h, reihen, dicke, saat + 1).verschoben(0, t / 2 - dicke / 2, z0)])
    seit = summe([wand(t - 2 * dicke, h, reihen, dicke, saat + 2 + i).gedreht('z', 90).verschoben(x * (b / 2 - dicke / 2), 0, z0) for i, x in enumerate((-1, 1))])
    return vorn, seit


def eckbaender(b, t, zs, lang=.15, breit=.05, d=.011, saat=0):
    """Eisenwinkel um die senkrechten Kanten in den Höhen zs, mit Nägeln."""
    T, N = [], []
    for k, z in enumerate(zs):
        for i, (sx, sy) in enumerate(((1, -1), (-1, -1), (1, 1))):
            x, y = sx * b / 2, sy * t / 2
            T.append(band([(x - sx * lang, y, z), (x, y, z), (x, y - sy * lang, z)], breit, d, (0, 0, 1), (0, 0, z), saat + i + 5 * k))
            N.append(naegel([(x - sx * lang * .78, y + sy * d, z), (x - sx * lang * .34, y + sy * d, z)], (0, sy, 0), .011, saat + i))
            N.append(naegel([(x + sx * d, y - sy * lang * .78, z), (x + sx * d, y - sy * lang * .34, z)], (sx, 0, 0), .011, saat + i + 3))
    return summe(T), summe(N)


def deckelband(linie, h, x, breit, d=.012, saat=0, raus=0.):
    """Band quer über einen gewölbten Deckel samt Nägeln. raus: so weit hängt es vorn über die Fuge."""
    weg = [(x, y, z + h) for y, z in linie]
    if raus:
        weg = [(x, weg[0][1], weg[0][2] - raus)] + weg
    P = np.array(weg)
    N = []
    for i in range(1, len(P) - 1, 3):
        n = norm(np.cross((1., 0, 0), P[i + 1] - P[i - 1]))
        n = n if n @ (P[i] - (x, 0, h)) > 0 else -n
        N += [nagel(P[i] + n * d + (s * breit * .26, 0, 0), n, .011, i + saat) for s in (-1, 1)]
    return band(weg, breit, d, (1, 0, 0), (x, 0, h), saat), summe(N)


def geldlager(tr, hoch=.10, muenzen=170, dinge=(), wand_=.05, tief=.07, bereich=(1., 1.), gold=None, saat=0, r=.036):
    """Üblicher Inhalt: Münzhaufen, in den die dinge [(teile, x, y, sink)] gelegt sind."""
    H = Schuettung(tr.b - 2 * wand_, tr.t - 2 * wand_, tr.h - tief, hoch, saat)
    gold = gold or altgold(insel=.75, dreck=.85, rauh=.32)
    T = [(H.grund(), altgold('#3a2814', '#120a05'))]
    erst = H.muenzen(int(muenzen * .45), r, bereich=bereich)
    for teile, x, y, sink in dinge:
        T += H.lege(teile, x, y, sink)
    return T + [(erst, gold), (H.muenzen(int(muenzen * .55), r, bereich=bereich), gold)]


def auf_woelbung(n, linie, h, x, y):
    """Legt ein Netz, dessen Schauseite nach -Y zeigt, bei (x, y) flach auf einen gewölbten Deckel."""
    i = max(1, int(np.searchsorted(linie[:, 0], y)))
    p, q = linie[i - 1], linie[i]
    e = norm(q - p)
    return n.gedreht('x', -math.degrees(math.atan2(e[0], e[1]))).verschoben(x, *(p + (q - p) * (y - p[0]) / (q[0] - p[0])) + (0, h))


def gedreht(teile, achse, grad):
    return [(n.gedreht(achse, grad), st) for n, st in teile]


# ---------------------------------------------------------------- Die Truhen
def holz():
    """Holztruhe: rohe Stollentruhe auf vier Brettfüßen, flacher Bohlendeckel, Seilgriff. Beutel, Pergament, ein paar Münzen."""
    b, t, h = 1.0, .60, .50
    tr = Truhe(b, t, h, 1., 101)
    w = dict(farbe='#74532f', dunkel='#2d1b0d', grau=.35)
    x_, y_, z_ = eiche(achse=0, **w), eiche(achse=1, **w), eiche(achse=2, **{**w, 'farbe': '#694a2b'})
    stollen = [bohle(h, .055, .16, .010, i, kerben=4).gedreht('y', -90).verschoben(sx * (b / 2 - .08), sy * (t / 2 - .0275), h / 2) for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    vorn = [wand(b - .30, h - .12, 2, .040, 3 + k).verschoben(0, sy * (t / 2 - .032), .12) for k, sy in enumerate((-1, 1))]
    seit = [wand(t - .10, h - .10, 2, .045, 7 + k).gedreht('z', 90).verschoben(sx * (b / 2 - .035), 0, .10) for k, sx in enumerate((-1, 1))]
    tr.fest += [(summe(stollen), z_), (summe(vorn), x_), (summe(seit), y_)]
    ei = schmiede(rost=.95)
    bohlen = [bohle(b + .08 + .015 * (i % 2), (t + .07) / 3 - .005, .046, .012, 20 + i, kerben=5).gedreht('x', (-.5, .4, -.3)[i]).verschoben(.006 * (i - 1), (i - 1) * (t + .07) / 3, h + .025) for i in range(3)]
    leisten = [bohle(t + .02, .085, .034, .009, 30 + i, kerben=4).gedreht('z', 90).verschoben(sx * (b / 2 - .10), 0, h + .064) for i, sx in enumerate((-1, 1))]
    tr.deckel += [(summe(bohlen), x_), (summe(leisten), y_)]
    tr.deckel.append((summe([bohle(t - .16, .075, .030, .008, 34 + i, kerben=4).gedreht('z', 90).verschoben(x, .01, h - .012) for i, x in enumerate((-.30, .02, .32))]), y_))
    vo = -t / 2 - .035
    baender = [band([(x, t / 2 + .04, h - .02), (x, t / 2 + .04, h + .049), (x, -t / 2 + .09, h + .049)], .052, .010, (1, 0, 0), (x, 0, h), 4 + i, (0, .09)) for i, x in enumerate((-.21, .21))]
    baender.append(band([(0, -t / 2 + .13, h + .049), (0, vo, h + .049), (0, vo, h - .12)], .070, .011, (1, 0, 0), (0, 0, h), 9, (.06, 0)))
    n = naegel([(x, y, h + .058) for x in (-.21, .21) for y in (-.12, .02, .16)] + [(sx * (b / 2 - .10) + .02 * k, y, h + .080) for sx in (-1, 1) for k, y in ((-1, -.24), (1, 0), (-1, .23))], (0, 0, 1), .013, 3)
    tr.deckel.append((summe(baender) + n, ei))
    flick = platte([(-.075, -.05), (.07, -.055), (.08, .05), (-.07, .045)], .008, (-.20, -t / 2 + .012, .27))
    tr.fest.append((flick + naegel([(-.20 + x, -t / 2 + .006, .27 + z) for x in (-.055, .055) for z in (-.034, .034)], r=.010) + naegel([(sx * (b / 2 - .08) + k * .035, -t / 2, z) for sx in (-1, 1) for z in (.17, .30, .43) for k in (-1, 1)], r=.013, saat=2), ei))
    tr.fest.append((summe([seilgriff((b / 2 - .012, 0, .37), (1, 0, 0), .24, .12, .018), seilgriff((-b / 2 + .012, 0, .37), (-1, 0, 0), .24, .12, .018)]), leinen('#8b7650', '#3f301c')))
    tr.fest.append((ring(.026, .009, 14, 7).gedreht('y', 90).verschoben(0, -t / 2 - .04, h - .10), ei))
    tr.zu += schloss((0, -t / 2 - .055, h - .085), 1.05)
    tr.inhalt = lambda: geldlager(tr, .07, 90, [(beutel(.135, 1), -.25, .03, .22), (beutel(.115, 2, S.leder('#6b3a24', '#2e160b', '#9a6040')), .30, .08, .2), (gedreht(rolle(.36, .040, 1), 'z', 24), .06, .10, .1), (gedreht(rolle(.30, .034, 2, False), 'z', -18), .02, .16, .0)], .06, .09, saat=1)
    tr.schatten_offen = [(0, .33, b, .12)]
    return tr


def eisen():
    """Eisentruhe: vernietete Kriegskasse mit Bandgitter, zwei Vorhängeschlössern und dem Riegelwerk im Deckel. Barren und Münzen."""
    b, t, h = .98, .62, .47
    tr = Truhe(b, t, h, 1.02, 100)
    blech, ei = schmiede('#54575b', '#292a2d', rost=.8, rauh=.55), schmiede('#7d8083', '#3e4043', rost=.55)
    v, s = rahmenwand(b, t, h - .03, 1, .035, .03, 1)
    tr.fest.append((v + s + bohle(b + .05, t + .05, .05, .010, 5).verschoben(0, 0, .03), blech))
    xs, zs = (-.435, -.145, .145, .435), (.115, .335)
    G, N = [], []
    for i, x in enumerate(xs):
        G.append(band([(x, -t / 2, .05), (x, -t / 2, h - .01)], .062, .013, (1, 0, 0), (x, 0, .3), i))
    for i, z in enumerate(zs):
        G.append(band([(-b / 2, t / 2, z), (-b / 2, -t / 2, z), (b / 2, -t / 2, z), (b / 2, t / 2, z)], .056, .018, (0, 0, 1), (0, 0, z), 9 + i))
    for i, y in enumerate((-.20, .0, .20)):
        G += [band([(sx * b / 2, y, .05), (sx * b / 2, y, h - .01)], .056, .013, (0, 1, 0), (0, y, .3), 20 + i) for sx in (-1, 1)]
    N.append(naegel([(x, -t / 2 - .018, z) for x in xs for z in zs] + [(x, -t / 2 - .013, z) for x in xs for z in (.225, .42)], r=.018, saat=1))
    N.append(naegel([((a + c) / 2, -t / 2, z) for a, c in zip(xs[:-1], xs[1:]) for z in (.17, .28)], r=.010, saat=2))
    N.append(naegel([(b / 2 + .018, y, z) for y in (-.20, .0, .20) for z in zs if (y, z) != (0, .335)], (1, 0, 0), .018, 3))
    tr.fest += [(summe(G), ei), (summe(N), ei), (ringgriff((b / 2 + .020, 0, .345), (1, 0, 0), .085, .015), ei)]
    B_, T_ = b + .055, t + .055
    platte_ = bohle(B_, T_, .060, .014, 8, .0015, 6).verschoben(0, 0, h + .032)
    rand = band([(-B_ / 2, -T_ / 2, h + .03), (B_ / 2, -T_ / 2, h + .03), (B_ / 2, T_ / 2, h + .03), (-B_ / 2, T_ / 2, h + .03), (-B_ / 2, -T_ / 2, h + .03)], .066, .010, (0, 0, 1), (0, 0, h), 3)
    oben = [band([(x, -T_ / 2 + .01, h + .062), (x, T_ / 2 - .01, h + .062)], .058, .012, (1, 0, 0), (x, 0, 0), 30 + i) for i, x in enumerate(xs)] + [band([(-B_ / 2 + .01, y, h + .062), (B_ / 2 - .01, y, h + .062)], .054, .017, (0, 1, 0), (0, y, 0), 40 + i) for i, y in enumerate((-.21, .02, .24))]
    kopf = naegel([(x, y, h + .079) for x in xs for y in (-.21, .02, .24)], (0, 0, 1), .019, 5)
    tr.deckel += [(platte_, blech), (summe(oben) + rand + kopf, ei)]
    ueber = [band([(x, -T_ / 2 - .010, h + .05), (x, -T_ / 2 - .010, h - .14)], .060, .012, (1, 0, 0), (x, 0, h), 50 + i, (0, 0)) for i, x in enumerate((-.29, .29))]
    tr.deckel.append((summe(ueber), ei))
    werk = [kasten(.30, .22, .035, .006, (0, 0, h - .018)), kasten(b - .16, .030, .022, .004, (0, -.20, h - .012)), kasten(b - .16, .030, .022, .004, (0, .20, h - .012))]
    werk += [kasten(.030, t - .14, .020, .004, (x, 0, h - .024)) for x in (-.36, .36)] + [kasten(.30, .026, .020, .004, (sx * .27, .0, h - .026)) for sx in (-1, 1)]
    werk += [kasten(.055, .060, .034, .006, (x, -t / 2 + .085, h - .020)) for x in (-.36, -.18, 0, .18, .36)] + [ring(.055, .010, 24, 7).verschoben(0, 0, h - .042), kugel((.026, .026, .016), 14, 8, (0, 0, h - .042))]
    tr.deckel += [(summe(werk), schmiede('#8a8478', '#4a4439', rost=.35, rauh=.36))]
    tr.fest += schluesselblech((0, -t / 2 - .004, .225), .17, .21, schmiede('#8a7348', '#3d2d16', rost=.25, blank='#d0b27a'))
    tr.zu += schloss((-.29, -t / 2 - .060, h - .085), 1.0) + schloss((.29, -t / 2 - .060, h - .085), 1.0)
    silber = schmiede('#9b9d9e', '#5a5c5e', rost=.05, rauh=.34)
    lage = summe([barren(.19, .072, .050, i).gedreht('z', 90 + (i * 13 % 7 - 3)).verschoben((i % 4) * .088, 0, (i // 4) * .047 - (i // 4) * .001 * i) for i in range(7)]).verschoben(-.13, 0, 0)
    tr.inhalt = lambda: geldlager(tr, .07, 150, [([(lage, silber)], .20, .03, .05), (beutel(.13, 3), -.28, .08, .25)], .045, .085, saat=2)
    tr.schatten_offen = [(0, .33, b, .10)]
    return tr


def prisma(umr, xs, saat=0, rauh=0.):
    """Körper aus einem Querschnitt (y, z), entlang x über die Stellen xs gezogen."""
    P = np.array([[(x, y, z) for x in xs] for y, z in umr])
    n = nach_aussen(gitter(P, True, False, True))
    return n.verformt(lambda v: v + np.stack([v[:, 0] * 0, fraktal(v, 4., 3, saat), fraktal(v, 4., 3, saat + 5)], 1) * rauh) if rauh else n


def riesen():
    """Schwere Truhe: aus einem ganzen Eichenstamm gehauen, fünf Eisenbänder, drei Schlösser, Zugringe an den Stirnen."""
    b, r, zc, h = 1.20, .375, .335, .43
    t = 2 * math.sqrt(r * r - (h - zc) ** 2)
    tr = Truhe(b, t, h, 1.01, 101, kraft=13.)
    a0 = math.asin((h - zc) / r)
    unten = np.array([(math.cos(a) * r, max(.0, zc + math.sin(a) * r)) for a in np.linspace(a0, -math.pi - a0, 46)])
    oben = np.array([(math.cos(a) * r, zc + math.sin(a) * r + .006) for a in np.linspace(math.pi - a0, a0, 36)])
    x0 = b / 2 - .12
    trog = np.vstack([unten, [(-.255, h), (-.235, .15), (.235, .15), (.255, h)]])
    innen = np.array([(math.cos(a) * (r - .075), zc + math.sin(a) * (r - .075) + .006) for a in np.linspace(a0 + .30, math.pi - a0 - .30, 24)])
    haube = np.vstack([oben, [(.27, h + .006)], innen, [(-.27, h + .006)]])
    stamm = eiche('#6e4c2d', '#21130a', .35, 0, 30., (0, .04, .30), schlamm=.16, borke=(0, zc, r))
    lang, stirn = np.linspace(-x0, x0, 26), lambda s: np.array([s * x0, s * (x0 + .06), s * (b / 2 - .012), s * b / 2])
    def kappe(u, s):
        n = prisma(u, stirn(s), 1 if u is unten else 2, .011)
        m = np.abs(n.v[:, 0]) > b / 2 - .004
        n.v[m, 1:] = (n.v[m, 1:] - (0, zc)) * .97 + (0, zc)
        return n
    tr.fest.append((prisma(trog, lang, 1, .011) + kappe(unten, -1) + kappe(unten, 1), stamm))
    tr.deckel.append((prisma(haube, lang, 2, .011) + kappe(oben, -1) + kappe(oben, 1), stamm))
    ei = schmiede(rost=.85)
    U, O, N, M = [], [], [], []
    for i, x in enumerate((-.50, -.25, 0, .25, .50)):
        br = .085 if i % 2 == 0 else .060
        U.append(band([(x, y * 1.012, zc + (z - zc) * 1.012) for y, z in unten[::3]], br, .017, (1, 0, 0), (x, 0, zc), i))
        O.append(band([(x, y * 1.012, zc + (z - zc) * 1.012) for y, z in oben[::3]], br, .017, (1, 0, 0), (x, 0, zc), i + 9))
        for w in np.radians((198, 214, 232, 340, 325)):
            n = np.array([0, math.cos(w), math.sin(w)])
            N += [nagel((x + s * br * .25, n[1] * (r * 1.012 + .017), zc + n[2] * (r * 1.012 + .017)), n, .014, i * 7) for s in (-1, 1)]
        for w in np.radians((28, 50, 72, 94, 116, 138, 156)):
            n = np.array([0, math.cos(w), math.sin(w)])
            M += [nagel((x + s * br * .25, n[1] * (r * 1.012 + .017), zc + n[2] * (r * 1.012 + .017)), n, .014, i * 5) for s in (-1, 1)]
    tr.fest.append((summe(U + N), ei))
    ueber = [band([(x, -r * math.cos(w) * 1.05 - .01, zc + r * math.sin(w) * 1.05) for w in np.linspace(.75, -.16, 12)], .070, .015, (1, 0, 0), (x, 0, zc), 60 + i, (.07, 0)) for i, x in enumerate((-.25, 0, .25))]
    tr.deckel.append((summe(O + M + ueber), ei))
    tr.fest.append((summe([ringgriff((s * b / 2, 0, .30), (s, 0, 0), .105, .019) for s in (-1, 1)]), ei))
    keil = lambda x, s: umriss([(0, 0), (.20, 0), (.02, .13)], .11, .008).gedreht('z', 90).verschoben(x, 0, 0).skaliert(1, s, 1).verschoben(0, s * .20, 0)
    tr.fest.append((summe([keil(x, s) for x in (-.37, .37) for s in (-1, 1)]), eiche('#5f4730', '#22150b', .4, 1)))
    for x, g in ((-.25, .95), (0, 1.25), (.25, .95)):
        tr.zu += schloss((x, -r - .055, h - .055), g)
    dinge = [(beutel(.15, 4), -.36, .06, .2), (beutel(.13, 5, S.leder('#4a3a2a', '#1d140c', '#7d6446')), .40, .10, .2), (gedreht(rolle(.36, .045, 3), 'z', 12), .02, .10, .05), (gedreht(rolle(.34, .040, 4), 'z', -14), .06, .17, -.2),
             (gedreht(urkunde(.20, .26, 2), 'z', 24), -.10, -.06, 0), (gedreht(runenstein(.075, 3, 2, '#9474e4', 2.), 'x', 24), .20, -.05, .2), (kelch(.19), -.18, .12, .15)]
    tr.inhalt = lambda: geldlager(tr, .11, 210, dinge, .13, .055, saat=3)
    tr.schatten = [(0, 0, b, t * .80)]
    tr.schatten_offen = [(0, .30, b, .20)]
    return tr


def steindeckel(b, t, kante, hoch, first, saat=0):
    """Walmdeckel aus einem Stein, unten ausgehöhlt → (Außenseite, Höhlung): Ringe aus Rechtecken von innen über die Unterkante bis zum First."""
    def rechteck(u, v, z, n=20):
        s = np.linspace(-1, 1, n, endpoint=False)
        return np.r_[np.c_[s * u / 2, s * 0 - v / 2, s * 0 + z], np.c_[s * 0 + u / 2, s * v / 2, s * 0 + z], np.c_[-s * u / 2, s * 0 + v / 2, s * 0 + z], np.c_[s * 0 - u / 2, -s * v / 2, s * 0 + z]]
    c = .012
    R = [(b - .30, t - .30, .10), (b - .18, t - .18, .012), (b - .17, t - .17, 0), (b - 2 * c, t - 2 * c, 0), (b, t, c), (b, t, kante - c), (b - 2 * c, t - 2 * c, kante)]
    R += [(b + (first[0] - b) * u, t + (first[1] - t) * u, kante + (hoch - kante) * u) for u in (.12, .3, .5, .7, .88, .97)] + [(first[0] - 2 * c, first[1] - 2 * c, hoch)]
    rauh = lambda n: n.verformt(lambda v: v + np.stack([fraktal(v, 6., 4, saat + i) for i in range(3)], 1) * .009)
    ganz = np.stack([rechteck(*q) for q in R], 1)
    aussen, innen = gitter(ganz[:, 3:], True), gitter(ganz[:, :4], True)
    m = len(R) - 3
    aussen.f.append(tuple(i * m + m - 1 for i in range(len(ganz))))
    innen.f.append(tuple(i * 4 for i in range(len(ganz)))[::-1])
    return rauh(aussen), rauh(innen)


def runen():
    """Runentruhe: Steinlade aus schwarzem Fels mit Walmdeckel, in Eisen gefasst; in den Rillen glimmt es."""
    b, t, h = .98, .58, .45
    tr = Truhe(b, t, h, 1.0, 101, '#b9a6ea', 9.)
    glut = '#7d62c8'
    bild('runen_vorn', runenzeile(b, .26, [0, 6, None, 9, 1], .58, einzug=.08))
    bild('runen_seite', runenzeile(t, .26, [7, 2, 3], .56, einzug=.09))
    bild('runen_deckel', runenzeile(b, .20, [None, None, None, 3, 7, 0, None, None, None], .50, rand=False))
    vorn = runenfels('#404147', glut=glut, gravur=('runen_vorn', (-b / 2, .12), (b / 2, .38), (0, 2)), staerke=2.)
    seite = runenfels('#404147', glut=glut, gravur=('runen_seite', (-t / 2, .12), (t / 2, .38), (1, 2)), staerke=2.)
    fels, ei = runenfels('#494a51'), schmiede('#6c6e73', '#2c2d31', rost=.8)
    platte_ = lambda l, saat: bohle(l, h - .07, .085, .016, saat, .0035, 7, 26).gedreht('x', 90)
    tr.fest += [(platte_(b, 1).verschoben(0, -t / 2 + .0425, h / 2 + .035), vorn), (platte_(b, 2).verschoben(0, t / 2 - .0425, h / 2 + .035), fels)]
    tr.fest += [(platte_(t - .17, 3 + i).gedreht('z', 90).verschoben(s * (b / 2 - .0425), 0, h / 2 + .035), seite) for i, s in enumerate((-1, 1))]
    tr.fest.append((bohle(b + .11, t + .11, .085, .018, 8, .004, 9, 26).verschoben(0, 0, .0425), fels))
    decke = runenfels('#494a51', glut=glut, gravur=('runen_deckel', (-b / 2, -t / 2 - .02), (b / 2, -t / 2 + .18), (0, 1)), staerke=2.)
    aussen, hoehlung = steindeckel(b + .09, t + .09, .075, .25, (b * .60, .13), 4)
    tr.deckel += [(aussen.verschoben(0, 0, h + .004), decke), (hoehlung.verschoben(0, 0, h + .004), fels)]
    G, N = [], []
    for i, (sx, sy) in enumerate(((1, -1), (-1, -1), (1, 1))):
        x, y = sx * b / 2, sy * t / 2
        for z in (.115, h - .045):
            G.append(band([(x - sx * .13, y, z), (x, y, z), (x, y - sy * .13, z)], .055, .014, (0, 0, 1), (0, 0, z), i * 3))
            N.append(naegel([(x - sx * .10, y + sy * .014, z)], (0, sy, 0), .017, i) + naegel([(x + sx * .014, y - sy * .10, z)], (sx, 0, 0), .017, i))
        G.append(band([(x + sx * .002, y - sy * .025, .10), (x + sx * .002, y - sy * .025, h - .02)], .060, .012, (0, 1, 0), (0, y, .2), i))
        G.append(band([(x - sx * .025, y + sy * .002, .10), (x - sx * .025, y + sy * .002, h - .02)], .060, .012, (1, 0, 0), (x, 0, .2), i + 4))
    tr.fest.append((summe(G + N), ei))
    B_, T_ = (b + .09) / 2, (t + .09) / 2
    D = []
    for i, x in enumerate((-.30, .30)):
        hang = [(x, -T_ - .004, h + .0), (x, -T_ - .004, h + .080), (x, -.070, h + .258), (x, .070, h + .258), (x, T_ + .004, h + .080), (x, T_ + .004, h)]
        D.append(band(hang, .070, .015, (1, 0, 0), (x, 0, h), 12 + i))
        D.append(naegel([(x, -T_ - .018, h + .042), (x, -T_ * .62, h + .152), (x, -.02, h + .272)], (0, -.6, .8), .018, i))
    tr.deckel.append((summe(D), ei))
    riegel = band([(0, -T_ - .004, h + .075), (0, -T_ - .004, h - .11)], .085, .016, (1, 0, 0), (0, 0, h), 3)
    tr.zu += [(riegel + drehteil([(.075, 0), (.078, .012), (.055, .026), (0, .030)], 24).gedreht('x', 90).verschoben(0, -T_ - .016, h - .075), ei)]
    tr.zu += [(n.gedreht('x', 90).verschoben(0, -T_ - .044, h - .075), st) for n, st in runenstein(.054, 5, 2, '#9474e4', 2.)]
    def inhalt():
        H = Schuettung(b - .17, t - .17, h - .11, .07, 5)
        T = [(H.grund(), runenfels('#2a2a2e', skala=2.))]
        lage = [(-.24, .06, 0, .105), (.02, .10, 1, .110), (.26, .05, 2, .100), (-.12, -.07, 3, .095), (.14, -.08, 7, .095), (-.31, -.08, 5, .080), (.33, -.09, 9, .080), (.10, .04, 4, .090), (-.10, .06, 6, .085)]
        for i, (x, y, rune, r) in enumerate(lage):
            T += H.lege(gedreht(gedreht(runenstein(r, rune, i, '#9474e4', 2.), 'x', 16 + 6 * (i % 3)), 'z', (i * 53 % 50) - 25), x, y, .15 if i < 7 else .05)
        return T + [(H.muenzen(38), altgold(insel=.75, dreck=.9))]
    tr.inhalt = inhalt
    tr.schatten = [(0, 0, b + .11, t + .11)]
    tr.schatten_offen = [(0, .36, b, .12)]
    return tr


def runenkiste():
    """Runenkiste: niedrige Lade aus Mooreiche, von Ketten gehalten, die ein glimmender Runenstein auf dem Deckel verschließt. Darin Runenscherben."""
    b, t, h, hoch = .98, .66, .30, .13
    tr = Truhe(b, t, h, 1.02, 103, '#b9a6ea', 9.)
    w = dict(farbe='#403a3a', dunkel='#0b0909', grau=.10, abrieb='#8b8178', ringe=52.)
    x_, y_ = eiche(achse=0, **w), eiche(achse=1, **w)
    ei = schmiede('#55575a', rost=.8)
    v, s = rahmenwand(b, t, h - .05, 2, .055, .05, 11)
    sockel = [bohle(b + .06, .075, .065, .012, 3, kerben=5).verschoben(0, sy * (t / 2), .0325) for sy in (-1, 1)]
    sockel_y = [bohle(t - .07, .075, .065, .012, 5, kerben=4).gedreht('z', 90).verschoben(sx * (b / 2 - .0), 0, .0325) for sx in (-1, 1)]
    tr.fest += [(v + summe(sockel), x_), (s + summe(sockel_y), y_)]
    linie = np.array([(-t / 2 - .02, 0), (-t / 2 - .02, .055), (-t * .30, hoch), (0, hoch + .012), (t * .30, hoch), (t / 2 + .02, .055), (t / 2 + .02, 0)])
    innen = np.array([(-t / 2 + .02, .0), (-t / 2 + .02, .040), (-t * .27, hoch - .035), (t * .27, hoch - .035), (t / 2 - .02, .040), (t / 2 - .02, 0)])
    tr.deckel += [(dauben(b + .05, linie, .042, 9).verschoben(0, 0, h + .004), x_), (summe([giebel(innen, .045, sx * (b / 2 - .012)) for sx in (-1, 1)]).verschoben(0, 0, h + .004), y_)]
    e, n = eckbaender(b, t, (.13, h - .035), .17, .058, .012, 3)
    tr.fest.append((e + n, ei))
    for x in (-.40, .40):
        q, k = deckelband(linie * (1.0, 1.0), h + .004, x, .060, .013, int(x * 10) + 7)
        tr.deckel.append((q + k, ei))
    # Runenstein in vier Klauen, Mitte des Deckels
    zo = h + hoch + .012
    fass_ = drehteil([(.178, 0), (.183, .014), (.152, .026), (.130, .020)], 28)
    klauen = [rohr([(.172, 0, .005), (.180, 0, .045), (.150, 0, .090), (.112, 0, .100)], [.019, .017, .013, .005], 8, 14).gedreht('z', -13 + i * 90) for i in range(4)]
    tr.deckel.append(((fass_ + summe(klauen)).verschoben(0, 0, zo), ei))
    tr.deckel += [(z.verschoben(0, 0, zo + .040), st) for z, st in gedreht(runenstein(.160, 4, 3, '#9474e4', 3., '#66646c', .46), 'x', 18)]
    glied = schmiede('#6a6c6f', rost=.75)
    def lauf(sx, sy):
        P = [(sx * .13, sy * .10, zo + .022), (sx * .27, sy * t * .30, zo + .012), (sx * .335, sy * (t / 2 + .035), h + .07), (sx * .345, sy * (t / 2 + .040), h - .02), (sx * .35, sy * (t / 2 + .035), .13)]
        return kettenzug(P, .030, .0092, (0, sy * .7, .7), int(5 + sx + 2 * sy))
    ketten = summe([lauf(sx, sy) for sx in (-1, 1) for sy in (-1, 1)])
    haken = summe([ring(.030, .011, 16, 7).gedreht('y', 90).verschoben(sx * .35, -t / 2 - .030, .115) for sx in (-1, 1)])
    tr.zu.append((ketten, glied))
    tr.fest.append((haken, ei))
    los = kettenzug([(-.35, -t / 2 - .035, .115), (-.345, -t / 2 - .075, .035), (-.24, -t / 2 - .13, .014), (-.10, -t / 2 - .10, .014), (.02, -t / 2 - .15, .014)], .030, .0092, (0, 0, 1), 3)
    los2 = kettenzug([(.35, -t / 2 - .035, .115), (.35, -t / 2 - .070, .035), (.42, -t / 2 - .11, .014), (.52, -t / 2 - .06, .014)], .030, .0092, (0, 0, 1), 4)
    tr.offen.append((los + los2, glied))
    tr.fest += schluesselblech((0, -t / 2, .17), .17, .19, ei, 'raute')
    def inhalt():
        H = Schuettung(b - .11, t - .11, h - .09, .06, 7)
        T = [(H.grund(), S.tuch('#4a4038', '#1c1612', dreck=.9))]
        # sechs Scherben einer Tafel, aneinandergelehnt, dazu zwei heile Runensteine und etwas Gold
        orte = [(-.27, .12, 58, -20), (.02, .15, 62, 8), (.27, .11, 55, 24), (-.17, -.06, 34, 30), (.12, -.05, 38, -24), (.33, -.09, 24, 50)]
        for teil, (x, y, kipp, dreh) in zip(scherben(.27, .055, 8, 6, 3), orte):
            T += H.lege(gedreht(gedreht(teil, 'x', kipp), 'z', dreh), x, y, .16)
        T += H.lege(gedreht(runenstein(.085, 1, 9, '#9474e4', 2.), 'x', 26), -.35, -.12, .1) + H.lege(gedreht(runenstein(.075, 5, 4, '#9474e4', 2.), 'x', 26), -.02, -.16, .1)
        return T + [(H.muenzen(26), altgold(insel=.75, dreck=.95))]
    tr.inhalt = inhalt
    tr.schatten = [(0, 0, b + .08, t + .08)]
    tr.schatten_offen = [(0, .38, b, .10), (-.18, -t / 2 - .10, .40, .06)]
    return tr


def arkade(b, h, n, gold, grund):
    """Bogenreihe in getriebenem Goldblech mit kleinen Standfiguren davor, Schauseite -Y, unten z = 0."""
    G, F = [], []
    zelle = b / n
    kreis = lambda r, z: [(math.cos(a) * r, 0, z + math.sin(a) * r) for a in np.linspace(0, math.pi, 13)]
    for i in range(n + 1):
        x = -b / 2 + i * zelle
        G += [zylinder((x, -.012, .015), (x, -.012, h * .62), .0105, None, 9), kasten(.034, .030, .016, .004, (x, -.010, .010)), kasten(.034, .030, .016, .004, (x, -.010, h * .64))]
    for i in range(n):
        x = -b / 2 + (i + .5) * zelle
        G.append(rohr([(p[0] + x, -.012, p[2]) for p in kreis(zelle * .43, h * .66)], .011, 8))
        gross = 1.10 if i == n // 2 else .98
        leib = rohr([(x, -.016, .018), (x, -.020, h * .30), (x, -.020, h * .52 * gross), (x, -.016, h * .60 * gross)], [zelle * .24, zelle * .19, zelle * .24, zelle * .10], 12, 14).verformt(lambda v: v * (1, .55, 1) + (0, -.006, 0))
        falten = [rohr([(x + k * zelle * .10, -.030, .02), (x + k * zelle * .06, -.030, h * .40)], .006, 5) for k in (-1, 0, 1)]
        arme = [rohr([(x + k * zelle * .20, -.022, h * .52), (x + k * zelle * .21, -.036, h * .38), (x, -.044, h * .40)], zelle * .055, 7, 10) for k in (-1, 1)]
        kopf = kugel((zelle * .115, .020, zelle * .145), 14, 10, (x, -.026, h * .70 * gross))
        schein = drehteil([(zelle * .24, 0), (zelle * .24, .006), (zelle * .20, .008), (0, .006)], 20).gedreht('x', 90).verschoben(x, -.004, h * .70 * gross)
        F += [leib, kopf, schein] + falten + arme
    return [(summe(G), gold), (summe(F), altgold('#bb8c45', '#553616', .33))]


def kronen():
    """Kronentruhe: königlicher Schrein in Hausform, Goldblech über Holz, Email in Blau und Ochsenblut. Im Inneren eine Krone auf Tuch."""
    b, t, z0, h, hoch = .94, .50, .085, .47, .33
    tr = Truhe(b, t, h, 1.05, 100, kraft=11.)
    gold, hell = altgold(), altgold('#bd8f48', '#57381a', .32)
    bild('ranken_lang', rankenwerk(b, .40, 5))
    bild('ranken_dach', rankenwerk(b, .40, 6))
    bild('ranken_giebel', rankenwerk(t, .72, 2))
    blau = email(ornament=('ranken_lang', (-b / 2, z0), (b / 2, h), (0, 2)))
    dach = email(ornament=('ranken_dach', (-b / 2, h), (b / 2, h + hoch), (0, 2)))
    rot = email('#571d18', '#240907', ornament=('ranken_giebel', (-t / 2, z0), (t / 2, h + hoch), (1, 2)))
    d = .040
    hw = h - z0
    tr.fest += [(summe([kasten(b, d, hw, .004, (0, s * (t / 2 - d / 2), z0 + hw / 2)) for s in (-1, 1)]), blau), (summe([kasten(d, t - 2 * d, hw, .004, (s * (b / 2 - d / 2), 0, z0 + hw / 2)) for s in (-1, 1)]), rot)]
    # Goldleisten, Eckpfosten auf Füßen, Steine
    L = [kasten(b + .03, .024, .050, .006, (0, -t / 2 - .006, z)) for z in (z0 + .025, h - .025)] + [kasten(.024, t + .03, .050, .006, (s * (b / 2 + .006), 0, z)) for s in (-1, 1) for z in (z0 + .025, h - .025)]
    P = [bohle(h, .070, .070, .009, i, .001, 5).gedreht('y', -90).verschoben(sx * (b / 2), sy * (t / 2), h / 2) for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]
    F = [kugel((.052, .052, .036), 16, 10, (sx * b / 2, sy * t / 2, .030)) for sx in (-1, 1) for sy in (-1, 1)]
    tr.fest.append((summe(L + P + F), gold))
    tr.fest += [(n.verschoben(0, -t / 2 - .004, z0 + .050), st) for n, st in arkade(b - .10, hw - .10, 5, gold, None)]
    stein_r, stein_b = edelstein(), edelstein('#0b1628', '#2c4d78')
    orte = [(x, -t / 2 - .020, z) for z in (z0 + .025, h - .025) for x in np.linspace(-b / 2 + .10, b / 2 - .10, 9)] + [(sx * b / 2, -t / 2 - .037, z) for sx in (-1, 1) for z in (.16, .28, .40)]
    seiten = [(b / 2 + .020, y, z) for z in (z0 + .025, h - .025) for y in np.linspace(-t / 2 + .10, t / 2 - .10, 4)] + [(b / 2 + .037, -t / 2, z) for z in (.16, .28, .40)]
    for st, k in ((stein_r, 0), (stein_b, 1)):
        tr.fest.append((summe([kugel((.013, .009, .013), 12, 8, o) for i, o in enumerate(orte) if i % 2 == k] + [kugel((.009, .013, .013), 12, 8, o) for i, o in enumerate(seiten) if i % 2 == k]), st))
    # Kreuz mit Stein auf der Giebelwand
    kreuz = lambda s: umriss([(-.03, -.11), (.03, -.11), (.022, -.022), (.085, -.03), (.085, .03), (.022, .022), (.03, .11), (-.03, .11), (-.022, .022), (-.085, .03), (-.085, -.03), (-.022, -.022)], .016, .004).gedreht('z', 90 * s).verschoben(s * (b / 2 + .010), 0, z0 + hw / 2)
    tr.fest += [(nach_aussen(kreuz(1)), hell), (kugel((.014, .024, .024), 14, 9, (b / 2 + .020, 0, z0 + hw / 2)), stein_r)]
    # Dach: zwei Flächen, Giebeldreiecke, Leisten, First
    tb = t / 2 + .035
    w = math.degrees(math.atan2(hoch, tb))
    lang = math.hypot(tb, hoch)
    def schraeg(n, s): return n.gedreht('x', w).verschoben(0, -tb / 2, h + hoch / 2).skaliert(1, s, 1)
    tr.deckel.append((summe([schraeg(kasten(b + .05, lang, .030, .004, (0, 0, -.015)), s) for s in (1, -1)]), dach))
    tr.deckel.append((summe([schraeg(bohle(b - .07, lang - .05, .014, .004, 5 + s, kerben=0).verschoben(0, 0, -.038), s) for s in (1, -1)]), eiche('#5a3524', '#1f0f08', .1, 0)))
    tr.deckel.append((summe([nach_aussen(umriss([(-t / 2, 0), (t / 2, 0), (0, hoch * .93)], .034, .004).gedreht('z', 90)).verschoben(s * (b / 2 - .02), 0, h) for s in (-1, 1)]), rot))
    D = [schraeg(kasten(b + .07, .042, .018, .005, (0, y, .004)), s) for s in (1, -1) for y in (-lang / 2 + .021, lang / 2 - .026)]
    D += [schraeg(kasten(.040, lang, .016, .005, (x, 0, .004)), s) for s in (1, -1) for x in np.linspace(-b / 2 + .005, b / 2 - .005, 5)]
    lilie = [(-.052, 0), (.052, 0), (.046, .018), (.020, .026), (.044, .050), (.018, .052), (0, .086), (-.018, .052), (-.044, .050), (-.020, .026), (-.046, .018)]
    zf = h + hoch - .002
    D += [kasten(b + .06, .036, .026, .006, (0, 0, zf + .006))] + [nach_aussen(umriss(lilie, .016, .005)).verschoben(x, 0, zf + .016) for x in np.linspace(-b / 2 + .05, b / 2 - .05, 9)]
    D += [zylinder((x, 0, zf), (x, 0, zf + .05), .016, None, 10) + kugel((.034, .034, .036), 18, 12, (x, 0, zf + .078)) + kugel(.011, 10, 6, (x, 0, zf + .120)) for x in (-b / 2 - .015, b / 2 + .015)]
    tr.deckel.append((summe(D), gold))
    J = [(schraeg(kugel((.020, .020, .012), 14, 8, (x, 0, .012)), 1)) for x in np.linspace(-b / 2 + .005, b / 2 - .005, 5)]
    tr.deckel += [(summe(J[::2]), stein_r), (summe(J[1::2]), stein_b)]
    tr.fest += schluesselblech((0, -t / 2 - .030, h - .030), .085, .110, hell)
    def inhalt():
        rot_ = S.tuch('#6a1f1c', '#2b0a09', dreck=.7)
        H = Schuettung(b - .08, t - .08, h - .055, .05, 8)
        T = [(H.grund().genarbt(.012, 9.), rot_)]
        kissen = kugel((.19, .15, .070), 30, 16).genarbt(.010, 7.)
        T += H.lege([(kissen, rot_)], 0, .02, .30)
        T += H.lege(gedreht(krone(.135, .145), 'x', -9), 0, .02, .14)
        T += H.lege(kelch(.24, hell), -.29, .05, .05) + H.lege(gedreht(kelch(.20, gold), 'x', 80), .30, -.05, .1)
        return T + [(H.muenzen(75), altgold(insel=.6, dreck=.8, rauh=.32))]
    tr.inhalt = inhalt
    tr.schatten = [(0, 0, b + .05, t + .05)]
    tr.schatten_offen = [(0, .32, b, .08)]
    return tr


def bannertuch(linie, h, x0, x1, vorn, hinten, saat=0, ab=.014):
    """Erbeutetes Banner, quer über den Deckel gelegt: folgt der Querschnittslinie, hängt vorn vorn weit herab und ist unten zerfetzt."""
    P = [(y, z + h) for y, z in linie]
    P = [(P[0][0], P[0][1] - vorn)] + P + [(P[-1][0], P[-1][1] - hinten)]
    Q = _weich(P, 46)
    u = np.linspace(0, 1, 34)
    rg = np.random.default_rng(saat)
    zacken = np.interp(u, np.linspace(0, 1, 18), rg.uniform(0, .10, 18))
    G = np.zeros((len(u), len(Q), 3))
    for i, a in enumerate(u):
        for j, (y, z) in enumerate(Q):
            s = j / (len(Q) - 1)
            hang = max(0., (h - z) / max(vorn, 1e-3)) if y < 0 else 0.
            f = math.sin(a * 21 + saat) * .5 + math.sin(a * 11 + 2 * saat) * .5
            zz = z + zacken[i] * hang if hang > 0 else z
            G[i, j] = (x0 + (x1 - x0) * a + .02 * math.sin(s * 9 + saat) - .03 * hang * (a - .5), y - (ab + .016 * abs(f) + .020 * hang * (1 + f)) * (1 if y < 0 and z < h + .02 else 0), zz + (ab * .8 + .008 * max(0, f)) * (z >= h + .02))
    return gitter(G).verdickt(.006)


def _weich(P, n):
    """Linienzug gleichmäßig in n Punkte teilen, Ecken leicht gerundet."""
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    Q = np.stack([np.interp(np.linspace(0, s[-1], n), s, P[:, k]) for k in range(2)], 1)
    Q[1:-1] = Q[1:-1] * .5 + (Q[:-2] + Q[2:]) * .25
    return Q


def siegel(ort, r=.085, saat=0):
    """Großes Wachssiegel mit Prägung, Schauseite -Y."""
    a = np.linspace(0, TAU, 40, endpoint=False)
    rand = r * (1 + .10 * np.sin(a * 3 + saat) + .06 * np.sin(a * 7 + 2 * saat) + .04 * np.sin(a * 11))
    quer = np.array([(1., 0), (1.02, .10), (.92, .24), (.76, .26), (.70, .15), (0, .15)])
    P = np.array([[(np.cos(w) * q * u, -v * r, np.sin(w) * q * u) for u, v in quer] for w, q in zip(a, rand)])
    S_ = nach_aussen(gitter(P, True, False, True))
    k = r / .085
    turm = [kasten(.050 * k, .014, .052 * k, .004, (0, -r * .17, -.010 * k)), kasten(.070 * k, .014, .016 * k, .003, (0, -r * .17, .020 * k))]
    turm += [kasten(.016 * k, .014, .018 * k, .002, (x * k, -r * .17, .034 * k)) for x in (-.027, 0, .027)]
    return (S_ + summe(turm)).verschoben(*ort)


def sieg():
    """Siegestruhe: geteerte Kriegskiste, kreuzweise verschnürt und versiegelt, darüber ein erbeutetes Banner und der Helm des Besiegten."""
    b, t, h = 1.02, .62, .40
    tr = Truhe(b, t, h, 1.0, 102)
    w = dict(farbe='#4c3522', dunkel='#170d07', grau=.15, abrieb='#8d6a45')
    x_, y_ = eiche(achse=0, **w), eiche(achse=1, **w)
    ei = schmiede(rost=.75)
    v, s = rahmenwand(b, t, h, 3, .050, 0., 21)
    tr.fest += [(v, x_), (s, y_)]
    e, n = eckbaender(b, t, (.055, h - .055), .20, .070, .013, 2)
    tr.fest.append((e + n, ei))
    linie = np.array([(-t / 2 - .025, .0), (-t / 2 - .025, .045), (-t * .16, .085), (t * .16, .085), (t / 2 + .025, .045), (t / 2 + .025, 0)])
    innen = np.array([(-t / 2 + .02, .0), (-t / 2 + .02, .02), (-t * .14, .045), (t * .14, .045), (t / 2 - .02, .02), (t / 2 - .02, 0)])
    tr.deckel += [(dauben(b + .05, linie, .036, 5).verschoben(0, 0, h + .004), x_), (summe([giebel(innen, .040, sx * (b / 2 - .006)) for sx in (-1, 1)]).verschoben(0, 0, h + .004), y_)]
    for x in (-.44, .44):
        q, k = deckelband(linie, h + .004, x, .070, .013, int(x * 10) + 7)
        tr.deckel.append((q + k, ei))
    hanf = leinen('#8f7a52', '#40311c')
    quer = [(.16, -t / 2 - .030, .02), (.16, -t / 2 - .034, h * .5), (.16, -t / 2 - .048, h - .01), (.16, -t / 2 - .046, h + .055), (.16, -t * .16, h + .108), (.16, t * .16, h + .108), (.16, t / 2 + .045, h + .055), (.16, t / 2 + .03, .02)]
    laengs = [(-b / 2 - .03, -.10, .19), (-b / 2 - .02, -t / 2 - .02, .20), (-.2, -t / 2 - .030, .195), (.16, -t / 2 - .045, .20), (.40, -t / 2 - .034, .205), (b / 2 + .01, -t / 2 - .02, .20), (b / 2 + .032, -t / 2 + .05, .20), (b / 2 + .03, .10, .195), (b / 2 + .03, t / 2, .20)]
    tr.zu.append((summe([seil(quer, .0175, saat=1), seil(laengs, .0175, saat=2)]), hanf))
    stoff = S.tuch('#5f2620', '#240d0a', dreck=1.)
    tr.zu.append((bannertuch(linie, h + .004, -.40, -.03, .24, .10, 3), stoff))
    tr.zu += [(siegel((.16, -t / 2 - .058, .200), .098, 1), siegelwachs('#8c1c13'))]
    zunge = lambda x, l, k: gitter(np.array([[(x + a * .046 + .010 * math.sin(z * 30 + k), -t / 2 - .050 - .012 * math.sin(z * 24 + k), .185 - z - .016 * abs(a) * (z > l * .95)) for z in np.linspace(0, l, 12)] for a in (-.5, 0, .5)])).verdickt(.003)
    tr.zu.append((zunge(.135, .150, 0) + zunge(.195, .130, 2), pergament('#a98f60')))
    tr.zu += [(n_.gedreht('z', 20).verschoben(.30, .02, h + .088), st) for n_, st in helm(.150)]
    tr.offen.append((bannertuch(np.array([(-t / 2 - .004, 0), (-t / 2 + .054, 0)]), h + .010, -.42, -.10, .25, .08, 3), stoff))
    tr.offen.append((seil([(.10, -t / 2 - .07, .018), (.22, -t / 2 - .12, .018), (.38, -t / 2 - .07, .018), (.50, -t / 2 - .13, .018), (.58, -t / 2 - .02, .018)], .0175, saat=3), hanf))
    dinge = [(gedreht(gedreht(helm(.150), 'x', -16), 'z', 24), .22, .04, .28), (beutel(.13, 6), -.30, .10, .2), (gedreht(rolle(.32, .036, 5), 'z', 14), -.10, .15, 0), (gedreht(kelch(.18), 'x', 60), -.06, -.03, .1)]
    tr.inhalt = lambda: geldlager(tr, .10, 170, dinge, .055, .080, saat=4)
    tr.schatten_offen = [(0, .35, b, .08), (.34, -t / 2 - .08, .40, .05)]
    return tr


def raute_blech(r):
    """Rautenförmiges Zierblech mit vier Nägeln, Schauseite -Y."""
    return platte([(0, -r), (r * .74, 0), (0, r), (-r * .74, 0)], .014, (0, 0, 0)) + naegel([(0, -.012, r * .72), (0, -.012, -r * .72), (r * .5, -.012, 0), (-r * .5, -.012, 0)], r=.009)


LOSE = {   # Stufe: Maße, Hölzer und Beschläge der fünf Schicksalstruhen
    1: dict(gross=.93, reihen=3, holz=dict(farbe='#77706a', dunkel='#2e2a26', grau=.75, abrieb='#a39a8c'), beschlag=lambda: schmiede('#5c5148', '#2c211a', rost=1.25, kante=.35)),
    2: dict(gross=.96, reihen=2, holz=dict(farbe='#6f5030', dunkel='#2a1a0c', grau=.15), beschlag=lambda: schmiede('#74777a', '#35373a', rost=.8)),
    3: dict(gross=.99, reihen=2, holz=dict(farbe='#74402a', dunkel='#2a120a', grau=.05, abrieb='#b07c50'), beschlag=lambda: altgold('#a06a3a', '#432512', .38)),
    4: dict(gross=1.01, reihen=1, holz=dict(farbe='#3a2f3a', dunkel='#120d14', grau=.10, abrieb='#7d6c78'), beschlag=lambda: schmiede('#b4b6bb', '#5f6168', rost=.03, rauh=.32, blank='#e2e3e6')),
    5: dict(gross=1.04, reihen=1, holz=dict(farbe='#30201a', dunkel='#140b08', grau=0., abrieb='#6e4a34', glanz=.2), beschlag=lambda: altgold('#c0903f', '#5a3a14', .30)),
}


def los(stufe):
    """Schicksalstruhe: gewölbter Deckel und eine Reihe von fünf Rauten, von denen so viele einen Stein tragen, wie die Truhe Funken hat.
    1 verwittert und geflickt, 2 lederbezogen und genagelt, 3 geschnitzt mit Bronze, 4 dunkel mit Silber und Eckpfeilern, 5 Ebenholz mit Gold auf Löwentatzen."""
    a = LOSE[stufe]
    b, t = .98, .62
    fuss = (0, .03, .055, .06, .11)[stufe - 1]
    h, hoch = .36 + fuss, (.22, .24, .25, .26, .27)[stufe - 1]
    tr = Truhe(b, t, h, a['gross'], 103, kraft=(8., 9., 10., 12., 14.)[stufe - 1])
    x_, y_ = eiche(achse=0, **a['holz']), eiche(achse=1, **a['holz'])
    be = a['beschlag']()
    d = .045
    linie = bogenlinie(t + .02, hoch, 13 if stufe < 4 else 21, 2.3)
    innen = bogenlinie(t - .06, hoch - .035, 21, 2.3)
    raute = [edelstein('#4a3a24', '#c79a52'), edelstein('#122417', '#4a7a4c'), edelstein('#4f1f0b', '#c06e2a'), edelstein('#23113c', '#7d56b4'), edelstein('#4a0a0c', '#b02a20')][stufe - 1]
    if stufe in (2, 4):   # Leder über Holz, Deckel aus einem Stück, innen Dauben
        haut = bezug() if stufe == 2 else bezug('#43304f', '#1a1122', '#75607a')
        tr.fest += [(n, haut) for n in rahmenwand(b, t, h - fuss, 1, d, fuss, 2)]
        tr.deckel.append((haube(b, t + .02, hoch, .020, 3).verschoben(0, 0, h + .004), haut))
        tr.deckel.append((dauben(b - .03, bogenlinie(t - .022, hoch - .021, 13, 2.3), .018, 5 * stufe).verschoben(0, 0, h + .004), eiche('#6b4a30', '#26160b', .15, 0)))
        tr.deckel.append((summe([giebel(innen + (0, .010), .05, s * (b / 2 - .030)) for s in (-1, 1)]).verschoben(0, 0, h + .004), haut))
    else:
        muster = stufe == 3
        v, s = rahmenwand(b, t, h - fuss, a['reihen'], d, fuss, 7 * stufe)
        tr.fest += [(v, x_), (s, y_)]
        tr.deckel += [(dauben(b + .01, linie, .040, 5 * stufe).verschoben(0, 0, h + .004), x_), (summe([giebel(innen, .040, s * (b / 2 - .030)) for s in (-1, 1)]).verschoben(0, 0, h + .004), y_)]
        if muster:
            bild('flecht', flechtband(b - .10, .17, 5))
            schnitz = schnitzwerk(('flecht', (-b / 2 + .05, fuss + .135), (b / 2 - .05, fuss + .305), (0, 2)))
            tr.fest.append((kasten(b - .10, .020, .170, .004, (0, -t / 2 - .004, fuss + .220)), schnitz))
            bild('flecht_s', flechtband(t - .12, .17, 3))
            tr.fest.append((kasten(.020, t - .12, .170, .004, (b / 2 + .004, 0, fuss + .220)), schnitzwerk(('flecht_s', (-t / 2 + .06, fuss + .135), (t / 2 - .06, fuss + .305), (1, 2)))))
    vorn = -t / 2
    # Bänder über Deckel und Front
    breit = (.055, .060, .075, .060, .070)[stufe - 1]
    orte = {1: (-.33, .33), 2: (-.31, .31), 3: (-.35, .35), 4: (-.36, 0, .36), 5: (-.37, -.13, .13, .37)}[stufe]
    lb, ln = [], []
    for i, x in enumerate(orte):
        q, n = deckelband(linie * (1.004, 1.004), h + .004, x, breit, .012, 11 * stufe + i)
        lb.append(q)
        ln.append(n)
    U = [band([(x, vorn, fuss + .005), (x, vorn, h - .010)], breit, .012 if stufe != 3 else .020, (1, 0, 0), (x, 0, .2), 40 + i) for i, x in enumerate(orte) if stufe != 4 or x]
    un = naegel([(x + s * breit * .26, vorn - (.012 if stufe != 3 else .020), z) for x in orte for s in (-1, 1) for z in (fuss + .05, h - .055) if stufe != 4 or x], r=.011, saat=stufe)
    e, n = eckbaender(b, t, (fuss + .040, h - .045) if stufe > 1 else (fuss + .06,), .14, .052, .012, stufe)
    riemen = S.leder('#4a2f1c', '#1c0f07', '#8e6642') if stufe == 2 else be
    tr.deckel += [(summe(lb), riemen), (summe(ln), be)]
    tr.fest += [(summe(U), riemen), (un + e + n, be)]
    # Lippe des Deckels: umlaufende Leiste
    if stufe > 1:
        lippe = band([(-b / 2 - .006, t / 2 + .01, h + .026), (-b / 2 - .006, vorn - .012, h + .026), (b / 2 + .006, vorn - .012, h + .026), (b / 2 + .006, t / 2 + .01, h + .026)], .046, .013, (0, 0, 1), (0, 0, h), 70)
        tr.deckel.append((lippe, be))
    if stufe == 1:   # geflickte Daube, ausgebrochene Ecke, Strick statt Griff
        tr.deckel.append((bohle(.36, .085, .016, .005, 88, kerben=6).gedreht('x', 52).verschoben(.03, vorn + .105, h + .172), eiche('#8a6b45', '#3a2613', .3, 0)))
        tr.deckel.append((naegel([(x, vorn + .092, h + .188) for x in (-.12, -.09, .16, .19)], (0, -.75, .6), .011, 4), be))
        tr.fest.append((seilgriff((b / 2 - .008, 0, .25), (1, 0, 0), .22, .11, .016), leinen()))
    else:
        tr.fest.append((ringgriff((b / 2 + .008, 0, fuss + (.255 if stufe != 3 else .32)), (1, 0, 0), .070, .0125), be))
    # Schlossblech mit den fünf Rauten
    if stufe == 1:
        tr.fest += rautenreihe((0, vorn - .002, .052), 1, 5, raute, be, .075, .022)
        tr.deckel.append((band([(0, vorn + .05, h + .150), (0, vorn - .004, h + .055), (0, vorn - .012, h - .01), (0, vorn - .012, h - .15)], .066, .010, (1, 0, 0), (0, 0, h), 5, (.05, 0)), be))
        tr.zu += schloss((0, vorn - .040, h - .085), .92, eisen=schmiede('#5e5650', rost=1.2, kante=.4))
    else:
        zeile = fuss + (.10, .085, .10, .10)[stufe - 2]
        if stufe > 3:
            tr.fest.append((band([(-b / 2, vorn, zeile), (b / 2, vorn, zeile)], .090, .014, (0, 0, 1), (0, 0, zeile), 81), be))
        tr.fest += rautenreihe((0, vorn - (.012 if stufe > 3 else 0.), zeile), stufe, 5, raute, be, .092, .029)
        sb = {2: (.17, .20), 3: (.17, .15), 4: (.18, .20), 5: (.20, .22)}[stufe]
        tr.fest += schluesselblech((0, vorn - .020, h - sb[1] * .50 - .004), *sb, be)
        weg = [(0, y * 1.03 - .006, z + h + .004) for y, z in linie[:len(linie) // 3 + 1][::-1]] + [(0, vorn - .030, h + .015), (0, vorn - .036, h - .060)]
        tr.deckel.append((band(weg, .074, .012, (1, 0, 0), (0, 0, h), 5, (.09, 0)) + summe([nagel((0, vorn - .048, h - .042), (0, -1, 0), .021), nagel((0, vorn - .040, h + .030), (0, -1, 0), .013)]), be))
    if stufe == 2:
        ecken = [bohle(h - fuss, .062, .062, .010, i, .001, 3).gedreht('y', -90).verschoben(sx * (b / 2 - .022), sy * (t / 2 - .022), fuss + (h - fuss) / 2) for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1)))]
        reihe = naegel([(x, vorn - .003, z) for z in (fuss + .022, h - .016) for x in np.linspace(-b / 2 + .06, b / 2 - .06, 23)] + [(sx * .24, vorn - .003, z) for sx in (-1, 1) for z in np.linspace(fuss + .04, h - .04, 8)], r=.0095, saat=9)
        reihe += naegel([(b / 2 + .003, y, z) for z in (fuss + .022, h - .016) for y in np.linspace(-t / 2 + .06, t / 2 - .06, 13)], (1, 0, 0), .0095, 10)
        tr.fest += [(reihe, altgold('#96713c', '#3c2812')), (summe([bohle(b - .06, .07, .05, .010, 40 + i).verschoben(0, sy * (t / 2 - .06), .022) for i, sy in enumerate((-1, 1))]), eiche(achse=0))]
        schnallen = [ring(.034, .0085, 4, 7).gedreht('x', 90).gedreht('y', 45).skaliert(1.25, 1, 1.1).verschoben(x, vorn - .016, h - .10) for x in orte]
        tr.fest.append((summe(schnallen), altgold('#96713c', '#3c2812')))
    if stufe == 3:
        tr.fest.append((summe([fusskugel((sx * (b / 2 - .08), sy * (t / 2 - .08)), .055) for sx in (-1, 1) for sy in (-1, 1)]), be))
        tr.fest.append((band([(-b / 2, t / 2, fuss + .020), (-b / 2, vorn, fuss + .020), (b / 2, vorn, fuss + .020), (b / 2, t / 2, fuss + .020)], .045, .018, (0, 0, 1), (0, 0, .1), 90), be))
        tr.deckel.append((summe([auf_woelbung(raute_blech(.055), linie, h + .004, x, -.20) for x in (-.18, .18)]), be))
    if stufe >= 4:
        P = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = sx * (b / 2 - .004), sy * (t / 2 - .004)
            r = .040
            P.append(drehteil([(r * 1.25, fuss), (r * 1.3, fuss + .03), (r * .9, fuss + .05), (r * .82, fuss + .08), (r * .95, h * .62), (r * .82, h - .07), (r * .9, h - .05), (r * 1.2, h - .03), (r * 1.2, h - .002)], 18).verschoben(x, y, 0))
        tr.fest.append((summe(P), be))
        G = [deckelband(linie * (1.0, 1.0), h + .004, s * (b / 2 - .015), .060, .020, 95)[0] for s in (-1, 1)]
        tr.deckel.append((summe(G), be))
    if stufe == 4:
        tr.fest.append((summe([drehteil([(.026, 0), (.052, .015), (.055, .035), (.034, .060)], 16).verschoben(sx * (b / 2 - .01), sy * (t / 2 - .01), 0) for sx in (-1, 1) for sy in (-1, 1)]), be))
        tr.deckel.append((summe([auf_woelbung(raute_blech(.085), linie, h + .004, x, -.20) for x in (-.18, .18)]), be))
        tr.deckel.append((summe([auf_woelbung(kugel((.030, .024, .042), 16, 10, (0, -.012, 0)), linie, h + .004, x, -.20) for x in (-.18, .18)]), raute))
    if stufe == 5:
        tr.fest.append((summe([tatze((sx * (b / 2 - .035), sy * (t / 2 - .035), 0), (40 if sx > 0 else -40) if sy < 0 else (140 if sx > 0 else -140), 1.0) for sx in (-1, 1) for sy in (-1, 1)]), be))
        zf = h + hoch
        kamm = [(-.036, 0), (.036, 0), (.030, .020), (.012, .026), (.026, .044), (0, .070), (-.026, .044), (-.012, .026), (-.030, .020)]
        F = [kasten(b - .03, .040, .022, .006, (0, 0, zf + .012))] + [nach_aussen(umriss(kamm, .016, .005)).verschoben(x, 0, zf + .020) for x in np.linspace(-b / 2 + .08, b / 2 - .08, 11)]
        F += [kugel((.034, .034, .034), 18, 12, (sx * (b / 2 - .02), 0, zf + .040)) + kugel(.012, 10, 6, (sx * (b / 2 - .02), 0, zf + .078)) for sx in (-1, 1)]
        tr.deckel.append((summe(F), be))
        tr.deckel.append((summe([auf_woelbung(raute_blech(.075), linie, h + .004, x, -.20) for x in (-.25, .25)]), be))
        tr.deckel.append((summe([auf_woelbung(kugel((.028, .022, .038), 16, 10, (0, -.012, 0)), linie, h + .004, x, -.20) for x in (-.25, .25)]), raute))
    dinge = {
        1: [(beutel(.115, 1, leinen('#80715a')), -.18, .06, .2), (gedreht(rolle(.26, .032, 1, False), 'z', 20), .18, .12, 0)],
        2: [(beutel(.125, 2), -.26, .08, .2), (gedreht(rolle(.32, .038, 2), 'z', 16), .10, .14, 0), (gedreht(runenstein(.070, 2, 1), 'x', 22), .26, -.05, .1)],
        3: [(beutel(.125, 3), -.28, .08, .2), (gedreht(rolle(.34, .040, 3), 'z', -14), .04, .16, 0), (kelch(.19), .28, .06, .1), (gedreht(runenstein(.078, 0, 2), 'x', 22), .06, -.06, .1)],
        4: [(kelch(.21), -.26, .06, .08), (gedreht(rolle(.34, .040, 4), 'z', 14), .02, .17, 0), (gedreht(runenstein(.085, 6, 3, '#9474e4', 2.), 'x', 24), .10, -.04, .1), (beutel(.12, 4, S.leder('#46304a', '#1c101e', '#80627f')), .31, .10, .2), (gedreht([(kugel((.036, .036, .026), 8, 6), edelstein('#23113c', '#7d56b4'))], 'x', 20), -.12, -.10, .1)],
        5: [(gedreht(krone(.130, .145), 'x', 8), .03, .06, .02), (kelch(.23), -.31, .10, .06), (gedreht(runenstein(.085, 9, 4), 'x', 26), -.13, -.08, .1), (gedreht(rolle(.30, .038, 5), 'z', -20), .28, .16, 0), (gedreht(runenstein(.078, 4, 5), 'x', 26), .24, -.06, .1), ([(kugel((.036, .036, .028), 8, 6), raute)], .12, -.13, .1), ([(kugel((.030, .030, .024), 8, 6), edelstein('#0b1628', '#2c4d78'))], -.24, -.15, .1)],
    }[stufe]
    tr.inhalt = lambda: geldlager(tr, (.03, .06, .08, .10, .13)[stufe - 1], (35, 95, 150, 190, 240)[stufe - 1], dinge, .05, (.13, .10, .085, .075, .06)[stufe - 1], saat=stufe * 10)
    tr.schatten_offen = [(0, .36, b, .08)]
    return tr


def goldkiste():
    """Goldkiste: kleine vernagelte Soldkiste, darauf ein praller Beutel, einer ist aufgegangen und Münzen liegen davor."""
    b, t, h = .80, .54, .34
    tr = Truhe(b, t, h, 1.16)
    w = dict(farbe='#7a5a36', dunkel='#2f1d0e', grau=.25)
    x_, y_, z_ = eiche(achse=0, **w), eiche(achse=1, **w), eiche(achse=2, **{**w, 'farbe': '#644626'})
    v, s = rahmenwand(b, t, h - .02, 3, .040, .02, 31)
    deckel = [bohle(b + .04, (t + .04) / 4 - .006, .036, .010, 60 + i, kerben=5).verschoben(.005 * (i % 2), (i - 1.5) * (t + .04) / 4, h + .018) for i in range(4)]
    tr.fest += [(v + summe(deckel), x_), (s, y_)]
    leisten = [bohle(h - .01, .026, .085, .008, 70 + i, kerben=3).gedreht('y', -90).verschoben(sx * (b / 2 - .06), sy * (t / 2 + .012), h / 2) for i, (sx, sy) in enumerate(((-1, -1), (1, -1)))]
    seitl = [bohle(h - .01, .085, .026, .008, 75 + i, kerben=3).gedreht('y', -90).verschoben(b / 2 + .012, sy * (t / 2 - .06), h / 2) for i, sy in enumerate((-1, 1))]
    tr.fest.append((summe(leisten + seitl), z_))
    ei, gold = schmiede(rost=.8), altgold('#c4934a', '#634116', insel=.55, dreck=.75, rauh=.36)
    B_ = [band([(x, -t / 2 - .026, .02), (x, -t / 2 - .026, h + .037), (x, t / 2 + .02, h + .037)], .050, .009, (1, 0, 0), (x, 0, .2), i) for i, x in enumerate((-.17, .17))]
    N = naegel([(sx * (b / 2 - .06) + k * .02, -t / 2 - .026, z) for sx in (-1, 1) for z in (.07, .17, .28) for k in (-1, 1)], r=.011) + naegel([(b / 2 + .026, sy * (t / 2 - .06), z) for sy in (-1, 1) for z in (.07, .17, .28)], (1, 0, 0), .011)
    tr.fest.append((summe(B_) + N, ei))
    marke = drehteil([(.098, 0), (.100, .012), (.086, .018), (.080, .010), (0, .012)], 32).gedreht('x', 90)
    kr = [umriss([(-.045, -.030), (.045, -.030), (.052, .035), (.024, .005), (0, .045), (-.024, .005), (-.052, .035)], .012, .003).verschoben(0, -.014, 0)]
    tr.fest.append(((marke + nach_aussen(kr[0])).verschoben(0, -t / 2 - .028, .185), altgold('#bd8d43', '#5a3a14', .32)))
    zd = h + .036
    H = Schuettung(b - .02, t - .02, zd, 0., 3)
    lauf = (H.X + .20) * .75 + (H.Y + .03) * .66             # Zunge aus Münzen, die nach links vorn aus dem Beutel läuft
    quer = -(H.X + .20) * .66 + (H.Y + .03) * .75
    huegel = np.exp(-((lauf / .125) ** 2 + (quer / .075) ** 2)) * .085
    H.H = np.maximum(H.H * 0 + zd, zd + huegel)
    H.grund_ = zd + huegel - .006
    kern = H.grund()
    tr.fest += [(kern.teil(kern.v[:, 2] > zd), altgold('#4a3216', '#160d05')), (H.muenzen(95, fleck=(-.215, -.045, .075)), gold)]
    H.H[:] = zd
    tr.fest += H.lege(gedreht(beutel(.150, 2), 'z', 30), .19, .05, .03)
    tr.fest += [(n.gedreht('y', -78).gedreht('z', 41).verschoben(-.055, .095, zd + .112), st) for n, st in beutel(.128, 7, S.leder('#6b4a2c', '#2e1c0e', '#a07a50'), offen=True)]
    boden = Schuettung(.70, .26, 0., 0., 9, (-.10, -t / 2 - .17))
    boden.H[:] = 0.
    tr.fest.append((boden.muenzen(15, bereich=(.95, .8)), gold))
    tr.schatten = [(0, 0, b + .03, t + .03), (-.10, -t / 2 - .14, .46, .10)]
    return tr


TRUHEN = {'holz': holz, 'eisen': eisen, 'riesen': riesen, 'runen': runen, 'runenkiste': runenkiste, 'kronen': kronen, 'sieg': sieg, **{f'los{i}': (lambda i=i: los(i)) for i in range(1, 6)}, 'goldkiste': goldkiste}
NUR_ZU = {'goldkiste'}


# ---------------------------------------------------------------- Rendern
def _stelle(teile, matrix):
    """Legt (Netz, Stoff) in die Szene; das Muster hängt an der unbewegten Lage (Attribut 'ruhe')."""
    for n, st in teile:
        me = bpy.data.meshes.new('t')
        me.from_pydata(n.v.tolist(), [], n.f)
        me.validate()
        a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT')
        if len(me.vertices) == len(n.v):
            a.data.foreach_set('vector', getattr(n, 'ruhe', n.v).astype(np.float32).ravel())
        me.materials.append(st)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(38))
        o = bpy.data.objects.new('t', me)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = matrix


def _rahmen(tr):
    """Bildmitte der geschlossenen Truhe: (x, Unterkante) in der Bildebene."""
    V = np.vstack([n.v for n, _ in tr.fest + tr.deckel]) @ rot('z', DREH).T
    hoch = V[:, 1] * math.sin(BLICK) + V[:, 2] * math.cos(BLICK)
    return (V[:, 0].min() + V[:, 0].max()) / 2, hoch.min()


def _bodenschatten(tr, offen, px, x0, y0, einheit):
    """Weicher Schatten dicht um die Aufstandsfläche: Abstand jedes Bodenpunkts zu den Rechtecken der Truhe."""
    j, i = np.mgrid[0:px, 0:px]
    sx = x0 + (i + .5 - px / 2) / einheit
    sy = (y0 + (px / 2 - j - .5) / einheit) / math.sin(BLICK)
    P = np.stack([sx - .012, sy, sx * 0], -1) @ rot('z', -DREH).T
    a = np.zeros((px, px))
    for x, y, b, t in tr.schatten + (tr.schatten_offen if offen else []):
        d = np.hypot(np.maximum(np.abs(P[..., 0] - x) - b / 2, 0), np.maximum(np.abs(P[..., 1] - y) - t / 2, 0))
        a = np.maximum(a, .80 * np.exp(-(d / .030) ** 1.0) * .55 + .80 * np.exp(-(d / .075) ** 1.6) * .45)
    return a


def rechne(name, offen, fein=1, proben=24):
    """Rendert ein Bild → RGBA-Feld (0…1, nicht vormultipliziert) in Endgröße."""
    sc = B.neu(proben, int(os.environ.get('FAEDEN', 2)))
    bpy.data.images.remove(bpy.data.images[0]) if len(bpy.data.images) else None
    tr = TRUHEN[name]()
    px, rand = (PX_OFFEN, RAND_OFFEN) if offen else (PX, RAND)
    einheit = PX / WEIT * tr.gross
    x0, unten = _rahmen(tr)
    y0 = unten + (px / 2 - rand) / einheit
    wurzel = Matrix.Rotation(math.radians(DREH), 4, 'Z')
    klappe = Matrix.Translation((0, *tr.angel)) @ Matrix.Rotation(math.radians(-tr.winkel if offen else 0), 4, 'X') @ Matrix.Translation((0, -tr.angel[0], -tr.angel[1]))
    _stelle(tr.fest + (tr.offen + tr.inhalt() if offen else tr.zu), wurzel)
    _stelle(tr.deckel, wurzel @ klappe)
    B.licht_figur(sc, 1.05)
    boden = bpy.data.meshes.new('boden')   # für die Kamera unsichtbar, gibt aber Schatten und Streulicht von unten
    boden.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
    boden.materials.append(S.glatt('#33291d', .95))
    bo = bpy.data.objects.new('boden', boden)
    sc.collection.objects.link(bo)
    bo.visible_camera = False
    if offen:
        l = bpy.data.lights.new('schein', 'POINT')
        l.energy, l.color, l.shadow_soft_size = tr.kraft, S.hexf(tr.schein)[:3], .16
        o = bpy.data.objects.new('schein', l)
        o.location = wurzel @ Matrix.Translation(tr.lampe).to_translation()
        sc.collection.objects.link(o)
    # Bildmitte: der Punkt, dessen Lage in der Bildebene (x0, y0) ist
    B.kamera(sc, px / einheit, px * fein, px * fein, (x0, 0, y0 / math.cos(BLICK)), BLICK)
    s, a = B.entwickeln(B.rendere(sc, 'truhe_' + name)[0], 1.10, 1.16, 1.0)
    k = np.dstack([s * a[..., None], a]).reshape(px, fein, px, fein, 4).mean((1, 3))
    schatten = _bodenschatten(tr, offen, px, x0, y0, einheit)[..., None] * (1 - k[..., 3:])
    al = k[..., 3:] + schatten
    farbe = (k[..., :3] + schatten * np.array([.030, .024, .018])) / np.maximum(al, 1e-3)
    return np.clip(np.dstack([farbe, al]), 0, 1)


def als_bild(feld):
    return Image.fromarray((feld * 255 + .5).astype(np.uint8), 'RGBA')


def auf(grund, im):
    """Bild auf einfarbigem Grund."""
    g = Image.new('RGBA', im.size, grund)
    g.alpha_composite(im)
    return g


LEDER, PERGAMENT = (38, 30, 25, 255), (176, 154, 116, 255)


def zeig(name):
    t0 = time.time()
    proben = int(os.environ.get('PROBEN', 18))
    zu = als_bild(rechne(name, False, 1, proben))
    teile = [auf(LEDER, zu)]
    if name not in NUR_ZU:
        teile.append(auf(LEDER, als_bild(rechne(name, True, 1, proben))))
    M = Image.new('RGBA', (sum(t.width for t in teile) + 130, PX_OFFEN), LEDER)
    x = 0
    for t in teile:
        M.paste(t, (x, PX_OFFEN - t.height))
        x += t.width
    for i, (g, w) in enumerate(((LEDER, 112), (PERGAMENT, 112), (LEDER, 56), (PERGAMENT, 56))):
        M.paste(auf(g, zu.resize((w, w), Image.LANCZOS)), (x + 9, 8 + i * 124))
    M.convert('RGB').save(f'{AUS}/{name}.png')
    print(name, f'{time.time() - t0:.0f} s', flush=True)


def fertig(name):
    for offen in (False, True):
        if offen and name in NUR_ZU:
            continue
        t0 = time.time()
        im = als_bild(rechne(name, offen, 2, int(os.environ.get('PROBEN', 40))))
        ziel = f'{ZIEL}/{name}{"_o" if offen else ""}.webp'
        im.save(ziel, quality=88, method=6, alpha_quality=92)
        print(ziel, im.size, os.path.getsize(ziel) // 1024, 'KB', f'{time.time() - t0:.0f} s', flush=True)


def blatt():
    """Alle Truhen nebeneinander, dazu in Spielgröße auf Leder und Pergament."""
    namen = ['holz', 'los1', 'los2', 'los3', 'los4', 'los5', 'sieg', 'eisen', 'riesen', 'runen', 'runenkiste', 'kronen', 'goldkiste']
    n = len(namen)
    M = Image.new('RGBA', (n * 200, 200 + 256 + 72 + 72), LEDER)
    M.paste(PERGAMENT, (0, 528, n * 200, 600))
    for i, k in enumerate(namen):
        zu = Image.open(f'{ZIEL}/{k}.webp').convert('RGBA')
        M.alpha_composite(zu.resize((200, 200), Image.LANCZOS), (i * 200, 0))
        if os.path.exists(f'{ZIEL}/{k}_o.webp'):
            M.alpha_composite(Image.open(f'{ZIEL}/{k}_o.webp').convert('RGBA').resize((200, 200), Image.LANCZOS), (i * 200, 220))
        for y in (464, 536):
            M.alpha_composite(zu.resize((56, 56), Image.LANCZOS), (i * 200 + 72, y))
    M.convert('RGB').save(f'{AUS}/blatt.png')


if __name__ == '__main__':
    os.makedirs(AUS, exist_ok=True)
    if sys.argv[1] == 'blatt':
        blatt()
    else:
        for name in sys.argv[2:] or list(TRUHEN):
            {'bild': fertig, 'zeig': zeig}[sys.argv[1]](name)
