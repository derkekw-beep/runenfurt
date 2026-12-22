"""Gemeinsames der Arenen 8–14: Licht, Schnee, Mauern und Burgen, Fernland, Säulen, Runen, Kerzen, Gerippe, Trümmer.

Wichtig fürs Bodenbild: Teamtuch und Wasser teilen sich eine Maske. In bau() hängt deshalb nur gefärbtes Tuch (tuchbahn),
nie S.tuch(team=…) – sonst begänne die Fahne im Spiel zu fließen."""
import math

import bpy
import numpy as np

from kit import *
from kit import bild as B
from kit.arena import *
from kit.arena import _bodenstoff, _netz, _ob
from kit.bauwerk import *


# ---------------------------------------------------------------- Licht
def tageslicht(sc, sonne, staerke, ort=(-9, -7, 16), winkel=3., himmel=('#8fa0b4', '#4a4238', .85), gegen=('#a9c4e8', .8), gegenort=(8, 9, 10)):
    """Wie kit.arena.licht, aber mit freiem Sonnenstand. Die Schatten der Figuren fallen nach rechts hinten: ort bleibt links vorn."""
    B.himmel(sc, *himmel)
    B.sonne(sc, ort, staerke, sonne, winkel)
    B.sonne(sc, gegenort, gegen[1], gegen[0], 30, False)


def lampe(sc, ort, farbe='#ff9a4a', watt=60., groesse=.3):
    """Punktlicht: Feuerstelle, Kerzen, Irrlicht."""
    l = bpy.data.lights.new('lampe', 'POINT')
    l.energy, l.color, l.shadow_soft_size = watt, S.hexf(farbe)[:3], groesse
    o = bpy.data.objects.new('lampe', l)
    o.location = ort
    sc.collection.objects.link(o)


def neu_hinzu(sc, fn, *a, **k):
    """Ruft fn(sc, …) auf und gibt die dabei entstandenen Objekte zurück (um sie im Gemälde zu versetzen)."""
    vorher = set(sc.collection.objects)
    fn(sc, *a, **k)
    return [o for o in sc.collection.objects if o not in vorher]


def auf(z, x, y, dz=0.):
    """Ort auf dem Gelände."""
    return (x, y, float(z(x, y).item()) + dz)


def ohne_sonne(sc):
    """Entfernt alle Sonnen: im Gemälde kommt das Licht oft von anderswo als im Bodenbild."""
    for o in list(sc.collection.objects):
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            bpy.data.objects.remove(o)


# ---------------------------------------------------------------- Werkstoffe
@S._merk
def schnee(hell='#b9c5d0', tief='#7f92a6', koernung=1.):
    """Verharschter Schnee: grau und blau, nie weiß."""
    b = S.Bau('schnee')
    n = b.rausch(1.9 * koernung, 5, .6)
    f = b.rausch(34 * koernung, 3, .6)
    c = b.misch(b.stufe(n, .34, .68), hell, tief)
    c = b.misch(b.stufe(b.hoehlung(.3), .9, .3, 0, .75), c, '#56687c')
    return b.fertig(c, .72, relief=b.math('ADD', b.math('MULTIPLY', n, 1.6), b.math('MULTIPLY', f, .25)), relief_staerke=.55, relief_weit=.05, haut=.1)


@S._merk
def kupfer(farbe='#8a5433', gruen='#4f7a6a', blank='#c07c4c', patina=.6):
    """Kupfer mit Grünspan."""
    b = S.Bau('kupfer')
    n = b.rausch(4, 6, .65)
    c = b.misch(b.math('MULTIPLY', b.stufe(n, .42, .62), patina), farbe, gruen)
    c = b.misch(b.math('MULTIPLY', b.kante(.012), .7), c, blank)
    c = b.misch(b.stufe(b.hoehlung(.08), .7, .15, 0, .8), c, '#14110e')
    return b.fertig(c, .5, .55, relief=n, relief_staerke=.3, relief_weit=.01)


@S._merk
def kohle(farbe='#25211e', asche='#6d665f', glimmen=0.):
    """Verkohltes Holz mit Aschekruste; glimmen > 0: rote Risse."""
    b = S.Bau('kohle')
    v = b.zellen(9, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeMapping', {0: b.ort(), 3: (1.6, 1.6, .7)}).outputs[0])
    n = b.rausch(6, 5, .62)
    c = b.misch(b.stufe(n, .46, .70, 0, .75), farbe, asche)
    c = b.misch(b.stufe(v, .05, 0, 0, .9), c, '#070605')
    r = b.math('ADD', b.stufe(v, 0, .12), b.math('MULTIPLY', n, .6))
    if not glimmen:
        return b.fertig(c, .92, relief=r, relief_staerke=.7, relief_weit=.02)
    g = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(v, .045, 0), b.stufe(b.rausch(1.7, 3), .52, .66)), glimmen)
    return b.fertig(c, .92, relief=r, relief_staerke=.7, relief_weit=.02, glut=g, glutfarbe='#ff5a1c')


