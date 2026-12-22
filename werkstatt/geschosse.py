"""Geschosse: kleine gerenderte Dinge, die durch die Luft fliegen oder über den Boden rollen.
Aufruf: python geschosse.py bild <name…>  rendert → $FX/g_<name>.npz     python geschosse.py packen  → engine/assets/fx/geschosse.webp + .json
        python geschosse.py zeig          Übersicht → $FX/geschosse.png
Maß: 1 Einheit = 1 Feld, 96 Bildpunkte je Einheit (doppelt gerendert, dann verkleinert). 'ziel' fliegt mit der Spitze nach rechts."""
import os, sys, json, math, time, numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from PIL import Image
FX = os.environ.get('FX') or '/tmp/claude-0/s/912902530416/scratchpad/fx'; ZIEL = os.path.join(HIER, '..', 'engine', 'assets', 'fx'); PPU = 96; F = 2
def baukasten():
    global bpy, B, S, R, W, N
    import bpy
    from kit import bild as B, stoff as S, ruestung as R, bauwerk as W, netz as N
    globals().update({k: getattr(N, k) for k in dir(N) if not k.startswith('_')})
# ---- Teile: Liste (Netz, Stoff) um den Ursprung; Ziel-Geschosse entlang +x
def quer(teile): return [(z.gedreht('y', 90), st) for z, st in teile]                    # +z → +x
def nk(l): return [(x[1], x[2]) for x in l]
def mal(teile, k, *t): return [(z.skaliert(k).verschoben(*(t or (0, 0, 0))), st) for z, st in teile]
def schaft(l, r, st, x0=None): x0 = -l / 2 if x0 is None else x0; return (rohr([(x0, 0, 0), (x0 + l * .5, 0, r * .3), (x0 + l, 0, 0)], [r, r, r * .9], 9, 10), st)
def fiedern(x, l, h, n, st, saat=0):
    """Federn am Schaftende, leicht ausgefranst."""
    rg = np.random.default_rng(saat); g = Netz(np.zeros((0, 3)), [])
    for i in range(n):
        u = np.linspace(0, 1, 9); o = h * np.sin(np.pi * np.clip(u * .85 + .12, 0, 1)) ** .7 * (1 - .22 * (rg.random(9) > .7)); p = [(x + l * a, b) for a, b in zip(u, o)] + [(x + l, .002), (x, .002)]; g = g + umriss(p, .006).gedreht('x', 90 + i * 360 / n)
    return (g, st)
def blattspitze(x, l, b, st, haken=0.):
    p = [(x, .012), (x - haken, b), (x + l * .45, b * .62), (x + l, 0), (x + l * .45, -b * .62), (x - haken, -b), (x, -.012)]; g = umriss(p, .028, .012); g.v[:, 1] *= np.clip(1.4 - np.abs(g.v[:, 2]) / b, .2, 1); return (g.gedreht('x', 70), st)
def pfeil(l=.78, spitze=None, feder='#8a8276'):
    eis = spitze or S.eisen('#8d9197', rost=.4); return [schaft(l * .86, .0135, S.holz('#8a6e48', '#4a3520', 3., 0)), blattspitze(l * .36, l * .17, .042, eis, .02), fiedern(-l * .46, l * .24, .062, 3, S.tuch(feder, dreck=.5), 1), (ring(.017, .006, 12, 6, 2.5).gedreht('y', 90).verschoben(l * .33, 0, 0), S.tuch('#3a2c1e'))]
def brandpfeil():
    t = pfeil(.80); return t[:1] + [blattspitze(.33, .10, .035, S.eisen(rost=.6))] + t[2:3] + [(stein(1., 3, .5, 14).skaliert(.095, .055, .055).verschoben(.24, 0, 0).genarbt(.012, 22), S.lava('#1c130d', '#ff7a1a', 16., 7., .16))]
