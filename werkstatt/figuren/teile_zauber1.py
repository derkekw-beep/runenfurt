"""Gemeinsames der Zauberbilder: Feuer, Rauch und Dunst als echte Wolken (Dichtefelder), Blitze, Lichtquellen, gemalter Himmel, Nebelbänke.
Alles hier stellt sich selbst in die gerade offene Szene oder gibt (Netz, Stoff) für 'extra' zurück. Wolken stehen vor dem Dunst der Karte,
darum rechnen Bilder mit Wolken ohne ihn (dunst=0) und bringen Himmel und Nebelbänke von hier mit."""
import atexit, itertools, os
import bpy
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from kit import *
from kit import ausgabe as O, bild as B

_zahl = itertools.count()


# ---------------------------------------------------------------- Stimmung und Licht
def stimmung(name, himmel, dunst, boden, haupt, gegen):
    """Eigene Lichtstimmung für ein Bild anmelden (Aufbau wie STIMMUNG in kit/ausgabe.py)."""
    O.STIMMUNG[name] = (himmel, dunst, boden, haupt, gegen)
    return name


def licht(ort, watt, farbe, gross=.25, nach=None, breit=None):
    """Punktlicht oder – mit Ziel 'nach' – eine leuchtende Scheibe (Kantenlänge breit)."""
    l = bpy.data.lights.new('zauber', 'AREA' if nach is not None else 'POINT')
    l.energy, l.color = watt, S.hexf(farbe)[:3]
    o = bpy.data.objects.new('zauber', l)
    o.location = ort
    if nach is None:
        l.shadow_soft_size = gross
    else:
        l.size = breit or gross
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = B.Vector(np.asarray(ort, float) - np.asarray(nach, float)).to_track_quat('Z', 'Y')
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- Wolken aus Dichtefeldern
class Raum:
    """Rechengitter von lo bis hi (Meter). X, Y, Z sind die Orte der Zellen."""
    def __init__(s, lo, hi, zelle=.04):
        s.lo, s.zelle = np.asarray(lo, float), zelle
        s.n = np.ceil((np.asarray(hi, float) - s.lo) / zelle).astype(int)
        s.X, s.Y, s.Z = (a.astype(np.float32) for a in np.meshgrid(*[s.lo[i] + zelle * np.arange(s.n[i]) for i in range(3)], indexing='ij'))

    def rauschen(s, weite, stufen=4, saat=0, rauh=.55, strecken=(1, 1, 1), ballig=False, achse=None):
        """Rauschen um 0 (etwa −1..1); weite: Größe der gröbsten Flocken in Metern; strecken: Dehnung je Achse; ballig: runde Bäusche mit scharfen Kehlen (0..1); achse: dorthin zeigt die dritte Achse (Schweife)."""
        rg = np.random.default_rng(saat)
        r, g = np.zeros(s.n, np.float32), 0.
        if achse is None:
            P, lang = [a - o for a, o in zip((s.X, s.Y, s.Z), s.lo)], s.n * s.zelle
        else:
            M = ausrichten((0, 0, 1), achse)
            P = [np.asarray((s.X * M[0, i] + s.Y * M[1, i] + s.Z * M[2, i]), np.float32) for i in range(3)]
            lang = np.array([np.ptp(a) for a in P])
            P = [a - a.min() for a in P]
        for k in range(stufen):
            w = weite * .5 ** k
            if w < s.zelle * 1.6: break
            zellen = np.ceil(lang / (w * np.asarray(strecken, float))).astype(int) + 4
            grob = rg.normal(size=zellen).astype(np.float32)
            feld = map_coordinates(grob, [a / (w * k_) + rg.uniform(.6, 1.4) for a, k_ in zip(P, strecken)], order=2, mode='mirror')
            r += (np.abs(feld) * 1.3 if ballig else feld) * rauh ** k
            g += rauh ** k
        return r / g * (1. if ballig else 1.5)

    def verzerrt(s, feld, weite, staerke, saat=0, stufen=2):
        """Feld entlang eines Rauschens verschieben: gibt Wirbel und Fetzen."""
        w = [s.rauschen(weite, stufen, saat + 31 * i) * staerke / s.zelle for i in range(3)]
        i = np.meshgrid(*[np.arange(n, dtype=np.float32) for n in s.n], indexing='ij')
        return map_coordinates(feld, [a + b for a, b in zip(i, w)], order=1, mode='nearest')

    def abstand(s, punkte, weit=1.):
        """Entfernung jeder Zelle zum nächsten der Punkte, höchstens 'weit' (für den Lichthof um Blitze)."""
        d, _ = cKDTree(punkte).query(np.stack([s.X, s.Y, s.Z], -1).reshape(-1, 3), distance_upper_bound=weit)
        return np.minimum(d, weit).reshape(s.n).astype(np.float32)

    def wolke(s, dichte, stoff, hitze=None):
        """Dichte (und Hitze) als Wolke in die Szene stellen."""
        bpy.utils.expose_bundled_modules()
        import openvdb
        felder = []
        for name, f in (('density', dichte), ('temperature', hitze)):
            if f is None: continue
            f = np.ascontiguousarray(f, np.float32)
            f[[0, -1]] = 0; f[:, [0, -1]] = 0; f[:, :, [0, -1]] = 0
            g = openvdb.FloatGrid()
            g.copyFromArray(f, tolerance=1e-3)
            g.transform = openvdb.createLinearTransform(voxelSize=s.zelle)
            g.name = name
            felder.append(g)
        pfad = os.path.join(B.TMP, f'wolke_{os.getpid()}_{next(_zahl)}.vdb')
        openvdb.write(pfad, grids=felder)
        atexit.register(lambda: os.path.exists(pfad) and os.remove(pfad))
        v = bpy.data.volumes.new('wolke')
        v.filepath = pfad
        v.materials.append(stoff)
        o = bpy.data.objects.new('wolke', v)
        o.location = s.lo
        bpy.context.scene.collection.objects.link(o)
        return o


