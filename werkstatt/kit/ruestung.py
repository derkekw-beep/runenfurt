"""Waffen, Schilde, Helme, Haare und Zubehör. Waffen: Griffpunkt im Ursprung, Stiel entlang +z, Schneide in ±x, Einheit Meter (Figur 1,8 m).
Jede Funktion gibt eine Liste (Name, Netz, Stoff) zurück; anbringen mit gib(fig, 'R', waffe) bzw. trage(fig, 'kopf', teile)."""
from .netz import *
from .figur import *
from . import stoff as S
def gib(fig, q, teile, k=1., h=None, dreh=0, kipp=0, schieb=(0, 0, 0)):
    """Waffe in die Hand geben (k: Größe; Figuren unter Spielmaß tragen Waffen etwas zu groß: 1.2–1.4)."""
    for n, z, st, *o in teile: fig.halte(n, z.skaliert(k), q, st, h, dreh, kipp, schieb, **(o[0] if o else {}))
def trage(fig, knochen, teile, ort=(0, 0, 0), k=1., R=None):
    """Teile (in Metern um den Ursprung gebaut) starr an einen Knochen hängen; ort in Ruhelage."""
    for n, z, st, *o in teile: z = z.skaliert(k) if np.isscalar(k) else z.skaliert(*k); z = z.matrix(R if R is not None else np.eye(3), ort); fig.starr(n, z, knochen, st, **(o[0] if o else {}))
# ---- Stiele, Griffe
def stiel(z0, z1, r=.016, krumm=0., n=10, st=None, knorrig=0., saat=0):
    P = np.array([(0, 0, z) for z in np.linspace(z0, z1, 24)]); t = np.linspace(-1, 1, 24); P[:, 0] += krumm * (t ** 2 - 1); 
    if knorrig: rg = np.random.default_rng(saat); P[:, 0] += knorrig * np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, 7), rg.normal(size=7)); P[:, 1] += knorrig * np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, 7), rg.normal(size=7)); P[:, :2] -= P[np.argmin(abs(P[:, 2])), :2]
    N = rohr(P, r, n); return N.genarbt(r * .35, 14, saat) if knorrig else N
def wickel(z0, z1, r, n=9): return sum((ring(r, r * .32, 14, 6).verschoben(0, 0, z) for z in np.linspace(z0, z1, n)), Netz(np.zeros((0, 3)), []))
def schwert(laenge=.80, breite=.055, parier=.20, griff=.17, kruemmung=0., eis=None, gr=None, zier=None, knauf=.026, **k):
    eis = eis or S.eisen(); gr = gr or S.leder('#3a2618'); zier = zier or S.bronze(); g = griff
    return [('klinge', klinge(laenge, breite, .012, kruemmung=kruemmung, **k).verschoben(0, 0, g * .42), eis), ('parier', rohr([(-parier / 2, 0, g * .42 - .015), (0, 0, g * .42 + .004), (parier / 2, 0, g * .42 - .015)], [.010, .014, .010], 8, 12), zier), ('griff', zylinder((0, 0, -g * .5), (0, 0, g * .42), .014, .012, 10) + wickel(-g * .45, g * .34, .0135, 10), gr), ('knauf', kugel((knauf, knauf * .7, knauf), 12, 8, (0, 0, -g * .5 - knauf * .6)), zier)]
def zweihaender(laenge=1.15, breite=.075, **k): return schwert(laenge, breite, .30, .34, knauf=.034, **k)
def krummsaebel(laenge=.62, **k): return schwert(laenge, .07, .10, .15, kruemmung=.16, verjuengung=1.15, **k)
def dolch(**k): return schwert(.30, .038, .10, .12, knauf=.018, **k)
def hackmesser(laenge=.48, eis=None, gr=None):
    """Rohes, schartiges Hackmesser (Goblins)."""
    rg = np.random.default_rng(4); z = np.linspace(0, 1, 15); r = [(.035 + .05 * zz ** .8 + rg.uniform(-.007, .004), zz * laenge) for zz in z] + [(.02, laenge * 1.06), (-.022, laenge * .97)] + [(-.024 + rg.uniform(-.003, .003), zz * laenge) for zz in z[::-2]]
    return [('klinge', umriss(r, .012, .012).verschoben(0, 0, .07), eis or S.eisen(rost=.9, dunkel='#2c2a28')), ('griff', zylinder((0, 0, -.08), (0, 0, .09), .016, .014, 8) + wickel(-.07, .06, .016, 8), gr or S.leder('#4a3420'))]
def axtblatt(h=.20, b=.17, dicke=.022, hohl=.5, dorn=0.):
    a = np.linspace(-1, 1, 13); aus = [(b * (1 - .10 * abs(t) ** 2), h / 2 * t * 1.0) for t in a]; r = [(-.012, -h * .16)] + [(b * .45, -h * .5 * (1 - hohl) - .0)] + aus + [(b * .45, h * .5 * (1 - hohl)), (-.012, h * .16)]; r = [(x, z) for x, z in r]; N = umriss(r, dicke, .012); N.v[:, 1] *= np.clip(1.15 - N.v[:, 0] / b, .12, 1); return N
def axt(laenge=.75, h=.22, b=.17, doppelt=False, griff=.25, eis=None, hz=None, r=.016):
    """Einhandaxt; griff: Griffpunkt vom unteren Ende."""
    z1 = laenge - griff; eis = eis or S.eisen(); k = axtblatt(h, b).verschoben(r * .6, 0, z1 - .07); 
    if doppelt: k = k + axtblatt(h, b).gedreht('z', 180).verschoben(-r * .6, 0, z1 - .07)
    return [('blatt', k + zylinder((0, 0, z1 - .13), (0, 0, z1 - .01), r * 1.7, r * 1.7, 10, .006), eis), ('stiel', stiel(-griff, z1 + .02, r, .0), hz or S.holz()), ('wickel', wickel(-griff * .55, griff * .45, r, 9), S.leder('#33221a'))]
