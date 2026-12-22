"""Gruft: halb versunkener Grabbau, aus dessen offenem Tor die Skelette treten."""
from karten import *
from figuren.teile_d import *


def gruft():
    """Grabbau mit Pfeilern, Giebel und Tor, leicht in die Erde gesackt (Front bei y = 0, nach hinten 2 m tief)."""
    st, dunkel, hell = S.fels('#7e796d', '#3b372f', .45), S.fels('#4e4a42', '#24211c', .3), S.fels('#8a8476', '#46423a', .3)
    T = [(mauer((-1.35, .30), (1.35, .30), 2.0, saat=3, tor=(.5, 1.0, 1.62), rauh=.016), st)]
    T += [(mauer((x, .30), (x, 2.4), 2.0, saat=5 + i), dunkel) for i, x in enumerate((-1.3, 1.3))]
    pfeiler = sum((kasten(.30, .36, 1.62, .04).verschoben(g * .68, .10, .80) + kasten(.42, .46, .16, .03).verschoben(g * .68, .10, 1.66) + kasten(.42, .46, .18, .03).verschoben(g * .68, .10, .05) for g in (1, -1)), LEER())
    T += [(pfeiler, hell), (kasten(2.95, .66, .22, .04).verschoben(0, .16, 1.86), hell)]
    giebel = umriss([(-1.55, 0), (1.55, 0), (.0, .78)], .50, .03).verschoben(0, .18, 1.97)
    rand = sum((balken((g * 1.62, .06, 1.99), (0, .06, 2.80), .16) for g in (1, -1)), LEER())
    T += [(giebel.genarbt(.014, 5), st), (rand, hell)]
    d = np.load(HIER + '/basis/schaedel.npz')
    kopf = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']]).skaliert(2.5).verschoben(0, -.08, 2.16)
    T += [(kopf, S.fels('#a39c8a', '#544d40', .2)), (grabstein((0, .1, 2.68), 1, .62, 0, (0, 5), 2), hell)]
    # Offene Torflügel, Stufen, Licht aus der Tiefe
    fluegel = sum((sum((kasten(.13, .05, 1.42, .012).verschoben(.07 + i * .14, 0, .74) for i in range(4)), LEER()).gedreht('z', w).verschoben(x, -.02, 0) for x, w in ((-.52, -118), (.52, -62))), LEER())
    band = sum((sum((kasten(.54, .07, .07, .01).verschoben(.27, 0, z) for z in (.35, 1.15)), LEER()).gedreht('z', w).verschoben(x, -.02, 0) for x, w in ((-.52, -118), (.52, -62))), LEER())
    T += [(fluegel, S.holz('#4a3524', alt=.6)), (band, S.eisen(rost=1.4)), (kasten(1.7, .5, .14, .03).verschoben(0, -.22, .02), hell), (kasten(1.0, .05, 1.7).verschoben(0, 2.2, .8), S.glut('#4f9c86', '#a8e8cc', .55))]
    return T


def szene():
    e = fig('kiesel')
    finger_richten(e.fig)
    a, ruhe = e.anims, e.anims['idle'][1](0)
    vorn = Haltung(ruhe).rumpf(12, dreh=-14).kopf(-10, dreh=18).dreh('kiefer', 'x', 12).greif('R', (.30, -.45, -.10), (.45, -.35, 1))
    vorn.bein('L', vor=26, knie=24, seit=6).bein('R', vor=-16, knie=18, seit=8)
    im_tor = Haltung(ruhe).rumpf(18, dreh=10).kopf(-14, neig=6).dreh('kiefer', 'x', 14).frei('R').arm('R', vor=30, seit=40, beuge=60).arm('L', vor=60, seit=30, beuge=50).faust('L', .3, .2).faust('R')
    extra = [(n.gedreht('y', -3).verschoben(.02, 1.75, -.16), s) for n, s in gruft()]
    st = S.fels('#7a766c', '#38352d', .35)
    extra += [(grabstein((-1.12, .70), 0, .95, 14, (-5, -7), 1) + grabstein((1.18, .55), 1, .95, -10, (3, 8), 2) + grabstein((1.75, 1.35), 2, 1., -12, (0, 5), 3), st)]
    return dict(gruppe=[(e.fig, vorn, (.42, -.25), -24), (e.fig, a['walk'][1](.6), (-.62, .45), 6), (e.fig, im_tor, (.02, 1.75), -6)], extra=extra, stimmung='gruft', el=5, hoehe=2.95, mitte=1.30, fuell=1.8, belichtung=1.25, glanz=1.1, saat=2)