def rauchstoff(farbe='#2a2522', dichte=8., feuer=None, staerke=1., streu=.2):
    """Rauch, Dunst oder Feuer. farbe: Farbe des Rauchs; feuer: [(hitze 0..1, farbe, helligkeit)] – Glut nach dem Hitzefeld; wo die Wolke deckt, ist sie so hell wie angegeben (über 2 brennt sie weiß aus)."""
    b = S.Bau('rauch')
    dicht = b.n('ShaderNodeAttribute', attribute_name='density').outputs['Fac']
    e = {'Color': farbe, 'Density': b.math('MULTIPLY', dicht, dichte), 'Density Attribute': '', 'Anisotropy': streu, 'Blackbody Intensity': 0.}
    k = b.n('ShaderNodeVolumePrincipled')
    for a, w in e.items():
        if isinstance(w, str) and not w.startswith('#'): k.inputs[a].default_value = w
        else: b.setz(k, a, w)
    if feuer:
        hitze = b.n('ShaderNodeAttribute', attribute_name='temperature').outputs['Fac']
        c, h = feuer[0][1], feuer[0][2]
        for (t0, *_), (t1, f, w) in zip(feuer, feuer[1:]):
            m = b.stufe(hitze, t0, t1)
            c, h = b.misch(m, c, f), b.math('ADD', b.math('MULTIPLY', h, b.math('SUBTRACT', 1., m)), b.math('MULTIPLY', m, w))
        b.setz(k, 'Emission Color', c)
        b.setz(k, 'Emission Strength', b.math('MULTIPLY', b.math('MULTIPLY', h, dicht), dichte * staerke))
    b.t.links.new(k.outputs[0], b.aus.inputs[1])
    return b.m


