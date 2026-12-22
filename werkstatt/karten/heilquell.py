"""Heilkreis: in einem Kreis aus warmem Licht richtet sich ein schwer Verwundeter wieder auf, hinter ihm steht ein zweiter schon auf den Beinen."""
from karten import *
from figuren.teile_zauber1 import *


def lichtkreis(r=1.45):
    """In den Boden gebrannter Ring mit Runen, dazu halb versunkene Steine ringsum."""
    from figuren.teile_g import rune, block
    a = np.linspace(0, TAU, 150)
    rand = summe(rohr(np.stack([np.cos(a) * (q + .018 * np.sin(a * 9 + i)), np.sin(a) * (q + .018 * np.sin(a * 7)), .045 + .012 * np.sin(a * 5 + i)], 1), d, 6) for i, (q, d) in enumerate(((r, .020), (r * .80, .011))))
    zeichen = summe(rune(i % 8, .085, .20, .02).gedreht('x', -90).verschoben(0, -r * .90, .05).gedreht('z', i * 360 / 16) for i in range(16))
    steine_ = summe(block(.34, .22, h, i, .05).gedreht('x', -8).gedreht('y', 6 * np.sin(i * 2.1)).verschoben(0, -r * 1.24, h * .28).gedreht('z', w) for i, (w, h) in enumerate(((62, .62), (104, .95), (142, 1.25), (180, .85), (218, 1.35), (257, .95), (298, .60), (24, .34), (336, .38))))
    return rand + zeichen, steine_


def aufstieg(r=1.45):
    """Lichtdunst, der in Schleiern aus dem Kreis steigt."""
    q = Raum((-1.9, -1.7, .0), (1.9, 1.9, 3.1), .05)
    R_ = np.hypot(q.X, q.Y)
    n = q.verzerrt(q.rauschen(.55, 4, 3, .6, (1, 1, 3.2)), .8, .16, 8)
    saum = np.exp(-((R_ - r * .92) / .17) ** 2) * glattstufe(2.7, .0, q.Z) + .30 * glattstufe(r, r * .3, R_) * glattstufe(3.1, .6, q.Z)
    d = saum * np.clip(.35 + n * .9, 0, 2)
    return q.wolke(d, rauchstoff('#c8a878', .55, [(0., '#b86a1c', .9), (.45, '#eba94a', 1.), (1., '#ffe6b0', 1.3)], .62), np.clip(saum * (.6 + .6 * n), 0, 1))


def szene():
    st = stimmung('heilung', '#15110f', '#4a3a28', '#3a3024', ('#ffd9a0', 1.6), ('#8a92b8', 3.))
    s, l = fig('speerwache'), fig('leibwaechterin')
    ohne(s.fig, 'schild', 'rand', 'band', 'buckel')
    kniet = Haltung(s.anims['idle'][1](0)).rumpf(6, dreh=-10).kopf(-30, dreh=16).bein('L', vor=82, knie=92, seit=16).bein('R', vor=0, knie=94, seit=12, fuss=-40)
    kniet.greif('R', (.42, -.46, .10), (.02, -.06, 1), pol=(1, .3, -.7)).greif('L', (-.22, -.40, -.26), (.75, -.2, .5), pol=(1, .3, -.8)).faust('L', .30, .2)
    steht = Haltung(l.anims['idle'][1](.2)).kopf(-16, dreh=14)
    gruppe = [(s.fig, kniet, (-.12, -.20), -20), (l.fig, steht, (.62, .78), 16)]
    ring_, steine_ = lichtkreis()
    aufstieg()
    licht((0, -.3, .25), 90, '#ffb85c', .5)
    licht((-.6, .6, .3), 60, '#ffae50', .4)
    licht((.1, .2, 2.7), 130, '#ffd08a', .5)
    rg = np.random.default_rng(3)
    funken = summe(stein(k, i, 0, 6).verschoben(np.cos(w) * q, np.sin(w) * q, z) for i, (k, w, q, z) in enumerate(zip(rg.uniform(.006, .017, 90), rg.uniform(0, TAU, 90), 1.45 * np.sqrt(rg.uniform(0, 1, 90)), 2.7 * rg.uniform(0, 1, 90) ** 1.4)))
    extra = [(ring_, S.glut('#ffa63a', '#ffe0a0', 3.6)), (steine_, S.fels('#7d7364', '#332c24', .4)), (funken, S.glut('#ffb24a', '#ffe8b8', 6.))]
    extra += himmelswand('#0e0d10', '#33291f', '#6a4c28', 2, schein=(0, 2.5, 5.)) + nebelbank(4.5, '#4e3c26', .5, 3., 2)
    return dict(gruppe=gruppe, stimmung=st, el=17, hoehe=3.05, mitte=1.02, extra=extra, dunst=0, blass=.95, fuell=.8)
