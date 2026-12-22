"""App-Symbol: verwitterter Schädel mit rostigem Kesselhelm vor einem glühenden Runenstein, als kolorierter Stich wie die Karten.
Aufruf: python symbol.py [zielordner]   (Vorgabe ../icons). Umgebung: PROBEN, FAEDEN, KANTE (Bildpunkte des Symbols, sonst 1024).
Gerechnet wird mit breitem Rand: die Mitte ist das Symbol, das ganze Bild die Fassung für runde Masken."""
import os, sys, math
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bpy
from mathutils import Vector
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from kit import *
from kit import bild as B
from kit.bauwerk import summe
from kit.malerei import stich
from figuren.teile_g import RUNEN

RAND = 1.28      # Bildbreite mit Rand / Breite des Symbols


# ---------------------------------------------------------------- Dinge
def schaedel():
    """Schädel um den Ursprung, Höhe etwa 2; der Unterkiefer hängt offen."""
    d = np.load(HIER + '/basis/schaedel.npz')
    n = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']])
    m = (n.v.max(0) + n.v.min(0)) / 2
    return n.verschoben(*-m).skaliert(2.05 / np.ptp(n.v[:, 2]))


def helm_():
    """Kesselhelm im Maß des Schädels: spitz getriebene Glocke aus vier Platten mit genieteten Spangen, abfallende verbeulte Krempe. → [(Netz, Stoff)]"""
    profil = [(1.17, -.30), (1.165, -.24), (1.06, -.10), (.93, .06), (.865, .16), (.86, .30), (.83, .52), (.73, .78), (.54, 1.00), (.28, 1.16), (0, 1.23)]
    p = kurve(np.array([(r, 0, z) for r, z in profil]), 44)[:, (0, 2)]
    n = drehteil(p, 120, deckel=False).verdickt(.05)

    def beulen(v):
        r = v.copy()
        w = np.arctan2(v[:, 0], -v[:, 1])
        aussen = np.clip((np.hypot(v[:, 0], v[:, 1]) - .88) / .28, 0, 1)
        r[:, 2] += aussen * (.05 * np.sin(w * 2 + .6) + .025 * np.sin(w * 5) + .07 * np.exp(-((w + .1) / .7) ** 2))
        for ort, tiefe, weit in (((.44, -.60, .66), .13, .24), ((-.66, -.42, .36), .07, .22), ((-.22, -.52, .98), .06, .18)):
            q = np.linalg.norm(v - ort, axis=1)
            r -= norm(np.array(ort) * (1, 1, .4)) * (tiefe * np.exp(-(q / weit) ** 2))[:, None]
        return r
    bogen = np.linspace(-1.42, 1.42, 40)
    lage = lambda a: (np.interp(abs(a), np.linspace(0, 1.42, 44), p[::-1, 0]), np.interp(abs(a), np.linspace(0, 1.42, 44), p[::-1, 1]))
    spangen, niet = [], []
    for dreh in (0, 90):
        bahn = np.array([(0, np.sign(a) * lage(a)[0], lage(a)[1]) for a in bogen if lage(a)[1] > .20])
        spangen.append(rohr(bahn, .045, 8, quer=2.2, auf=(0, 0, 1)).gedreht('z', dreh))
        niet += [kugel(.030, 8, 5, q * 1.035).gedreht('z', dreh) for q in bahn[1::3]]
    band = ring(.872, .040, 100, 8, 2.).verschoben(0, 0, .24)
    niet += [kugel(.034, 10, 6, (.915 * math.sin(a), -.915 * math.cos(a), .24)) for a in np.linspace(0, TAU, 17)[:-1]]
    rand = rohr([(1.17 * math.sin(a), -1.17 * math.cos(a), -.27) for a in np.linspace(0, TAU, 121)], .030, 7, deckel=False)
    return [(n.verformt(beulen).genarbt(.012, 3.5, 4), S.eisen('#ab9480', '#84604a', rost=1.7, rauh=.52)), (summe(spangen + [band, rand]).verformt(beulen), S.eisen('#8a7c6c', '#40302a', rost=1.9, rauh=.55)),
            (summe(niet).verformt(beulen), S.eisen('#a0978c', '#5a4636', rost=.8))]