# ---------------------------------------------------------------- Himmel und Nebelbänke
def himmelswand(oben, unten, hell=None, saat=0, y=15., schein=(0, 3., 4.), wolken=.8, staerke=1.):
    """Gemalter Himmel hinter allem: Wolkenzüge von unten nach oben dunkler; hell: Farbe eines Lichtscheins um (x, z) mit Weite."""
    b = S.Bau('himmel')
    p = b.ort()
    q = b.n('ShaderNodeSeparateXYZ', {0: p})
    n = b.rausch(1., 6, .58, 1.1, b.n('ShaderNodeMapping', {0: p, 1: (saat * 3.7, saat, 0), 3: (.16, .16, .30)}).outputs[0])
    c = b.misch(b.stufe(b.math('ADD', q.outputs[2], b.math('MULTIPLY', b.math('SUBTRACT', n, .5), 6.)), 0., 8.), unten, oben)
    h = b.math('ADD', 1 - wolken * .5, b.math('MULTIPLY', b.stufe(n, .30, .72), wolken))
    if hell:
        x, z, w = schein
        d = b.math('SQRT', b.math('ADD', b.math('POWER', b.math('SUBTRACT', q.outputs[0], x), 2.), b.math('POWER', b.math('SUBTRACT', q.outputs[2], z), 2.)))
        c = b.misch(b.math('MULTIPLY', b.stufe(d, w, 0.), b.stufe(n, .25, .65, .55, 1.)), c, hell)
    b.t.links.new(b.n('ShaderNodeEmission', {0: c, 1: b.math('MULTIPLY', h, staerke)}).outputs[0], b.aus.inputs[0])
    return [(gitter(np.array([[(x, y, z) for z in np.linspace(-6, 14, 9)] for x in np.linspace(-13, 13, 9)])), b.m)]


def nebelbank(y, farbe, dicht=.5, hoch=2.5, saat=0, unten=-1., staerke=1.):
    """Dünne Nebelschicht quer durchs Bild: unten dicht, nach oben ausgefranst."""
    b = S.Bau('nebel')
    p = b.ort()
    z = b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
    n = b.rausch(1., 5, .55, .6, b.n('ShaderNodeMapping', {0: p, 1: (saat * 2.3, 0, 0), 3: (.35, .35, .9)}).outputs[0])
    a = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(z, hoch, unten), b.stufe(n, .22, .75, .25, 1.)), dicht, klemm=True)
    m = b.n('ShaderNodeMixShader', {0: a, 1: b.n('ShaderNodeBsdfTransparent').outputs[0], 2: b.n('ShaderNodeEmission', {0: farbe, 1: staerke}).outputs[0]})
    b.t.links.new(m.outputs[0], b.aus.inputs[0])
    return [(gitter(np.array([[(x, y, q) for q in np.linspace(-1, hoch + 1.5, 7)] for x in np.linspace(-9, 9, 7)])), b.m)]


# ---------------------------------------------------------------- Blitze
def blitzbahn(a, b, zacken=.16, stufen=6, saat=0):
    """Gezackte Bahn von a nach b: wiederholt in der Mitte geknickt."""
    rg = np.random.default_rng(saat)
    P = np.array([a, b], float)
    for k in range(stufen):
        d = np.linalg.norm(P[1:] - P[:-1], axis=1, keepdims=True)
        m = (P[1:] + P[:-1]) / 2 + rg.normal(size=(len(P) - 1, 3)) * d * zacken * (1, .5, .6)
        Q = np.empty((2 * len(P) - 1, 3))
        Q[::2], Q[1::2] = P, m
        P = Q
    return P