def grossaxt(laenge=1.35, **k): return axt(laenge, **{'h': .36, 'b': .27, 'griff': .45, 'r': .021, **k})
def hammer(laenge=.8, kopf=(.20, .11, .11), griff=.25, eis=None, hz=None, r=.017):
    z1 = laenge - griff; a, b, c = kopf; k = kasten(a, b, c, .018).verschoben(0, 0, z1) + kasten(a * .16, b * 1.12, c * 1.12, .012).verschoben(a * .36, 0, z1) + kasten(a * .16, b * 1.12, c * 1.12, .012).verschoben(-a * .36, 0, z1); return [('kopf', k, eis or S.eisen(rost=.4)), ('stiel', stiel(-griff, z1 + c * .55, r), hz or S.holz()), ('wickel', wickel(-griff * .5, griff * .45, r, 9), S.leder('#33221a'))]
def streitkolben(laenge=.68, r=.055, stacheln=0, blaetter=7, griff=.2, eis=None):
    z1 = laenge - griff; eis = eis or S.eisen(); k = kugel((r * .62, r * .62, r * .9), 12, 8, (0, 0, z1)); 
    if stacheln:
        for d in _verteilt(stacheln): k = k + zylinder(d * r * .5 + (0, 0, z1), d * r * 1.55 + (0, 0, z1), r * .2, .002, 6)
    else:
        for i in range(blaetter): k = k + umriss([(r * .3, -r * 1.1), (r * 1.05, -r * .35), (r * 1.15, r * .35), (r * .3, r * 1.1)], .012, .008).verschoben(0, 0, z1).gedreht('z', 360 / blaetter * i)
    return [('kopf', k, eis), ('stiel', stiel(-griff, z1, .013), eis), ('wickel', wickel(-griff * .7, griff * .5, .014, 10), S.leder('#33221a'))]
def _verteilt(n):
    i = np.arange(n) + .5; p = np.arccos(1 - 2 * i / n); t = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(t) * np.sin(p), np.sin(t) * np.sin(p), np.cos(p)], 1)
def keule(laenge=.75, r=.075, naegel=9, griff=.2, hz=None, saat=0):
    z1 = laenge - griff; P = [(0, 0, -griff), (0, 0, 0), (.01, 0, z1 * .5), (.0, .01, z1)]; k = rohr(P, [.020, .019, .022, r * .75, r, r * .8], 14, 26).genarbt(.012, 9, saat); rg = np.random.default_rng(saat); d = Netz(np.zeros((0, 3)), [])
    for i in range(naegel): a = rg.uniform(0, TAU); z = z1 * rg.uniform(.62, .98); e = v3(np.cos(a), np.sin(a), 0); d = d + zylinder(e * r * .5 + (0, 0, z), e * (r + .05) + (0, 0, z + .01), .008, .001, 6)
    return [('keule', k, hz or S.holz('#5a4029'))] + ([('naegel', d, S.eisen(rost=.8))] if naegel else [])
def speer(laenge=1.75, spitze=.24, griff=.75, breite=.055, eis=None, hz=None, r=.014):
    z1 = laenge - griff - spitze; return [('spitze', klinge(spitze, breite, .016, .75, 8, verjuengung=1.).verschoben(0, 0, z1 + .03) + zylinder((0, 0, z1 - .05), (0, 0, z1 + .06), r * 1.5, r, 10), eis or S.eisen()), ('stiel', stiel(-griff, z1 + .02, r), hz or S.holz()), ('wickel', wickel(z1 - .10, z1 - .05, r * 1.1, 4), S.leder('#33221a'))]
def hellebarde(laenge=1.9, griff=.8, eis=None, hz=None): 
    z1 = laenge - griff - .25; eis = eis or S.eisen(); return speer(laenge, .25, griff, .04, eis, hz, .016) + [('blatt', axtblatt(.28, .17).verschoben(.012, 0, z1 - .10) + umriss([(-.01, -.03), (-.13, -.05), (-.01, .03)][::-1], .014, .004).verschoben(0, 0, z1 - .10), eis)]