def bolzen(): return [schaft(.44, .021, S.holz('#7a5a38', '#3a2716', 3., 0)), (rohr([(.18, 0, 0), (.26, 0, 0), (.36, 0, 0)], [.024, .036, .003], 4, None), S.eisen('#7d8187', rost=.45)), fiedern(-.22, .15, .060, 3, S.leder('#4a3626'), 2)]
def speer():
    """Bolzen einer Belagerungsballiste."""
    return [(rohr([(-.62, 0, 0), (0, 0, 0), (.45, 0, 0)], [.040, .046, .038], 12, 14).genarbt(.004, 14), S.holz('#6b4a2c', '#2c1b0e', 2., 0)), (rohr([(.40, 0, 0), (.50, 0, 0), (.58, 0, 0), (.80, 0, 0)], [.046, .052, .070, .003], 4, None), S.eisen('#6f7277', rost=.55)), fiedern(-.62, .30, .125, 3, S.holz('#5a4028', '#22160c', 3., 0), 3), (sum((ring(.046, .010, 18, 6, 2.2).gedreht('y', 90).verschoben(x, 0, 0) for x in (.38, -.26, -.60)), Netz(np.zeros((0, 3)), [])), S.eisen('#55585c', rost=.8))]
def wurfspeer(): return [schaft(1.02, .0155, S.holz('#6e5434', '#32210f', 3., 0)), blattspitze(.44, .22, .050, S.eisen('#7a7c7e', rost=.8), .0), (sum((ring(.019, .007, 12, 6, 2.).gedreht('y', 90).verschoben(x, 0, 0) for x in np.linspace(.36, .44, 5)), Netz(np.zeros((0, 3)), [])), S.leder('#4a3420')), fiedern(-.50, .14, .050, 2, S.tuch('#7a3a2a', dreck=.7), 7)]
def blaspfeil(): return [schaft(.34, .010, S.holz('#a08a5a', '#5a4826', 3., 0)), (rohr([(.15, 0, 0), (.27, 0, 0)], [.011, .001], 7), S.knochen('#6f7a3a')), (stein(1., 5, .3, 14).skaliert(.050, .038, .038).verschoben(-.165, 0, 0).genarbt(.012, 30), S.tuch('#8a3f22', dreck=.4))]
def axt():
    """Wurfaxt eines Hünen: breites Bartblatt, wirbelt in der Bildebene (Blatt zeigt zur Kamera)."""
    eis = S.eisen('#8a8e94', rost=.35); h = S.holz('#5a4028', '#24170c', 2.); bl = R.axtblatt(.40, .30, .045, .55); g2 = R.axtblatt(.30, .20, .04, .4).gespiegelt()
    return mal([(R.stiel(-.42, .42, .024), h), (R.wickel(-.40, -.16, .026, 9), S.leder('#3a2618')), (Netz(bl.v, bl.f).verschoben(0, 0, .27), eis), (Netz(g2.v, [f[::-1] for f in g2.f]).verschoben(0, 0, .27), eis), (kasten(.07, .06, .15, .012).verschoben(0, 0, .27), S.eisen('#5a5d62', rost=.6))], .86, 0, 0, -.06)
def messer(): eis = S.eisen('#9aa0a6', rost=.15); return [(klinge(.24, .052, .012, spitze=.4).verschoben(0, 0, .02), eis), (zylinder((0, 0, -.16), (0, 0, .03), .013, .011, 8), S.leder('#2c1f16')), (ring(.022, .007, 14, 6).gedreht('x', 90).verschoben(0, 0, -.18), eis)]
def stern(): return [(umriss([(math.cos(a) * r, math.sin(a) * r) for a, r in [(i * math.pi / 8 + (.12 if i % 2 else 0), (.17, .055, .17, .055)[i % 4]) for i in range(16)]], .022, .012), S.eisen('#6e737a', rost=.2)), (ring(.032, .009, 16, 6).gedreht('x', 90), S.schwarzstahl())]
def dolch(): return mal(quer(nk(R.dolch())), 1.05, -.14, 0, 0)
def knochen():
    k = S.knochen(); g = rohr([(0, 0, -.17), (.008, 0, 0), (0, 0, .17)], [.030, .022, .024, .032], 10, 14); return [(g + sum((kugel(r, 12, 8, (x, 0, z)) for x, z, r in ((-.030, -.19, .036), (.030, -.185, .034), (-.028, .19, .034), (.030, .185, .036))), Netz(np.zeros((0, 3)), [])).genarbt(.003, 20), k)]
