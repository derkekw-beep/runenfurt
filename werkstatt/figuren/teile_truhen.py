"""Gemeinsames der Truhenbilder (../truhen.py): Werkstoffe, Bretter, Beschläge, Schlösser und alles, was in einer Truhe liegt.
Maß: eine gewöhnliche Truhe ist etwa 1 breit, steht auf z = 0 und zeigt ihre Schauseite nach -Y. Teile sind Paare (Netz, Stoff)."""
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter
from kit.netz import *
from kit.bauwerk import summe
from kit import stoff as S


# ---------------------------------------------------------------- Werkstoffe
def _achsen(b, p):
    """x, y, z eines Vektors als einzelne Ausgänge."""
    return b.n('ShaderNodeSeparateXYZ', {0: p}).outputs


def _vektor(b, op, a, c):
    return b.n('ShaderNodeVectorMath', {0: a, 1: c}, operation=op).outputs[0]


def _abrieb(b, r, skala, von=.42, bis=.62):
    """Abgegriffene Kanten, von Rauschen unterbrochen – nie eine gleichmäßige helle Linie."""
    return b.math('MULTIPLY', b.kante(r), b.stufe(b.rausch(skala, 5, .7), von, bis))


@S._merk
def eiche(farbe='#6f4d30', dunkel='#2b1a0e', grau=.25, achse=0, ringe=34., mitte=None, abrieb='#a98960', dreck=.85, schlamm=.10, glanz=0., borke=None):
    """Altes Holz als räumliche Maserung: Jahresringe um die Faserachse, Fasern, Trockenrisse, Flecken, Dreck.
    Jedes Brett (Insel des Netzes) bekommt einen eigenen Ausschnitt und Ton. mitte: Lage des Marks für ganze Stämme;
    borke = (y, z, Radius): außerhalb davon sitzen noch Rindenreste (nur Faser in x)."""
    b = S.Bau('eiche')
    wurf = b.n('ShaderNodeTexWhiteNoise', {'W': b.n('ShaderNodeNewGeometry').outputs['Random Per Island']}, noise_dimensions='1D')
    if mitte is None:
        versatz = _vektor(b, 'MULTIPLY', _vektor(b, 'SUBTRACT', wurf.outputs['Color'], (.5, .5, .5)), (1.1, 1.1, 1.1))
        p = _vektor(b, 'ADD', b.ort(), versatz)
    else:
        p = _vektor(b, 'SUBTRACT', b.ort(), mitte)
    beule = b.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 2.6, 'Detail': 3.}).outputs['Color']
    q = _vektor(b, 'ADD', p, _vektor(b, 'MULTIPLY', _vektor(b, 'SUBTRACT', beule, (.5, .5, .5)), (.10, .10, .10)))
    xyz = _achsen(b, q)
    u, v = [xyz[i] for i in range(3) if i != achse]
    radius = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', u, u), b.math('MULTIPLY', v, v)))
    ring = b.math('FRACT', b.math('MULTIPLY', radius, ringe))
    spaet = b.math('MULTIPLY', b.stufe(ring, .30, .88), b.stufe(ring, 1., .92))
    streck = [130.] * 3
    streck[achse] = 5.
    faser = b.rausch(1., 5, .62, 0., b.n('ShaderNodeMapping', {0: p, 3: tuple(streck)}).outputs[0])
    streck = [26.] * 3
    streck[achse] = 1.5
    spalt = b.rausch(1., 2, .5, .4, b.n('ShaderNodeMapping', {0: p, 3: tuple(streck)}).outputs[0])
    riss = b.math('MULTIPLY', b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', spalt, .5)), .022, .004), b.stufe(b.rausch(3.3, 3), .50, .60))
    if mitte is not None:   # Trockenrisse, die vom Mark nach außen laufen
        kluft = b.rausch(1., 2, .5, 0., b.n('ShaderNodeCombineXYZ', {0: b.math('MULTIPLY', b.math('ARCTAN2', u, v), 3.1), 1: b.math('MULTIPLY', xyz[achse], .9)}).outputs[0])
        spalt_ = b.math('MULTIPLY', b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', kluft, .5)), .030, .010), b.stufe(radius, .06, .20))
        riss = b.math('MAXIMUM', riss, spalt_)
    c = b.misch(b.math('MULTIPLY', spaet, .62), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(faser, .44, .72), .50), c, dunkel)
    c = b.misch(b.math('MULTIPLY', wurf.outputs['Value'], .42), c, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(b.rausch(4.2, 5, .65), .34, .66, .35, 1.), grau), c, '#8b8173')
    c = b.misch(b.stufe(b.rausch(3.1, 6, .7), .54, .74, 0., .60), c, '#170e08')
    c = b.misch(b.math('MULTIPLY', _abrieb(b, .014, 13.), .80), c, abrieb)
    c = b.misch(riss, c, '#080503')
    hoehe = b.math('SUBTRACT', b.math('ADD', faser, b.math('MULTIPLY', spaet, .55)), b.math('MULTIPLY', riss, 2.2))
    if borke:
        ax = _achsen(b, _vektor(b, 'SUBTRACT', b.ort(), (0, borke[0], borke[1])))
        weit = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', ax[1], ax[1]), b.math('MULTIPLY', ax[2], ax[2])))
        rinde = b.math('MULTIPLY', b.stufe(weit, borke[2] - .012, borke[2] - .004), b.stufe(b.rausch(2.7, 7, .66), .49, .53))
        grat = b.stufe(b.zellen(1., 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeMapping', {0: q, 3: (7., 21., 21.)}).outputs[0]), .0, .22)
        c = b.misch(rinde, c, b.misch(grat, '#120d09', b.misch(b.rausch(30, 5), '#3a2d22', '#6e6353')))
        hoehe = b.math('ADD', hoehe, b.math('MULTIPLY', rinde, b.math('ADD', .8, b.math('MULTIPLY', grat, 2.6))))
    c = S._schmutz(b, c, '#0e0805', dreck, .07, schlamm)
    return b.fertig(c, b.math('SUBTRACT', .84, b.math('MULTIPLY', spaet, .12)), relief=hoehe, relief_staerke=.55, relief_weit=.007, glanz=glanz or None)


@S._merk
def schmiede(farbe='#66686b', dunkel='#2b2c2f', rost=.6, blank='#b4b5b4', rauh=.50, kante=.85):
    """Geschmiedetes, lange gebrauchtes Eisen: Zunder, Hammerschlag, Rostnester in Winkeln, blanke Stoßkanten."""
    b = S.Bau('schmiede')
    hammer = b.zellen(30, 'SMOOTH_F1')
    fein = b.rausch(75, 3, .7)
    ao = b.hoehlung(.05)
    c = b.misch(b.stufe(b.rausch(9, 7, .72), .34, .66), farbe, dunkel)
    nest = b.math('ADD', b.math('MULTIPLY', b.rausch(8.5, 9, .74), .85), b.math('MULTIPLY', b.math('SUBTRACT', 1., ao), .55))
    r = b.math('MULTIPLY', b.stufe(nest, .41, .57), rost, klemm=True)
    rostton = b.misch(b.stufe(b.rausch(33, 5, .7), .38, .64), '#7d4321', '#2c160c')
    c = b.misch(r, c, rostton)
    c = b.misch(b.math('MULTIPLY', _abrieb(b, .009, 17.), kante), c, blank)
    c = b.misch(b.stufe(ao, .60, .12, 0, .85), c, '#0c0805')
    rauheit = b.math('ADD', b.math('MULTIPLY', r, .38), b.math('ADD', rauh - .1, b.math('MULTIPLY', fein, .22)))
    hoehe = b.math('ADD', b.math('MULTIPLY', hammer, 1.3), b.math('MULTIPLY', b.math('MULTIPLY', fein, r), 1.1))
    return b.fertig(c, rauheit, b.math('SUBTRACT', .62, b.math('MULTIPLY', r, .60), klemm=True), relief=hoehe, relief_staerke=.38, relief_weit=.008)


@S._merk
def bezug(farbe='#434632', dunkel='#1d1e14', roh='#7b6142'):
    """Lederhaut über Holz: gefärbt, rissig, an Rundungen und Kanten bis aufs rohe Leder durchgescheuert."""
    b = S.Bau('bezug')
    n = b.rausch(5, 6, .66)
    narben = b.zellen(85, 'DISTANCE_TO_EDGE')
    ader = b.zellen(9, 'DISTANCE_TO_EDGE', 0, _vektor(b, 'ADD', b.ort(), b.n('ShaderNodeTexNoise', {'Vector': b.ort(), 'Scale': 12.}).outputs['Color']))
    riss = b.math('MULTIPLY', b.stufe(ader, .020, .0), b.stufe(b.rausch(4.5, 4), .46, .60))
    scheuer = b.math('ADD', b.stufe(b.rausch(7, 8, .75), .57, .68, 0., .75), _abrieb(b, .020, 12., .36, .58), klemm=True)
    c = b.misch(b.stufe(n, .34, .68), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', scheuer, .75), c, roh)
    c = b.misch(b.math('MULTIPLY', riss, .85), c, '#0d0a06')
    c = S._schmutz(b, c, '#100b06', .85, .06, .12)
    hoehe = b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', b.stufe(narben, 0, .12), .5), n), b.math('MULTIPLY', riss, 1.6))
    return b.fertig(c, b.math('ADD', .52, b.math('MULTIPLY', scheuer, .25)), relief=hoehe, relief_staerke=.40, relief_weit=.008)


@S._merk
def altgold(farbe='#b0803a', dunkel='#4a2f12', rauh=.36, dreck=1., insel=0., relief=None, relief_staerke=.3):
    """Goldblech oder Messing mit Alter: nachgedunkelt in den Tiefen, an den Kanten blank. insel: Tonstreuung je Stück (Münzen)."""
    b = S.Bau('altgold')
    n = b.rausch(8, 6, .66)
    fein = b.rausch(60, 3, .7)
    c = b.misch(b.stufe(n, .36, .70), farbe, dunkel)
    if insel:
        wurf = b.n('ShaderNodeTexWhiteNoise', {'W': b.n('ShaderNodeNewGeometry').outputs['Random Per Island']}, noise_dimensions='1D').outputs['Value']
        c = b.misch(b.math('MULTIPLY', b.stufe(wurf, .35, 1.), insel), c, dunkel)
        c = b.misch(b.stufe(wurf, .12, .10, 0., .7), c, '#5d5a54')
    c = b.misch(b.math('MULTIPLY', _abrieb(b, .007, 20., .35, .55), .75), c, '#e0bd78')
    c = b.misch(b.stufe(b.hoehlung(.045), .72, .14, 0, .92 * dreck), c, '#120a04')
    hoehe = b.math('ADD', b.math('MULTIPLY', b.zellen(26, 'SMOOTH_F1'), .5), b.math('MULTIPLY', fein, .3))
    if relief is not None:
        hoehe = b.math('ADD', hoehe, b.math('MULTIPLY', _bildwert(b, *relief), 3.))
    return b.fertig(c, b.math('ADD', rauh - .08, b.math('MULTIPLY', n, .30)), .92, relief=hoehe, relief_staerke=relief_staerke, relief_weit=.008)


@S._merk
def leinen(farbe='#7d6d52', dunkel='#3d3122'):
    return S.tuch(farbe, dunkel, dreck=.9)


@S._merk
def siegelwachs(farbe='#7a1a12'):
    b = S.Bau('wachs')
    n = b.rausch(16, 4)
    c = S._schmutz(b, b.misch(b.stufe(n, .35, .7), farbe, '#3a0a07'), '#160302', .8, .03)
    return b.fertig(c, .34, relief=n, relief_staerke=.2, relief_weit=.006, haut=.15, glanz=.25)


@S._merk
def pergament(farbe='#a88f62', dunkel='#5d4526'):
    b = S.Bau('pergament')
    c = b.misch(b.stufe(b.rausch(9, 6, .65), .36, .70), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.kante(.006), .5), c, '#3d2912')
    return b.fertig(S._schmutz(b, c, '#1a0f06', .8, .05), .82, relief=b.rausch(30, 4), relief_staerke=.25, relief_weit=.004)


@S._merk
def edelstein(farbe='#3f0a0e', kern='#93261f'):
    """Mugelig geschliffener Stein: dunkel, mit Glanz und etwas Tiefe."""
    b = S.Bau('edelstein')
    return b.fertig(b.misch(b.n('ShaderNodeLayerWeight', {'Blend': .45}).outputs['Facing'], kern, farbe), .10, glanz=1., haut=.1)


def bild(name, feld):
    """Graubild (0…1, oberste Zeile zuerst) als Blender-Bild; gleicher Name wird wiederverwendet."""
    if name in bpy.data.images:
        return bpy.data.images[name]
    f = np.asarray(feld, np.float32)[::-1]
    im = bpy.data.images.new(name, f.shape[1], f.shape[0], float_buffer=True, is_data=True)
    im.pixels.foreach_set(np.dstack([f, f, f, np.ones_like(f)]).ravel())
    im.update()
    return im


def _bildwert(b, name, von, bis, achsen=(0, 2)):
    """Wert eines mit bild() angelegten Graubilds, über das Rechteck von…bis der beiden Achsen gelegt."""
    xyz = _achsen(b, b.ort())
    uv = [b.n('ShaderNodeMapRange', {0: xyz[a], 1: v, 2: w, 3: 0., 4: 1.}, clamp=False).outputs[0] for a, v, w in zip(achsen, von, bis)]
    k = b.n('ShaderNodeTexImage', {0: b.n('ShaderNodeCombineXYZ', {0: uv[0], 1: uv[1]})}, extension='EXTEND', interpolation='Cubic')
    k.image = bpy.data.images[name]
    return b.n('ShaderNodeSeparateColor', {0: k.outputs['Color']}).outputs[0]


@S._merk
def runenfels(farbe='#34353a', dunkel='#111215', glut='#8a6ad0', staerke=3., gravur=None, skala=1.):
    """Schwarzer, behauener Stein; gravur = (Bildname, von, bis, achsen): eingemeißelte Rillen, in deren Grund es glimmt."""
    b = S.Bau('runenfels')
    n = b.rausch(4.5 * skala, 8, .68)
    g = b.rausch(24 * skala, 6, .7)
    c = b.misch(b.stufe(n, .33, .68), farbe, dunkel)
    c = b.misch(b.math('MULTIPLY', b.stufe(g, .50, .72), .50), c, '#77757a')
    c = b.misch(b.math('MULTIPLY', _abrieb(b, .018, 11., .34, .56), .85), c, '#98948d')
    c = S._schmutz(b, c, '#0b0908', .85, .08, .10)
    hoehe = b.math('ADD', b.math('MULTIPLY', n, 1.2), b.math('MULTIPLY', g, .7))
    if gravur is None:
        return b.fertig(c, .74, relief=hoehe, relief_staerke=.8, relief_weit=.022)
    tief = _bildwert(b, *gravur)
    c = b.misch(b.stufe(tief, .10, .5, 0, .95), c, '#050407')
    schein = b.math('MULTIPLY', b.stufe(tief, .62, 1.), b.stufe(b.rausch(7, 6, .74), .36, .64, .03, 1.))
    return b.fertig(c, .74, relief=b.math('SUBTRACT', hoehe, b.math('MULTIPLY', tief, 2.6)), relief_staerke=.8, relief_weit=.020, glut=b.math('MULTIPLY', schein, staerke), glutfarbe=glut)


@S._merk
def email(grund='#21374f', tief='#0c1624', ornament=None, gold='#b0803a'):
    """Grubenschmelz: Glasfluss in Goldstegen (ornament wie bei runenfels), stellenweise ausgeplatzt."""
    b = S.Bau('email')
    n = b.rausch(11, 5, .6)
    steg = b.stufe(_bildwert(b, *ornament), .35, .60) if ornament else 0.
    platz = b.stufe(b.rausch(15, 7, .72), .60, .63)
    glas = b.misch(platz, b.misch(b.stufe(n, .36, .68), grund, tief), '#3a2a1a')
    metall = b.misch(b.stufe(n, .35, .7), gold, '#5a3a16')
    c = b.misch(b.stufe(b.hoehlung(.04), .7, .15, 0, .85), b.misch(steg, glas, metall), '#0a0604')
    c = S._schmutz(b, c, '#0c0805', .6, .10)
    rauh = b.math('ADD', b.math('ADD', .26, b.math('MULTIPLY', n, .22)), b.math('MULTIPLY', platz, .4))
    return b.fertig(c, rauh, b.math('MULTIPLY', steg, .9), relief=b.math('SUBTRACT', b.math('MULTIPLY', steg, .8), b.math('MULTIPLY', platz, .6)), relief_staerke=.45, relief_weit=.008)


@S._merk
def schnitzwerk(muster, farbe='#6a3f26', dunkel='#22110a'):
    """Holz mit geschnitztem Flachrelief (muster wie bei runenfels): Grund dunkel, Höhen abgegriffen."""
    b = S.Bau('schnitzwerk')
    h = _bildwert(b, *muster)
    faser = b.rausch(1., 5, .62, 0., b.n('ShaderNodeMapping', {0: b.ort(), 3: (5, 120, 120)}).outputs[0])
    c = b.misch(b.stufe(faser, .40, .72, 0, .6), farbe, dunkel)
    c = b.misch(b.stufe(h, .50, .10, 0, .82), c, '#0f0704')
    c = b.misch(b.math('MULTIPLY', b.stufe(h, .72, .98), b.stufe(b.rausch(12, 4), .4, .62, 0, .55)), c, '#a87a4e')
    c = S._schmutz(b, c, '#0c0604', .8, .06)
    return b.fertig(c, .70, relief=b.math('ADD', b.math('MULTIPLY', h, 3.2), b.math('MULTIPLY', faser, .3)), relief_staerke=.75, relief_weit=.014)


# ---------------------------------------------------------------- Zeichnungen für Gravur, Email und Schnitzwerk
RUNEN = [   # Striche im Kästchen 0…1 (x nach rechts, y nach oben)
    [(.3, 0, .3, 1), (.3, 1, .78, .70), (.3, .62, .78, .32)],
    [(.2, 0, .2, 1), (.8, 0, .8, 1), (.2, .66, .8, .34)],
    [(.5, 0, .5, 1), (.5, .62, .12, 1), (.5, .62, .88, 1)],
    [(.25, 0, .25, 1), (.25, 1, .75, .75), (.75, .75, .25, .5), (.25, .5, .78, 0)],
    [(.5, 1, .9, .55), (.9, .55, .5, .1), (.5, .1, .1, .55), (.1, .55, .5, 1), (.32, .30, .12, 0), (.68, .30, .88, 0)],
    [(.5, 0, .5, 1), (.18, .38, .82, .62)],
    [(.5, 0, .5, 1), (.5, 1, .15, .66), (.5, 1, .85, .66)],
    [(.2, 0, .2, 1), (.2, 1, .62, .75), (.62, .75, .2, .5), (.2, .5, .62, .25), (.62, .25, .2, 0)],
    [(.22, 0, .22, 1), (.78, 0, .78, 1), (.22, 1, .78, .5), (.78, 1, .22, .5)],
    [(.7, 1, .28, .66), (.28, .66, .72, .34), (.72, .34, .3, 0)],
]


def runenzeile(b, h, folge, hoch=.56, dichte=640, rand=True, strich=.030, einzug=0.):
    """Tiefenbild einer Tafel b × h mit einer Zeile eingemeißelter Runen (None = Lücke) zwischen zwei Rillen. einzug: freier Rand links und rechts."""
    im = Image.new('L', (int(b * dichte), int(h * dichte)))
    z = ImageDraw.Draw(im)
    breit = max(3, int(strich * h * dichte * 1.6))
    W, H = im.size
    if rand:
        for y in (.10, .90):
            z.line([(0, H * y), (W, H * y)], 255, max(2, breit * 2 // 3))
    zelle = (W - 2 * einzug * dichte) / len(folge)
    gh = hoch * H
    for i, r in enumerate(folge):
        if r is None:
            continue
        x0 = einzug * dichte + (i + .5) * zelle - gh * .31
        for x, y, u, v in RUNEN[r]:
            a, e = (x0 + x * gh * .62, H / 2 + gh * (.5 - y)), (x0 + u * gh * .62, H / 2 + gh * (.5 - v))
            z.line([a, e], 255, breit)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(breit * .30)), float) / 255
    return np.clip(f * 1.25, 0, 1)


def flechtband(b, h, wellen=4, dichte=640, breit=.17, zuege=2):
    """Höhenbild eines Flechtbands: Stränge kreuzen sich abwechselnd darüber und darunter."""
    W, H = int(b * dichte), int(h * dichte)
    x = np.linspace(0, wellen * TAU, W)[None, :]
    y = np.linspace(1, -1, H)[:, None]
    f = np.zeros((H, W))
    for k in range(zuege):
        ph = k * TAU / zuege
        mitte = .62 * np.sin(x + ph)
        steil = np.sqrt(1 + (.62 * np.cos(x + ph) * wellen * TAU / W * H / 2) ** 2)
        d = np.abs(y - mitte) / breit / steil
        hoch = .80 + .20 * np.cos(x * 2 + ph * 2) * (-1) ** k
        strang = np.where(d < 1, hoch * (.72 + .28 * np.cos(d * np.pi)) * (1 - .35 * (d < .16)), 0)
        rand = (d >= 1) & (d < 1.25)
        f = np.where((strang > f) | (rand & (hoch > .85)), strang, f)
    rahmen = np.abs(y) > .90
    return np.clip(np.where(rahmen, .85, f), 0, 1)


def rankenwerk(b, h, n=3, dichte=1100, strich=.009):
    """Linienbild gegenläufiger Blattranken (Stege für Email)."""
    W, H = int(b * dichte), int(h * dichte)
    im = Image.new('L', (W, H))
    z = ImageDraw.Draw(im)
    s = max(2, int(strich * dichte))
    zelle = W / n
    q = min(zelle, H)
    punkt = lambda x, y, r: z.ellipse([x - r, y - r, x + r, y + r], fill=255)
    for reihe in range(max(1, round(H / zelle))):
        cy = (reihe + .5) * H / max(1, round(H / zelle))
        for i in range(n):
            cx, k = (i + .5) * zelle, 1 if (i + reihe) % 2 else -1
            t = np.linspace(0, 1, 50)
            w, r = np.pi / 2 + t * 3.1 * np.pi, (.47 - .38 * t ** .8) * q
            P = [(cx + np.cos(a) * m, cy - k * np.sin(a) * m) for a, m in zip(w, r)]
            z.line(P, 255, s, joint='curve')
            punkt(*P[-1], s * 1.7)
            for j in (12, 22, 32):   # Blättchen außen an der Ranke
                a, m = w[j], r[j] + s * 1.8
                punkt(cx + np.cos(a) * m, cy - k * np.sin(a) * m, s * 1.1)
    return np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(s * .30)), float) / 255 * 1.2, 0, 1)