@S._merk
def schiefer(farbe='#59636f', dunkel='#262d36', hell='#8a97a6', rauh=.34, skala=1.):
    """Nasser Schiefer: waagrechte Lagen, dunkle Fugen, matter Glanz."""
    b = S.Bau('schiefer')
    p = b.n('ShaderNodeMapping', {0: b.ort(), 3: (.9 * skala, .9 * skala, 6.5 * skala)}).outputs[0]
    n = b.rausch(1., 6, .6, .5, p)
    g = b.rausch(11 * skala, 5, .65)
    c = b.misch(b.stufe(n, .34, .66), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(g, .54, .75), .35), c, hell)
    c = b.misch(b.stufe(b.hoehlung(.25), .8, .2, 0, .85), c, '#0c0f13')
    return b.fertig(c, b.math('ADD', rauh, b.math('MULTIPLY', g, .3)), relief=b.math('ADD', b.math('MULTIPLY', n, 1.6), b.math('MULTIPLY', g, .4)), relief_staerke=.6, relief_weit=.06 / skala)


@S._merk
def fensterlicht(farbe='#ffb45a', staerke=3.):
    """Trübes Licht hinter Fensterluken."""
    b = S.Bau('fenster')
    return b.fertig('#0a0604', .9, glut=staerke, glutfarbe=farbe)


def wasser_matt(k=.3):
    """Nimmt dem Wasser den Himmelsspiegel: schwarzes, blindes Wasser. Nach wasser() aufrufen."""
    for m in bpy.data.materials:
        if m.name.startswith('wasser'):
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Specular IOR Level'].default_value = .5 * k


# ---------------------------------------------------------------- Netze
def schneehaube(netz, dick=.05, ab=.5, saat=0):
    """Schneedecke auf allem, was nach oben zeigt."""
    t = netz.teil(netz.normalen()[:, 2] > ab)
    if not len(t.f):
        return LEER()
    t.v[:, 2] += dick * (1 + fraktal(t.v, 3., 3, saat) * .35)
    return t.verdickt(dick * 1.05)


def mit_schnee(teile, dick=.05, ab=.5):
    """Hängt an eine Liste [(Netz, Stoff)] die passende Schneedecke an."""
    return teile + [(schneehaube(summe([g for g, _ in teile]), dick, ab), schnee())]


def fladen(hoch=.05, saat=0, n=40):
    """Runder, ausgefranster Fleck (Radius 1) für durchscheinende Auflagen. Kein Viereck: die Höhlung im Bodenstoff dunkelt unter jeder Fläche ab, auch unter durchsichtigen."""
    a, q = np.linspace(0, TAU, n, endpoint=False), np.linspace(.02, 1, 7)
    R_ = .86 + .22 * fraktal(np.stack([np.cos(a) * 1.4, np.sin(a) * 1.4, a * 0 + saat * 3], 1), 1., 3, saat)
    return gitter(np.array([[(math.cos(t) * r * f, math.sin(t) * r * f, hoch * (1 - f * f)) for f in q] for t, r in zip(a, R_)]), True)


def erstarrt(fig, h):
    """Eine Figur in einer festen Haltung → [(Netz, Stoff)] zum Aufstellen."""
    return [(Netz(v, T.netz.f), T.stoff) for T, v in zip(fig.teile, fig.punkte(h))]


def gestellt(teile, ort=(0, 0, 0), k=1., dreh=0., kipp=0., um='x'):
    """[(Netz, Stoff)] vergrößern, kippen, drehen und verschieben."""
    return [(g.skaliert(k).gedreht(um, kipp).gedreht('z', dreh).verschoben(*ort), st) for g, st in teile]


def waffe(teile, ort, kipp=0., dreh=0., k=1., um='x'):
    """Teile aus kit.ruestung [(Name, Netz, Stoff)] in die Landschaft stecken."""
    return gestellt([(g, st) for _, g, st, *_ in teile], ort, k, dreh, kipp, um)


def saeule(r=.5, h=4., saat=0, trommel=.8, riefen=14, bruch=False, sockel=True, kapitell=True):
    """Säule aus versetzten, bestoßenen Trommeln. bruch: oben schräg abgebrochen, ohne Kapitell."""
    rg = np.random.default_rng(saat)
    T, z = [], 0.
    if sockel:
        T += [kasten(r * 2.7, r * 2.7, r * .55, .05).verschoben(0, 0, r * .27), drehteil([(r * 1.28, r * .5), (r * 1.3, r * .72), (r * 1.05, r * .95)], 28)]
        z = r * .9
    oben = h - (r * .9 if kapitell and not bruch else 0)
    a = np.linspace(0, TAU, riefen * 4, endpoint=False)
    while z < oben - .05:
        d = min(trommel * rg.uniform(.85, 1.15), oben - z)
        letzte = z + d >= oben - .05
        rand = r * (1 - .10 * z / h) * (1 - .055 * (np.cos(a * riefen) * .5 + .5) ** 3)
        hs = np.array([0, .03, .06, .5, .94, .97, 1.]) * d
        ein = np.array([.93, .975, 1, 1, 1, .975, .93])
        P = np.stack([np.stack([np.cos(a) * rand * e, np.sin(a) * rand * e, np.full(len(a), z + q)], 1) for e, q in zip(ein, hs)], 1)
        if letzte and bruch:
            P[:, 3:, 2] += ((np.cos(a - rg.uniform(0, TAU)) * .35 - .3) * d)[:, None] * np.linspace(.3, 1, 4)
        k = gitter(P, True, False, True).genarbt(r * .05, 2.2 / r * .5, saat + len(T))
        T.append(k.gedreht('z', rg.uniform(0, 360)).verschoben(*(rg.normal(size=2) * r * .02), 0))
        z += d
    if kapitell and not bruch:
        T += [drehteil([(r * .9, oben), (r * 1.0, oben + r * .2), (r * 1.35, oben + r * .5)], 28), kasten(r * 2.8, r * 2.8, r * .42, .05).verschoben(0, 0, h - r * .2)]
    return summe(T)