def dreschflegel(laenge=.55, eis=None): eis = eis or S.eisen(rost=.4); k = kugel(.05, 12, 8, (.10, 0, laenge * .48)); k = k + sum((zylinder(d * .035 + (.10, 0, laenge * .48), d * .085 + (.10, 0, laenge * .48), .011, .001, 6) for d in _verteilt(14)), Netz(np.zeros((0, 3)), [])); kt = sum((ring(.012, .0035, 8, 5).gedreht('x', 90 * (i % 2)).gedreht('y', 60).verschoben(.012 + .011 * i, 0, laenge * .62 - .009 * i) for i in range(6)), Netz(np.zeros((0, 3)), [])); return [('kopf', k + kt, eis), ('stiel', stiel(-.16, laenge * .63, .015), S.holz())]
def stab(laenge=1.65, griff=.9, kopf='astgabel', st=None, licht=None, r=.017, saat=3):
    """Zauberstab. kopf: 'astgabel' (Wurzelholz mit Kristall), 'schaedel', 'sichel', 'kristall', 'ring', 'kugel', None."""
    z1 = laenge - griff; st = st or S.holz('#4a3424', '#1c110a'); licht = licht or S.glut('#58c26a', '#d8ffb0', 5.); t = [('stab', stiel(-griff, z1, r, knorrig=.012, saat=saat), st)]
    if kopf == 'astgabel':
        g = sum((rohr([(0, 0, z1 - .06), (.075 * c, .075 * s, z1 + .05), (.085 * c, .085 * s, z1 + .13), (.03 * c, .03 * s, z1 + .20 + .02 * i)], [r * 1.1, r * .9, r * .7, .003], 7, 12) for i, (c, s) in enumerate([(np.cos(a), np.sin(a)) for a in (0.3, 1.9, 3.4, 4.9)])), Netz(np.zeros((0, 3)), [])); t += [('gabel', g.genarbt(.004, 25), st), ('kern', stein((.036, .036, .055), 2, 0, 10).verschoben(0, 0, z1 + .09), licht)]
    elif kopf == 'schaedel':
        d = np.load(f'{HIER}/basis/schaedel.npz'); n = Netz(d['v'].astype(float), [tuple(int(i) for i in q if i >= 0) for q in d['f']]); t += [('schaedel', n.skaliert(.95).verschoben(0, 0, z1 + .07), S.knochen()), ('augen', kugel(.017, 8, 6, (.030, -.055, z1 + .075)) + kugel(.017, 8, 6, (-.030, -.055, z1 + .075)), licht)]
    elif kopf == 'sichel':
        a = np.radians(np.linspace(-150, 60, 22)); R = .13; P = np.stack([R * np.cos(a), 0 * a, z1 + .13 + R * np.sin(a)], 1); t += [('sichel', rohr(P, [.002, .015, .020, .015, .002], 6), S.schwarzstahl()), ('kern', kugel(.032, 12, 8, (0, 0, z1 + .13)), licht)]
    elif kopf == 'kristall': t += [('fassung', rohr([(0, 0, z1 - .05), (0, 0, z1 + .02)], [r * 1.2, r * 2.2], 8, 6), S.bronze())] + [('kern', sum((drehteil([(.0, 0), (.028 * k, .04 * k), (.024 * k, .13 * k), (0, .19 * k)], 6).gedreht('x', ax).gedreht('z', az).verschoben(0, 0, z1) for k, ax, az in ((1.1, 0, 0), (.75, 32, 40), (.65, 34, 160), (.7, 30, 280))), Netz(np.zeros((0, 3)), [])), licht, dict(glatt=False))]
    elif kopf == 'ring': t += [('ring', ring(.10, .012, 28, 8).gedreht('x', 90).verschoben(0, 0, z1 + .10), S.gold()), ('kern', kugel(.030, 12, 8, (0, 0, z1 + .10)), licht)]
    elif kopf == 'kugel': t += [('kern', kugel(.055, 16, 12, (0, 0, z1 + .06)), licht), ('krallen', sum((rohr([(0, 0, z1 - .04), (.055 * np.cos(a), .055 * np.sin(a), z1 + .02), (.05 * np.cos(a), .05 * np.sin(a), z1 + .09)], [.010, .008, .002], 6, 8) for a in np.linspace(0, TAU, 5)[:4]), Netz(np.zeros((0, 3)), [])), S.bronze())]
    return t
def bogen(h=1.25, spannung=.16, st=None, gez=0.):
    """Bogen (Griff im Ursprung, Wurfarme entlang z, Sehne bei +y; Pfeil fliegt nach -y). gez: Auszug der Sehne in Metern."""
    z = np.linspace(-1, 1, 25); P = np.stack([0 * z, spannung * abs(z) ** 1.7 - .06 * np.maximum(abs(z) - .85, 0) / .15, z * h / 2], 1); r = np.interp(abs(z), [0, .15, 1], [.018, .015, .006]); a = P[0], P[-1]; return [('bogen', rohr(P, r, 8, None, 1.3, auf=(1, 0, 0)), st or S.holz('#5a3a22')), ('griff', wickel(-.05, .05, .018, 9), S.leder('#33221a')), ('sehne', rohr([a[0], (0, a[0][1] + gez, 0), a[1]], .0025, 5), S.glatt('#c9bfa8', .7))]
def pfeil(l=.70, eis=None): return [('schaft', zylinder((0, 0, 0), (0, 0, l), .005, .005, 6), S.holz('#8a7050')), ('spitze', klinge(.06, .026, .008, .9, 4, verjuengung=1).verschoben(0, 0, l - .005), eis or S.eisen()), ('federn', sum((umriss([(.004, .02), (.028, .015), (.028, .09), (.004, .13)], .002).gedreht('z', a) for a in (0, 120, 240)), Netz(np.zeros((0, 3)), [])), S.tuch('#b8ae98'))]
def armbrust(l=.62, b=.62, st=None, eis=None):
    """Armbrust: Schaft entlang z (Mündung oben), Bogen in x; Griff im Ursprung."""
    x = np.linspace(-1, 1, 19); P = np.stack([x * b / 2, 0 * x, l * .62 - .10 * abs(x) ** 1.6], 1); eis = eis or S.schwarzstahl(); return [('schaft', kasten(.045, .06, l, .012).verschoben(0, .0, l * .2) + kasten(.04, .10, .16, .02).verschoben(0, .035, -l * .22), st or S.holz('#4e3521')), ('buegel', rohr(P, np.interp(abs(x), [0, 1], [.016, .007]), 7, None, 1.4), eis), ('sehne', rohr([P[0], (0, -.034, l * .22), P[-1]], .003, 5), S.glatt('#c9bfa8', .7)), ('bolzen', zylinder((0, -.036, l * .20), (0, -.036, l * .74), .006, .006, 6) + klinge(.05, .024, .01, .9, 4).verschoben(0, -.036, l * .73), eis), ('abzug', rohr([(0, .03, -.02), (0, .08, -.03), (0, .09, -.10)], .006, 6, 8), eis)]
