"""Werkstoffe: realistische, abgenutzte Oberflächen. Alle Muster hängen an der Ruhelage (Attribut 'ruhe'), wandern also nicht über die Haut.
Teamflächen: team='haupt' (Hauptfarbe) oder 'dunkel' – sie werden neutral grau gerendert und im Spiel eingefärbt. glut=1: leuchtet."""
import bpy
_lager = {}
def hexf(h, a=1.):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c) + (a,)
class Bau:
    """Kleine Hilfe zum Bauen von Knotenbäumen."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        try: s.m.use_nodes = True
        except Exception: pass
        s.t = s.m.node_tree; s.t.nodes.clear(); s.aus = s.n('ShaderNodeOutputMaterial')
    def n(s, typ, ein=None, **eig):
        k = s.t.nodes.new(typ)
        for a, b in eig.items(): setattr(k, a, b)
        for a, b in (ein or {}).items(): s.setz(k, a, b)
        return k
    def setz(s, k, ein, wert):
        i = k.inputs[ein]
        if isinstance(wert, bpy.types.NodeSocket): s.t.links.new(wert, i)
        elif isinstance(wert, bpy.types.Node): s.t.links.new(wert.outputs[0], i)
        elif isinstance(wert, str): i.default_value = hexf(wert)
        else: i.default_value = wert
    def math(s, op, a, b=0., c=None, klemm=False):
        k = s.n('ShaderNodeMath', operation=op, use_clamp=klemm); s.setz(k, 0, a); s.setz(k, 1, b)
        if c is not None: s.setz(k, 2, c)
        return k.outputs[0]
    def misch(s, f, a, b, art='MIX'):
        k = s.n('ShaderNodeMix', data_type='RGBA', blend_type=art); s.setz(k, 0, f); s.setz(k, 6, a); s.setz(k, 7, b); return k.outputs[2]
    def stufe(s, x, a, b, von=0., bis=1.):
        k = s.n('ShaderNodeMapRange', {0: x, 1: a, 2: b, 3: von, 4: bis}, interpolation_type='SMOOTHSTEP'); return k.outputs[0]
    def ort(s): return s.n('ShaderNodeAttribute', attribute_name='ruhe').outputs['Vector']
    def rausch(s, skala, stufen=4., rauh=.55, verz=0., p=None): return s.n('ShaderNodeTexNoise', {'Vector': p or s.ort(), 'Scale': skala, 'Detail': stufen, 'Roughness': rauh, 'Distortion': verz}).outputs[0]
    def zellen(s, skala, art='F1', aus=0, p=None, zufall=1.): k = s.n('ShaderNodeTexVoronoi', {'Vector': p or s.ort(), 'Scale': skala, 'Randomness': zufall}, feature=art); return k.outputs[aus]
    def hoehlung(s, weit=.05, innen=False): return s.n('ShaderNodeAmbientOcclusion', {'Distance': weit}, samples=4, inside=innen).outputs['AO']
    def kante(s, r=.008):
        """1 an ausgesetzten Kanten, 0 in der Fläche."""
        b = s.n('ShaderNodeBevel', {'Radius': r}, samples=4).outputs[0]; g = s.n('ShaderNodeNewGeometry').outputs['Normal']; d = s.n('ShaderNodeVectorMath', {0: b, 1: g}, operation='DOT_PRODUCT').outputs['Value']; return s.stufe(d, .995, .86)
    def fertig(s, farbe, rauh=.6, metall=0., relief=None, relief_staerke=.3, relief_weit=.01, team=None, glut=None, glutfarbe=None, haut=0., alpha=None, glanz=None):
        e = {'Base Color': farbe, 'Roughness': rauh, 'Metallic': metall}
        if haut: e['Subsurface Weight'] = haut; e['Subsurface Radius'] = (.03, .012, .006); e['Subsurface Scale'] = .6
        if glut is not None: e['Emission Color'] = glutfarbe or farbe; e['Emission Strength'] = glut
        if glanz is not None: e['Coat Weight'] = glanz
        if alpha is not None: e['Alpha'] = alpha
        k = s.n('ShaderNodeBsdfPrincipled', e)
        if relief is not None: s.setz(k, 'Normal', s.n('ShaderNodeBump', {'Height': relief, 'Strength': relief_staerke, 'Distance': relief_weit}).outputs[0])
        s.t.links.new(k.outputs[0], s.aus.inputs[0]); a = s.n('ShaderNodeOutputAOV', aov_name='maske'); a.inputs[0].default_value = (1. if team == 'haupt' else 0., 1. if team == 'dunkel' else 0., 1. if glut is not None else 0., 1.); return s.m
def _merk(fn):
    def g(*a, **k):
        key = (fn.__name__, a, tuple(sorted(k.items())))
        if key not in _lager or _lager[key].name not in bpy.data.materials: _lager[key] = fn(*a, **k)
        return _lager[key]
    g.__doc__ = fn.__doc__; g.__name__ = fn.__name__; return g
def leeren(): _lager.clear()
def _schmutz(b, farbe, dreck='#2a2018', menge=.6, weit=.06, boden=.0):
    """Dreck in Vertiefungen und unten am Saum (boden: Höhe in m, bis zu der es schlammig ist)."""
    ao = b.hoehlung(weit); f = b.math('MULTIPLY', b.stufe(ao, .75, .15), menge); r = b.misch(f, farbe, dreck)
    if boden: z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs[2]; w = b.math('ADD', z, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(9), .5), boden * .9)); r = b.misch(b.stufe(w, boden, boden * .15, 0., .75), r, '#3a2c1e')
    return r

@_merk
def knochen(farbe='#cbb993', alt='#6d5534', dreck='#2b1f13', s=1.):
    """Alter Knochen: vergilbt, fleckig, dunkel in den Fugen."""
    b = Bau('knochen'); n = b.rausch(9 * s, 6, .62); g = b.rausch(46 * s, 4, .6); c = b.misch(b.stufe(n, .42, .68), farbe, alt); c = b.misch(b.math('MULTIPLY', b.stufe(g, .5, .72), .45), c, '#4a3820'); ao = b.hoehlung(.045 * s); c = b.misch(b.stufe(ao, .82, .30), c, dreck); return b.fertig(c, .62, relief=b.math('ADD', b.math('MULTIPLY', g, .5), n), relief_staerke=.35, relief_weit=.006)
@_merk
def haut(farbe='#b98a6a', rot='#9a5a45', dunkel='#5d3a2a', fleck=.35, dreck=.45, glanz=.0, poren=1., falten=.12, adern=0.):
    """Haut: Durchblutung, Flecken, Schmutz in den Falten. falten 0..1.5: Runzeln (alt, Goblin, Ork), adern: dunkle Adern (Untote)."""
    b = Bau('haut'); n = b.rausch(7, 5, .6); f = b.rausch(26, 4, .6); p = b.zellen(210 * poren); c = b.misch(b.stufe(n, .45, .72, 0, .55), farbe, rot); c = b.misch(b.math('MULTIPLY', b.stufe(f, .55, .75), fleck), c, dunkel)
    w = b.rausch(1., 5, .62, 1.4, b.n('ShaderNodeMapping', {0: b.ort(), 3: (42, 42, 88)}).outputs[0]); r = b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', w, .5)), .055, .0); c = b.misch(b.math('MULTIPLY', r, .42 * min(1, falten)), c, dunkel)
    if adern: v = b.zellen(16, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: b.ort(), 1: b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 22}).outputs[1], 1: (.09, .09, .09)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]); c = b.misch(b.math('MULTIPLY', b.stufe(v, .022, 0), adern * .45), c, '#3a3a48')
    c = _schmutz(b, c, '#2c1c12', dreck, .05); return b.fertig(c, .60, haut=.12, relief=b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', p, .35), f), b.math('MULTIPLY', r, 1.1 * falten)), relief_staerke=.30, relief_weit=.005, glanz=glanz)
def goblinhaut(farbe='#6b7a3a', rot='#8a6a3a', dunkel='#2f3a1a', **k): return haut(farbe, rot, dunkel, **{'fleck': .65, 'dreck': .6, 'falten': .5, **k})
@_merk
def schuppen(farbe='#4a3a34', hell='#8a6f58', dunkel='#1c1512', skala=38., glanz=.25):
    """Schuppenhaut (Drachen, Echsen)."""
    b = Bau('schuppen'); v = b.zellen(skala, 'DISTANCE_TO_EDGE'); f = b.zellen(skala, 'F1', 1); n = b.rausch(5, 4); c = b.misch(b.stufe(n, .35, .7), farbe, hell); h = b.n('ShaderNodeSeparateColor', {0: f}).outputs[0]; c = b.misch(b.math('MULTIPLY', h, .4), c, dunkel); c = b.misch(b.stufe(v, .09, .0), c, dunkel); c = _schmutz(b, c, '#140e0a', .6, .08); return b.fertig(c, .42, relief=b.stufe(v, 0, .16), relief_staerke=.6, relief_weit=.008, glanz=glanz)
@_merk
def eisen(farbe='#a9adb2', dunkel='#5a5d62', rost=.35, rauh=.38, kratz=1., kante=.8):
    """Geschmiedetes Eisen: Hammerschlag, Kratzer, blanke Kanten, Rost in den Ecken."""
    b = Bau('eisen'); n = b.rausch(5, 5, .6); h = b.zellen(34, 'SMOOTH_F1'); k = b.rausch(60, 3, .7, p=b.n('ShaderNodeMapping', {0: b.ort(), 3: (1, .15, 1)}).outputs[0]); c = b.misch(b.stufe(n, .35, .7), farbe, dunkel); ao = b.hoehlung(.05); r = b.math('MULTIPLY', b.math('MULTIPLY', b.stufe(b.math('ADD', b.math('MULTIPLY', b.math('SUBTRACT', 1., ao), .8), b.math('MULTIPLY', b.rausch(13, 6, .7), .7)), .52, .78), rost), 1.6, klemm=True); c = b.misch(r, c, b.misch(b.rausch(40), '#5a2c14', '#2a160c')); e = b.math('MULTIPLY', b.kante(.007), kante); c = b.misch(e, c, '#c9ccd0'); c = b.misch(b.stufe(ao, .55, .1, 0, .7), c, '#15110e')
    ro = b.math('ADD', b.math('MULTIPLY', r, .4), b.math('ADD', rauh - .1, b.math('MULTIPLY', k, .22 * kratz))); return b.fertig(c, ro, b.math('SUBTRACT', .82, b.math('MULTIPLY', r, .70)), relief=b.math('ADD', b.math('MULTIPLY', h, .5), b.math('MULTIPLY', k, .2)), relief_staerke=.22, relief_weit=.006)
def schwarzstahl(**k): return eisen(**{'farbe': '#3b3d42', 'dunkel': '#17181b', 'rost': .2, 'rauh': .42, **k})
def gold(**k): return eisen(**{'farbe': '#b88a3c', 'dunkel': '#5f401a', 'rost': 0., 'rauh': .34, **k})
def bronze(**k): return eisen(**{'farbe': '#8a6238', 'dunkel': '#3d2a18', 'rost': .15, 'rauh': .42, **k})
@_merk
def kette(farbe='#7d8085', skala=95.):
    """Kettenhemd."""
    b = Bau('kette'); p = b.n('ShaderNodeMapping', {0: b.ort(), 3: (1, 1, 1.25)}).outputs[0]; v = b.zellen(skala, 'F1', 0, p, .25); n = b.rausch(6, 4); c = b.misch(b.stufe(n, .35, .7), farbe, '#3c3d40'); c = b.misch(b.stufe(v, .38, .62), c, '#0c0b0a'); ao = b.hoehlung(.06); c = b.misch(b.stufe(ao, .6, .15, 0, .8), c, '#15110e'); return b.fertig(c, .45, .9, relief=b.stufe(v, .62, .2), relief_staerke=.8, relief_weit=.008)
@_merk
def leder(farbe='#5a3c26', dunkel='#26170d', abrieb='#96704a', rauh=.62, boden=.0):
    """Gegerbtes Leder: rissig, an Kanten hell gescheuert."""
    b = Bau('leder'); n = b.rausch(6, 5, .6); z = b.zellen(95, 'DISTANCE_TO_EDGE'); c = b.misch(b.stufe(n, .35, .7), farbe, dunkel); c = b.misch(b.math('MULTIPLY', b.kante(.008), .7), c, abrieb); c = _schmutz(b, c, '#120c07', .75, .05, boden); return b.fertig(c, b.math('ADD', rauh - .12, b.math('MULTIPLY', n, .25)), relief=b.math('ADD', b.stufe(z, 0, .12), n), relief_staerke=.28, relief_weit=.005)
@_merk
def tuch(farbe='#6a6259', dunkel=None, team=None, faden=640., dreck=.6, boden=.0, muster=None, rauh=.88):
    """Grober Stoff mit Webung, Flecken und schmutzigem Saum. team='haupt'/'dunkel' → neutral grau, wird im Spiel eingefärbt."""
    b = Bau('tuch')
    if team: farbe, dunkel = ('#b9b9b9', '#7e7e7e')
    p = b.ort(); x = b.n('ShaderNodeSeparateXYZ', {0: p}); w1 = b.math('SINE', b.math('MULTIPLY', b.math('ADD', x.outputs[0], x.outputs[1]), faden * 2)); w2 = b.math('SINE', b.math('MULTIPLY', x.outputs[2], faden * 2)); w = b.math('MULTIPLY', b.math('ADD', w1, w2), .25); n = b.rausch(5, 5, .62); f = b.rausch(28, 4, .6); c = b.misch(b.stufe(n, .36, .72), farbe, dunkel or '#3b352f'); c = b.misch(b.math('MULTIPLY', b.stufe(f, .5, .8), .3), c, '#4c4c4c' if team else '#2a241e')
    fa = b.rausch(1., 3, .5, 1.6, b.n('ShaderNodeMapping', {0: p, 3: (17, 17, 3.2)}).outputs[0]); c = b.misch(b.stufe(fa, .52, .30, 0, .55), c, '#3a3a3a' if team else '#120e0b'); c = b.misch(b.stufe(fa, .56, .74, 0, .30), c, '#e6e6e6' if team else '#9a8f80')
    if team:
        ao = b.hoehlung(.07); c = b.misch(b.stufe(ao, .7, .1, 0, .8), c, '#2a2a2a'); z = b.math('ADD', x.outputs[2], b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(8), .5), .5)); c = b.misch(b.stufe(z, .55, .10, 0, .45), c, '#4a4640')
    else: c = _schmutz(b, c, '#1a130d', dreck, .07, boden)
    return b.fertig(c, rauh, relief=b.math('ADD', b.math('MULTIPLY', fa, 9.), b.math('ADD', w, b.math('MULTIPLY', f, 1.2))), relief_staerke=.42, relief_weit=.005, team=team)
@_merk
def teammetall(art='haupt'):
    """Bemaltes Blech in Teamfarbe (Schilde, Helme)."""
    b = Bau('teammetall'); n = b.rausch(6, 6, .65); k = b.rausch(50, 4, .7); ab = b.stufe(b.math('ADD', b.math('MULTIPLY', n, .6), b.math('MULTIPLY', k, .4)), .60, .68); c = b.misch(b.stufe(n, .3, .7), '#b9b9b9', '#8a8a8a'); ao = b.hoehlung(.05); c = b.misch(b.stufe(ao, .65, .1, 0, .75), c, '#303030'); c = b.misch(b.math('MULTIPLY', b.kante(.008), .8), c, '#e2e2e2'); return b.fertig(b.misch(b.math('MULTIPLY', ab, .5), c, '#585858'), .48, .25, relief=k, relief_staerke=.15, relief_weit=.004, team=art)
@_merk
def holz(farbe='#6b4a2e', dunkel='#2e1c10', skala=1., achse=2, alt=.4):
    """Holz mit Maserung entlang einer Achse (0 x, 1 y, 2 z), Risse, verwittert."""
    b = Bau('holz'); s = [26 * skala] * 3; s[achse] = 2.2 * skala; p = b.n('ShaderNodeMapping', {0: b.ort(), 3: tuple(s)}).outputs[0]; n = b.rausch(1., 6, .62, .8, p); g = b.rausch(5, 4); c = b.misch(b.stufe(n, .34, .66), farbe, dunkel); c = b.misch(b.math('MULTIPLY', b.stufe(g, .45, .7), alt), c, '#80766a'); c = b.misch(b.math('MULTIPLY', b.kante(.01), .55), c, '#a58a68'); c = _schmutz(b, c, '#120b06', .7, .06); return b.fertig(c, .78, relief=n, relief_staerke=.5, relief_weit=.008)
@_merk
def fels(farbe='#77726a', dunkel='#38352f', moos=.0, skala=1., riss=.6, moosfarbe='#4b5a26'):
    """Gewachsener oder behauener Stein; moos: Bewuchs auf Flächen, die nach oben zeigen."""
    b = Bau('fels'); n = b.rausch(3.2 * skala, 8, .66); g = b.rausch(17 * skala, 6, .7); v = b.zellen(3.4 * skala, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: b.ort(), 1: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 4 * skala}).outputs[1]}, operation='ADD').outputs[0]); c = b.misch(b.stufe(n, .33, .7), farbe, dunkel); c = b.misch(b.math('MULTIPLY', b.stufe(g, .5, .75), .5), c, '#a39c90'); r = b.math('MULTIPLY', b.stufe(v, .035, .0), riss); c = b.misch(r, c, '#171411'); c = b.misch(b.math('MULTIPLY', b.kante(.012), .5), c, '#b9b2a5'); c = _schmutz(b, c, '#1b1611', .7, .10)
    if moos: z = b.n('ShaderNodeSeparateXYZ', {0: b.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; m = b.stufe(b.math('ADD', z, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(8 * skala, 6, .7), .5), 1.8)), 1.05 - moos, 1.35 - moos); c = b.misch(m, c, b.misch(b.rausch(60 * skala), moosfarbe, '#20280f'))
    return b.fertig(c, .86, relief=b.math('ADD', b.math('MULTIPLY', n, 1.4), b.math('SUBTRACT', b.math('MULTIPLY', g, .5), b.math('MULTIPLY', r, .8))), relief_staerke=.65, relief_weit=.03 / skala)
@_merk
def glut(farbe='#ff6a18', kern='#ffd27a', staerke=6., skala=6.):
    """Glühendes: Lava, Augen, Runen, Feuer. Kommt in die Leuchtmaske."""
    b = Bau('glut'); n = b.rausch(skala, 5, .6, .6); c = b.misch(b.stufe(n, .4, .72), farbe, kern); return b.fertig('#080402', .8, glut=staerke, glutfarbe=c)
@_merk
def lava(kruste='#1d1512', farbe='#ff5a10', skala=5., staerke=9., breit=.10):
    """Erkaltete Kruste mit glühenden Rissen."""
    b = Bau('lava'); p = b.n('ShaderNodeVectorMath', {0: b.ort(), 1: b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': skala * .9}).outputs[1]}, operation='ADD').outputs[0]; v = b.zellen(skala, 'DISTANCE_TO_EDGE', 0, p); n = b.rausch(18, 6, .65); r = b.stufe(v, breit, .0); c = b.misch(b.stufe(n, .35, .7), kruste, '#4a3b34'); c = b.misch(b.math('MULTIPLY', b.kante(.012), .35), c, '#7a675c'); return b.fertig(c, .85, relief=b.math('ADD', b.stufe(v, 0, .2), b.math('MULTIPLY', n, .5)), relief_staerke=.7, relief_weit=.02, glut=b.math('MULTIPLY', b.math('MULTIPLY', r, r), staerke), glutfarbe=b.misch(r, farbe, '#ffb347'))
@_merk
def eis(farbe='#a9c8d6', tief='#35607a', rauh=.18):
    """Trübes Gletschereis."""
    b = Bau('eis'); n = b.rausch(4, 6, .6, .5); v = b.zellen(6, 'DISTANCE_TO_EDGE'); ao = b.hoehlung(.15, True); c = b.misch(b.stufe(n, .35, .7), farbe, tief); c = b.misch(b.stufe(v, .05, 0, 0, .7), c, '#e8f4f8'); c = b.misch(b.math('MULTIPLY', b.kante(.015), .8), c, '#f2fafc'); c = b.misch(b.stufe(ao, .9, .4, 0, .4), c, '#5d8fa8'); return b.fertig(c, b.math('ADD', rauh, b.math('MULTIPLY', n, .3)), relief=b.math('ADD', n, b.math('MULTIPLY', v, .4)), relief_staerke=.5, relief_weit=.02, haut=.25, glanz=.5)
@_merk
def fell(farbe='#4a3a2c', spitze='#8a7458', dunkel='#1a120c', skala=1.):
    """Fell (für Haarnetze und den Untergrund)."""
    b = Bau('fell'); s = b.rausch(4 * skala, 4); f = b.rausch(70 * skala, 2, p=b.n('ShaderNodeMapping', {0: b.ort(), 3: (1, 1, .2)}).outputs[0]); c = b.misch(b.stufe(s, .35, .7), farbe, dunkel); c = b.misch(b.math('MULTIPLY', b.stufe(f, .45, .7), .6), c, spitze); c = _schmutz(b, c, '#0c0805', .8, .07); return b.fertig(c, .8, relief=f, relief_staerke=.5, relief_weit=.01)
@_merk
def haar(farbe='#3a2a1c', hell='#6b5238'):
    b = Bau('haar'); f = b.rausch(60, 3); c = b.misch(b.stufe(f, .35, .7), farbe, hell); c = _schmutz(b, c, '#0a0705', .8, .05); return b.fertig(c, .48, relief=f, relief_staerke=.3, relief_weit=.004)
@_merk
def auge(iris='#3a5a30', weiss='#cfc6b4', glut_=0.):
    """Augapfel: Iris sitzt vorn (-Y)."""
    b = Bau('auge'); g = b.n('ShaderNodeNewGeometry').outputs['Normal']; y = b.math('MULTIPLY', b.n('ShaderNodeSeparateXYZ', {0: g}).outputs[1], -1.); c = b.misch(b.stufe(y, .80, .84), weiss, iris); c = b.misch(b.stufe(y, .93, .95), c, '#050403'); return b.fertig(c, .15, glanz=.6) if not glut_ else b.fertig(c, .3, glut=b.math('MULTIPLY', b.stufe(y, .70, .84), glut_), glutfarbe=iris)
@_merk
def glatt(farbe='#808080', rauh=.5, metall=0., team=None, haut_=0.):
    b = Bau('glatt'); n = b.rausch(12, 4); return b.fertig(b.misch(b.stufe(n, .3, .8, 0, .35), farbe, '#101010'), rauh, metall, team=team, haut=haut_)
@_merk
def geist(farbe='#8fc9c4', staerke=1.2, dicht=.55):
    """Halb durchsichtige Erscheinung: am Rand heller."""
    b = Bau('geist'); f = b.n('ShaderNodeLayerWeight', {'Blend': .35}).outputs['Facing']; n = b.rausch(4, 5, .6, 1.); a = b.math('ADD', b.math('MULTIPLY', f, .7), b.math('MULTIPLY', n, dicht), klemm=True); return b.fertig('#1a2a2a', .6, glut=b.math('MULTIPLY', a, staerke), glutfarbe=farbe, alpha=a)