def runenstein():
    """Aufrechter Findling hinter dem Schädel: grob behauen, ein Bogen großer glühender Zeichen, glimmende Risse. → [(Netz, Stoff)]"""
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 120)[:-1]
    form = np.stack([1.82 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .62, 1.95 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .80], 1)
    form[:, 0] = np.where(form[:, 1] < 0, 1.82 * np.sign(form[:, 0]) * np.minimum(1, np.abs(form[:, 0]) / 1.82 * 2.2), form[:, 0] * (1 - .10 * np.clip(form[:, 1], 0, 2)))
    for t, h in ((52, 1.84), (28, 1.80), (74, 1.90), (100, 1.93), (128, 1.80), (158, 1.74), (182, 1.72), (4, 1.72)):      # grob zugehauen: gerade Bruchkanten
        d = np.array([math.cos(math.radians(t)), math.sin(math.radians(t))])
        form -= np.maximum(form @ d - h, 0)[:, None] * d
    form *= (1 + .012 * np.sin(a * 7) + .010 * np.sin(a * 13 + 2) + .008 * np.sin(a * 23))[:, None]
    ringe = [(.02, -.30), (.35, -.30), (.62, -.30), (.76, -.30), (.90, -.27), (.965, -.20), (1., -.06), (1., .2), (.95, .3)]
    n = gitter(np.stack([kurve(np.array([(x * k, y, z * k) for k, y in ringe]), 60) for x, z in form]), True, False, True)
    zeichen = []
    for t, i, k in ((-24, 1, .9), (4, 4, 1.), (33, 2, 1.05), (62, 6, 1.), (90, 4, .9), (118, 0, 1.05), (147, 3, 1.), (176, 7, 1.), (204, 5, .9)):
        w = math.radians(t)
        for x0, z0, x1, z1 in RUNEN[i]:
            s = np.linspace((x0 * .19 * k, 0, z0 * .28 * k), (x1 * .19 * k, 0, z1 * .28 * k), 6)
            zeichen.append(rohr(s, .036, 7, quer=.7).gedreht('y', 90 - t).verschoben(1.40 * math.cos(w), -.305, 1.50 * math.sin(w) + .10 * math.sin(w) ** 8))
    hinten = lambda l: l.verschoben(0, 1.55, .20)
    return [(hinten(n.genarbt(.075, 1.5, 7, 5)), S.fels('#46413d', '#171514', .1, .7, .7)), (hinten(summe(zeichen)), S.glut('#f4600f', '#ffac48', 6.))]


def kragen():
    """Kettenhaube, auf die Schultern gesunken, darunter schwarzes Leder: nach unten verliert sich alles im Dunkel."""
    def mantel(p, wellen, tief):
        q = kurve(np.array([(r, 0, z) for r, z in p]), 44)[:, (0, 2)]
        n = drehteil(q[::-1], 140, deckel=False).skaliert(1.12, .85, 1).verschoben(0, .18, 0)
        w = np.arctan2(n.v[:, 0], -n.v[:, 1])
        n.v += norm(n.v * (1, 1, 0)) * (tief * np.sin(w * wellen + n.v[:, 2] * 4 + np.sin(w * 3)) * np.clip(-n.v[:, 2] - .8, 0, .6))[:, None]
        return n
    kette_ = mantel([(.50, -.74), (.66, -.84), (.74, -.98), (.70, -1.10), (.92, -1.20), (1.28, -1.36), (1.42, -1.58), (1.40, -1.64)], 8, .10)
    leder_ = mantel([(.9, -1.22), (1.35, -1.44), (1.75, -1.75), (1.95, -2.6)], 5, .06)
    return [(kette_.verdickt(.03), S.kette('#85878a', 62.)), (leder_, S.leder('#1a1410', '#090705', '#4a3626'))]


# ---------------------------------------------------------------- Bild
def lampe(sc, art, ort, ziel, farbe, watt, groesse):
    l = bpy.data.lights.new('l', art)
    l.energy, l.color = watt, S.hexf(farbe)[:3]
    if art == 'AREA':
        l.size = groesse
    else:
        l.shadow_soft_size = groesse
    if art == 'SPOT':
        l.spot_size, l.spot_blend = math.radians(31), .5
    o = bpy.data.objects.new('l', l)
    sc.collection.objects.link(o)
    o.location = ort
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(ort) - Vector(ziel)).to_track_quat('Z', 'Y')