def blitz(a, b, dicke=.03, zacken=.17, aeste=5, saat=0, tief=2, duenn=.35):
    """Blitz als Netz: Hauptbahn mit Verästelungen, die nach unten weglaufen und dünner werden."""
    rg = np.random.default_rng(saat + 77)
    P = blitzbahn(a, b, zacken, 6 if tief == 2 else 5, saat)
    r = dicke * np.linspace(1., duenn, len(P)) * (1 + .25 * np.sin(np.arange(len(P)) * 1.7 + saat))
    N = rohr(P, r, 6)
    if tief:
        lang = np.linalg.norm(np.subtract(b, a))
        for i in range(aeste):
            j = int(rg.uniform(.12, .85) * len(P))
            d = norm(norm(np.subtract(b, a)) * .8 + rg.normal(size=3) * (.75, .35, .45))
            N = N + blitz(P[j], P[j] + d * lang * rg.uniform(.12, .34), dicke * (.50 if tief == 2 else .45), zacken * 1.15, 2, saat * 13 + i + 1, tief - 1, .06)
    return N


# ---------------------------------------------------------------- Figuren im Bild
def welt(eintrag, ort):
    """Punkt in Figurenkoordinaten → Ort im Bild; eintrag wie in 'gruppe'."""
    k = eintrag[4] if len(eintrag) > 4 else 1.
    o = eintrag[2]
    return rot('z', eintrag[3]) @ (np.asarray(ort, float) * k) + v3(o[0], o[1], o[2] if len(o) > 2 else 0)


def gelenk_im_bild(eintrag, knochen, ende=False):
    """Anfang (oder Ende) eines Knochens in der Haltung des Eintrags, im Bild."""
    eintrag[0].stell(eintrag[1])
    return welt(eintrag, eintrag[0].ende(knochen) if ende else eintrag[0].P[knochen])


def aufliegen(f, h, sink=.015):
    """Haltung so heben oder senken, dass der tiefste Punkt der Figur den Boden berührt (kniend, kriechend, liegend)."""
    h.boden = False
    tief = min(v[:, 2].min() for v in f.punkte(h))
    h.ort = h.ort - (0, 0, (tief + sink) * 1.8 / f.h)
    return h


def ohne(f, *namen):
    """Teile einer Figur weglassen (Waffe, Schild …)."""
    f.teile = [t for t in f.teile if t.name not in namen]
    return f


def bereift(f, menge=.55, farbe='#dfe8ec', schatten='#8fb0c0'):
    """Alles an einer Figur mit Raureif überziehen: dick auf dem, was nach oben zeigt, fleckig an den Seiten; die Teamfarbe verschwindet darunter."""
    for t in f.teile:
        m = t.stoff.copy()
        b = S.Bau.__new__(S.Bau)
        b.m, b.t = m, m.node_tree
        p = next(n for n in b.t.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
        aus = next(n for n in b.t.nodes if n.bl_idname == 'ShaderNodeOutputAOV')
        oben = b.n('ShaderNodeSeparateXYZ', {0: b.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
        wo = b.math('ADD', b.math('MULTIPLY', oben, .55), b.math('ADD', b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(7, 6, .66), .5), 1.9), b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(48, 4, .7), .5), .9)))
        reif = b.math('MULTIPLY', b.stufe(wo, .55 - menge, .85 - menge), .92)
        alt = p.inputs['Base Color']
        farbe_alt = alt.links[0].from_socket if alt.is_linked else tuple(alt.default_value)
        b.setz(p, 'Base Color', b.misch(reif, farbe_alt, b.misch(b.stufe(b.rausch(20, 4), .35, .7), farbe, schatten)))
        b.setz(p, 'Metallic', b.math('MULTIPLY', b.math('SUBTRACT', 1., reif), p.inputs['Metallic'].default_value if not p.inputs['Metallic'].is_linked else p.inputs['Metallic'].links[0].from_socket))
        if not aus.inputs[0].is_linked:
            b.setz(aus, 0, b.misch(reif, tuple(aus.inputs[0].default_value), (0., 0., 0., 1.)))
        t.stoff = m
    return f


def summe(netze):
    """Viele Netze zu einem."""
    return sum(netze, Netz(np.zeros((0, 3)), []))


FEUER = [(.0, '#2a0802', .02), (.16, '#961c04', .45), (.40, '#f24a08', 1.0), (.72, '#ff8016', 1.7), (1., '#ffbc54', 2.8)]
