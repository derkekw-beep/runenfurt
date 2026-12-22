"""Erdbeben: der Boden reißt auf, Schollen kippen, ein Wachturm neigt sich in die Kluft, Krieger verlieren den Halt."""
from karten import *
from figuren.teile_zauber2 import *

TURM = np.array([.42, 3.3, -.35])


def riss_mitte(y):
    """x der Kluft in der Tiefe y: gezackt, läuft auf den Turm zu."""
    y = np.asarray(y, float)
    zack = np.abs(((y + .3) / 1.15) % 2 - 1) * 2 - 1
    return -.10 + .34 * zack + .05 * np.maximum(y, 0)


def kluft(x, y):
    breit = np.interp(y, (-2.5, -.6, 1.5, 3.2, 6.), (.85, .62, .46, .62, .04))
    ab = np.abs(x - riss_mitte(y)) - breit * .5
    quer = np.abs(y - (1.2 + .5 * x + .22 * np.sin(x * 5))) - np.interp(np.abs(x), (0, .3, 2.4), (.26, .22, -.08))
    ab = np.minimum(ab, quer)
    return ab, np.clip(1.1 - ab / 1.9, .05, 1)


def turm():
    t = importlib.import_module('figuren.aussenturm').turm('schaden')[1:]
    M = rot('y', -17) @ rot('x', 7)
    return [(n.matrix(M, TURM), st) for n, st in t]


def szene():
    r, k = fig('eisenwaechter'), fig('kiesel')
    feld = schollenfeld(kluft, (-4.5, -2.6), (4.5, 9.), .05, .75, 3, fuge=.6)
    erde = abgrundfels('#94785f', '#5c4637', '#120a07', oben=2.95, unten=2.1)
    quader = flugsteine(TURM + (-.6, -.7, 1.3), 34, 1.7, (.07, .17), 4, (-.6, -.5, -.3), .5)
    staub = dunst(saum(TURM + (0, -.4, .3), 1.15, .60, 10, saat=2), '#bda086', 3.4, 1.4, .55, .6, 2)
    tief = dunst([(float(riss_mitte(y)), y, -1.0, .45) for y in np.linspace(-1.5, 2.4, 6)], '#8a5632', 1.2, 1.6, .5, .6, 3)
    wankt = Haltung(r.anims['idle'][1](0)).rumpf(-10, dreh=26, neig=16).kopf(16, dreh=-30, neig=-10).frei('R').arm('R', vor=70, seit=80, beuge=24)
    wankt.greif('R', (.75, -.25, .45), (.6, -.1, .8)).bein('L', vor=44, knie=50, seit=20).bein('R', vor=-6, knie=40, seit=22)
    gruppe = [(r.fig, wankt, (.92, .15, .0), -26, .92),
              (k.fig, geschleudert(k, -40, 20, (165, 130), (60, 20)), (-.30, -.25, -.12), 30, .92),
              (k.fig, geduckt(k, 'L'), (-1.12, .55, .0), 34, .92)]
    return gehoben(3., gruppe, [himmel('beben', (.6, .8), .5, 4), (feld, erde), (quader, S.fels('#8a7a68', '#45382c')), staub, tief] + turm(), 1.02, [((-.1, .8, -1.6), '#ff9a60', 30, .4)],
                   stimmung='beben', el=22, hoehe=4.5, dunst=.2, blass=.95)