# ---------------------------------------------------------------- Holz und Blech
class Fest(Netz):
    """Netz, dessen Werkstoffmuster an der Lage beim Anlegen haften bleibt, auch wenn es danach gedreht und verschoben wird."""
    def __init__(s, n, ruhe=None):
        super().__init__(n.v, n.f)
        s.ruhe = n.v.copy() if ruhe is None else ruhe

    def kopie(s):
        return Fest(Netz(s.v.copy(), s.f), s.ruhe)


def nach_aussen(n):
    """Dreht die Flächen eines geschlossenen Netzes so, dass sie nach außen zeigen."""
    voll = 0.
    for t in n.f:
        a = n.v[t[0]]
        for i in range(1, len(t) - 1):
            voll += a @ np.cross(n.v[t[i]], n.v[t[i + 1]])
    return n if voll >= 0 else Netz(n.v, [t[::-1] for t in n.f])


def bohle(l, b, h, fase=.009, saat=0, rauh=.0022, kerben=2, n=16):
    """Brett entlang x (Länge l, Breite b in y, Dicke h in z), Mitte im Ursprung: verzogen, mit gebrochenen und angeschlagenen Kanten."""
    rg = np.random.default_rng(saat)
    c = min(fase, b * .4, h * .4, l * .2)
    quer = np.array([(b / 2, -h / 2 + c), (b / 2, h / 2 - c), (b / 2 - c, h / 2), (0, h / 2), (-b / 2 + c, h / 2), (-b / 2, h / 2 - c), (-b / 2, -h / 2 + c), (-b / 2 + c, -h / 2), (0, -h / 2), (b / 2 - c, -h / 2)])
    x = np.r_[-l / 2, np.linspace(-l / 2 + c, l / 2 - c, n), l / 2]
    P = np.zeros((len(quer), len(x), 3))
    P[..., 0] = x
    P[..., 1:] = quer[:, None]
    P[:, 0, 1:] -= np.sign(quer) * c * .8
    P[:, -1, 1:] -= np.sign(quer) * c * .8
    for _ in range(kerben):   # angeschlagene Stellen an den langen Kanten
        i, j = rg.integers(len(quer)), rg.integers(1, len(x) - 1)
        P[i, j, 1:] *= 1 - rg.uniform(.3, 1.) * fase * 1.6 / max(b, h) * 2
    N = gitter(P, True, False, True)
    N.v[:, 1:] += np.stack([fraktal(N.v, 3.2, 3, saat + k) for k in (1, 2)], 1) * rauh * 1.6
    return N


