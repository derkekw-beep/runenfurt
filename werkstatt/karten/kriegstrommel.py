"""Blutrausch: ein brüllender Hüne drischt auf die Kriegstrommel ein; im roten Dunst hinter ihm recken die Rasenden ihre Waffen."""
from karten import *
from figuren.teile_zauber1 import *


def trommelfell(r):
    """Gespannte Rohhaut: Rand speckig dunkel, Mitte blank geschlagen, darüber angetrocknetes Blut in Lachen, Läufern und Spritzern."""
    b = S.Bau('trommelfell')
    p = b.ort()
    q = b.n('ShaderNodeSeparateXYZ', {0: p})
    weit = b.math('DIVIDE', b.math('SQRT', b.math('ADD', b.math('POWER', q.outputs[0], 2.), b.math('POWER', q.outputs[2], 2.))), r)
    fleck, fein = b.rausch(3, 4, .55, .8), b.rausch(30, 5, .65)
    c = b.misch(b.stufe(fleck, .30, .72), '#d6b98a', '#a5835a')
    c = b.misch(b.stufe(b.math('ADD', weit, b.math('MULTIPLY', b.math('SUBTRACT', fleck, .5), .5)), .78, 1.04), c, '#4a2f1d')
    laeufer = b.rausch(1., 3, .5, .4, b.n('ShaderNodeMapping', {0: p, 1: (2.4, 0, 1.3), 3: (9., 9., 1.7)}).outputs[0])
    lache = b.rausch(1., 3, .5, 1.0, b.n('ShaderNodeMapping', {0: p, 1: (.7, 0, 3.1), 3: (3.4, 3.4, 3.4)}).outputs[0])
    blut = b.stufe(b.math('ADD', b.math('MULTIPLY', lache, .62), b.math('MULTIPLY', laeufer, .46)), .585, .605)
    blut = b.math('MAXIMUM', blut, b.math('MULTIPLY', b.stufe(b.zellen(13., p=p), .20, .17), b.stufe(lache, .46, .50)))
    c = b.misch(b.math('MULTIPLY', blut, .95), c, '#4c0804')
    return b.fertig(c, .75, relief=fein, relief_staerke=.12, relief_weit=.004)


def trommel(r=.54, l=.60):
    """Große Kriegstrommel, Fell nach −y, mit Seilen verspannt, Eisenreifen."""
    dreh = lambda n: n.gedreht('x', 90)
    kessel = dreh(drehteil([(r * .97, 0), (r * 1.06, l * .3), (r * 1.06, l * .7), (r * .97, l)], 48, deckel=False)).verschoben(0, l, 0)
    fell_ = dreh(drehteil([(0, .035)] + [(r * q, .035 - .02 * q ** 6 + .0015 * np.sin(q * 40)) for q in np.linspace(.08, 1, 16)] + [(r * 1.035, -.02), (r * 1.04, -.12)], 64, deckel=False)).genarbt(.006, 5, 2)
    reifen = summe(dreh(ring(r * 1.055, .022, 60, 8, 2.)).verschoben(0, y, 0) for y in (.13, l - .08))
    a = np.radians(np.arange(0, 360, 20))
    am_rand = lambda t, q, y: (np.cos(t) * r * q, y, np.sin(t) * r * q)
    seil = summe(rohr([am_rand(t, 1.09, .13), am_rand(t + .175, 1.13, l / 2), am_rand(t + .35, 1.09, l - .08)], .012, 6, 10) for t in a)
    naegel = summe(kugel((.022, .016, .022), 9, 6, am_rand(t, 1.05, .05)) for t in np.radians(np.arange(0, 360, 12)))
    return [(kessel, S.holz('#4a3020', '#1c1009')), (fell_, trommelfell(r)), (reifen, S.eisen(rost=.8)), (seil, S.tuch('#8a7452', '#4a3a26')), (naegel, S.eisen(rost=.6))]


def schlegel(a, d, l=.62):
    """Trommelschlegel: knorriger Stiel mit lederumwickeltem Kopf."""
    M = ausrichten((0, 0, 1), d)
    return [(rohr([(0, 0, -.16), (0, 0, l * .5), (0, 0, l)], [.021, .019, .023], 9, 14).matrix(M, a), S.holz('#5e452e')), (kugel((.085, .085, .11), 16, 12, (0, 0, l)).genarbt(.012, 12, 2).matrix(M, a), S.leder('#6e2418', '#2a0c08'))]