def stein_(): return [(stein(.105, 4, .55, 22).genarbt(.010, 14), S.fels('#7f786c', '#3a362f', 0., 5., .5))]
def fels(): return [(stein(.46, 9, .6, 34).genarbt(.030, 4.5, 2).genarbt(.012, 14), S.fels('#7a7266', '#34302a', .12, 1.6, .8))]
def kugel_(): return [(kugel(.12, 30, 20).genarbt(.006, 16), S.eisen('#4c4e52', '#1f2023', rost=.55, rauh=.55))]
def bombe(): return mal(nk(R.bombe(.15))[:3] , 1.) + [(stein(.026, 5, 0, 8).verschoben(.055, 0, .262), S.glut('#ff8a20', '#fff0b0', 18.))]
def fass(): return [(z.gedreht('y', 90), st) for z, st in nk(R.fass(.62, .235))]
def kiste():
    h = S.holz('#6e5232', '#2e2012', 1.6, 0); h2 = S.holz('#4e3820', '#20150a', 1.6); T = []
    k = Netz(np.zeros((0, 3)), []); rg = np.random.default_rng(2)
    for s_ in (0, 90, 180, 270): 
        for i in range(4): k = k + kasten(.90, .045, .205, .010).verschoben(rg.normal() * .006, -.44, -.33 + i * .22).gedreht('z', s_)
    for z in (-.45, .45):
        for i in range(4): k = k + kasten(.90, .205, .045, .010).verschoben(0, -.33 + i * .22, z)
    p = sum((kasten(.10, .10, .98, .014).verschoben(x, y, 0) for x in (-.45, .45) for y in (-.45, .45)), Netz(np.zeros((0, 3)), [])); e = Netz(np.zeros((0, 3)), [])
    for z in (-.40, .40): e = e + sum((kasten(1.03, .014, .07, .004).verschoben(0, -.505, z).gedreht('z', s_) for s_ in (0, 90, 180, 270)), Netz(np.zeros((0, 3)), []))
    return [(k, h), (p, h2), (e, S.eisen('#4e5155', rost=.8))]
def flasche(): g = drehteil([(0, -.13), (.075, -.13), (.098, -.09), (.098, .0), (.070, .055), (.030, .085), (.028, .14), (.038, .145), (.038, .16), (0, .16)], 22); return [(g, S.eis('#7a8a4a', '#2c3a14', .12)), (zylinder((0, 0, .15), (0, 0, .195), .026, .024, 10), S.holz('#8a6a44')), (R.wickel(.085, .12, .031, 3), S.leder())]
def eisball(): return [(stein(.20, 6, .7, 26).genarbt(.012, 12), S.eis('#b9d6e2', '#3f6d88')), (sum((rohr([(0, 0, .10), (0, 0, .30 + .06 * (i % 3))], [.050, .003], 5).matrix(ausrichten((0, 0, 1), norm(np.array(d, float)))) for i, d in enumerate([(1, .2, .3), (-.8, .4, .7), (.2, -1, .4), (-.3, -.6, -1), (.5, .5, -1), (-1, -.3, -.2), (.3, -.5, 1), (.9, -.5, -.4)])), Netz(np.zeros((0, 3)), [])), S.eis('#d2e6ee', '#5a8aa4'))]
def giftblase(): return [(stein(.15, 8, .15, 26).genarbt(.020, 9), S.eis('#7d8f3a', '#26330f', .10)), (sum((kugel(r, 12, 8, c) for c, r in (((.12, -.06, .05), .045), ((-.10, -.09, -.06), .055), ((.02, -.10, .12), .040), ((-.12, -.04, .08), .030))), Netz(np.zeros((0, 3)), [])), S.eis('#94a548', '#3a4a16', .08))]
def seelenschaedel():
    """Totenschädel, aus dessen Augen kaltes Licht scheint – fliegt mit dem Gesicht voran (nach rechts)."""
    from kit import figur as Fi
    f = Fi.Mensch('skelett'); G = f.G['kopf']; k = f.koerper; w = f.g('kopf'); t = k.teil(w > .5) if hasattr(k, 'teil') else k; t.v = t.v - (t.v.max(0) + t.v.min(0)) / 2; t = Netz(t.v, t.f).skaliert(.36 / np.ptp(t.v[:, 2])); augen = sum((kugel(.026, 10, 8, (x, -.085, .012)) for x in (-.052, .052)), Netz(np.zeros((0, 3)), []))
    return [(t.gedreht('z', 62), S.knochen('#a9a888', '#55563c', '#1c2014')), (augen.gedreht('z', 62), S.glut('#7ad08a', '#e0ffd8', 14.))]