def rechnen(px, proben, faeden):
    sc = B.neu(proben, faeden)
    B.himmel(sc, '#3a4658', '#2a1a12', .10)
    kopf_ = lambda n: n.skaliert(1.10).gedreht('z', -17).gedreht('x', 5).verschoben(0, 0, .03)
    knochen = S.knochen('#c9b58d', '#6d5230', '#1c130b', .75)
    hoehlen = summe(kugel((.17, .10, .13), 20, 12, (g * .36, -.48, .0)) for g in (1, -1))
    T = [(kopf_(schaedel()), knochen), (kopf_(hoehlen), S.glatt('#0a0705', .9))]
    T += [(kopf_(n.gedreht('x', -11).gedreht('y', -4).verschoben(0, .05, .30)), st) for n, st in helm_()]
    T += kragen() + runenstein()
    for n, st in T:
        me = bpy.data.meshes.new('t')
        me.from_pydata(n.v.tolist(), [], n.f)
        me.validate()
        a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT')
        a.data.foreach_set('vector', n.v.astype(np.float32).ravel())
        me.materials.append(st)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(42))
        sc.collection.objects.link(bpy.data.objects.new('t', me))
    lampe(sc, 'SPOT', (-2.6, -5.0, 1.7), (0, 0, .42), '#ffe8c8', 1900, .5)
    lampe(sc, 'AREA', (-3., -5., 5.), (0, 1., .5), '#a8b8d0', 130, 1.5)
    lampe(sc, 'AREA', (3.6, -3.4, .2), (0, 0, -.2), '#7fa0c8', 80, 2.5)
    # Schein der Runen: Flächen dicht vor dem Stein, die nur nach vorn auf Helm und Schultern leuchten
    for x, z, watt in ((-1.75, .9, 80), (1.75, .9, 80), (0, 2.1, 60), (-1.7, -.3, 8), (1.7, -.3, 8)):
        lampe(sc, 'AREA', (x, 1.10, z), (0, -.2, .8), '#ff7a22', watt, .6)
    b = int(round(px * RAND / 2)) * 2
    k = B.kamera(sc, 3.72 * RAND, b, b, (0, 0, .22), math.radians(3), 0., 12)
    k.data.type = 'PERSP'
    k.data.angle = 2 * math.atan(3.72 * RAND / 2 / 12)
    return B.rendere(sc, 'symbol')


def entwickeln(rgba, m):
    """Grund, Schein der Runen, Randabdunklung, Farbstimmung, Stich."""
    s, a = B.entwickeln(rgba, 1.05, 1.30, 1.0, .5)
    h = len(s)
    y, x = np.mgrid[0:h, 0:h] / h
    q = h / 1310
    # Rauch hinter dem Stein, vom Schein der Zeichen gefärbt: davor steht der Stein als dunkler Umriss
    rg = np.random.default_rng(5)
    rauch = sum(k * zoom(rg.uniform(0, 1, (n, n)), h / n, order=3)[:h, :h] for n, k in ((5, .5), (11, .3), (24, .2)))
    schein = np.exp(-(((x - .5) / .33) ** 2 + ((y - .38) / .30) ** 2))
    grund = np.array([.040, .037, .040]) + (schein * np.clip(rauch * 1.9 - .35, .05, 1.2))[..., None] * np.array([1.15, .46, .16])
    r = s * a[..., None] + grund * (1 - a[..., None])
    leucht = np.clip(r - .6, 0, 1) * .5 + m[..., 2:3] * r
    for weit, k in ((7, .55), (26, .50), (80, .55)):
        r = r + gaussian_filter(leucht, (weit * q, weit * q, 0)) * k
    r = r * (1 - .80 * np.clip(np.hypot((x - .5) * 1.05, (y - .47)) - .30, 0, 1)[..., None] * 1.7)
    g = (r @ np.array([.3, .59, .11]))[..., None]
    r = np.clip(g + (r - g) * .95, 0, 1)
    # Gestochen wird in halber Größe: so sind die Linien im Symbol so kräftig wie auf den Karten
    k = max(1, round(h / 655))
    klein = lambda q: q[:h // k * k, :h // k * k].reshape(h // k, k, h // k, k, -1).mean((1, 3))
    return stich(klein(r), 3, 1., .35 + .65 * klein(a)[..., 0], 1., .55, .95, .92)


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, '..', 'icons')
    px, proben, faeden = (int(os.environ.get(k, v)) for k, v in (('KANTE', 1024), ('PROBEN', 40), ('FAEDEN', 0)))
    r = entwickeln(*rechnen(px, proben, faeden))
    voll = Image.fromarray((r * 255 + .5).astype(np.uint8)).convert('RGBA')
    b = round(voll.width / RAND)
    o = (voll.width - b) // 2
    symbol = voll.crop((o, o, o + b, o + b))
    os.makedirs(ziel, exist_ok=True)
    for name, bild, k in (('icon-512', symbol, 512), ('icon-192', symbol, 192), ('apple-touch-icon', symbol, 180), ('icon-maskable-512', voll, 512)):
        bild.resize((k, k), Image.LANCZOS).save(f'{ziel}/{name}.png', optimize=True)
    print(ziel, voll.size, flush=True)


if __name__ == '__main__':
    main()