# ---- Schilde: Mitte im Ursprung, Außenseite nach -y, oben +z
def rundschild(r=.30, buckel=.075, team=True, rand=None, holzig=True):
    p = drehteil([(0, 0), (r * .5, -.004), (r * .92, -.016), (r, -.022), (r, -.040), (r * .9, -.036), (r * .5, -.022), (0, -.018)], 36, deckel=False).gedreht('x', 90); e = rand or S.eisen(rost=.5); n = sum((kugel(.010, 7, 5, (r * .82 * np.cos(a), -.004 + .012, r * .82 * np.sin(a))) for a in np.linspace(0, TAU, 12, endpoint=False)), Netz(np.zeros((0, 3)), [])).verschoben(0, 0, 0)
    return [('schild', p.verschoben(0, 0, 0), S.teammetall() if team else S.holz()), ('buckel', kugel((buckel, buckel * .75, buckel), 18, 12).verschoben(0, -.004, 0), e), ('rand', ring(r * .985, .013, 40, 8).gedreht('x', 90).verschoben(0, .028, 0), e), ('niete', n, e), ('kreuz', kasten(r * 1.8, .010, .045, .004).verschoben(0, -.002, 0) if holzig else kugel(.001, 4, 3), e)]
def dreieckschild(b=.42, h=.60, team=True, rand=None, woelb=.55):
    t = np.linspace(0, 1, 12); re = [(b / 2 * np.sqrt(np.clip(1 - tt ** 2.1, 0, 1)), h * .38 - tt * h) for tt in t]; oben = [(b / 2 * x, h * .38 + .02 * (1 - x * x)) for x in np.linspace(-1, 1, 9)]; pts = (re[::-1] and [(-x, z) for x, z in re[1:]][::1]) ; pts = [(-x, z) for x, z in re[1:]] + [(x, z) for x, z in re[1:-1]][::-1] + oben[::-1]; w = lambda x, z: woelb * x * x; e = rand or S.eisen(rost=.4)
    pr = np.array(pts); s = umriss(pr, .024, .008, w); L = np.vstack([pr, pr[:1]]); kr = np.stack([L[:, 0], w(L[:, 0], 0), L[:, 1]], 1); return [('schild', s, S.teammetall() if team else S.holz()), ('rand', rohr(kr, .013, 7, deckel=False), e), ('rippe', kasten(.03, .02, h * .9, .006).verschoben(0, -.012, -h * .10), e), ('buckel', kugel((.055, .035, .055), 14, 10, (0, -.012, h * .04)), e)]
def turmschild(b=.50, h=.95, team=True, rand=None):
    w = lambda x, z: .75 * x * x; c = .06; pr = np.array([(-b / 2 + c, -h / 2), (b / 2 - c, -h / 2), (b / 2, -h / 2 + c), (b / 2, h / 2 - c), (b / 2 - c, h / 2), (0, h / 2 + .04), (-b / 2 + c, h / 2), (-b / 2, h / 2 - c), (-b / 2, -h / 2 + c)]); fein = np.vstack([np.linspace(pr[i], pr[(i + 1) % len(pr)], 7)[:-1] for i in range(len(pr))]); e = rand or S.eisen(rost=.4); N = umriss(fein, .026, .008); 
    # mehr Punkte in der Fläche, damit die Wölbung rund wird
    xs, zs = np.linspace(-b / 2 + .012, b / 2 - .012, 13), np.linspace(-h / 2 + .012, h / 2 - .012, 9); g = gitter(np.array([[(x, w(x, z), z + (.04 * (1 - abs(x) / (b / 2)) if z > h / 2 - .03 else 0)) for z in zs] for x in xs])).verdickt(-.024); L = np.vstack([fein, fein[:1]]); kr = np.stack([L[:, 0], w(L[:, 0], 0) + .012, L[:, 1]], 1); return [('schild', g, S.teammetall() if team else S.holz()), ('rand', rohr(kr, .015, 7, deckel=False), e), ('band', gitter(np.array([[(x, w(x, 0) - .006, zz) for zz in (-.03, .03)] for x in xs])).verdickt(-.012) + kasten(.05, .02, h * .92, .006).verschoben(0, -.004, 0), e), ('buckel', kugel((.07, .05, .07), 16, 10, (0, -.008, 0)), e)]
# ---- Kopf: Maße in Metern um den Kopfmittelpunkt; mit helm(fig, …) angepasst
def kopfmass(fig):
    """Mitte und Halbmaße des Kopfs in Ruhelage: Breite über den Schläfen, Tiefe Stirn–Hinterkopf, Höhe Kinn–Scheitel."""
    w = fig.g('kopf', 'kiefer') > .6; v = fig.koerper.v[w]; oben = v[:, 2].max(); kinn = fig.G['kiefer'][1][2] - .012 * fig.h; z = (v[:, 2] - kinn) / (oben - kinn); o = v[(z > .55) & (z < .9)]; b = np.percentile(np.abs(o[:, 0]), 90); y0, y1 = np.percentile(o[:, 1], [2, 99.5]); return np.array([0, (y0 + y1) / 2, (kinn + oben) / 2]), np.array([b, (y1 - y0) / 2, (oben - kinn) / 2])
def _helm(fig, teile, zu=1.12, hebe=0.):
    m, h = kopfmass(fig); k = h * np.array([1.0, 1.0, 1.0]) * zu
    for n, z, st, *o in teile: z = z.skaliert(*k).verschoben(*(m + (0, 0, hebe * h[2]))); fig.starr(n, z, 'kopf', st, **(o[0] if o else {}))