def maul(f, h, breit=.40, hoch=.36, mitte=-.92):
    """Aufgerissener Mund für die Haltung h: dunkler Schlund, der sich ans Gesicht schmiegt, mit zwei Zahnreihen; der Bart weicht ihm aus."""
    m, k = kopfmass(f)
    im_kopf = lambda v: ((v - f.ts['kopf']) @ f.R['kopf'] - m) / k
    punkte = f.punkte(h)
    for teil, v in zip(f.teile, punkte):
        if teil.name == 'haar_bart':
            b = im_kopf(v)
            teil.netz = teil.netz.teil((b[:, 0] / breit) ** 2 + ((b[:, 2] - mitte) / hoch) ** 2 > .85)
    q = im_kopf(punkte[0])
    q = q[q[:, 1] < -.3]
    baum = cKDTree(q[:, [0, 2]])
    vorn = lambda x, z: q[baum.query(np.stack([x, z], -1), 5)[1], 1].min(-1)
    A, T = np.meshgrid(np.linspace(0, TAU, 30, endpoint=False), np.linspace(0, 1, 7), indexing='ij')
    x, z = breit * T * np.cos(A) * (1 - .18 * np.sin(A)), mitte + hoch * T * np.sin(A)
    schlund = gitter(np.stack([x, vorn(x, z) - .035, z], -1), True)
    zaehne = []
    for n, oben in ((8, 1), (6, -1)):
        for i in range(n):
            x_ = (i - (n - 1) / 2) * .078
            z_ = mitte + oben * (hoch * np.sqrt(1 - (x_ / breit) ** 2) - .10)
            zaehne.append(kasten(.068, .05, .12 + .05 * (i in (1, n - 2)), .014).verschoben(x_, float(vorn(x_, z_)) - .05, z_))
    for name, n, st in (('schlund', schlund, S.glatt('#1a0504', .5)), ('zaehne', summe(zaehne), S.knochen('#c8b088', '#7a5c34'))):
        f.starr(name, n.skaliert(*k).verschoben(*m), 'kopf', st)


def szene():
    st = stimmung('blut', '#140606', '#5a160c', '#2a120c', ('#ffd0a8', 4.4), ('#ff3a18', 11.))
    m, s, g, k = fig('muellerbursche'), fig('hammerschmied'), fig('wicht'), fig('kiesel')
    ohne(m.fig, 'stamm', 'naegel', 'reifen', 'wickel')
    for t in m.fig.teile:
        if t.name == 'augen': t.stoff = S.auge('#ff2a0a', '#a84a34', 3.)
        if t.name in ('haar_bart', 'haar_braue'): t.stoff = S.haar('#33200f', '#543820')
    h = Haltung().rumpf(-4, dreh=-12).kopf(-6, dreh=6, neig=-6).dreh('kiefer', 'x', 16).bein('L', vor=20, seit=18, knie=22).bein('R', vor=-6, seit=18, knie=18)
    h.greif('R', (.42, -.20, .80), (.10, .45, .9), pol=(1, .3, .1)).greif('L', (.26, -.80, .10), (-.30, -.70, .35), pol=(1, .1, -.4)).faust('R').faust('L')
    maul(m.fig, h)
    gruppe = [(m.fig, h, (.0, .10, .12), 0)]
    m.fig.stell(h)
    schlaegel = []
    for q in 'RL':
        c, M = m.fig.griff(q)
        schlaegel += schlegel(welt(gruppe[0], c), M[:, 2])
    b = s.anims['windup'][1](1.)
    gruppe += [(s.fig, Haltung(b).kopf(-10), (1.02, 1.35, .10), -16), (g.fig, Haltung(g.anims['windup'][1](1.)).kopf(-20), (-.98, 1.1, .35), 18),
               (k.fig, k.anims['windup'][1](1.), (-.62, 2.3, .4), 6), (k.fig, k.anims['windup'][1](.8), (.42, 2.6, .5), -10)]
    q = Raum((-2.2, .35, .0), (2.2, 3.6, 3.4), .05)
    n = q.verzerrt(q.rauschen(1., 5, 6, .56, ballig=True), .8, .16, 3)
    hoehe = glattstufe(3.3, .4, q.Z)
    q.wolke(np.clip(hoehe * .95 - n * .9, 0, 1) * glattstufe(.4, 1.3, q.Y), rauchstoff('#7a2416', 1.5, [(0., '#7a1206', .7), (1., '#ff4a1a', 1.2)], .5), np.clip(1.2 * hoehe - n, 0, 1))
    licht((0, 2.2, 1.2), 420, '#ff3a16', .6)
    fell_ort = v3(.05, -.66, .50)
    M = rot('z', -5) @ rot('x', -16)
    extra = [(n_.matrix(M, fell_ort), st_) for n_, st_ in trommel()] + schlaegel
    rg = np.random.default_rng(4)
    funken = summe(stein(r_, i, 0, 6).verschoben(*o)
                   for i, (r_, o) in enumerate(zip(rg.uniform(.005, .014, 60), np.c_[rg.uniform(-1.2, 1.2, 60), rg.uniform(-.3, 2.5, 60), rg.uniform(.3, 2.9, 60)])))
    extra.append((funken, S.glut('#ff3a0c', '#ff7a26', 2.2)))
    extra += himmelswand('#120506', '#6a180c', '#b83214', 7, schein=(0, 2.2, 4.5))
    return dict(gruppe=gruppe, stimmung=st, el=-3, hoehe=2.0, mitte=1.30, extra=extra, dunst=0, blass=.95, fuell=1.25)