def walze():
    """Baumwalze mit Eisenstacheln, Achse in x."""
    r, L = .36, 2.1; g = rohr([(-L / 2, 0, 0), (-L / 4, 0, .01), (L / 4, 0, -.01), (L / 2, 0, 0)], [r * .97, r * 1.02, r, r * .95], 26, 24).genarbt(.030, 5., 3).genarbt(.012, 16.); ei = S.eisen('#5e6166', rost=.6); st = Netz(np.zeros((0, 3)), [])
    for i in range(7):
        for j in range(7): a = (j + .5 * (i % 2)) / 7 * TAU; st = st + rohr([(0, 0, r * .9), (0, 0, r + .17)], [.050, .004], 5).gedreht('x', math.degrees(a)).verschoben(-L / 2 + (i + .5) * L / 7, 0, 0)
    e = sum((ring(r * 1.02, .026, 34, 6, 2.4).gedreht('y', 90).verschoben(x, 0, 0) for x in (-L / 2 + .06, -L / 6, L / 6, L / 2 - .06)), Netz(np.zeros((0, 3)), [])); n = zylinder((-L / 2 - .10, 0, 0), (L / 2 + .10, 0, 0), .075, .075, 12, .01)
    return [(g, S.holz('#5c4128', '#23160b', 1.1, 0)), (st, ei), (e, S.eisen('#4a4d51', rost=.75)), (n, S.holz('#8a7048', '#4a3520', 2., 0))]
def steinwalze(): return [(rohr([(-.78, 0, 0), (-.70, 0, 0), (0, 0, 0), (.70, 0, 0), (.78, 0, 0)], [.40, .50, .53, .50, .40], 26, 26).genarbt(.045, 2.6, 4).genarbt(.018, 9.), S.fels('#766e62', '#302c26', .15, 1.5, .8))]
def kette():
    """Ein Stück Kette, genau eine Einheit lang, an den Enden fortsetzbar."""
    g = Netz(np.zeros((0, 3)), []); n = 8
    for i in range(n): r = ring(.052, .014, 18, 8); r.v[:, 0] *= 1.45; g = g + r.gedreht('x', 90 if i % 2 else 18).verschoben(-.5 + (i + .5) / n, 0, 0)
    return [(g, S.eisen('#6a6d72', rost=.7))]
def haken(): return [(rohr([(-.16, 0, 0), (.02, 0, .0), (.13, 0, .03), (.17, 0, -.06), (.10, 0, -.13), (.00, 0, -.12), (-.04, 0, -.05)], [.018, .022, .024, .022, .018, .012, .002], 10, 30), S.eisen('#7d8187', rost=.5)), (ring(.04, .013, 16, 8).gedreht('x', 90).verschoben(-.19, 0, 0), S.eisen('#6a6d72', rost=.7))]
def balken():
    """Geborstener Balken aus einem eingestürzten Turm."""
    rg = np.random.default_rng(3); g = kasten(1.05, .12, .13, .014).genarbt(.010, 9.); sp = Netz(np.zeros((0, 3)), [])
    for s_ in (-1, 1):
        for i in range(7): y, z = rg.uniform(-.045, .045), rg.uniform(-.05, .05); sp = sp + rohr([(s_ * .48, y, z), (s_ * (.56 + rg.random() * .16), y * 1.2, z * 1.2)], [.026, .003], 4)
    return [(g + sp, S.holz('#5a4229', '#1e140b', 1.6, 0)), (sum((kasten(.05, .135, .145, .004).verschoben(x, 0, 0) for x in (-.30, .34)), Netz(np.zeros((0, 3)), [])), S.eisen('#45484c', rost=.8))]