def wand(l, h, reihen, dicke=.045, saat=0, fuge=.004, fase=.009, n=16):
    """Wand aus liegenden Brettern: Länge l in x, z von 0 bis h, Dicke in y (Mitte 0)."""
    rg = np.random.default_rng(saat)
    teil = rg.uniform(.82, 1.18, reihen)
    grenzen = np.r_[0, np.cumsum(teil / teil.sum() * h)]
    T = []
    for i in range(reihen):
        a, b = grenzen[i], grenzen[i + 1]
        k = bohle(l * rg.uniform(.992, 1.), b - a - fuge, dicke * rg.uniform(.92, 1.06), fase, saat * 31 + i, n=n).gedreht('x', 90)
        T.append(k.gedreht('y', rg.normal() * .25).verschoben(0, rg.normal() * .002, (a + b) / 2))
    return summe(T)


def _verteilt(weg, schritt):
    """Linienzug in kurze Stücke teilen, Ecken bleiben erhalten."""
    P = np.asarray(weg, float)
    L = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / schritt)))
        L += [a + (b - a) * (i + 1) / k for i in range(k)]
    return np.array(L)


def band(weg, b, d=.012, quer=(1, 0, 0), mitte=(0, 0, .3), saat=0, spitz=(0, 0), schritt=.035, rauh=.06):
    """Geschmiedetes Flacheisen: liegt mit der Unterseite auf dem Linienzug, Breite b in Richtung quer, Dicke d nach außen (weg von mitte).
    spitz: Länge der auslaufenden Spitze am Anfang und Ende."""
    P = _verteilt(weg, schritt)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = norm(np.asarray(quer, float))
    N = norm(np.cross(norm(np.diff(P, axis=0)), q))
    if ((P[:-1] + P[1:]) / 2 - np.asarray(mitte, float)).ravel() @ N.ravel() < 0:
        N = -N
    a, e = np.vstack([N[:1], N]), np.vstack([N, N[-1:]])
    N = (a + e) / np.maximum(1 + (a * e).sum(1), .35)[:, None]   # auf Gehrung um Ecken
    w = b / 2 * (1 + rauh * fraktal(P, 11., 3, saat))
    for lang, ab in ((spitz[0], s), (spitz[1], s[-1] - s)):
        if lang:
            t = np.clip(ab / lang, 0, 1)
            w = w * np.interp(t, [0, .5, .62, .8, 1], [.06, 1.35, 1.30, .72, 1])
    dd = d * (1 + .25 * fraktal(P, 7., 2, saat + 3))
    f = d * .45
    R = [np.stack([P + q * (u * (w - r))[:, None] + N * (k * dd - g)[:, None] for u, r, k, g in ((-1, 0, 0, .004), (1, 0, 0, .004), (1, 0, 1, f), (1, f, 1, 0), (-1, f, 1, 0), (-1, 0, 1, f))])]
    return nach_aussen(gitter(R[0], True, False, True))