def gefallene_trommeln(r, n, saat=0, weit=1.6):
    """Umgestürzte Säulentrommeln, halb im Boden."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(n):
        t = saeule(r * rg.uniform(.92, 1.), rg.uniform(.7, 1.1), saat * 7 + i, 1.4, 14, False, False, False)
        T.append(t.gedreht('x', 90 + rg.normal() * 8).gedreht('z', rg.uniform(0, 360)).verschoben(i * weit * .8 + rg.normal() * .2, rg.normal() * weit * .3, r * .55))
    return summe(T)


# Eigene Zeichen (keine geschichtlichen Runen): je Zeichen Striche von (x, y) nach (x, y) im Feld 0..1
ZEICHEN = [
    [((.5, 0), (.5, 1)), ((.5, .75), (.9, .95)), ((.5, .5), (.1, .7)), ((.5, .25), (.9, .45))],
    [((.2, 0), (.2, 1)), ((.8, 0), (.8, 1)), ((.2, .3), (.8, .3)), ((.2, .3), (.5, .7)), ((.8, .3), (.5, .7))],
    [((.5, 0), (.5, 1)), ((.15, .5), (.5, .85)), ((.5, .15), (.85, .5)), ((.15, .5), (.5, .15))],
    [((.25, 0), (.25, 1)), ((.25, 1), (.75, .7)), ((.75, .7), (.25, .45)), ((.25, .2), (.75, 0))],
    [((.1, 0), (.5, .5)), ((.9, 0), (.5, .5)), ((.5, .5), (.5, 1)), ((.2, .8), (.8, .8))],
    [((.3, 0), (.3, 1)), ((.3, .9), (.8, .6)), ((.3, .6), (.8, .3)), ((.8, .3), (.8, .6))],
    [((.5, 0), (.5, .45)), ((.5, .45), (.15, .75)), ((.15, .75), (.5, 1)), ((.5, 1), (.85, .75)), ((.85, .75), (.5, .45))],
    [((.2, 0), (.2, 1)), ((.2, .5), (.85, .5)), ((.85, .5), (.85, .1)), ((.55, .5), (.55, .9))],
]


def zeichen(nr, groesse=.8, strich=.07, dick=.02):
    """Ein eingemeißeltes Zeichen als flache Kerbe, liegend, Mitte im Ursprung."""
    T = []
    for a, b in ZEICHEN[nr % len(ZEICHEN)]:
        a, b = (np.array(a) - .5) * groesse * (.72, 1), (np.array(b) - .5) * groesse * (.72, 1)
        d, L = b - a, np.linalg.norm(b - a)
        k = umriss([(-L / 2 - strich * .3, 0), (-L / 2 + strich, -strich / 2), (L / 2 - strich, -strich * .4), (L / 2 + strich * .3, 0), (L / 2 - strich, strich * .5), (-L / 2 + strich, strich * .4)], dick)
        T.append(k.gedreht('x', 90).gedreht('z', math.degrees(math.atan2(d[1], d[0]))).verschoben(*((a + b) / 2), 0))
    return summe(T)


def zeichenkreis(r, n, groesse=.7, saat=0, strich=.07):
    """Zeichen im Kreis, Fuß zur Mitte, dazu zwei Ritzringe."""
    rg = np.random.default_rng(saat)
    T = [zeichen(int(rg.integers(8)), groesse, strich).verschoben(0, r, 0).gedreht('z', i / n * 360) for i in range(n)]
    for q in (r - groesse * .72, r + groesse * .72):
        T.append(ring(q, strich * .35, 96, 4, .4))
    return summe(T)


def tuchbahn(ort, b=.6, l=1.6, winkel=0., farbe='#5c4a3e', saat=0, stange=True, zerfetzt=.5):
    """Verblasstes Banner aus gefärbtem Tuch, unten ausgefranst."""
    rg = np.random.default_rng(saat)
    u = np.linspace(-.5, .5, 25)
    ende = 1 - zerfetzt * .55 * np.abs(np.interp(u, np.linspace(-.5, .5, 9), rg.uniform(0, 1, 9)))
    P = np.array([[(s * b, -.03 - .035 * np.sin(s * 9 + t * 4 + saat) - .03 * t, -t * l * e) for t in np.linspace(0, 1, 16)] for s, e in zip(u, ende)])
    T = [(gitter(P).verdickt(.014).gedreht('z', winkel).verschoben(*ort), S.tuch(farbe))]
    if stange:
        T.append((zylinder((-b * .62, -.03, .02), (b * .62, -.03, .02), .025, None, 8).gedreht('z', winkel).verschoben(*ort), S.holz('#3a2a1c')))
    return T


def standarte(ort, h=3., b=.8, l=1.7, farbe='#5c4a3e', saat=0, neig=4., dreh=0.):
    """Feldzeichen: Stange, Querholz, zerfetzte Bahn."""
    T = [(stamm((0, 0, -.1), (0, 0, h), .045, .12, saat), S.holz('#3e3024'))] + tuchbahn((0, -.06, h - .25), b, l, 0, farbe, saat, True, .7)
    return gestellt(T, ort, 1., dreh, neig, 'y')


def wagenrad(r=.55, saat=0, speichen=10, fehlt=()):
    """Speichenrad, liegt um die x-Achse stehend; fehlt: Nummern gebrochener Speichen."""
    T = [ring(r, r * .10, 40, 8, .9).gedreht('y', 90), zylinder((-.13, 0, 0), (.13, 0, 0), r * .17, r * .15, 14, .02)]
    for i in range(speichen):
        if i in fehlt:
            continue
        T.append(rohr([(0, 0, r * .12), (0, 0, r * .95)], [.030, .022], 6).gedreht('x', i / speichen * 360))
    return summe(T)


def karrenwrack(saat=0):
    """Zerschlagener Trosswagen: gekippter Kasten, ein stehendes und ein liegendes Rad. → Netz (alles Holz)"""
    rg = np.random.default_rng(saat)
    T = [bretter(1.1, 2.0, 0, .18, .05, saat, (1, 4)).verschoben(0, 0, .55)]
    for s in (-1, 1):
        for j in range(3):
            if rg.uniform() > .25:
                T.append(kasten(.05, 2.0 * rg.uniform(.6, 1.), .15, .01).gedreht('x', rg.normal() * 3).verschoben(s * .56, rg.normal() * .1, .68 + j * .17))
    T += [balken((x, -1.0, .46), (x, 1.1, .46), .10) for x in (-.4, .4)] + [balken((-.75, y, .42), (.75, y, .42), .09) for y in (-.65, .65)]
    T += [balken((.2, 1.0, .45), (.35, 2.4, .1), .08), balken((-.25, 1.0, .45), (-.1, 1.9, .05), .08)]
    k = summe(T).gedreht('y', 17).gedreht('x', -6)
    return summe([k, wagenrad(.55, saat, 10, (2, 3)).gedreht('z', 6).verschoben(-.72, -.6, .52), wagenrad(.55, saat + 1, 10, (6,)).gedreht('y', 84).verschoben(1.5, -.9, .10), wagenrad(.55, saat + 2).gedreht('y', 20).verschoben(.78, .7, .42)])


def liegender_schild(farbe='#5a4638', r=.36, saat=0):
    """Runder Holzschild mit Eisenbuckel und verblasster Bemalung, liegt auf dem Boden."""
    n = 26
    s = drehteil([(0, .02), (r * .5, .035), (r, .0), (r, -.03), (0, -.01)], n, deckel=False)
    return [(s, S.holz(farbe, '#2a1e16', 1., 0, .5)), (ring(r, .022, n, 6).verschoben(0, 0, -.01) + kugel((.09, .09, .06), 12, 8, (0, 0, .04)), S.eisen(rost=.8))]


def kerzengruppe(n=7, r=.35, saat=0, hoch=(.06, .28), brennt=.8):
    """Heruntergebrannte Kerzen, teils mit Flamme. → [(Netz, Stoff)]"""
    rg = np.random.default_rng(saat)
    W, F = [], []
    for i in range(n):
        a, q, h, d = rg.uniform(0, TAU), r * math.sqrt(rg.uniform()), rg.uniform(*hoch), rg.uniform(.030, .055)
        x, y = math.cos(a) * q, math.sin(a) * q
        W.append(drehteil([(d * 1.9, 0), (d * 1.3, .02), (d, .05), (d * .95, h), (d * .6, h - .01)], 10).genarbt(.006, 14, i).verschoben(x, y, 0))
        if rg.uniform() < brennt:
            F.append(drehteil([(.004, -.01), (.022, .025), (.014, .07), (.002, .12)], 8).verschoben(x, y, h + .02))
    T = [(summe(W), S.knochen('#b8a888', '#8a7450', '#3a2c1c'))]
    return T + ([(summe(F), S.glut('#ff9a3a', '#ffe6a8', 14.))] if F else [])


def totenkoepfe(k=1., stoff=None, n=4):
    """Schädel (Höhe etwa .3 · k, Mitte im Ursprung, Blick nach −Y) in leicht verschiedener Neigung, für streue und reihe."""
    from kit.figur import HIER
    d = np.load(HIER + '/basis/schaedel.npz')
    s = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']])
    s.v = (s.v - s.v.mean(0)) * k * 1.35
    rg = np.random.default_rng(8)
    return [[(s.gedreht('x', rg.normal() * 9).gedreht('y', rg.normal() * 8).gedreht('z', rg.normal() * 9), stoff or S.knochen(['#b9a67c', '#a8946a', '#c2b290', '#9c8a66'][i % 4], '#6b5232'))] for i in range(n)]


def reihe(sc, varianten, orte_, dreh=0., k=1., saat=0):
    """Kopien mit gemeinsamem Netz ausgerichtet aufstellen (streue dreht jede zufällig)."""
    rg = np.random.default_rng(saat)
    M = [[_netz(g, st) for g, st in v] for v in varianten]
    for i, p in enumerate(orte_):
        for me in M[int(rg.integers(len(M)))]:
            sc.collection.objects.link(_ob(me, p, (dreh[i] if np.ndim(dreh) else dreh) + rg.normal() * 4, k * rg.uniform(.93, 1.07), rg.normal(size=2) * 3))


def nebelbank(sc, ort, breite, hoehe, farbe='#8a8f88', dichte=.6, saat=0):
    """Senkrechte Fläche mit Bodennebel, die echte Dinge davor und dahinter hat."""
    b = S.Bau('nebelbank')
    p = b.n('ShaderNodeSeparateXYZ', {0: b.ort()})
    u, v = b.math('DIVIDE', p.outputs[0], breite / 2), b.math('DIVIDE', p.outputs[2], hoehe)
    n = b.rausch(12 / breite, 6, .6, .4, b.n('ShaderNodeMapping', {0: b.ort(), 1: (saat * 7.3, saat * 3.1, 0), 3: (1, 1, 2.2)}).outputs[0])
    a = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(b.math('ABSOLUTE', u), 1., .5), b.stufe(n, .30, .70)), b.math('MULTIPLY', b.stufe(v, 1., .15), b.stufe(v, 0., .10)))
    g = gitter(np.array([[(x * breite, 0, z * hoehe) for z in (0, 1)] for x in (-.5, .5)])[::-1])
    ding(sc, [(g, b.fertig(farbe, 1., alpha=b.math('MULTIPLY', a, dichte)))], ort)


# ---------------------------------------------------------------- Klippen und Fernland
def klippe(b=10., h=6., saat=0, schicht=.45, tiefe=1.1, nu=90, nv=60, neigung=.18, zacken=.35, rund=.6):
    """Felswand, Schauseite nach −Y, Fuß bei z = 0: waagrechte Bänke, senkrechte Klüfte, gezackte Oberkante."""
    u = np.linspace(-.5, .5, nu)
    v = np.linspace(0, 1, nv)
    U, V = np.meshgrid(u, v, indexing='ij')
    kante = h * (1 - zacken * (.5 + .5 * fraktal(np.c_[u * b * .6, u * 0 + saat, u * 0], .8, 4, saat)))[:, None]
    X, Z = U * b, V * kante
    p = np.stack([X, X * 0 + saat * 3.1, Z], -1).reshape(-1, 3)
    grob = fraktal(p, .32, 4, saat).reshape(X.shape)
    bank = np.floor(Z / schicht + fraktal(p, .5, 2, saat + 5).reshape(X.shape) * .8)
    stufe_ = _h_feld(bank, np.floor(X / (schicht * 2.6) + bank * .37), saat)
    kluft = np.abs(fraktal(np.c_[p[:, 0] * 1.4, p[:, 1], p[:, 2] * .22], .9, 3, saat + 9).reshape(X.shape))
    Y = Z * neigung - tiefe * grob - schicht * .55 * stufe_ + np.clip(.13 - kluft, 0, 1) * 4 * schicht
    Y = Y + rund * b * .25 * (np.abs(U) * 2) ** 3
    P = np.stack([X, Y, Z], -1)
    ruecken = P[:, -1:] + (0, tiefe * 3, -schicht)      # oben nach hinten abdecken
    return gitter(np.concatenate([P, ruecken], 1)[::-1])


def _h_feld(i, j, saat):
    x = np.sin(i * 127.1 + j * 311.7 + saat * 19.19) * 43758.5453
    return (x - np.floor(x)) * 2 - 1


def bergmassiv(b=40., t=16., h=18., saat=0, n=(150, 60), grat=1., schaerfe=1.):
    """Freistehender Berg: scharfe Grate, Rinnen. Fuß bei z = 0, Mitte im Ursprung."""
    x, y = np.meshgrid(np.linspace(-.5, .5, n[0]), np.linspace(-.5, .5, n[1]), indexing='ij')
    p = np.stack([x * b, y * t, x * 0 + saat * 7.7], -1).reshape(-1, 3)
    form = np.clip(1 - np.abs(y * 2) ** 1.25, 0, 1) * np.clip(1 - np.abs(x * 2) ** 2.4, 0, 1)
    kamm = 1 - np.abs(fraktal(p, 2.6 / b * grat * 2, 5, saat).reshape(x.shape)) * 1.7 * schaerfe
    fein = fraktal(p, 14 / b, 5, saat + 3).reshape(x.shape)
    z = h * form * (.35 + .65 * np.clip(kamm, 0, 1) ** 1.5) + fein * h * .07 * form
    return gitter(np.stack([x * b, y * t, z], -1))


def felssockel(a, b, h, saat=0, n=(200, 140), fuss=1.5):
    """Burgfels: ebene Kuppe (Halbachsen a, b) auf Höhe h, ringsum zerklüftet abfallend bis zum fuss-fachen der Halbachsen."""
    x, y = np.meshgrid(np.linspace(-1, 1, n[0]) * a * (fuss + .15), np.linspace(-1, 1, n[1]) * b * (fuss + .15), indexing='ij')
    p = np.stack([x, y, x * 0 + saat * 7.7], -1).reshape(-1, 3)
    grob = fraktal(p, .16, 5, saat).reshape(x.shape)
    rippe = 1 - np.abs(fraktal(p, .30, 4, saat + 2).reshape(x.shape)) * 2
    r = (np.abs(x / a) ** 2.6 + np.abs(y / b) ** 2.6) ** (1 / 2.6) + grob * .13 - np.clip(rippe, 0, 1) * .10
    t = np.clip((fuss - r) / (fuss - 1.0), 0, 1)
    z = h * np.floor(t * 5 + grob) / 5 * .35 + h * t ** 1.25 * .65
    z = np.where(t >= 1, h, np.minimum(z, h)) + fraktal(p, .9, 4, saat + 4).reshape(x.shape) * h * .035 * (t < 1)
    return gitter(np.stack([x, y, z], -1))


@S._merk
def bergstoff(fels_='#6a6f76', dunkel='#33373d', schnee_='#c3ced8', schatten='#7d90a6', ab=.55, von=2., skala=.35):
    """Fels, auf dem Schnee nur in flachen Lagen und oberhalb der Höhe von liegt."""
    b = S.Bau('berg')
    g = b.n('ShaderNodeNewGeometry')
    z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs[2]
    steil = b.n('ShaderNodeSeparateXYZ', {0: g.outputs['Normal']}).outputs[2]
    n = b.rausch(skala, 8, .66)
    f = b.rausch(skala * 5, 6, .7)
    c = b.misch(b.stufe(n, .36, .66), fels_, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(f, .52, .74), .4), c, '#8c8f94')
    w = b.math('ADD', steil, b.math('MULTIPLY', b.math('SUBTRACT', f, .5), .9))
    m = b.math('MULTIPLY', b.stufe(w, ab - .06, ab + .06), b.stufe(b.math('ADD', z, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), 5.)), von - 1., von + 1.))
    c = b.misch(m, c, b.misch(b.stufe(n, .35, .65), schnee_, schatten))
    return b.fertig(c, .85, relief=b.math('ADD', n, b.math('MULTIPLY', f, .5)), relief_staerke=.7, relief_weit=.12 / skala)


def fernland(sc, hoehe, zonen, lagen, x=70., y=(-26., 150.), n=(230, 260)):
    """Das Land jenseits des Bodenbilds (nur fürs Gemälde): dieselben Funktionen wie bei gelaende, grob, in der Mitte abgesenkt."""
    u = np.linspace(-1, 1, n[0])
    X, Y = np.meshgrid(np.sign(u) * np.abs(u) ** 1.7 * x, np.r_[np.linspace(y[0], 24, 60), np.linspace(24.6, y[1], n[1] - 60)], indexing='ij')
    mitte = (np.abs(X) < 14.6) & (Y < 25.5)
    Z = np.where(mitte, -6., np.asarray(hoehe(X, Y), float) - .03)
    W = np.clip(np.asarray(zonen(X, Y), float), 0, 1).reshape(-1, 3)
    g = gitter(np.stack([X, Y, Z], -1))
    me = bpy.data.meshes.new('fernland')
    me.from_pydata(g.v.tolist(), [], g.f)
    me.shade_smooth()
    a = me.color_attributes.new('zonen', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.c_[W, np.ones(len(W))].astype(np.float32).ravel())
    me.materials.append(_bodenstoff(lagen))
    sc.collection.objects.link(bpy.data.objects.new('fernland', me))


# ---------------------------------------------------------------- Burgen für den Hintergrund
def feste(plan, stein, dach, saat=0, licht=None, lage=.42, holz=None):
    """Burg aus einem Bauplan → [(Netz, Stoff)]. Grundmaße in Feldern, Schauseite nach −Y.
    ('rund', x, y, r, h, dachhöhe)  Rundturm, dachhöhe 0: Zinnen
    ('eck', x, y, b, t, h, dachhöhe)  eckiger Turm oder Palas
    ('mauer', x0, y0, x1, y1, h)  Wehrmauer mit Zinnen
    ('tor', x, y, b, h)  Torbau mit dunkler Durchfahrt"""
    rg = np.random.default_rng(saat)
    st, da, du, li, hz = [], [], [], [], []

    def scharte(x, y, z, w, hoch=.62, hell=False):
        (li if hell else du).append(kasten(.17, .12, hoch, .02).gedreht('z', w).verschoben(x, y, z))

    for i, (art, *p) in enumerate(plan):
        if art == 'rund':
            x, y, r, h, d = p
            k = [rundmauer(r, h, lage, lage * 1.9, .4, saat + i, 0, .018), drehteil([(r - .3, 0), (r - .35, h)], 24), rundmauer(r + .24, lage * 2, lage, lage * 1.9, .5, saat + i + 50, h - .1)]
            m = max(8, int(TAU * r / .9))
            k += [kasten(.24, .55, .5, .03).verschoben(0, r + .05, h - .35).gedreht('z', q / m * 360) for q in range(m)]
            if d:
                da.append(ziegeldach(0, 0, h + lage * 1.6, d, 0, (.42, .5), saat + i, None, 'kegel', r + .5).verschoben(x, y, 0))
                da.append(drehteil([(r + .35, h + lage * 1.5), (0, h + d * .95)], 24).verschoben(x, y, 0))
            else:
                k.append(zinnen_rund(r + .24, h + lage * 1.8, m, .5, .62, .42, saat + i))
            st += [q.verschoben(x, y, 0) for q in k]
            for q in range(int(h / 2.1)):
                w = rg.uniform(-55, 55)
                a = math.radians(w - 90)
                scharte(x + math.cos(a) * r, y + math.sin(a) * r, 1.6 + q * 2.1, w, .62, rg.uniform() < .35)
        elif art == 'eck':
            x, y, b, t, h, d = p
            for j in range(int(d / .30)):      # Walmdach aus Schieferlagen
                v = j * .30 / d
                da.append(kasten(b + .8 - v * min(b, t + .8) * .92, (t + .8) * (1 - v), .20, .02).genarbt(.03, 2., j).verschoben(x, y, h + j * .30))
            e = [(-b / 2, -t / 2), (b / 2, -t / 2), (b / 2, t / 2), (-b / 2, t / 2)]
            k = [mauer(e[q], e[(q + 1) % 4], h, lage, lage * 2, .4, saat + i * 5 + q) for q in (0, 1, 3)] + [kasten(b - .3, t - .3, h, 0).verschoben(0, 0, h / 2)]
            if not d:
                k += [zinnen(e[q], e[(q + 1) % 4], h, .5, .62, .42, saat + q) for q in range(4)]
            st += [q.verschoben(x, y, 0) for q in k]
            for zq in np.arange(1.8, h - .6, 2.):
                for xq in np.arange(-b / 2 + .8, b / 2 - .5, 1.5):
                    if rg.uniform() < .6:
                        scharte(x + xq, y - t / 2 - .16, zq, 0, .7, rg.uniform() < .45)
        elif art == 'mauer':
            x0, y0, x1, y1, h = p
            st += [mauer((x0, y0), (x1, y1), h, lage, lage * 2, .6, saat + i), zinnen((x0, y0), (x1, y1), h, .52, .6, .4, saat + i)]
        elif art == 'tor':
            x, y, b, h = p
            st += [mauer((x - b / 2, y), (x + b / 2, y), h, lage, lage * 2, .7, saat + i, 0, None, (.5, b * .42, h * .62)), zinnen((x - b / 2, y), (x + b / 2, y), h, .5, .6, .5)]
            du.append(kasten(b * .5, .1, h * .64, 0).verschoben(x, y + .3, h * .32))
            hz.append(summe([kasten(.10, .10, h * .30, .01).verschoben(x + q, y - .1, h * .5) for q in np.linspace(-b * .19, b * .19, 6)]))
    T = [(summe(st), stein), (summe(da), dach), (summe(du), S.glatt('#0a0908', .9)), (summe(hz), holz or S.holz('#33281e'))]
    T.append((summe(li), licht or fensterlicht()))
    return [(g, s) for g, s in T if len(g.f)]


def kettenzug(p, q, durchhang=.5, glied=.13, dick=.24):
    """Durchhängende Kette von p nach q aus einzelnen Gliedern."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    t = np.linspace(0, 1, 60)
    P = p + (q - p) * t[:, None] - np.array([0, 0, 1.]) * (4 * durchhang * t * (1 - t))[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(s[-1] / (glied * 1.25)))
    T = []
    for i in range(n):
        a, b = (np.array([np.interp((i + e) / n * s[-1], s, P[:, j]) for j in range(3)]) for e in (0, 1))
        g = ring(glied * .5, glied * .5 * dick, 10, 5).skaliert(1.6, .95, 1.).gedreht('x', 90 * (i % 2) + 20)
        T.append(g.matrix(ausrichten((1, 0, 0), b - a), (a + b) / 2))
    return summe(T)