def helm(fig, art='nasal', st=None, zier=None, zu=1.16, busch=False, hebe=0.):
    """Helme im Einheitskopf (Halbmaße 1): 'nasal', 'topf' (Großhelm), 'kessel' (Eisenhut), 'schaller', 'haube' (Kettenhaube), 'horn', 'korinth', 'krone'."""
    st = st or S.eisen(); zier = zier or S.bronze(); t = []; schale = lambda u, sp=0., n=30: drehteil([(1.0, u), (1.02, u * .5), (1.0, .1), (.93, .42), (.76, .70), (.48, .90), (.2, 1.0 + sp * .6), (0.012, 1.03 + sp)], n, deckel=False).verdickt(.06)
    if art in ('nasal', 'horn'):
        t = [('helm', schale(-.10, .10), st), ('reif', ring(1.02, .06, 36, 8, 1.5).verschoben(0, 0, -.08), zier), ('nase', kasten(.15, .07, .62, .03).verschoben(0, -1.07, -.36), st), ('grat', sum((rohr(np.array([(1.03 * np.cos(a) * np.cos(p), 1.03 * np.sin(a) * np.cos(p), 1.05 * np.sin(p) * 1.02) for p in np.linspace(0, np.pi / 2, 12)]), .045, 6) for a in np.radians((0, 90, 180, 270))), Netz(np.zeros((0, 3)), [])), zier)]
        if art == 'horn': t += [('hoerner', sum((rohr([(g * .92, 0, .25), (g * 1.45, -.05, .35), (g * 1.75, -.18, .85), (g * 1.6, -.35, 1.35)], [.22, .19, .12, .01], 10, 16) for g in (1, -1)), Netz(np.zeros((0, 3)), [])), S.knochen('#a8977a', '#4a3a26'))]
    elif art == 'topf':
        z = drehteil([(.98, -1.05), (1.06, -.98), (1.10, -.1), (1.06, .35), (.98, .74), (.70, .98), (0, 1.04)], 32, deckel=False).verdickt(.06); s = kasten(1.5, .10, .085, .02).verschoben(0, -1.075, -.02); l = sum((kugel(.035, 6, 4, (x, -1.05 + .10 * abs(x), zz)) for x in (-.42, -.28, .28, .42) for zz in (-.42, -.56, -.70)), Netz(np.zeros((0, 3)), [])); t = [('helm', z, st), ('schlitz', s, S.glatt('#050505', .9)), ('loecher', l, S.glatt('#050505', .9)), ('kreuz', kasten(.12, .06, 1.75, .02).verschoben(0, -1.12, -.12) + kasten(1.62, .10, .05, .02).verschoben(0, -1.075, .06) + kasten(1.62, .10, .05, .02).verschoben(0, -1.075, -.10), zier), ('reif', ring(1.085, .045, 36, 6, 1.4).verschoben(0, 0, .36), zier)]
    elif art == 'kessel': t = [('helm', drehteil([(1.62, -.28), (1.60, -.22), (1.10, .02), (1.02, .12), (.97, .42), (.78, .74), (.42, .96), (0, 1.02)], 34, deckel=False).verdickt(.06), st), ('reif', ring(1.05, .05, 36, 6, 1.6).verschoben(0, 0, .10), zier)]
    elif art == 'schaller':
        def z(v): r = v.copy(); h = v[:, 1] > .1; r[h, 1] += (v[h, 1] - .1) * .55 * glattstufe(.3, -.6, v[h, 2]); return r
        t = [('helm', drehteil([(1.05, -.55), (1.07, -.40), (1.03, .1), (.95, .44), (.76, .72), (.45, .93), (0, 1.03)], 34, deckel=False).verdickt(.06).verformt(z), st), ('schlitz', kasten(1.35, .14, .075, .02).verschoben(0, -1.03, -.06), S.glatt('#050505', .9)), ('grat', rohr([(0, -1.08, .05), (0, -.75, .82), (0, 0, 1.08), (0, .75, .82), (0, 1.1, .1)], .05, 6, 20), st)]
    elif art == 'haube':
        w = (fig.g('kopf', 'hals', 'kiefer') > .4); m, hh = kopfmass(fig); v = fig.koerper.v; ges = (v[:, 1] < m[1] - .30 * hh[1]) & (np.abs(v[:, 0]) < .66 * hh[0]) & (v[:, 2] < m[2] + .42 * hh[2]) & (v[:, 2] > m[2] - .98 * hh[2]); n = fig.huelle(w & ~ges, .016 * fig.h / 1.8 * zu, .008, 14); fig.teil('haube', n, st if st else S.kette()); return
    elif art == 'korinth': t = [('helm', schale(-.1, .04), st), ('wangen', sum((umriss([(-.38, -1.05), (.30, -1.0), (.52, -.1), (-.40, -.1)], .07, .03).verschoben(0, 0, 0).gedreht('z', g * 58).verschoben(g * .66, -.78, 0) for g in (1, -1)), Netz(np.zeros((0, 3)), [])), st), ('nase', kasten(.14, .08, .70, .03).verschoben(0, -1.08, -.38), st), ('reif', ring(1.03, .05, 36, 8, 1.5).verschoben(0, 0, -.06), zier)]
    elif art == 'krone': t = [('krone', drehteil([(1.05, .28), (1.08, .62)], 36, deckel=False).verdickt(.07) + sum((umriss([(-.16, 0), (.16, 0), (.05, .42), (0, .50), (-.05, .42)], .06, .02).verschoben(0, -1.06, .58).gedreht('z', a) for a in range(0, 360, 45)), Netz(np.zeros((0, 3)), [])), st if st else S.gold())]
    _helm(fig, t, zu, hebe)
    if busch: _helm(fig, [('busch', _busch(), S.tuch(team='haupt'))], zu, hebe)
def _busch():
    a = np.radians(np.linspace(-60, 100, 60)); r = Netz(np.zeros((0, 3)), []); rg = np.random.default_rng(1)
    for i, t in enumerate(a): b = v3(0, 1.0 * np.sin(t), 1.05 * np.cos(t)); d = norm(v3(rg.normal() * .12, b[1] + .25, b[2])); r = r + rohr([b, b + d * .30, b + d * .50 + v3(0, .12, -.03)], [.055, .06, .012], 5, 6)
    return r