def platte(umr, d, ort, richtung=(0, -1, 0), fase=.004):
    """Blech aus einem 2D-Umriss (x, z), das auf einer Fläche an ort liegt und nach richtung zeigt (nur Drehung um z)."""
    n = umriss(umr, d, fase).verschoben(0, -d / 2 + .002, 0)
    w = np.degrees(np.arctan2(richtung[0], -richtung[1]))
    return nach_aussen(n).gedreht('z', w).verschoben(*ort)


def nagel(ort, richtung=(0, -1, 0), r=.014, saat=0, hoch=.62):
    """Geschmiedeter Nagelkopf, leicht schief."""
    rg = np.random.default_rng(saat)
    n = drehteil([(r, -r * .25), (r, r * .12), (r * .72, r * hoch * .82), (0, r * hoch)], 9, deckel=False)
    d = norm(np.asarray(richtung, float)) + rg.normal(size=3) * .07
    return n.matrix(ausrichten((0, 0, 1), d), ort)


def naegel(orte, richtung=(0, -1, 0), r=.014, saat=0):
    return summe([nagel(o, richtung, r * (.88 + .24 * ((i * 37 + saat * 11) % 10) / 10), saat * 100 + i) for i, o in enumerate(orte)])


def bogenlinie(t, hoch, n=17, potenz=2.2):
    """Querschnitt eines gewölbten Deckels: Punkte (y, z) von vorn (-t/2, 0) über den Scheitel nach hinten."""
    a = np.linspace(np.pi, 0, n)
    c, s = np.cos(a), np.sin(a)
    return np.stack([np.sign(c) * np.abs(c) ** (2 / potenz) * t / 2, np.abs(s) ** (2 / potenz) * hoch], 1)


