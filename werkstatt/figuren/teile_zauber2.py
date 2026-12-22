"""Gemeinsames der Zauberkarten (zweite Hälfte): eigene Stimmungen, Dunst als echter Rauminhalt, Felsblöcke, geworfene Figuren, Lichter."""
from karten import *
from kit.figur import IX
from kit.stoff import Bau, _merk, hexf
import bpy


# ---------------------------------------------------------------- Bühne
def licht(ort, farbe, watt, groesse=.3):
    """Punktlicht der Szene (Glut, Zauberschein)."""
    l = bpy.data.lights.new('zauber', 'POINT')
    l.energy, l.color, l.shadow_soft_size = watt, hexf(farbe)[:3], groesse
    o = bpy.data.objects.new('zauber', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = ort


def gehoben(z, gruppe, extra, mitte, lichter=(), fuell=1., **rest):
    """Hebt die ganze Szene um z über den Boden der Werkstatt, damit ein eigener Boden mit Klüften und Schlünden darunter Platz hat.
    lichter: [(ort, farbe, watt, groesse)]. Das Fülllicht der Werkstatt bliebe unter der Erde, darum hier ein eigenes."""
    for ort, *l in list(lichter) + [((1.1, -3.4, 1.1), '#ffd9b0', 60 * fuell, 1.1)]:
        licht((ort[0], ort[1], ort[2] + z), *l)
    hoch = [(g[0], g[1], (g[2][0], g[2][1], (g[2][2] if len(g[2]) > 2 else 0) + z), *g[3:]) for g in gruppe]
    return dict(gruppe=hoch, extra=[(n.verschoben(0, 0, z), st) for n, st in extra], mitte=mitte + z, fuell=0., **rest)


def _entwickelt(h):
    """Linearer Farbwert, der nach der Entwicklung in ausgabe.karte ungefähr wie der Farbton h aussieht."""
    t = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    t = np.clip((t - .42) / 1.28 + .42, .002, .95)
    l = np.where(t > .04045, ((t + .055) / 1.055) ** 2.4, t / 12.92)
    return (*(l / (1 - .55 * l) / 1.05), 1.)


@_merk
def himmelsstoff(oben, unten, mitte, wolken, saat):
    b = Bau('himmel')
    p = b.n('ShaderNodeTexCoord').outputs['Window']
    y = b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[1]
    f = lambda skala, s_: b.n('ShaderNodeTexNoise', {'Vector': b.n('ShaderNodeMapping', {0: p, 1: (s_, s_, 0), 3: (1., 1.7, 1.)}).outputs[0], 'Scale': skala, 'Detail': 5., 'Roughness': .6, 'Distortion': .8}).outputs[0]
    c = b.misch(b.stufe(y, 1.02, .30), _entwickelt(oben), _entwickelt(unten))
    d = b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeVectorMath', {0: p, 1: (*mitte, 0.)}, operation='SUBTRACT').outputs[0], 1: (1.25, 1., 0.)}, operation='MULTIPLY').outputs[0]
    schein = b.stufe(b.n('ShaderNodeVectorMath', {0: d}, operation='LENGTH').outputs['Value'], .62, .0)
    c = b.misch(b.math('MULTIPLY', schein, .75), c, _entwickelt(unten))
    hell = b.math('ADD', 1. - wolken, b.math('MULTIPLY', b.stufe(b.math('ADD', b.math('MULTIPLY', f(2.6, saat), .65), b.math('MULTIPLY', f(7., saat + 4.), .35)), .34, .66), 1.6 * wolken))
    e = b.n('ShaderNodeEmission', {0: c, 1: hell})
    m = b.n('ShaderNodeMixShader', {0: b.n('ShaderNodeLightPath').outputs['Is Camera Ray'], 1: b.n('ShaderNodeBsdfTransparent'), 2: e})
    b.t.links.new(m.outputs[0], b.aus.inputs[0])
    return b.m


def himmel(stimmung, mitte=(.5, .55), wolken=.5, saat=0):
    """Gemalter Himmel als Wand hinter der Szene, nur für die Kamera sichtbar. Nötig, sobald Dunst im Bild ist: über leerem Grund
    bekäme er dunkle Säume. mitte: hellste Stelle im Bild (0..1, y von unten)."""
    oben, unten = O.STIMMUNG[stimmung][:2]
    return gitter(np.array([[(x, 17., z) for z in (-14., 40.)] for x in (-45., 45.)])), himmelsstoff(oben, unten, tuple(mitte), wolken, saat)


# ---------------------------------------------------------------- Dunst
@_merk
def dunststoff(ballen, lo, mass, farbe, dichte, skala, zerfall, weich, saat, glut, glutfarbe, streckung, drall):
    b = Bau('dunst')
    p = b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeTexCoord').outputs['Generated'], 1: mass, 2: lo}, operation='MULTIPLY_ADD').outputs[0]
    q = p
    if drall:
        x, y, k = drall
        q = b.n('ShaderNodeVectorRotate', {'Vector': p, 'Center': (x, y, 0), 'Axis': (0, 0, 1), 'Angle': b.math('MULTIPLY', b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2], k)}).outputs[0]
    q = b.n('ShaderNodeMapping', {0: q, 1: (saat * 3.7, saat * 1.9, saat * 5.3), 3: streckung}).outputs[0]
    n = b.n('ShaderNodeTexNoise', {'Vector': q, 'Scale': skala, 'Detail': 5., 'Roughness': .62, 'Distortion': .5}).outputs[0]
    nah = None
    for x, y, z, r in ballen:
        d = b.n('ShaderNodeVectorMath', {0: p, 1: (x, y, z)}, operation='DISTANCE').outputs['Value']
        d = b.math('DIVIDE', d, r)
        nah = d if nah is None else b.math('SMOOTH_MIN', nah, d, .25)
    voll = b.math('ADD', b.math('SUBTRACT', 1., nah), b.math('MULTIPLY', b.math('SUBTRACT', n, .5), zerfall * 4))
    dicht = b.stufe(voll, 0., weich, 0., dichte)
    e = {'Color': farbe, 'Density': dicht, 'Anisotropy': .25}
    if glut:
        e['Emission Color'] = glutfarbe
        e['Emission Strength'] = b.math('MULTIPLY', dicht, glut)
    k = b.n('ShaderNodeVolumePrincipled', e)
    b.t.links.new(k.outputs[0], b.aus.inputs[1])
    return b.m


