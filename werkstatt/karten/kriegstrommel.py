"""Blutrausch: ein brüllender Hüne drischt auf die Kriegstrommel ein; im roten Dunst hinter ihm recken die Rasenden ihre Waffen."""
from karten import *
from figuren.teile_zauber1 import *


def trommelfell(r):
    """Gespannte Rohhaut: Rand speckig dunkel, Mitte blank geschlagen, darüber angetrocknetes Blut in Spritzern und Läufern."""
    b = S.Bau('trommelfell')
    p = b.ort()
    q = b.n('ShaderNodeSeparateXYZ', {0: p})
    weit = b.math('DIVIDE', b.math('SQRT', b.math('ADD', b.math('POWER', q.outputs[0], 2.), b.math('POWER', q.outputs[2], 2.))), r)
    fleck, fein = b.rausch(4, 6, .62, .8), b.rausch(30, 5, .65)
    c = b.misch(b.stufe(fleck, .32, .70), '#b89a70', '#7c5e3e')
    c = b.misch(b.math('MULTIPLY', b.stufe(weit, .45, .0), b.stufe(fein, .25, .60, .3, .8)), c, '#d4bc92')
    c = b.misch(b.stufe(b.math('ADD', weit, b.math('MULTIPLY', b.math('SUBTRACT', fleck, .5), .7)), .72, 1.05), c, '#3a2517')
    laeufer = b.rausch(1., 5, .6, .5, b.n('ShaderNodeMapping', {0: p, 1: (2.4, 0, 1.3), 3: (11., 11., 2.6)}).outputs[0])
    lache = b.rausch(1., 5, .66, 1.1, b.n('ShaderNodeMapping', {0: p, 1: (.7, 0, 3.1), 3: (4.6, 4.6, 4.6)}).outputs[0])
    tropfen = b.stufe(b.zellen(15., p=p), .22, .12)
    blut = b.math('MAXIMUM', b.stufe(b.math('ADD', b.math('MULTIPLY', lache, .62), b.math('MULTIPLY', laeufer, .46)), .575, .615), b.math('MULTIPLY', tropfen, b.stufe(lache, .46, .54)))
    c = b.misch(b.math('MULTIPLY', blut, .94), c, b.misch(b.stufe(fein, .35, .7), '#6a0d06', '#2c0503'))
    return b.fertig(c, b.math('SUBTRACT', .72, b.math('MULTIPLY', blut, .30)), relief=b.math('ADD', fleck, b.math('MULTIPLY', fein, .4)), relief_staerke=.35, relief_weit=.008)


def trommel(r=.56, l=.60):
    """Große Kriegstrommel, Fell nach −y, mit Seilen verspannt, Eisenreifen."""
    dreh = lambda n: n.gedreht('x', 90)
    kessel = dreh(drehteil([(r * .97, 0), (r * 1.06, l * .3), (r * 1.06, l * .7), (r * .97, l)], 48, deckel=False)).verschoben(0, l, 0)
    fell_ = dreh(drehteil([(0, .035)] + [(r * q, .035 - .02 * q ** 6 + .0015 * np.sin(q * 40)) for q in np.linspace(.08, 1, 16)] + [(r * 1.035, -.02), (r * 1.04, -.12)], 64, deckel=False)).genarbt(.006, 5, 2)
    reifen = summe(dreh(ring(r * 1.055, .022, 60, 8, 2.)).verschoben(0, y, 0) for y in (.13, l - .08))
    a = np.radians(np.arange(0, 360, 20))
    seil = summe(rohr([(np.cos(t) * r * 1.09, .13, np.sin(t) * r * 1.09), (np.cos(t + s * .175) * r * 1.13, l / 2, np.sin(t + s * .175) * r * 1.13), (np.cos(t + s * .35) * r * 1.09, l - .08, np.sin(t + s * .35) * r * 1.09)], .012, 6, 10) for t in a for s in (1,))
    naegel = summe(kugel((.022, .016, .022), 9, 6, (np.cos(t) * r * 1.05, .05, np.sin(t) * r * 1.05)) for t in np.radians(np.arange(0, 360, 12)))
    return [(kessel, S.holz('#4a3020', '#1c1009')), (fell_, trommelfell(r)), (reifen, S.eisen(rost=.8)), (seil, S.tuch('#8a7452', '#4a3a26')), (naegel, S.eisen(rost=.6))]