def dauben(l, linie, dicke=.04, saat=0, fuge=.003, fase=.008, n=16):
    """Gewölbter Deckel aus Dauben (Bretter entlang x) außen an einer Querschnittslinie (y, z)."""
    T = []
    for i, (p, q) in enumerate(zip(linie[:-1], linie[1:])):
        e = q - p
        w = np.degrees(np.arctan2(e[1], e[0]))
        aus = norm(np.array([-e[1], e[0]]))
        m = (p + q) / 2 - aus * dicke / 2
        T.append(bohle(l * (1 - .006 * ((i * 7) % 3)), np.linalg.norm(e) - fuge + dicke * .10, dicke, fase, saat * 17 + i, n=n).gedreht('x', w).verschoben(0, m[0], m[1]))
    return summe(T)


def haube(l, t, hoch, dicke=.04, saat=0):
    """Gewölbter Deckel aus einem Stück (Leder über Holz): die Dauben darunter zeichnen sich schwach ab."""
    linie = bogenlinie(t, hoch, 61, 2.3)
    P = np.array([[(x, y, z) for x in np.linspace(-l / 2, l / 2, 26)] for y, z in linie])
    N = gitter(P)
    u = np.repeat(np.linspace(0, 1, 61), 26)
    N = N.aufgeblasen(fraktal(N.v, 6., 3, saat) * .004 - .003 * (np.abs(np.sin(u * 11 * np.pi)) < .16))
    if (N.normalen() * (N.v - (0, 0, -.1))).sum() < 0:
        N.f = [f[::-1] for f in N.f]
    return N.verdickt(dicke)


def giebel(linie, dicke, x):
    """Stirnbrett eines gewölbten Deckels an der Stelle x (Mitte der Dicke)."""
    p = [(a, b) for a, b in linie[::-1]]
    return nach_aussen(umriss(p, dicke, .006).gedreht('z', 90)).verschoben(x, 0, 0)


# ---------------------------------------------------------------- Seil, Kette, Griffe, Schlösser
def seil(punkte, r=.016, gang=46., laengs=None, saat=0):
    """Gedrehtes Seil aus drei Litzen."""
    P = np.asarray(punkte, float)
    s = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    m = laengs or max(12, int(s / r * 3.2))
    Q = kurve(P, m)
    N = rohr(Q, r, 15, deckel=True)
    ring_ = N.v[:15 * m].reshape(15, m, 3)
    a = np.arange(15)[:, None] / 15 * TAU
    lauf = np.linspace(0, s, m)[None, :]
    k = 1 + .17 * np.cos(3 * (a - lauf * gang)) + .05 * np.cos(9 * (a - lauf * gang))
    N.v[:15 * m] = (Q[None] + (ring_ - Q[None]) * k[..., None]).reshape(-1, 3)
    return N


def kettenzug(punkte, r=.024, d=.0075, auf=(0, 0, 1), saat=0):
    """Kette entlang einer Kurve: Glieder abwechselnd hochkant und flach. auf: Flächennormale der Unterlage."""
    P = kurve(punkte, 400)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(s[-1] / (r * 1.75)))
    T = []
    rg = np.random.default_rng(saat)
    for i in range(n):
        t = (i + .5) / n * s[-1]
        p = np.array([np.interp(t, s, P[:, k]) for k in range(3)])
        q = np.array([np.interp(min(t + .01, s[-1]), s, P[:, k]) - np.interp(max(t - .01, 0), s, P[:, k]) for k in range(3)])
        x = norm(q)
        z = np.asarray(auf, float)
        z = norm(z - x * (z @ x))
        g = ring(r * .72, d, 16, 7)
        g.v[:, 0] *= 1.55
        g = g.gedreht('x', (80 if i % 2 else 12) + rg.normal() * 7)
        T.append(g.matrix(np.stack([x, np.cross(z, x), z], 1), p))
    return summe(T)


def ringgriff(ort, richtung, r=.075, d=.013, fall=78):
    """Beweglicher Ziehring mit Öse; hängt an einer Wand mit Außenrichtung richtung herab."""
    g = ring(r, d, 26, 9).gedreht('x', 90).verschoben(0, 0, -r).gedreht('x', -90 + fall).verschoben(0, -.030, 0)
    oese = ring(.024, .010, 14, 7).gedreht('y', 90).verschoben(0, -.024, .004)
    scheibe = drehteil([(.044, 0), (.044, .006), (.030, .014), (0, .016)], 16).gedreht('x', 90)
    w = np.degrees(np.arctan2(richtung[0], -richtung[1]))
    return summe([g, oese, scheibe]).gedreht('z', w).verschoben(*ort)


def seilgriff(ort, richtung, b=.20, hang=.10, r=.017):
    """Tragseil mit Knoten in zwei Bohrungen einer Wand."""
    P = [(-b / 2, .02, 0), (-b / 2, -.035, -.004), (-b * .30, -.055, -hang * .8), (0, -.058, -hang), (b * .32, -.055, -hang * .75), (b / 2, -.035, -.004), (b / 2, .02, 0)]
    knoten = [stein((r * 1.7, r * 1.4, r * 1.7), i, .1, 14).verschoben(x, -.018, .004) for i, x in enumerate((-b / 2, b / 2))]
    w = np.degrees(np.arctan2(richtung[0], -richtung[1]))
    return summe([seil(P, r)] + knoten).gedreht('z', w).verschoben(*ort)