def dunst(ballen, farbe='#8d8170', dichte=5., skala=1.6, zerfall=.5, weich=.5, saat=0, glut=0., glutfarbe='#ff8030', streckung=(1., 1., 1.), drall=None):
    """Staub, Rauch, Schneestaub als echter Rauminhalt aus Ballen (x, y, z, Halbmesser), vom Rauschen zerrissen. → (Netz, Stoff)
    drall: (x, y, k) windet das Rauschen um eine lotrechte Achse (k Bogenmaß je Meter Höhe)."""
    b = tuple(tuple(float(x) for x in q) for q in ballen)
    a = np.array(b)
    r = a[:, 3:] * (1 + zerfall)
    lo, hi = (a[:, :3] - r).min(0), (a[:, :3] + r).max(0)
    return kasten(*(hi - lo)).verschoben(*((lo + hi) / 2)), dunststoff(b, tuple(map(float, lo)), tuple(map(float, hi - lo)), farbe, dichte, skala, zerfall, weich, saat, glut, glutfarbe, streckung, drall)


def spur(a, b, ra, rb, n=6, wild=.15, saat=0):
    """Ballen entlang einer Bahn von a nach b."""
    rg = np.random.default_rng(saat)
    t = np.linspace(0, 1, n)[:, None]
    p = np.array(a, float) * (1 - t) + np.array(b, float) * t
    r = ra * (1 - t[:, 0]) + rb * t[:, 0]
    return [(*(q + rg.normal(size=3) * k * wild), k) for q, k in zip(p, r)]


def saum(mitte, r, k, n=9, von=0., bis=360., hoch=.1, saat=0):
    """Ballen im Kreis um mitte (Staubkranz eines Einschlags)."""
    rg = np.random.default_rng(saat)
    w = np.radians(np.linspace(von, bis, n, endpoint=bis - von < 360))
    return [(mitte[0] + np.cos(a) * r, mitte[1] + np.sin(a) * r, hoch + rg.uniform(-.2, .3) * k, k * rg.uniform(.75, 1.2)) for a in w]


@_merk
def schleier(farbe='#b0a684', deckung=.55, skala=3.):
    """Dünne, halb durchsichtige Staubschlieren."""
    b = Bau('schleier')
    n = b.rausch(skala, 4)
    f = b.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']
    a = b.math('MULTIPLY', b.stufe(f, .95, .25), b.stufe(n, .35, .62, 0, deckung))
    return b.fertig(farbe, .95, alpha=a)


