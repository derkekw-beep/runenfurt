"""Felssturz: ein Felsen groß wie ein Haus schlägt ein, Staub reißt hinter ihm her, wer darunter steht, fliegt oder duckt sich."""
from karten import *
from figuren.teile_zauber2 import *


def szene():
    r, k = fig('eisenwaechter'), fig('kiesel')
    fels = block((1.18, 1.05, 1.78), 11, 90, 30, (.55, .92), .016, .06).gedreht('z', 60).gedreht('x', 14).gedreht('y', 40).verschoben(.30, 1.6, 1.98)
    aufwurf = summe(richte(block((.24, .10, .5), i, 26, 12, rauh=.05).verschoben(0, 0, .2), (.05 + np.cos(w) * .95, 1.5 + np.sin(w) * .85, -.05), (np.cos(w) * .9, np.sin(w) * .9, 1.))
                    for i, w in enumerate(np.linspace(0, TAU, 17)[:-1]))
    brocken = flugsteine((.05, 1.3, .35), 80, 2.1, (.05, .19), 5, (0, -.4, .55), .75)
    st, erde = S.fels('#857b6e', '#4a433b', .0, .35, .3), S.fels('#5a4c3c', '#241c14', 0., 1.4)
    staub = dunst(saum((.05, 1.5), 1.35, .55, 10, saat=1), '#c4b8a2', 5., 1.5, .5, .5, 1)
    bahn = dunst(spur((.95, 2.1, 3.2), (2.0, 2.6, 5.2), .85, 1.1, 5, .1, 2), '#d2c6b0', 4.5, 1.2, .55, .5, 2)
    gruppe = [(r.fig, geduckt(r), (-.66, -.35), 26, .86),
              (k.fig, geschleudert(k, -70), (.95, .10, .75), -30, .95),
              (k.fig, geschleudert(k, -100, -30, (100, 160), (20, 80)), (-1.0, .9, 1.55), 50, .9)]
    return dict(gruppe=gruppe, stimmung='fels', el=1, hoehe=3.8, mitte=1.62, extra=[himmel('fels', (.75, .75), .55, 1), (fels, st), (brocken, st), (aufwurf, erde), staub, bahn], fuell=1.3, dunst=.2, blass=.95)
