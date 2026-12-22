"""Blitzschlag: ein einzelner Blitz fährt in das erhobene Hackmesser eines Goblins und springt auf die beiden neben ihm über."""
from karten import *
from figuren.teile_zauber1 import *


def szene():
    st = stimmung('blitz', '#080e20', '#1c3458', '#181e2c', ('#b0c4e8', 1.5), ('#6fa4f8', 6.))
    w = fig('wicht')
    a = w.anims
    zuckt = Haltung(a['idle'][1](0)).rumpf(-18, dreh=10, neig=-8).kopf(-6, dreh=-14, neig=10).dreh('kiefer', 'x', 18).bein('L', vor=24, knie=30, seit=26).bein('R', vor=-12, knie=34, seit=26)
    zuckt.greif('R', (.42, -.12, .84), (.25, .05, 1), pol=(1, .3, 0)).arm('L', vor=36, seit=86, beuge=34, hand=(-20, 0, 0)).faust('L', .12, .0)
    links = Haltung(a['walk'][1](.3)).rumpf(6, dreh=-34, neig=16).kopf(-6, dreh=-20).arm('L', vor=84, seit=36, beuge=60).faust('L', .2, .1)
    rechts = Haltung(a['walk'][1](.8)).rumpf(-16, dreh=26, neig=-10).kopf(-26, dreh=24).arm('L', vor=30, seit=70, beuge=50).faust('L', .2, .1).greif('R', (.55, -.20, -.10), (.6, -.3, .5))
    gruppe = [(w.fig, zuckt, (.20, -.10, .04), -6), (w.fig, links, (-.72, .85), 38), (w.fig, rechts, (1.12, .80), -44)]

    w.fig.stell(zuckt)
    c, M = w.fig.griff('R')
    spitze = welt(gruppe[0], c + M @ v3(.02, 0, .66))
    brust = gelenk_im_bild(gruppe[0], 'brust', True)
    hand_l = gelenk_im_bild(gruppe[0], 'hand.L', True)
    fuss = [gelenk_im_bild(gruppe[0], f'fuss.{q}', True) for q in 'LR']
    fern = [gelenk_im_bild(gruppe[1], 'hand.L', True), gelenk_im_bild(gruppe[2], 'brust', True)]
    haupt = blitz((.95, .9, 3.9), spitze, .042, .15, 5, 6, duenn=.75)
    neben = [blitz(spitze, brust + (0, -.16, 0), .013, .22, 3, 8, 1), blitz(hand_l, fern[1] + (-.05, -.15, 0), .016, .20, 5, 12, 1), blitz(brust + (-.1, -.18, 0), fern[0], .016, .20, 5, 14, 1),
             blitz(fuss[0], fuss[0] + (.50, -.42, -.06), .011, .22, 3, 16, 1), blitz(fuss[1], fuss[1] + (-.52, -.35, -.06), .011, .22, 3, 18, 1)]
    licht(spitze + (0, -.35, .15), 80, '#a8c6ff', .12)
    licht(brust + (0, .6, .3), 110, '#7faaff', .2)
    licht((0, .6, .4), 24, '#8fb4ff', .3)
    licht((-.9, -2.2, 2.3), 120, '#cfe0ff', nach=(.1, 0, 1.2), breit=.5)
    q = Raum((-1.6, -.6, -.05), (1.6, 1.9, 2.6), .045)
    n = q.verzerrt(q.rauschen(.6, 5, 2, .58, ballig=True), .5, .10, 4)
    fahne = np.exp(-((q.X - .05 + .25 * np.sin(q.Z * 2.)) ** 2 + (q.Y - .55) ** 2) / (.34 + .30 * q.Z) ** 2) * glattstufe(2.6, .9, q.Z) + .9 * np.exp(-(q.Z / .30) ** 2)
    hof = q.abstand(np.vstack([z.v[::4] for z in [haupt] + neben]), .8)
    dunst = np.clip(fahne * 1.1 - n * 1.4, 0, 1) + .30 * np.exp(-hof / .10)
    q.wolke(dunst, rauchstoff('#6f86b0', 1.7, [(0., '#1c3c90', 0.), (.30, '#2f62e0', .30), (1., '#8fb8ff', 1.5)]), np.exp(-hof / .17))
    rg = np.random.default_rng(8)
    funken = summe(rohr([p, p + d * l], [.006, .002], 5) for p, d, l in zip(spitze + rg.normal(size=(30, 3)) * .03, norm(rg.normal(size=(30, 3)) + (0, -.2, -.3)), rg.uniform(.05, .26, 30)))
    extra = [(haupt, S.glut('#7ea8ff', '#d0e0ff', 2.3)), (summe(neben), S.glut('#5f90f8', '#b4ccff', 1.8)), (funken, S.glut('#9cbcff', '#dfe8ff', 2.4))]
    extra += himmelswand('#070c1a', '#16294a', '#3c68ac', 5, schein=(1.2, 4.4, 5.)) + nebelbank(5., '#182c4e', .6, 3., 3)
    return dict(gruppe=gruppe, stimmung=st, el=3, hoehe=2.5, mitte=1.20, extra=extra, dunst=0, blass=1.05, fuell=.7, team=(.30, .10, .08))