def schloss(ort, k=1., offen=False, eisen=None, blech=None, dreh=0.):
    """Schweres Vorhängeschloss vor einer Wand (Außenrichtung -Y); ort = Scheitel des Bügels."""
    eisen = eisen or schmiede('#6a6c6e', rost=.45)
    blech = blech or schmiede('#7a6a4c', '#3a2c18', rost=.35)
    leib = umriss([(-.062, .0), (-.074, -.045), (-.060, -.100), (0, -.128), (.060, -.100), (.074, -.045), (.062, .0), (.030, .012), (-.030, .012)][::-1], .052, .010)
    buegel = rohr([(-.042, 0, -.05), (-.042, 0, .030), (-.028, 0, .062), (0, 0, .074), (.028, 0, .062), (.042, 0, .030), (.042, 0, -.05)], .0115, 9, 26)
    if offen:
        buegel = buegel.verschoben(.042, 0, 0).gedreht('z', 62).verschoben(-.042, 0, .030)
    schild = umriss([(-.026, .010), (0, -.052), (.026, .010), (0, .030)], .010, .003).verschoben(0, -.030, -.048)
    loch = summe([kugel((.009, .006, .009), 10, 6, (0, -.036, -.042)), kasten(.008, .008, .026, 0., (0, -.035, -.058))])
    band_ = summe([kasten(.150, .060, .012, .003, (0, 0, z)) for z in (-.012, -.088)]).skaliert(.92, 1, 1)
    T = [(leib + buegel, eisen), (nach_aussen(schild) + band_, blech), (loch, S.glatt('#050403', .9))]
    return [(n.gedreht('y', dreh).skaliert(k).verschoben(ort[0], ort[1] - .030 * k, ort[2] - .070 * k), st) for n, st in T]


def schluesselblech(ort, b=.16, h=.20, stoff=None, form='schild'):
    """Schlossblech mit Schlüsselloch auf der Schauseite; ort = Mitte."""
    if form == 'raute':
        u = [(0, -h / 2), (b / 2, 0), (0, h / 2), (-b / 2, 0)]
    elif form == 'schild':
        u = [(-b / 2, h / 2), (-b * .46, -h * .10), (-b * .22, -h * .36), (0, -h / 2), (b * .22, -h * .36), (b * .46, -h * .10), (b / 2, h / 2), (0, h * .40)]
    else:
        u = [(-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2)]
    p = platte(u, .012, ort)
    n = naegel([(ort[0] + x * .84, ort[1] - .010, ort[2] + z * .84) for x, z in u if (x, z) != (0, h * .40)], r=.0085)
    loch = summe([kugel((.013, .004, .013), 12, 6, (ort[0], ort[1] - .012, ort[2] + .014)), kasten(.012, .006, .040, 0., (ort[0], ort[1] - .011, ort[2] - .012))])
    return [(p + n, stoff or schmiede()), (loch, S.glatt('#040302', .95))]


def rautenreihe(ort, n, anzahl, stein_, fassung, abstand=.085, r=.026):
    """Fünf Rauten für die fünf Schicksalsfunken; die ersten n tragen einen Stein, die übrigen sind leere Fassungen."""
    T, G, L = [], [], []
    for i in range(anzahl):
        x = ort[0] + (i - (anzahl - 1) / 2) * abstand
        u = [(0, -r), (r * .78, 0), (0, r), (-r * .78, 0)]
        rand = [(0, -r * 1.45), (r * 1.2, 0), (0, r * 1.45), (-r * 1.2, 0)]
        T.append(platte(rand, .010, (x, ort[1], ort[2])))
        (G if i < n else L).append(platte(u, .020 if i < n else .012, (x, ort[1], ort[2]), fase=.008))
    R = [(summe(T), fassung)]
    if G:
        R.append((summe(G), stein_))
    if L:
        R.append((summe(L), S.glatt('#0a0806', .9)))
    return R


# ---------------------------------------------------------------- Was in der Truhe liegt
def muenze(r=.036, d=.009, saat=0):
    """Grob geschlagene Münze: unrund, mit Randwulst und erhabener Mitte."""
    rg = np.random.default_rng(saat)
    h = d / 2
    p = [(0, h * .9), (r * .30, h * .9), (r * .42, h * .45), (r * .78, h * .45), (r * .86, h), (r, h * .7)]
    N = drehteil([(x, -z) for x, z in p] + p[::-1], 16, deckel=False)
    a = np.arctan2(N.v[:, 1], N.v[:, 0])
    N.v[:, :2] *= (1 + .045 * np.cos(2 * a + rg.uniform(0, 6)) + .03 * np.cos(3 * a + rg.uniform(0, 6)))[:, None]
    return N


class Schuettung:
    """Haufen im Innenraum b × t: ein Höhenfeld merkt sich, wie hoch es liegt; alles Hineingelegte ruht darauf."""
    def __init__(s, b, t, z, hoch, saat=0, mitte=(0, 0), res=.008):
        s.b, s.t, s.m, s.saat, s.rg = b, t, np.asarray(mitte, float), saat, np.random.default_rng(saat)
        s.x = np.linspace(-b / 2, b / 2, int(b / res))
        s.y = np.linspace(-t / 2, t / 2, int(t / res))
        s.X, s.Y = np.meshgrid(s.x, s.y, indexing='ij')
        p = np.stack([s.X, s.Y, s.X * 0], -1).reshape(-1, 3)
        rand = np.minimum(b / 2 - np.abs(s.X), t / 2 - np.abs(s.Y))    # flache Böschung, sonst rutscht dort alles ab
        huegel = np.clip(rand / max(.10, hoch * 1.5), 0, 1) ** .85
        s.H = z + hoch * huegel + fraktal(p, 5., 3, saat).reshape(s.X.shape) * .02
        s.grund_ = s.H.copy()
        s.frei = np.ones(s.H.shape, bool)    # wo Münzen liegen bleiben (nicht auf Beuteln und Rollen)

    def grund(s):
        """Unterlage, die zwischen den Stücken durchscheint."""
        n = gitter(np.stack([s.X, s.Y, s.grund_], -1)[::3, ::3])
        return n.verschoben(*s.m, 0)

    def hoehe(s, x, y):
        return float(s.H[np.abs(s.x - x).argmin(), np.abs(s.y - y).argmin()])

    def lege(s, teile, x, y, sink=.25):
        """Legt fertige Teile (um den Ursprung gebaut) auf den Haufen; sink: Anteil der Höhe, der einsinkt."""
        V = np.vstack([n.v for n, _ in teile])
        lo, hi = V[:, 2].min(), V[:, 2].max()
        z = s.hoehe(x, y) - lo - (hi - lo) * sink
        i = np.clip(((V[:, 0] + x + s.b / 2) / s.b * (len(s.x) - 1)).round().astype(int), 0, len(s.x) - 1)
        j = np.clip(((V[:, 1] + y + s.t / 2) / s.t * (len(s.y) - 1)).round().astype(int), 0, len(s.y) - 1)
        drin = (np.abs(V[:, 0] + x) < s.b / 2) & (np.abs(V[:, 1] + y) < s.t / 2)
        hoch = drin & (V[:, 2] + z > s.H[i, j] + .025)
        s.frei[i[hoch], j[hoch]] = False
        np.maximum.at(s.H, (i[drin], j[drin]), V[drin, 2] + z)
        return [(n.verschoben(x + s.m[0], y + s.m[1], z), st) for n, st in teile]

    def muenzen(s, n, r=.036, d=.009, bereich=(1., 1.), steil=1.3, fleck=None):
        """n Münzen fallen lassen: jede legt sich an die Steigung unter ihr an. fleck = (x, y, weit): nur dort."""
        T = []
        for k in range(n * 3):
            if len(T) >= n:
                break
            x = s.rg.uniform(-1, 1) * (s.b / 2 - r) * bereich[0]
            y = s.rg.uniform(-1, 1) * (s.t / 2 - r) * bereich[1]
            if fleck:
                x, y = np.asarray(fleck[:2]) + s.rg.normal(size=2) * fleck[2]
            m = (s.X - x) ** 2 + (s.Y - y) ** 2 < r * r
            if m.sum() < 6 or s.frei[m].mean() < .80:
                continue
            A = np.c_[s.X[m] - x, s.Y[m] - y, np.ones(m.sum())]
            q = np.linalg.lstsq(A, s.H[m], rcond=None)[0]
            hang = np.hypot(q[0], q[1])
            if hang > steil:
                continue
            q[:2] = q[:2] * min(1, .55 / max(hang, 1e-6)) + s.rg.normal(size=2) * .09
            q[2] += np.percentile(s.H[m] - A @ q, 72)
            s.H[m] = np.maximum(s.H[m], A @ q + d * .9)
            nn = norm(np.array([-q[0], -q[1], 1.]))
            c = muenze(r * s.rg.uniform(.86, 1.08), d, s.saat * 1000 + k).gedreht('z', s.rg.uniform(0, 360))
            T.append(c.matrix(ausrichten((0, 0, 1), nn), (x + s.m[0], y + s.m[1], q[2] + d * .5)))
        return summe(T)