def hexenhut(fig, st=None, band=None, krempe=2.1, hoch=2.3, knick=.55, saat=0, zerfranst=.05, zu=1.12):
    """Hoher, geknickter Filzhut mit wettergegerbter Krempe."""
    n = 44; rg = np.random.default_rng(saat); p = [(krempe, .10), (krempe * .97, .12), (krempe * .75, .20), (1.25, .24), (1.06, .34), (.92, .75), (.66, 1.25), (.40, 1.70), (.18, 2.08), (.03, hoch)]; N = drehteil(p, n, deckel=False).verdickt(.05)
    def w(v): r = v.copy(); R = np.hypot(v[:, 0], v[:, 1]); a = np.arctan2(v[:, 1], v[:, 0]); s = glattstufe(1.1, krempe, R) * (v[:, 2] < .3); r[:, 2] += s * (.20 * np.sin(a * 2 + .6) + .10 * np.sin(a * 3 + 2) - .12); r[:, :2] *= (1 + s * zerfranst * np.sin(a * 13 + 1))[:, None]; t = np.clip((v[:, 2] - .6) / (hoch - .6), 0, 1); r[:, 1] += knick * t ** 2.2 * 1.5; r[:, 0] += .35 * knick * np.sin(t * 3) * t; r[:, 2] -= knick * .55 * t ** 3; return r
    N = N.verformt(w); N = N.aufgeblasen(.035 * fraktal(N.v, 3., 3, saat)); _helm(fig, [('hut', N, st or S.tuch('#2b2723', '#15120f', dreck=.3)), ('band', drehteil([(1.09, .30), (1.07, .52)], 36, deckel=False).verdickt(-.05), band or S.tuch(team='haupt'))], zu, .12)
def kapuze(fig, st, zu=1.25, tief=.25, spitz=.25):
    """Kapuze mit Schulterkragen; Gesicht bleibt im Schatten."""
    m, h = kopfmass(fig); a = np.radians(np.linspace(-132, 132, 34)); T = np.linspace(0, 1, 16); P = np.zeros((34, 16, 3))
    for j, t in enumerate(T): z = -1.5 + 2.75 * t; r = (1.18 if z < .2 else 1.18 * np.sqrt(max(0, 1 - ((z - .2) / 1.08) ** 2))) * (1.0 + .28 * glattstufe(-.8, -1.5, z)); y = r * np.cos(a) * 1.08; x = r * np.sin(a); y = np.where(np.abs(a) > np.radians(95), y - tief * (np.abs(a) - np.radians(95)) * 1.4 * (z > -1.1), y); P[:, j] = np.stack([x, y + spitz * glattstufe(.5, 1.2, z) * .5 * (np.cos(a) > 0), np.full(34, z + spitz * glattstufe(.6, 1.25, z) * .3)], 1)
    n = gitter(P).skaliert(*(h * zu)).verschoben(*m); n = n.aufgeblasen(.010 * fig.h / 1.8 * fraktal(n.v, 9, 3)); n = n.verdickt(.008 * fig.h / 1.8); n.w = fig.w_starr(len(n.v), 'kopf'); u = glattstufe(m[2] - .7 * h[2], m[2] - 1.6 * h[2] * zu, n.v[:, 2]); n.w[:, IX['kopf']] = 1 - u; n.w[:, IX['brust']] = u; fig.teil('kapuze', n, st)
def straehnen(wurzeln, richtung, laenge, dicke, n=7, eck=3, krause=.15, schwer=.8, saat=0):
    """Haarsträhnen als dünne Schläuche. wurzeln (N,3), richtung (N,3)."""
    rg = np.random.default_rng(saat); N = len(wurzeln); L = laenge * rg.uniform(.75, 1.15, N); t = np.linspace(0, 1, n)[None, :, None]; d = norm(richtung + rg.normal(size=(N, 3)) * krause * .5); g = np.array([0, 0, -1.]); P = wurzeln[:, None] + d[:, None] * L[:, None, None] * t * (1 - .35 * t * schwer) + g * L[:, None, None] * t ** 1.8 * schwer * .75; P = P + (rg.normal(size=(N, 1, 3)) * krause * L[:, None, None] * .35) * np.sin(t * np.pi * 1.5); T = norm(np.gradient(P, axis=1)); u = norm(np.cross(T, np.array([.3, .5, .81]))); w = np.cross(T, u); a = np.linspace(0, TAU, eck, endpoint=False); r = dicke * (1 - t[0, :, 0] ** 2 * .92); V = P[:, :, None] + (np.cos(a)[None, None, :, None] * u[:, :, None] + np.sin(a)[None, None, :, None] * w[:, :, None]) * r[None, :, None, None]
    b = np.arange(N)[:, None, None] * n * eck + np.arange(n - 1)[None, :, None] * eck; i = np.arange(eck)[None, None]; j = (i + 1) % eck; F_ = np.stack([b + i, b + j, b + eck + j, b + eck + i], -1).reshape(-1, 4); return Netz(V.reshape(-1, 3), F_.tolist())
def haare(fig, st, laenge=.18, dicke=.006, n=700, richtung='hinten', bereich='kopf', saat=0, krause=.15, schwer=.8):
    """Haar oder Bart. bereich: 'kopf', 'bart', 'schnauz', 'kranz' (Halbglatze), 'iro', 'braue'."""
    m, h = kopfmass(fig); v, a = fig.koerper.v, fig.koerper.normalen(); w = fig.g('kopf', 'kiefer', 'hals') > .5; y, z, x = (v[:, 1] - m[1]) / h[1], (v[:, 2] - m[2]) / h[2], v[:, 0] / h[0]; g_ = {'kopf': (z > -.35 + .0) & ((y > -.55) | (z > .62)) & ~((np.abs(x) > .80) & (z < .0) & (y < .15)), 'kranz': (z > -.45) & (z < .35) & (y > -.15), 'iro': (np.abs(x) < .20) & (z > .0) & ((y > -.7)), 'bart': (z < -.52) & (y < .05) & (z > -1.35) & ~((np.abs(x) < .26) & (z > -.72) & (y < -.6)), 'schnauz': (z > -.66) & (z < -.50) & (np.abs(x) < .42) & (y < -.55), 'braue': (z > .02) & (z < .12) & (np.abs(x) < .62) & (np.abs(x) > .10) & (y < -.55)}[bereich] & w
    ix = np.where(g_)[0]; rg = np.random.default_rng(saat); i = rg.choice(ix, n); f = fig.h / 1.8; q = v[i] + rg.normal(size=(n, 3)) * .003 * f; r = {'hinten': np.array([0, .9, .15]), 'oben': np.array([0, .25, 1.]), 'unten': np.array([0, -.25, -1.]), 'wild': np.array([0, .4, .5])}[richtung]; d = norm(a[i] * .75 + r * .8); L = straehnen(q, d, laenge * f, dicke * f, 7, 3, krause, schwer, saat); t = np.clip((m[2] - 1.1 * h[2] - L.v[:, 2]) / (.18 * f), 0, 1); L.w = fig.w_starr(len(L.v), 'kiefer' if bereich in ('bart',) and False else 'kopf'); L.w[:, IX['kopf']] = 1 - .7 * t; L.w[:, IX['brust']] = .7 * t; return fig.teil('haar_' + bereich, L, st, kante=0)