def rakete():
    """Goblinrakete: Pappröhre an einem krummen Stab, hinten brennt sie."""
    return [(zylinder((-.14, 0, .02), (.16, 0, .02), .046, .046, 14, .004).genarbt(.004, 14), S.tuch('#7a3524', dreck=.8)), (rohr([(.15, 0, .02), (.20, 0, .02), (.29, 0, .02)], [.050, .046, .003], 14), S.leder('#3a2a1c')), (R.wickel(-.10, .11, .047, 4).gedreht('y', 90).verschoben(0, 0, .02), S.leder('#5a4630')), (rohr([(-.46, 0, -.035), (0, 0, -.03), (.12, 0, -.03)], [.011, .013, .012], 7, 10), S.holz('#8a7050', '#4a3520', 3., 0)), (stein(1., 5, .4, 12).skaliert(.055, .036, .036).verschoben(-.17, 0, .02), S.glut('#ff7a1a', '#ffe9a0', 16.))]
def bola():
    """Drei Steine an Riemen (Wolfsreiter)."""
    T = []; h = S.leder('#4a3522'); st = S.fels('#7a7266', '#35312a', 0., 6., .4)
    for i in range(3): a = i * TAU / 3 + .3; e = np.array([math.cos(a) * .24, 0, math.sin(a) * .24]); q = np.array([-math.sin(a), 0, math.cos(a)]); T += [(rohr([(0, 0, 0), e * .5 + q * .03, e], .011, 6, 9), h), (stein(.062, 3 + i, .5, 14).verschoben(*e), st)]
    return T
def fasswalze():
    """Großes Fass, das quer liegend rollt."""
    L, r = 1.9, .56; z = np.linspace(-1, 1, 13); g = rohr([(L / 2 * t, 0, 0) for t in z], [r * (.80 + .20 * math.cos(t * 1.35)) for t in z], 40); a = np.arctan2(g.v[:, 2], g.v[:, 1]); g.v[:, 1:] *= (1 - .014 * (np.cos(a * 16) > .93))[:, None]; e = sum((ring(r * (.80 + .20 * math.cos(t * 1.35)) + .008, .024, 40, 6, 2.).gedreht('y', 90).verschoben(L / 2 * t, 0, 0) for t in (-.92, -.52, .52, .92)), Netz(np.zeros((0, 3)), [])); zapfen = zylinder((0, 0, r * .9), (0, 0, r * 1.06), .06, .05, 10)
    return [(g, S.holz('#6a4a2c', '#2a1a0d', 1.2, 0)), (e, S.eisen('#55585c', rost=.8)), (zapfen, S.holz('#3a2716'))]
#        name: (Art, Bilder, Bau, Drehachse je Bild)
DINGE = {'pfeil': ('ziel', 1, pfeil), 'brandpfeil': ('ziel', 1, brandpfeil), 'bolzen': ('ziel', 1, bolzen), 'speer': ('ziel', 1, speer), 'wurfspeer': ('ziel', 1, wurfspeer), 'blaspfeil': ('ziel', 1, blaspfeil), 'dolch': ('ziel', 1, dolch), 'seelenschaedel': ('ziel', 1, seelenschaedel),
    'rakete': ('ziel', 1, rakete), 'kette': ('ziel', 1, kette), 'haken': ('ziel', 1, haken), 'axt': ('dreh', 1, axt), 'balken': ('dreh', 1, balken), 'messer': ('dreh', 1, messer), 'stern': ('dreh', 1, stern), 'bola': ('dreh', 1, bola), 'knochen': ('dreh', 1, knochen), 'bombe': ('dreh', 1, bombe), 'flasche': ('dreh', 1, flasche), 'giftblase': ('dreh', 1, giftblase),
    'stein': ('roll', 8, stein_), 'fels': ('roll', 8, fels), 'kugel': ('roll', 4, kugel_), 'fass': ('roll', 8, fass), 'kiste': ('roll', 8, kiste), 'eisball': ('roll', 8, eisball), 'walze': ('walze', 8, walze), 'steinwalze': ('walze', 8, steinwalze), 'fasswalze': ('walze', 8, fasswalze)}