def bildort(g, p):
    """Wo im Gemälde (0..1) der Punkt p liegt; g: GEMAELDE."""
    a = np.array(g['auge'], float)
    f = norm(np.array(g['blick'], float) - a)
    r = norm(np.cross(f, (0, 0, 1)))
    v = np.asarray(p, float) - a
    k = g['brenn'] / 36 / (v @ f)
    return .5 + (v @ r) * k * 1536 / 864, .5 - (v @ np.cross(r, f)) * k


# ---------------------------------------------------------------- Malen in nachher(): Bild r (h, b, 3), Lage x, y in 0..1
def himmelskante(r, x=None, y=None):
    """Der Baukasten wickelt beim Beleuchten der Wolken die unterste Bildzeile an den oberen Rand; hier wird der Streifen aus dem Himmel darunter ergänzt."""
    k = int(r.shape[0] * .022) + 1
    r[:k] = r[k:2 * k][::-1]
    return r


def tonung(r, dunkel, hell, k=.3):
    """Zieht Schatten und Lichter in zwei Farben: gibt jedem Ort seinen eigenen Klang."""
    a, b = (np.array([int(f[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for f in (dunkel, hell))
    l = np.clip(r @ np.array([.3, .59, .11]), 0, 1)[..., None]
    t = a * (1 - l) + b * l
    t = t * (l + .02) / (t @ np.array([.3, .59, .11])[:, None] + .02)
    return r * (1 - k) + t * k


def schein(r, x, y, ort, farbe='#ffb060', radius=.03, kraft=.6):
    """Weicher Lichthof um einen Bildpunkt (0..1, siehe bildort)."""
    f = np.array([int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    d = np.hypot((x - ort[0]) * r.shape[1] / r.shape[0], y - ort[1]) / radius
    return r + (np.exp(-d * d * 3) * .7 + np.exp(-d * 1.5) * .45)[..., None] * f * kraft


def rauchsaeule(r, x, y, fuss, wind=.2, breit=(.010, .10), farbe='#2a2422', hell='#7a5a48', saat=0, kraft=.85, oben=0.):
    """Quellende Rauchsäule von fuss (Bild 0..1) bis zur Höhe oben, vom Wind zur Seite gebogen."""
    a, b = (np.array([int(f[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for f in (farbe, hell))
    t = np.clip((fuss[1] - y) / (fuss[1] - oben), 0, 1)
    w = breit[0] + (breit[1] - breit[0]) * t ** .75
    q = fraktal(np.stack([x * 9, y * 9 + saat, x * 0], -1).reshape(-1, 3), 1., 3, saat + 1).reshape(x.shape)
    u = (x - fuss[0] - wind * t ** 1.5) / w + q * .7
    n = fraktal(np.stack([u * 1.3, np.log(t + .05) * 5, u * 0 + saat], -1).reshape(-1, 3), 1., 5, saat).reshape(x.shape)
    d = np.clip(1.25 - np.abs(u) ** 1.6 + n * 1.3, 0, 1) * (y < fuss[1]) * (1 - .75 * t ** 2) * kraft
    licht = np.clip(.45 + n * .9 - u * .35, 0, 1)[..., None]
    return r * (1 - d[..., None]) + (a * (1 - licht) + b * licht) * d[..., None]


def blitz(r, x, y, von, nach, saat=0, breite=.0016, farbe=(.62, .78, 1.), aeste=5, hof=.05, kraft=1.):
    """Verästelter Blitz mit Lichthof. von, nach: (x, y) im Bild 0..1."""
    from scipy.ndimage import gaussian_filter
    rg = np.random.default_rng(saat)
    h, b = r.shape[:2]
    L = np.zeros((h, b))

    def strahl(p, q, w, tiefe):
        P = [np.array(p, float), np.array(q, float)]
        for s in range(6):
            N = [P[0]]
            for c, d in zip(P, P[1:]):
                e = d - c
                N += [(c + d) / 2 + np.array([-e[1], e[0]]) * rg.normal() * .17, d]
            P = N
        P = np.array(P) * (b, h)
        t = np.linspace(0, 1, 14)[:, None]
        dicht = np.concatenate([c + (d - c) * t for c, d in zip(P, P[1:])])
        rr = max(1, int(round(w * h)))
        for dx in range(-rr, rr + 1):
            for dy in range(-rr, rr + 1):
                i, j = (dicht[:, 1] + dy).astype(int), (dicht[:, 0] + dx).astype(int)
                m = (i >= 0) & (i < h) & (j >= 0) & (j < b)
                L[i[m], j[m]] = np.maximum(L[i[m], j[m]], .35 + .65 * tiefe)
        if tiefe > .4:
            for _ in range(aeste if tiefe == 1 else 2):
                k = int(rg.integers(len(P) // 5, len(P) * 4 // 5))
                a = P[k] / (b, h)
                d = (np.array(q) - p) * rg.uniform(.15, .35)
                w_ = rg.choice([-1, 1]) * rg.uniform(.45, .9)
                strahl(a, a + (d[0] * math.cos(w_) - d[1] * math.sin(w_), d[0] * math.sin(w_) + d[1] * math.cos(w_)), w * .5, tiefe * .5)

    strahl(von, nach, breite, 1.)
    fein = gaussian_filter(L, .0006 * h)
    glanz = gaussian_filter(L, hof * .16 * h) * 5 + gaussian_filter(L, hof * h) * 16
    r = r + np.clip(glanz, 0, 1.2)[..., None] * .42 * np.array(farbe) * kraft
    f = np.clip(fein * 1.2, 0, 1)[..., None] * min(1., kraft + .3)
    return r * (1 - f) + (.4 * np.array(farbe) + .6) * f
