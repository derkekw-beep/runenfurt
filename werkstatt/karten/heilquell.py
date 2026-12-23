"""Heilkreis: in einem Kreis aus warmem Licht richtet sich ein schwer Verwundeter wieder auf, hinter ihm steht ein zweiter schon auf den Beinen."""
from karten import *
from figuren.teile_zauber1 import *


def lichtkreis(r=1.45):
    """In den Boden gebrannter Ring mit Runen, dazu halb versunkene Steine ringsum."""
    from figuren.teile_g import rune, block
    a = np.linspace(0, TAU, 150)
    rand = summe(rohr(np.stack([np.cos(a) * (q + .018 * np.sin(a * 9 + i)), np.sin(a) * (q + .018 * np.sin(a * 7)), .045 + .012 * np.sin(a * 5 + i)], 1), d, 6)
                 for i, (q, d) in enumerate(((r, .020), (r * .80, .011))))
    zeichen = summe(rune(i % 8, .085, .20, .02).gedreht('x', -90).verschoben(0, -r * .90, .05).gedreht('z', i * 360 / 16) for i in range(16))
    kranz = (62, .62), (104, .95), (142, 1.25), (180, .85), (218, 1.35), (257, .95), (298, .60), (24, .34), (336, .38)      # Winkel, Höhe
    steine_ = summe(block(.34, .22, h, i, .05).gedreht('x', -8).gedreht('y', 6 * np.sin(i * 2.1)).verschoben(0, -r * 1.24, h * .28).gedreht('z', w)
                    for i, (w, h) in enumerate(kranz))
    return rand + zeichen, steine_


def aufstieg(r=1.45):
    """Lichtdunst, der in Schleiern aus dem Kreis steigt."""
    q = Raum((-1.9, -1.7, .0), (1.9, 1.9, 3.1), .05)
    R_ = np.hypot(q.X, q.Y)
    n = q.verzerrt(q.rauschen(.55, 4, 3, .6, (1, 1, 3.2)), .8, .16, 8)
    hinten = glattstufe(-.5, .9, q.Y)      # vor den Figuren bleibt die Luft klar
    saum = np.exp(-((R_ - r * .92) / .17) ** 2) * glattstufe(2.7, .0, q.Z) * (.20 + .80 * hinten) + .62 * hinten * glattstufe(r, r * .3, R_) * glattstufe(3.1, .6, q.Z)
    d = saum * np.clip(.35 + n * .9, 0, 2)
    return q.wolke(d, rauchstoff('#c8b890', .55, [(0., '#b4722a', .8), (.45, '#f4b050', 1.), (1., '#ffe2a8', 1.3)], 1.1), np.clip(saum * (.6 + .6 * n), 0, 1))


def szene():
    st = stimmung('heilung', '#0c1014', '#362f28', '#40301f', ('#ffe0ac', 1.5), ('#7f9cb8', 3.5))
    s, l = fig('speerwache'), fig('leibwaechterin')
    ohne(s.fig, 'schild', 'rand', 'band', 'buckel')
    kniet = Haltung(s.anims['idle'][1](0)).rumpf(4, dreh=14).kopf(-26, dreh=24).bein('L', vor=84, knie=88, seit=14).bein('R', vor=8, knie=98, seit=12, fuss=-150)
    kniet.greif('R', (.42, -.46, .10), (.02, -.06, 1), pol=(1, .3, -.7)).greif('L', (-.22, -.40, -.26), (.75, -.2, .5), pol=(1, .3, -.8)).faust('L', .30, .2)
    aufliegen(s.fig, kniet)
    steht = Haltung(l.anims['idle'][1](.2)).kopf(-16, dreh=14)
    gruppe = [(s.fig, kniet, (-.16, -.10), -56), (l.fig, steht, (.62, .78), 16)]
    ring_, steine_ = lichtkreis()
    aufstieg()
    for w in range(0, 360, 60):
        licht((np.cos(np.radians(w)) * 1.05, np.sin(np.radians(w)) * 1.05, .32), 46, '#ffb654', .3)
    licht((.1, .2, 2.7), 90, '#ffe4b0', .5)
    rg = np.random.default_rng(3)
    funken = summe(stein(k, i, 0, 6).verschoben(np.cos(w) * q, np.sin(w) * q, z)
                   for i, (k, w, q, z) in enumerate(zip(rg.uniform(.006, .017, 90), rg.uniform(0, TAU, 90), 1.45 * np.sqrt(rg.uniform(0, 1, 90)), 2.7 * rg.uniform(0, 1, 90) ** 1.4)))
    extra = [(ring_, S.glut('#ffc45c', '#fff0c0', 3.2)), (steine_, S.fels('#7d7364', '#332c24', .4)), (funken, S.glut('#ffcc70', '#fff2cc', 4.))]
    extra += himmelswand('#0a1014', '#1e2c2e', '#94783a', 2, schein=(0, 1.8, 4.5)) + nebelbank(4.5, '#34403a', .5, 3., 2)
    return dict(gruppe=gruppe, stimmung=st, el=17, hoehe=3.05, mitte=1.02, extra=extra, dunst=0, blass=1.1, fuell=.8)