# ---------------------------------------------------------------- Fels
def block(r=1., saat=0, n=70, schnitte=26, tiefe=(.60, .95), rauh=.03, schichten=.0):
    """Gebrochener Felsblock mit großen ebenen Bruchflächen. r: Zahl oder drei Halbmesser; schichten: Stufen quer zur Höhe."""
    k = kugel(1, n, n // 2 + 2)
    rg = np.random.default_rng(saat)
    v = k.v.copy()
    for _ in range(schnitte):
        d = norm(rg.normal(size=3))
        v -= np.maximum(v @ d - rg.uniform(*tiefe), 0)[:, None] * d
    if schichten:
        lage = v @ norm(np.array([.18, .1, 1.])) * 5.5 + fraktal(v, 1.4, 2, saat) * .6
        stufe = np.abs(lage - np.round(lage)) * 2
        v *= 1 - schichten * (1 - glattstufe(.0, .55, stufe))[:, None]
    k.v = v * np.broadcast_to(np.asarray(r, float), 3)
    return k.genarbt(rauh * np.mean(r), 2.6 / np.mean(r), saat, 4)


def richte(netz, ort, nach):
    """Teil, das von z = 0 nach oben gebaut ist, an einen Ort setzen und in eine Richtung drehen."""
    return netz.matrix(ausrichten((0, 0, 1), np.asarray(nach, float)), ort)


def huegel(stoff, saat=0, r=8., n=130, unruhe=1., mulde=None):
    """Eigener Boden als Höhenfeld um den Ursprung. mulde: fn(x, y) → zusätzliche Höhe."""
    u = np.linspace(-r, r, n)
    X, Y = np.meshgrid(u, u, indexing='ij')
    p = np.stack([X, Y, X * 0], -1).reshape(-1, 3)
    z = (fraktal(p, .4, 3, saat) * .22 + fraktal(p, 1.7, 5, saat + 3) * .10) * unruhe
    if mulde:
        z = z + mulde(p[:, 0], p[:, 1])
    p[:, 2] = z
    return gitter(p.reshape(n, n, 3)), stoff


def flugsteine(mitte, n, weit, gross, saat=0, richtung=(0, 0, .5), leer=0.):
    """Brocken, die von mitte wegfliegen: nah beieinander große, außen kleine. leer: innerer Halbmesser ohne Steine."""
    rg = np.random.default_rng(saat)
    l = []
    for i in range(n):
        d = norm(rg.normal(size=3) + richtung)
        t = leer + (weit - leer) * rg.uniform(0, 1) ** .7
        k = rg.uniform(*gross) * (1.25 - .7 * t / weit)
        l.append(stein((k, k * rg.uniform(.6, 1.), k * rg.uniform(.5, .9)), int(rg.integers(999)), .5, 9 if k < .05 else 14).gedreht(norm(rg.normal(size=3)), rg.uniform(0, 360)).verschoben(*(np.array(mitte) + d * t)))
    return summe(l)


# ---------------------------------------------------------------- Figuren
def leere_haende(fig, seiten='LR'):
    """Nimmt der Figur alles ab, was starr an der Hand hängt (Waffe, Schild)."""
    fest = [IX['hand.' + q] for q in seiten]
    fig.teile = [t for t in fig.teile if t.netz.w is None or t.netz.w[:, fest].max(1).min() < .999]
    return fig


def gekippt(h, achse, grad, hoch=0.):
    """Ganze Figur um die Hüfte kippen und vom Boden lösen."""
    h.setz('huefte')
    h.dreh('huefte', achse, grad)
    h.boden = False
    return h.wurzel(0, 0, hoch)


def geschleudert(e, grad=-60, dreh=20, arme=(150, 120), beine=(70, 20), kopf=-20, waffe=False):
    """Von der Wucht weggerissen: Rücken durchgebogen, Arme und Beine hinterher."""
    h = Haltung(e.anims['idle'][1](0)).rumpf(-24, dreh=dreh).kopf(kopf, neig=12)
    for q, v in zip('RL', arme):
        if not (waffe and q == 'R'):
            h.frei(q)
            h.arm(q, vor=v, seit=48, beuge=28).faust(q, .35, .2)
    for q, v in zip('RL', beine):
        h.bein(q, vor=v, knie=38 + v * .5, seit=16, fuss=-25)
    return gekippt(h, 'x', grad)


def geduckt(e, arm='L', dreh=-20):
    """In die Knie gegangen, einen Arm schützend über dem Kopf."""
    h = Haltung(e.anims['idle'][1](0)).rumpf(26, dreh=dreh, neig=-8).kopf(-34, dreh=-dreh * .5, neig=-8)
    h.bein('L', vor=62, knie=88, seit=20).bein('R', vor=-6, knie=72, seit=16)
    return h.greif(arm, (-.05, -.55, .62), (-.9, -.1, .4), pol=(1, -.2, .2))


# ---------------------------------------------------------------- Eigene Stimmungen (Himmel oben, Dunst, Boden, Hauptlicht, Gegenlicht)
O.STIMMUNG.update({
    'fels': ('#22303e', '#a9b2b6', '#33302c', ('#ffe6c4', 5.2), ('#dce8f4', 9.)),
    'orkan': ('#1c2c38', '#b9a45c', '#2a2a20', ('#ffeccc', 4.6), ('#ffe09a', 9.)),
    'spiegel': ('#5a5468', '#c4b8c6', '#4a4450', ('#ffe8d0', 4.2), ('#d8c8f0', 8.)),
    'beben': ('#38271f', '#a8835f', '#2c1c13', ('#ffe2c0', 4.8), ('#ffc698', 7.)),
    'glocke': ('#0e1615', '#4c665e', '#1e2420', ('#ffce90', 4.6), ('#8fd0ba', 7.)),
    'reif': ('#0f2036', '#4f7fa6', '#5a6a74', ('#eef2ff', 3.7), ('#8cc8ff', 8.)),
    'schlund': ('#08070f', '#2a2446', '#100d18', ('#f0e8f0', 5.2), ('#9488e8', 6.)),
})


# ---------------------------------------------------------------- Weitere Stoffe und Formen
@_merk
def erscheinung(farbe='#d8d0e8', dunkel='#5a5078', deckung=.8, richtung=(1., 0., 0.), von=-.4, bis=.4, saat=0, rand=.5, schein=.06):
    """Trugbild: heller, nebliger Körper mit leuchtendem Umriss, der sich in einer Richtung (Weltachsen) in Fetzen auflöst.
    von/bis: Lage längs der Richtung, bei der er ganz verschwunden bzw. ganz da ist."""
    b = Bau('erscheinung')
    ort = b.n('ShaderNodeNewGeometry').outputs['Position']
    lage = b.n('ShaderNodeVectorMath', {0: ort, 1: richtung}, operation='DOT_PRODUCT').outputs['Value']
    q = b.n('ShaderNodeMapping', {0: ort, 1: (saat, saat * 2., 0), 3: (1.2, 1.2, 4.)}).outputs[0]
    n = b.rausch(2.4, 5, .62, .6, q)
    da = b.stufe(b.math('ADD', lage, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), (bis - von) * 1.6)), von, bis)
    f = b.n('ShaderNodeLayerWeight', {'Blend': .42}).outputs['Facing']
    kante = b.math('POWER', f, 2.2)
    c = b.misch(b.stufe(b.rausch(5, 4), .35, .7), farbe, dunkel)
    alpha = b.math('MULTIPLY', da, b.math('ADD', deckung, b.math('MULTIPLY', kante, 1 - deckung)))
    b.fertig(c, .7, glut=b.math('ADD', b.math('MULTIPLY', kante, rand), schein), glutfarbe=farbe, alpha=alpha)
    next(k for k in b.t.nodes if k.type == 'OUTPUT_AOV').inputs[0].default_value = (0., 0., 0., 1.)      # kein Lichthof: die Zeichnung bleibt stehen
    return b.m


