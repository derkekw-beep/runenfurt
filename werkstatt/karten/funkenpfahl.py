"""Blitzpfahl: aus dem Boden gefahren, entlädt er sich in einen Goblin, der gerade darüberging."""
from karten import *
from figuren.funkenpfahl import *


def strahl(a, c, saat, r=.016, zack=.10):
    """Ein gezielter Blitz von a nach c mit zwei Ästen."""
    rg = np.random.default_rng(saat)
    a, c = np.asarray(a, float), np.asarray(c, float)
    t = np.linspace(0, 1, 15)
    P = a + (c - a) * t[:, None] + rg.normal(size=(15, 3)) * zack * np.minimum(1, np.sin(np.pi * t) * 2)[:, None]
    T = [rohr(P, np.linspace(r, r * .5, 15), 6)]
    for i in (5, 9):
        d = (c - a) * .28 + rg.normal(size=3) * .28
        q = P[i] + d * np.linspace(0, 1, 7)[:, None] + rg.normal(size=(7, 3)) * zack * .5 * np.linspace(0, 1, 7)[:, None]
        q[0] = P[i]
        T.append(rohr(q, np.linspace(r * .55, r * .1, 7), 5))
    return summe(T)


def szene():
    b = Buehne(1.32, 18, (.18, .35, 0))
    w = fig('wicht')
    f = w.fig
    h = Haltung(w.anims['idle'][1](0.)).rumpf(-26, dreh=16, neig=-8).kopf(-24, dreh=-12)
    h.ik = {}
    h.arm('L', vor=58, seit=72, beuge=34).arm('R', vor=70, seit=80, beuge=26).bein('L', vor=46, seit=20, knie=58).bein('R', vor=-10, seit=22, knie=34).faust('L', .1, .1)
    h.dreh('huefte', 'x', -16)
    kugel_ = b.dreh and rot('z', b.dreh) @ v3(0, 0, KERN) * b.k + b.ort
    ort = (-.72, -.62, .34)
    treffer = np.array(ort) + (.10, -.02, .78)
    blitz = strahl(kugel_ + (-.12, -.12, .02), treffer, 4) + strahl(kugel_ + (-.10, -.10, -.06), treffer + (.12, -.05, -.34), 9, .010) + strahl(kugel_ + (.14, 0, .1), (1.25, .2, 3.15), 12, .010) + strahl(kugel_ + (.12, -.1, 0), (1.15, -.3, .12), 15, .011)
    return dict(gruppe=[b.figur(blitzpfahl(), {'auf': 1., 'blitz': .8, 'saat': 13}, k=1.), (f, h, ort, 38, 1.05)], stimmung='sturm', el=4, hoehe=3.35, mitte=1.50, extra=b.teile(stellung('heil')) + [(blitz, S.glut('#dfe8ff', '#ffffff', 9.))], fuell=1.6, saat=7)