# ---- Rüstungsteile
def schulterplatte(fig, st, r=.105, lagen=3, seiten='LR', rand=None, stachel=0, hoch=.01):
    f = fig.h / 1.8
    for q in seiten:
        g = 1 if q == 'L' else -1; S0 = fig.G['oarm.' + q][0]; ax = richt(*fig.G['oarm.' + q]); 
        for i in range(lagen):
            k = 1 - .10 * i; b = r * f * k; n = drehteil([(1.02, -.42), (1.04, -.30), (.98, .05), (.80, .55), (.45, .88), (0, 1.0)], 22, deckel=False).verdickt(.08).skaliert(b, b * 1.12, b * .95); n = n.matrix(ausrichten((0, 0, 1), v3(g * .75, 0, .75)), S0 + ax * (.055 * f * i) + v3(g * .018 * f, 0, hoch * f)); fig.starr(f'schulter{q}{i}', n, {'oarm.' + q: .75, 'schluessel.' + q: .25} if i == 0 else 'oarm.' + q, st)
            if i == 0 and stachel: fig.starr(f'stachel{q}', sum((zylinder((0, 0, 0), (0, 0, .13 * f), .022 * f, .001, 8).matrix(ausrichten((0, 0, 1), v3(g * (.5 + .4 * j), .25 * (j - 1), 1 - .35 * j)), S0 + v3(g * (.03 + .035 * j) * f, .03 * (j - 1) * f, r * .75 * f - .02 * j * f)) for j in range(stachel)), Netz(np.zeros((0, 3)), [])), {'oarm.' + q: .75, 'schluessel.' + q: .25}, rand or st)