def trug(fig, stoff):
    """Alle Teile einer Figur in einen einzigen Stoff tauchen (verdeckte Haut entfällt)."""
    for t in fig.teile:
        t.stoff = stoff
    return fig


@_merk
def abgrundfels(hell='#a39a94', dunkel='#5e5862', tief='#0b0912', oben=0., unten=-1., skala=1.):
    """Fahler Stein, der nach unten ins Schwarze läuft. oben/unten: Höhen in der fertigen Szene, zwischen denen er dunkel wird."""
    b = Bau('fels')
    n, f = b.rausch(1.1 * skala, 4, .5), b.rausch(9. * skala, 4, .6)
    c = b.misch(b.stufe(n, .36, .66), hell, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(b.hoehlung(.18), .8, .2), .7), c, tief)
    z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs[2]
    c = b.misch(b.stufe(b.math('ADD', z, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .5)), oben, unten), c, tief)
    return b.fertig(c, .9, relief=b.math('ADD', n, b.math('MULTIPLY', f, .25)), relief_staerke=.3, relief_weit=.02)


@_merk
def gletscher(farbe='#a9cfe4', tief='#2f6890', reif='#e6f3fa', rauh=.3):
    """Dichtes, schlieriges Gletschereis: wenige lange Risse, Reif auf Kanten und oben liegenden Flächen."""
    b = Bau('eis')
    ort = b.ort()
    n = b.rausch(1.8, 5, .6, .9)
    schlieren = b.rausch(1., 5, .65, 1.2, b.n('ShaderNodeMapping', {0: ort, 2: (.5, .7, 0.), 3: (3., 3., 11.)}).outputs[0])
    c = b.misch(b.stufe(n, .36, .66), farbe, tief)
    c = b.misch(b.stufe(schlieren, .50, .68, 0, .55), c, reif)
    verzerrt = b.n('ShaderNodeVectorMath', {0: ort, 1: b.n('ShaderNodeTexNoise', {'Vector': ort, 'Scale': 1.6}).outputs[1]}, operation='ADD').outputs[0]
    risse = b.stufe(b.zellen(1.3, 'DISTANCE_TO_EDGE', 0, verzerrt), .022, .004)
    c = b.misch(risse, c, '#16384e')
    oben_ = b.n('ShaderNodeSeparateXYZ', {0: b.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    c = b.misch(b.stufe(b.math('ADD', oben_, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(7, 5), .5), 1.2)), .45, .95, 0, .8), c, reif)
    c = b.misch(b.math('MULTIPLY', b.kante(.02), .8), c, '#f2fafd')
    return b.fertig(c, rauh, relief=b.math('SUBTRACT', b.math('ADD', n, b.math('MULTIPLY', schlieren, .4)), risse), relief_staerke=.45, relief_weit=.02, haut=.2, glanz=.4)