def rendern(name):
    art, n, bau = DINGE[name]; t0 = time.time(); sc = B.neu(int(os.environ.get('PROBEN', 40)), 2); T = bau(); V = np.vstack([z.v for z, _ in T]); r = float(np.linalg.norm(V, axis=1).max()); b, h = (r, r) if art != 'walze' else (float(np.abs(V[:, 0]).max()), float(np.hypot(V[:, 1], V[:, 2]).max())); b, h = b * 2 + .10, h * 2 + .10; px, py = int(b * PPU * F), int(h * PPU * F)
    col = bpy.data.collections.new('d'); sc.collection.children.link(col); W._objekte(T, col); el = math.radians(38 if art in ('walze', 'roll') else 12); B.licht_figur(sc, 1.1); B.kamera(sc, px / PPU / F, px, py, (0, 0, 0), el); L = []
    for i in range(n):
        # roll: taumelt über eine schräge Achse; walze: dreht sich um die Querachse (x), ein Achtel einer Stachelteilung würde stehen bleiben – daher eine ganze Drehung auf n Bilder
        for o in col.objects:
            o.rotation_mode = 'QUATERNION'; from mathutils import Quaternion, Vector
            if art == 'roll': o.rotation_quaternion = Quaternion(Vector((1, .28, .12)).normalized(), i / n * math.tau) @ Quaternion(Vector((0, 0, 1)), .6 if name in ('kiste', 'fass') else 0)
            elif art == 'walze': o.rotation_quaternion = Quaternion(Vector((1, 0, 0)), i / n * math.tau)
        rgba, m = B.rendere(sc, 'g_' + name); s, a = B.entwickeln(rgba, 1.12, 1.16, 1.0); k = np.dstack([s * a[..., None], a]); k = k[:py // F * F, :px // F * F].reshape(py // F, F, px // F, F, 4).mean((1, 3)); L.append(np.dstack([k[..., :3] / np.maximum(k[..., 3:], 1e-3), k[..., 3]]))
    A = np.stack(L); np.savez_compressed(f'{FX}/g_{name}.npz', bilder=(np.clip(A, 0, 1) * 255 + .5).astype(np.uint8), art=art); print(name, A.shape, f'{time.time() - t0:.0f} s', flush=True)
def eiskristalle(N=160, n=14, einheit=3.2, ay=.375):
    """Kristalle, die in einem Kranz aus dem Boden schießen, stehen und zersplittern (Vorlage der Folge 'eis' in effekte.py)."""
    sc = B.neu(int(os.environ.get('PROBEN', 24)), 2); rg = np.random.default_rng(11); st = S.eis('#b4cfdb', '#3d6780'); X = []
    for i in range(26): a = i * 2.4 + rg.normal() * .2; q = math.sqrt((i + .4) / 26) * .78; lg = rg.uniform(.35, .95) * (1.15 - .5 * q); r = lg * rg.uniform(.10, .16); g = rohr([(0, 0, -.1), (0, 0, lg * .72), (0, 0, lg)], [r, r * .8, .004], int(rg.integers(5, 7))); g.v = g.v * (1 + (rg.random((len(g.v), 1)) - .5) * .10); X.append((g, a, q, rg.uniform(12, 34) * (.4 + q), rg.uniform(0, .22), rg.uniform(.55, .8)))
    B.licht_figur(sc, 1.15); el = math.radians(52); W_ = N * F; B.kamera(sc, einheit, W_, W_, (0, 0, (.5 - ay) * einheit / math.cos(el)), el); L = []; obs = []
    for g, *_ in X: c = bpy.data.collections.new('k'); sc.collection.children.link(c); obs.append(W._objekte([(g, st)], c)[0])
    from mathutils import Euler, Quaternion, Vector
    for b in range(n):
        t = b / (n - 1)
        for o, (g, a, q, kipp, los, bruch) in zip(obs, X):
            k = N_glatt(0, .20, t - los * .5); u = max(0, t - bruch) / (1 - bruch); h = (1.12 if k < 1 and k > .9 else 1.) * k; o.scale = (k * (1 - .7 * u), k * (1 - .7 * u), max(.001, h * (1 - .85 * u))); ax = Vector((-math.sin(a), math.cos(a), 0)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion(ax, math.radians(kipp + 40 * u)); o.location = (math.cos(a) * q * (1 + .25 * u), math.sin(a) * q * (1 + .25 * u), -.12 * u)
        me = None; rgba, m = B.rendere(sc, 'g_eis'); s, al = B.entwickeln(rgba, 1.1, 1.15, .95); k = np.dstack([s * al[..., None], al]).reshape(N, F, N, F, 4).mean((1, 3)); L.append(np.dstack([k[..., :3] / np.maximum(k[..., 3:], 1e-3), k[..., 3]]))
    np.savez_compressed(f'{FX}/g_eiskristalle.npz', bilder=(np.clip(np.stack(L), 0, 1) * 255 + .5).astype(np.uint8), art='-'); print('eiskristalle', flush=True)
def summe(L): return sum(L, Netz(np.zeros((0, 3)), []))
def wurzelwerk(N=184, n=7, einheit=2.7, ay=.36):
    """Knorrige Wurzeln brechen aus dem Boden und krallen sich nach innen (Vorlage der Folge 'wurzel'; n Bilder Wachstum, stehen bleibt das letzte)."""
    sc = B.neu(int(os.environ.get('PROBEN', 24)), 2); rg = np.random.default_rng(4); holz = S.holz('#5e4a30', '#1f150b', 2.2, 0); erde = S.fels('#4b3a25', '#1d140b', .2, 5., .5); W0 = []
    for i in range(15):
        a = i * 2.4 + rg.normal() * .25; q = .30 + .62 * math.sqrt((i + .5) / 15); lg = rg.uniform(.55, 1.05) * (1.1 - .25 * q); drall = rg.uniform(-.9, .9); dick = lg * rg.uniform(.062, .092); P = []; k = 26; fu = np.array([math.cos(a) * q, math.sin(a) * q, -.06])
        for j in range(k): t = j / (k - 1); ein = -(.05 + .62 * t ** 2.1) * lg * .8; quer = drall * .34 * lg * t ** 1.5 + .035 * math.sin(t * 13 + i); P.append(fu + np.array([math.cos(a) * ein - math.sin(a) * quer, math.sin(a) * ein + math.cos(a) * quer, lg * math.sin(min(t * 2.15, 2.75)) * .80 + .02 * math.sin(t * 17 + i * 2)]))
        W0.append((np.array(P), dick, rg.uniform(0, .35), [(rg.uniform(.25, .8), rg.uniform(0, TAU), rg.uniform(.10, .20)) for _ in range(4)], fu))
    B.licht_figur(sc, 1.2); el = math.radians(52); W_ = N * F; B.kamera(sc, einheit, W_, W_, (0, 0, (.5 - ay) * einheit / math.cos(el)), el); L = []
    klumpen = summe([stein(1., 40 + i * 3 + j, .6, 10).skaliert(*(np.array([.085, .075, .05]) * rg.uniform(.5, 1.25))).verschoben(fu[0] + rg.normal() * .085, fu[1] + rg.normal() * .085, .01) for i, (_, _, _, _, fu) in enumerate(W0) for j in range(3)])
    for b in range(n):
        g = []; tt = (b + 1) / n
        for P, dick, los, dorn, fu in W0:
            l = N_glatt(los * .6, .72 + los * .28, tt) if b < n - 1 else 1.
            if l < .06: continue
            m = max(4, int(l * 25)); u = np.linspace(0, l, m + 1); Q = np.stack([np.interp(u, np.linspace(0, 1, len(P)), P[:, c]) for c in range(3)], 1); r = dick * (1.05 - .95 * (u / l) ** 1.3) * (.6 + .4 * l) * (1 + .16 * np.sin(u * 23 + los * 40)); g.append(rohr([tuple(p) for p in Q], [max(.004, float(x)) for x in r], 8))
            for s0, w, ld in dorn:
                if s0 < l * .92: p = np.array([np.interp(s0, np.linspace(0, 1, len(P)), P[:, c]) for c in range(3)]); d = np.array([math.cos(w), math.sin(w), .35]) * ld * min(1., (l - s0) * 4); g.append(rohr([tuple(p), tuple(p + d * .5 + np.array([0, 0, .02])), tuple(p + d)], [dick * .42, dick * .26, .003], 5))
        c = bpy.data.collections.new('w'); sc.collection.children.link(c); obs = W._objekte([(summe(g).genarbt(.006, 26), holz), (klumpen, erde)], c)
        rgba, _ = B.rendere(sc, 'g_wurzel'); s_, al = B.entwickeln(rgba, 1.1, 1.15, .95); k = np.dstack([s_ * al[..., None], al]).reshape(N, F, N, F, 4).mean((1, 3)); L.append(np.dstack([k[..., :3] / np.maximum(k[..., 3:], 1e-3), k[..., 3]]))
        for o in obs: bpy.data.objects.remove(o, do_unlink=True)
    np.savez_compressed(f'{FX}/g_wurzelwerk.npz', bilder=(np.clip(np.stack(L), 0, 1) * 255 + .5).astype(np.uint8), art='-'); print('wurzelwerk', flush=True)
def N_glatt(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def packen(breite=2048):
    X = {}
    for n in DINGE:
        if not os.path.exists(f'{FX}/g_{n}.npz'): print('FEHLT:', n); continue
        z = np.load(f'{FX}/g_{n}.npz'); A = z['bilder']; al = A[..., 3].max(0) > 8; r, c = np.where(al.any(1))[0], np.where(al.any(0))[0]; cy, cx = A.shape[1] / 2, A.shape[2] / 2      # mittig zuschneiden: gedreht wird um die Bildmitte
        dy, dx = int(max(cy - r[0], r[-1] + 1 - cy)) + 1, int(max(cx - c[0], c[-1] + 1 - cx)) + 1; X[n] = (str(z['art']), A[:, max(0, int(cy) - dy):int(cy) + dy, max(0, int(cx) - dx):int(cx) + dx])
    # Dünnes ist auf dem Feld nur zwei, drei Punkte breit: heller stellen, sonst geht es im Gras unter
    for n, h in {'pfeil': 1.75, 'brandpfeil': 1.5, 'bolzen': 1.6, 'wurfspeer': 1.75, 'speer': 1.3, 'blaspfeil': 1.6, 'dolch': 1.45, 'messer': 1.45, 'axt': 1.25, 'bola': 1.4, 'rakete': 1.35, 'kette': 1.3, 'haken': 1.4}.items():
        if n in X: A = X[n][1].copy(); A[..., :3] = np.clip(255 * (1 - (1 - A[..., :3] / 255.) ** h), 0, 255).astype(np.uint8); X[n] = (X[n][0], A)
    teile, pos, x, y, zh = {}, [], 2, 2, 0
    for n, (art, A) in sorted(X.items(), key=lambda q: -q[1][1].shape[1]):
        k, h, w = A.shape[:3]; b = k * w
        if b > breite - 4: raise SystemExit(f'{n} ist zu breit: {b}')
        if x + b + 2 > breite: x = 2; y += zh + 4; zh = 0
        teile[n] = {'art': art, 'x': x, 'y': y, 'w': w, 'h': h, 'n': k}; pos.append((x, y, np.concatenate(list(A), 1))); x += b + 4; zh = max(zh, h)
    H = (y + zh + 5) // 4 * 4; M = np.zeros((H, breite, 4), np.uint8)
    for x, y, a in pos: M[y:y + a.shape[0], x:x + a.shape[1]] = a
    os.makedirs(ZIEL, exist_ok=True); Image.fromarray(M).save(f'{ZIEL}/geschosse.webp', quality=88, method=6, alpha_quality=92); json.dump({'size': [breite, H], 'ppu': PPU, 'teile': teile}, open(f'{ZIEL}/geschosse.json', 'w'), separators=(',', ':')); print('geschosse', M.shape, os.path.getsize(f'{ZIEL}/geschosse.webp') // 1024, 'KB')
def zeig():
    M = Image.open(f'{ZIEL}/geschosse.webp').convert('RGBA'); b = Image.new('RGBA', M.size, (84, 84, 60, 255)); b.alpha_composite(M); b.convert('RGB').save(f'{FX}/geschosse.png')
if __name__ == '__main__':
    if sys.argv[1] == 'bild':
        baukasten()
        for n in sys.argv[2:] or DINGE:
            try: eiskristalle() if n == 'eiskristalle' else wurzelwerk() if n == 'wurzelwerk' else rendern(n)
            except Exception as e: import traceback; print('FEHLER', n, e); traceback.print_exc()
    elif sys.argv[1] == 'packen': packen(); zeig()
    elif sys.argv[1] == 'zeig': zeig()