def brustplatte(fig, st, ab=.022, bauch=True, zu=8):
    v = fig.koerper.v; m = (fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R') > .55) & (v[:, 2] < fig.G['hals'][0][2] - .012 * fig.h) & (v[:, 2] > fig.G['bauch'][0][2] + (0 if bauch else .6) * (fig.G['brust'][0][2] - fig.G['bauch'][0][2])); w = np.full(len(v), ab); return fig.teil('brustplatte', fig.huelle(m, w, .012, zu), st, fein=1)
def schienen(fig, st, wo=('uarm', 'uschenkel'), ab=.014, von=.08, bis=.90, seiten='LR'):
    for k in wo:
        for q in seiten: b = f'{k}.{q}'; t = fig.laengs(b); m = (fig.g(b) > .5) & (t > von) & (t < bis); fig.teil(f'schiene_{b}', fig.huelle(m, ab, .010, 5), st)
def hemd(fig, st, ab=.012, aermel=.9, unten=.47, kragen=.0, glatt=5):
    """Hemd/Wams/Kettenhemd: Rumpf bis unten (Anteil der Höhe), Ärmel bis aermel (0 kurz … 1 Ellbogen … 2 Handgelenk)."""
    v = fig.koerper.v; m = (fig.g('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R', 'oschenkel.L', 'oschenkel.R') > .5) & (v[:, 2] > fig.z(unten)) & (v[:, 2] < fig.G['hals'][0][2] + kragen * fig.h)
    for q in 'LR':
        if aermel > 0: m |= (fig.g('oarm.' + q) > .4) & (fig.laengs('oarm.' + q) < min(aermel, 1.05))
        if aermel > 1: m |= (fig.g('uarm.' + q) > .4) & (fig.laengs('uarm.' + q) < aermel - 1)
    m |= (fig.g('hals') > .4) & (v[:, 2] < fig.G['hals'][0][2] + kragen * fig.h); return fig.teil('hemd', fig.huelle(m, ab, .007, glatt), st, fein=1)
def hose(fig, st, ab=.012, bis=1.0, glatt=5):
    """bis: 1 Knie … 2 Knöchel"""
    v = fig.koerper.v; m = (fig.g('huefte') > .5) & (v[:, 2] < fig.z(.60)); 
    for q in 'LR': m |= (fig.g('oschenkel.' + q) > .3) & (fig.laengs('oschenkel.' + q) < min(bis, 1.1)); m |= (fig.g('uschenkel.' + q) > .4) & (fig.laengs('uschenkel.' + q) < bis - 1)
    return fig.teil('hose', fig.huelle(m, ab, .006, glatt), st, fein=1)
def stiefel(fig, st, schaft=.55, ab=.014, spitz=0., breit=1., sohle=None, stulpe=0.):
    """Stiefel über einen Leisten geformt (keine Zehen); schaft: Anteil des Unterschenkels, spitz: Schnabel, stulpe: umgeschlagener Rand (m)."""
    f = fig.h / 1.8
    for q in 'LR':
        k, fu, ze = 'uschenkel.' + q, 'fuss.' + q, 'zeh.' + q; A_, B_, C_ = fig.G[fu][0], fig.G[ze][0], fig.G[ze][1]; w = fig.g(fu, ze) > .5; v = fig.koerper.v[w]; br = np.ptp(v[:, 0]) * .36 * breit; r = norm((C_ - A_) * (1, 1, 0)); hacke = np.array([A_[0], A_[1], 0]) - r * .035 * f; zeh = np.array([C_[0], C_[1], 0]) + r * (.02 + spitz) * f; ball = hacke + (zeh - hacke) * .66
        fn = lambda p: np.maximum(weich(weich(sdf_kapsel(p, hacke + (0, 0, br * .95), ball + (0, 0, br * .80), br * .92, br * 1.05), sdf_kapsel(p, ball + (0, 0, br * .80), zeh + (0, 0, br * .62 + spitz * .25 * f), br * 1.02, br * (.72 - min(.5, spitz * 4))), .02 * f), sdf_kapsel(p, hacke + r * .03 * f + (0, 0, br), A_ + (A_ - B_) * .0 + (0, 0, .05 * f), br * .95, br * .98), .035 * f), -p[:, 2] - .002 * f)
        lo = np.minimum(hacke, zeh) - (br * 1.8, br * 1.8, .01); hi = np.maximum(hacke, zeh) + (br * 1.8, br * 1.8, A_[2] + .07 * f); n = sdf_netz(fn, lo, hi, .011 * f, 2); t = (n.v - hacke) @ r / np.linalg.norm(zeh - hacke); n.w = fig.w_starr(len(n.v), fu); z = glattstufe(.60, .78, t); n.w[:, IX[fu]] = 1 - z; n.w[:, IX[ze]] = z; u = glattstufe(A_[2] * 1.15, A_[2] + .06 * f, n.v[:, 2]) * .8; n.w *= (1 - u)[:, None]; n.w[:, IX[k]] += u; fig.teil('schuh.' + q, n, st, fein=0)
        so = Netz(n.v.copy(), n.f, n.w).teil(n.v[:, 2] < .024 * f); so.v[:, :2] = (so.v[:, :2] - so.v[:, :2].mean(0)) * 1.05 + so.v[:, :2].mean(0); fig.teil('sohle.' + q, so.verdickt(-.004 * f), sohle or S.leder('#2a1c12'))
        m = (fig.g(k) > .4) & (fig.laengs(k) > 1 - schaft) & (fig.laengs(k) < 1.02); n = fig.huelle(m, ab, .008, 9); fig.teil('stiefel.' + q, n, st, fein=1)
        if stulpe: a, b = fig.G[k]; t = fig.laengs(k); m = (fig.g(k) > .4) & (t > 1 - schaft - .02) & (t < 1 - schaft + stulpe / np.linalg.norm(b - a)); fig.teil('stulpe.' + q, fig.huelle(m, ab + .012, .010, 9), st)
def handschuh(fig, st, stulpe=.25, ab=.009):
    for q in 'LR': k = 'uarm.' + q; m = (fig.g('hand.' + q, *[x + '.' + q for x in ('fingA', 'fingB', 'fingC', 'daumA', 'daumB')]) > .45) | ((fig.g(k) > .4) & (fig.laengs(k) > 1 - stulpe)); fig.teil('handschuh.' + q, fig.huelle(m, ab, .004, 1), st)
def fetzen(fig, knochen, st, ort, breite=.10, laenge=.25, n=5, saat=0, winkel=0):
    """Ein paar zerrissene Stoffstreifen."""
    rg = np.random.default_rng(saat); f = fig.h / 1.8; r = Netz(np.zeros((0, 3)), [])
    for i in range(n): x = (i / max(1, n - 1) - .5) * breite; L = laenge * rg.uniform(.55, 1.1); b = breite / n * rg.uniform(.7, 1.15); P = np.array([[(x + b * (u - .5) * (1 - .5 * t), -.012 * np.sin(t * 5 + i) - .01 * t, -L * t) for t in np.linspace(0, 1, 7)] for u in (0, .5, 1)]); r = r + gitter(P).verdickt(.004)
    fig.starr('fetzen', r.skaliert(f).gedreht('z', winkel).verschoben(*ort), knochen, st)
def fass(h=.55, r=.21, st=None, eis=None):
    z = np.linspace(0, 1, 11); d = 14; P = []; pr = [(r * (.80 + .20 * np.sin(np.pi * t)), t * h) for t in z]; k = drehteil([(0, .015)] + [(pr[0][0] - .015, .015)] + pr + [(pr[-1][0] - .015, h - .015), (0, h - .015)], 28, deckel=False); a = np.arctan2(k.v[:, 1], k.v[:, 0]); k.v[:, :2] *= (1 - .012 * (np.cos(a * d) > .93))[:, None]; e = sum((ring(r * (.80 + .20 * np.sin(np.pi * t)) + .003, .010, 30, 6, 2.).verschoben(0, 0, t * h) for t in (.08, .30, .70, .92)), Netz(np.zeros((0, 3)), [])); return [('dauben', k.verschoben(0, 0, -h / 2), st or S.holz('#5e4128')), ('reifen', e.verschoben(0, 0, -h / 2), eis or S.eisen(rost=.8))]
def bombe(r=.12, licht=None): return [('bombe', kugel(r, 20, 14).genarbt(r * .02, 12), S.schwarzstahl(rauh=.5)), ('stutzen', zylinder((0, 0, r * .85), (0, 0, r * 1.2), r * .28, r * .26, 12, .004), S.eisen(rost=.6)), ('lunte', rohr([(0, 0, r * 1.15), (r * .1, 0, r * 1.5), (r * .35, 0, r * 1.7)], .010, 6, 8), S.tuch('#7a6a50')), ('funke', stein(r * .2, 5, 0, 8).verschoben(r * .38, 0, r * 1.75), licht or S.glut('#ff8a20', '#fff0b0', 14.))]