def schlegel(a, d, l=.62):
    """Trommelschlegel: knorriger Stiel mit lederumwickeltem Kopf."""
    M = ausrichten((0, 0, 1), d)
    return [(rohr([(0, 0, -.16), (0, 0, l * .5), (0, 0, l)], [.021, .019, .023], 9, 14).matrix(M, a), S.holz('#5e452e')), (kugel((.085, .085, .11), 16, 12, (0, 0, l)).genarbt(.012, 12, 2).matrix(M, a), S.leder('#6e2418', '#2a0c08'))]


def szene():
    st = stimmung('blut', '#140606', '#5a160c', '#2a120c', ('#ffc8a0', 3.4), ('#ff3a18', 11.))
    m, s, g, k = fig('muellerbursche'), fig('hammerschmied'), fig('wicht'), fig('kiesel')
    ohne(m.fig, 'stamm', 'naegel', 'reifen', 'wickel')
    next(t for t in m.fig.teile if t.name == 'augen').stoff = S.auge('#ff3a14', '#c86a50', 7.)
    h = Haltung().rumpf(-4, dreh=-12).kopf(-14, dreh=6, neig=-6).dreh('kiefer', 'x', 26).bein('L', vor=20, seit=18, knie=22).bein('R', vor=-6, seit=18, knie=18)
    h.greif('R', (.42, -.20, .80), (.10, .45, .9), pol=(1, .3, .1)).greif('L', (.26, -.80, .10), (-.30, -.70, .35), pol=(1, .1, -.4)).faust('R').faust('L')
    gruppe = [(m.fig, h, (.0, .10, .12), 0)]
    m.fig.stell(h)
    schlaegel = []
    for q in 'RL':
        c, M = m.fig.griff(q)
        schlaegel += schlegel(welt(gruppe[0], c), M[:, 2])
    b = s.anims['windup'][1](1.)
    gruppe += [(s.fig, Haltung(b).kopf(-10), (1.02, 1.35, .10), -16), (g.fig, Haltung(g.anims['windup'][1](1.)).kopf(-20), (-.98, 1.1, .35), 18), (k.fig, k.anims['windup'][1](1.), (-.62, 2.3, .4), 6), (k.fig, k.anims['windup'][1](.8), (.42, 2.6, .5), -10)]
    q = Raum((-2.2, .35, .0), (2.2, 3.6, 3.4), .05)
    n = q.verzerrt(q.rauschen(1., 5, 6, .56, ballig=True), .8, .16, 3)
    hoehe = glattstufe(3.3, .4, q.Z)
    q.wolke(np.clip(hoehe * .95 - n * .9, 0, 1) * glattstufe(.4, 1.3, q.Y), rauchstoff('#7a2416', 1.5, [(0., '#7a1206', .7), (1., '#ff4a1a', 1.2)], .5), np.clip(1.2 * hoehe - n, 0, 1))
    licht((0, 2.2, 1.2), 420, '#ff3a16', .6)
    licht((0, -1.1, .5), 26, '#ff6a3a', .4)
    fell_ort = v3(.04, -.66, .56)
    M = rot('z', -5) @ rot('x', -16)
    extra = [(n_.matrix(M, fell_ort), st_) for n_, st_ in trommel()] + schlaegel
    rg = np.random.default_rng(4)
    funken = summe(stein(r_, i, 0, 6).verschoben(*o) for i, (r_, o) in enumerate(zip(rg.uniform(.005, .014, 60), np.c_[rg.uniform(-1.2, 1.2, 60), rg.uniform(-.3, 2.5, 60), rg.uniform(.3, 2.9, 60)])))
    extra.append((funken, S.glut('#ff4a14', '#ffb060', 7.)))
    extra += himmelswand('#120506', '#6a180c', '#b83214', 7, schein=(0, 2.2, 4.5))
    return dict(gruppe=gruppe, stimmung=st, el=-3, hoehe=2.12, mitte=1.26, extra=extra, dunst=0, blass=.95, fuell=1.25)
