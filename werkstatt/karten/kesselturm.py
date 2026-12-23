"""Pechturm: oben auf dem Gerüst reißt der tote Pechknecht die brennende Kelle aus dem Kessel."""
from karten import *
from figuren.kesselturm import *
from figuren.sonnenspiegel import zungen, flammenstoff


def szene():
    fig, warten, schoepfen, hoch, wurf = pechknecht()
    b = Buehne(1 / KNOCHENMANN, -20, (.05, .25, 0))
    boden_ = BRETT / KNOCHENMANN
    welt = lambda p: rot('z', b.dreh) @ np.asarray(p, float) * b.k + b.ort       # Turmmaß → Bild
    # Haltung: Kelle hochgerissen
    h = Haltung(hoch).rumpf(4, dreh=-20).kopf(2, dreh=26, neig=6)
    r, faust = norm(v3(.16, -.12, 1.)), v3(-.34, -.34, 1.36)
    setze(fig, h, 'R', faust, r, pol=(1, .4, -.4))
    fest(h.mitgreifen('L', -.36), 'L', 'R')
    fig.stell(h)
    napf = welt(STAND + (0, 0, BRETT) + (faust + r * STIEL) * KNOCHENMANN)
    # brennendes Pech: im Kessel, in der Kelle und als Faden, der von ihr herabrinnt
    mitte = welt(KESSEL + (0, 0, BRETT + .24))
    rg = np.random.default_rng(5)
    feuer = [(mitte + (q * np.cos(a), q * np.sin(a), -.02), (.10 * np.cos(a), .10 * np.sin(a), 1), rg.uniform(.16, .36), rg.uniform(.04, .07)) for a, q in zip(np.linspace(0, TAU, 12)[:11] + .2, rg.uniform(.12, .34, 11))]
    feuer += [(napf + (x, 0, .03), (.35 + x, 0, 1), l, d) for x, l, d in ((-.03, .22, .045), (.03, .18, .040), (0, .30, .050))]
    netz, form = zungen(feuer, 4)
    brand = Geraet([(netz, flammenstoff(), lambda h: form(1., .2))])
    faden = rohr([napf + (-.05, -.03, -.06), napf + (-.07, -.03, -.16), napf + (-.07, -.03, -.34), napf + (-.08, -.03, -.50)], [.022, .013, .008, .003], 7, 14)
    faden = faden + summe([stein((g, g, g * 1.7), i, 0, 8).verschoben(*(napf + (-.08 + dx, -.03, -t))) for i, (dx, t, g) in enumerate(((.005, .60, .013), (-.01, .78, .010)))])
    funken = summe([stein(rg.uniform(.005, .012), i, 0, 6).verschoben(*rg.normal((0, 0, boden_ + 1.30), (.42, .30, .40))) for i in range(34)])
    extra = b.teile([(n.verschoben(0, 0, BRETT), s) for n, s in kessel()] + geruest('heil')) + [(faden + funken, S.glut('#ff6a1c', '#ffd090', 8.))]
    extra += [lampe((1.7, -2.6, boden_ + .9), (0, 0, boden_ + 1.1), 1.3, 6.), lampe((-1.6, -2.2, boden_ + 2.8), (0, 0, boden_ + 1.2), .8, 4., '#ffe2c0')]
    return dict(gruppe=[b.figur(fig, h, STAND + (0, 0, BRETT), 0, KNOCHENMANN), (brand, {}, (0, 0, 0), 0, 1.)], stimmung='nacht', el=17, hoehe=3.0, mitte=boden_ + 1.19, extra=extra, glanz=1.1, saat=4)