def kristall(h, r, saat=0, ecken=6):
    """Eisnadel: unregelmäßiges Prisma mit schräg gebrochener Spitze, steht auf z = 0."""
    rg = np.random.default_rng(saat)
    a = np.linspace(0, TAU, ecken, endpoint=False) + rg.uniform(-.25, .25, ecken)
    k = rg.uniform(.75, 1.15, ecken) * r
    P = []
    for z, w in ((-.15, .85), (0, .9), (.55, 1.), (.74, .82)):
        P.append(np.stack([np.cos(a) * k * w, np.sin(a) * k * w, np.full(ecken, z * h) + (rg.uniform(-.06, .06, ecken) * h if z > .3 else 0)], 1))
    s = np.array([rg.uniform(-.3, .3) * r, rg.uniform(-.3, .3) * r, h])
    P.append(np.repeat(s[None], ecken, 0) + np.stack([np.cos(a), np.sin(a), a * 0], 1) * r * .04)
    return gitter(np.stack(P, 1), True, False, True)


def schollenfeld(kontur, lo, hi, schritt=.045, gross=.55, saat=0, kippen=.16, heben=.10, spalt=.045, tief=2.6, fuge=1.):
    """Aufgebrochener Boden als Höhenfeld: Erdschollen mit Klüften dazwischen.
    kontur(x, y) → (Abstand zum Loch in Metern, < 0 im Loch; Unruhe 0..1). Schollen kippen, wo Unruhe ist; fuge: Tiefe der Klüfte zwischen ihnen."""
    from scipy.spatial import cKDTree
    rg = np.random.default_rng(saat)
    nx, ny = (int((hi[i] - lo[i]) / schritt) + 1 for i in (0, 1))
    X, Y = np.meshgrid(np.linspace(lo[0], hi[0], nx), np.linspace(lo[1], hi[1], ny), indexing='ij')
    p = np.stack([X.ravel(), Y.ravel()], 1)
    p3 = np.c_[p, np.zeros(len(p))]
    keime = np.stack(np.meshgrid(np.arange(lo[0], hi[0], gross), np.arange(lo[1], hi[1], gross), indexing='ij'), -1).reshape(-1, 2)
    keime = keime + rg.uniform(-.42, .42, keime.shape) * gross
    wackel = np.stack([fraktal(p3, 2.6, 3, saat), fraktal(p3, 2.6, 3, saat + 5)], 1) * .09
    d, i = cKDTree(keime).query(p + wackel, k=2)
    i, naht = i[:, 0], d[:, 1] - d[:, 0]
    _, ku = kontur(*keime.T)
    neig = rg.normal(size=keime.shape) * kippen * ku[:, None]
    hub = rg.uniform(-.7, 1., len(keime)) * heben * ku
    ab, u = kontur(p[:, 0] + wackel[:, 0], p[:, 1] + wackel[:, 1])
    z = hub[i] + ((p - keime[i]) * neig[i]).sum(1) + fraktal(p3, 1.1, 4, saat + 9) * .05
    z -= (1 - glattstufe(0, spalt, naht)) * (.05 + .30 * u) * fuge
    z -= glattstufe(.02, -.16, ab) * tief * (.75 + .25 * fraktal(p3, 3., 3, saat + 3))
    return gitter(np.c_[p, z].reshape(nx, ny, 3))