def beutel(r=.12, saat=0, stoff=None, schnur=None, offen=False):
    """Praller Geldbeutel mit zugeschnürtem Hals (offen: Rand umgeschlagen, für herausquellende Münzen)."""
    stoff = stoff or S.leder('#5e4228', '#2a190d', '#8e6b45')
    p = np.array([(.02, 0), (.62, .01), (.92, .16), (1., .42), (.93, .72), (.70, 1.0), (.40, 1.18), (.25, 1.26), (.23, 1.31), (.32, 1.42), (.42, 1.52), (.36, 1.50), (.12, 1.36), (.02, 1.34)])
    if offen:
        p = np.array([(.02, 0), (.62, .01), (.94, .16), (1.02, .42), (.98, .66), (.90, .84), (.98, .92), (1.02, .84), (.96, .80), (.86, .86), (.84, .70), (.02, .66)])
    q = kurve(np.c_[p, p[:, 0] * 0], 44)[:, :2]
    N = drehteil(q, 44, deckel=False)
    a = np.arctan2(N.v[:, 1], N.v[:, 0])
    f = np.clip((N.v[:, 2] - .75) / .5, 0, 1) if not offen else np.clip((N.v[:, 2] - .4), 0, .3)
    N.v[:, :2] *= (1 + f * .16 * np.cos(a * 9 + saat) + f * .07 * np.cos(a * 17 + 2 * saat))[:, None]
    N.v += np.stack([fraktal(N.v, 1.7, 3, saat + k) for k in range(3)], 1) * np.array([.09, .09, .05]) * np.clip(N.v[:, 2:] * 4, 0, 1)
    N = N.skaliert(r, r, r * .92)
    if offen:
        return [(N, stoff)]
    s = summe([ring(.255, .040, 20, 8).verschoben(0, 0, z) for z in (1.235, 1.30)] + [rohr([(.24, -.05, 1.27), (.40, -.10, 1.10), (.62, -.16, .70), (.72 - .1 * (saat % 2), -.30, .42)], .034, 6, 14), rohr([(.22, -.10, 1.27), (.34, -.28, 1.06), (.44, -.56, .72)], .034, 6, 12)])
    return [(N, stoff), (s.skaliert(r, r, r * .92), schnur or S.leder('#8a7550', '#4a3a22'))]


def rolle(l=.26, r=.032, saat=0, siegel=True, bandfarbe='#6b2018'):
    """Pergamentrolle mit Band und kleinem Siegel, liegt entlang x."""
    t = np.linspace(0, 1, 70)
    a = t * TAU * 3.4 + saat
    q = r * (.42 + .58 * t)
    x = np.linspace(-l / 2, l / 2, 14)
    enden = 1 + .02 * np.sin(a * 1.3 + saat)
    P = np.array([[(u * e, np.cos(w) * k, np.sin(w) * k) for u in x] for w, k, e in zip(a, q, enden)])
    N = gitter(P)
    N.v[:, 1:] *= (1 + .05 * fraktal(N.v, 9., 2, saat))[:, None]
    T = [(N, pergament())]
    if siegel:
        T.append((ring(r * 1.04, .005, 24, 6, 3.).gedreht('y', 90).verschoben(l * .06, 0, 0), S.tuch(bandfarbe, dreck=.6)))
        T.append((stein((.026, .026, .009), saat, .1, 16).gedreht('x', 35).verschoben(l * .06, -r * .55, r * .92), siegelwachs()))
    return T


def urkunde(b=.20, h=.27, saat=0):
    """Lose Pergamentseite mit gewellten Rändern und Schriftzeilen, liegt flach."""
    rg = np.random.default_rng(saat)
    u = np.linspace(-.5, .5, 15)
    P = np.array([[(x * b * (1 + .03 * np.sin(y * 9)), y * h, .018 * np.sin(x * 5 + saat) + .10 * h * max(0, y - .28) + .035 * (x * 2) ** 2) for y in u] for x in u])
    zeilen = []
    for k in range(7):
        y = .36 - k * .10
        z = np.linspace(-.38, rg.uniform(.2, .38), 9)
        zeilen.append(gitter(np.array([[(x * b, (y + d) * h, .018 * np.sin(x * 5 + saat) + .10 * h * max(0, y - .28) + .035 * (x * 2) ** 2 + .002) for d in (-.012, .012)] for x in z])))
    return [(gitter(P).verdickt(.002), pergament('#b39a6c')), (summe(zeilen), S.glatt('#1c120a', .9))]


def _runenbild(rune, strich=24, kreis=False):
    """Tiefenbild einer einzelnen Rune im Quadrat, auf Wunsch in einem doppelten Rillenkreis."""
    name = f'rune_{rune}_{strich}_{kreis}'
    if name not in bpy.data.images:
        n = 384 if kreis else 256
        im = Image.new('L', (n, n))
        z = ImageDraw.Draw(im)
        for x, y, u, v in RUNEN[rune]:
            z.line([(n * (.18 + .64 * x), n * (.94 - .88 * y)), (n * (.18 + .64 * u), n * (.94 - .88 * v))], 255, strich)
        if kreis:
            im = im.resize((n * 5 // 8, n * 5 // 8), Image.LANCZOS)
            im = im.crop((-n * 3 // 16, -n * 3 // 16, n * 13 // 16, n * 13 // 16))
            z = ImageDraw.Draw(im)
            for k in (.03, .13):
                z.ellipse([n * k, n * k, n * (1 - k), n * (1 - k)], outline=255, width=strich // 3)
        bild(name, np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(strich * (.16 if kreis else .29))), float) / 255 * 1.2, 0, 1))
    return name


def runenstein(r=.085, rune=0, saat=0, glut='#e08a34', staerke=1.6, farbe='#5a5752', flach=.42):
    """Flacher Kiesel mit eingemeißelter, schwach glimmender Rune auf der Oberseite."""
    k = r * .62
    return [(Fest(stein((r, r * .84, r * flach), saat, .25, 30)), runenfels(farbe, '#26241f', glut, staerke, (_runenbild(rune % len(RUNEN)), (-k, -k), (k, k), (0, 1)), 2.))]


def scherben(r=.24, dicke=.05, rune=0, n=6, saat=0, glut='#9474e4', staerke=2.):
    """Zerbrochene Runentafel: n Bruchstücke, jedes trägt sein Stück der Rune. → Liste von Teilen, jedes um den Ursprung gelegt."""
    rg = np.random.default_rng(saat)
    mitte = rg.uniform(-.14, .14, 2) * r
    w = np.linspace(0, TAU, n, endpoint=False) + rg.uniform(-.22, .22, n)
    rand = lambda a: np.array([np.cos(a), np.sin(a)]) * r * (1 + .06 * np.sin(a * 3 + saat) + .04 * np.sin(a * 7))
    knick = [mitte + (rand(a) - mitte) * rg.uniform(.42, .60) + rg.normal(size=2) * r * .06 for a in w]
    k = r * .90
    st = runenfels('#767370', '#2f2e30', glut, staerke, (_runenbild(rune, 30, True), (-k, -k), (k, k), (0, 1)), 1.6)
    T = []
    for i in range(n):
        j = (i + 1) % n
        a, b = w[i], w[j] + (TAU if j == 0 else 0)
        u = [mitte, knick[i]] + [rand(q) * rg.uniform(.97, 1.02) for q in np.linspace(a, b, 6)] + [knick[j]]
        N = Fest(nach_aussen(umriss(u, dicke, dicke * .16)).gedreht('x', -90))
        m = N.v.mean(0)
        T.append([(N.verschoben(*-m), st)])
    return T


def kelch(h=.20, gold=None):
    """Getriebener Kelch mit Knauf."""
    p = [(0, 0), (.36, 0), (.38, .04), (.20, .10), (.09, .20), (.08, .34), (.16, .39), (.16, .45), (.08, .50), (.10, .56), (.30, .66), (.38, .82), (.40, 1.), (.37, 1.), (.33, .84), (.22, .72), (0, .66)]
    return [(drehteil([(x * h, z * h) for x, z in p], 28, deckel=False).genarbt(h * .012, 14), gold or altgold())]


def krone(r=.14, h=.13, gold=None, juwel=None):
    """Offene Lilienkrone mit Steinen am Reif."""
    gold = gold or altgold('#b98a42')
    reif = drehteil([(r, 0), (r * 1.02, h * .04), (r, h * .10), (r * .99, h * .34), (r * 1.02, h * .40), (r, h * .44)], 40, deckel=False).verdickt(.007)
    zacke = umriss([(-.034, 0), (.034, 0), (.022, .030), (.042, .055), (.018, .060), (.014, .078), (0, .100), (-.014, .078), (-.018, .060), (-.042, .055), (-.022, .030)], .009, .003)
    klein = umriss([(-.012, 0), (.012, 0), (.007, .034), (0, .050), (-.007, .034)], .008, .002)
    k = h / .15
    T = [reif] + [z.skaliert(k * r / .14, 1, k).verschoben(0, -r, h * .42).gedreht('z', i * 30) for i in range(12) for z in [klein if i % 2 else zacke]]
    J = [kugel((.013, .009, .013), 12, 8, (0, -r * 1.01, h * .22)).gedreht('z', i * 30) for i in range(12)]
    return [(summe([nach_aussen(T[0])] + T[1:]), gold), (summe(J), juwel or edelstein())]


def barren(l=.17, b=.062, h=.045, saat=0):
    """Gegossener Barren, oben schmaler."""
    N = bohle(l, b, h, .006, saat, .001, 1, 8)
    N.v[:, :2] *= (1 - .22 * (N.v[:, 2:] / h + .5))
    return N


def helm(r=.17, eisen=None, spangen=None):
    """Spangenhelm eines Gefallenen: verbeult, mit Nasenschutz; steht auf z = 0."""
    eisen = eisen or schmiede('#6f7072', rost=.55)
    spangen = spangen or schmiede('#6e5836', '#2e2110', rost=.35, blank='#c2a066')
    p = np.array([(1.0, 0), (1.01, .25), (.95, .60), (.76, .95), (.45, 1.25), (.16, 1.44), (.01, 1.48)])
    schale = drehteil(kurve(np.c_[p, p[:, 0] * 0], 20)[:, :2], 36, deckel=False)
    schale.v[:, 0] *= .90
    beule = np.exp(-((schale.v - np.array([-.45, -.55, .75])) ** 2).sum(1) / .06)
    schale.v -= norm(schale.v * (1, 1, 0) + 1e-9) * beule[:, None] * .11
    B = [band([(np.sin(w) * .90 * x, -np.cos(w) * x, z) for x, z in p[:-1]], .16, .035, (np.cos(w) * .9, np.sin(w), 0), (0, 0, .2), i) for i, w in enumerate(np.radians((0, 90, 180, 270)))]
    w = np.linspace(0, TAU, 41)
    B.append(band([(np.cos(a) * .905, np.sin(a), .10) for a in w], .20, .045, (0, 0, 1), (0, 0, .1)))
    nase = umriss([(-.10, -.52), (.10, -.52), (.13, -.40), (.075, .16), (-.075, .16), (-.13, -.40)], .05, .02).verschoben(0, -1.06, .10)
    N = naegel([(np.cos(a) * .95, np.sin(a) * 1.05, .10) for a in w[:-1:3]], (0, 0, 1), .035)
    N.v[:, 2] = np.clip(N.v[:, 2], .05, .16)
    return [(nach_aussen(schale).skaliert(r).verschoben(0, 0, r * .42), eisen), ((summe(B) + nach_aussen(nase) + N).skaliert(r).verschoben(0, 0, r * .42), spangen)]


def fusskugel(ort, r=.05, k=.8):
    return kugel((r, r, r * k), 16, 10, (ort[0], ort[1], r * k))


def tatze(ort, richtung, k=1.):
    """Löwentatze als Truhenfuß, Zehen nach richtung (Grad um z, 0 = nach vorn)."""
    T = [kugel((.050, .058, .046), 16, 10, (0, 0, .046)), kapsel((0, .010, .05), (0, .022, .12), .040, .048, 12)]
    T += [kapsel((x, -.030, .026), (x * 1.25, -.072, .018), .021, .017, 10) for x in (-.032, 0, .032)]
    T += [rohr([(x * 1.3, -.080, .020), (x * 1.35, -.098, .012), (x * 1.35, -.104, .001)], [.009, .007, .002], 6) for x in (-.032, 0, .032)]
    return summe(T).skaliert(k).gedreht('z', richtung).verschoben(*ort)
