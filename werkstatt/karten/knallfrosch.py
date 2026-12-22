"""Raketengoblin: die Rakete verlässt eben das Rohr."""
from karten import *
from figuren.knallfrosch import rakete


def szene():
    e = fig('knallfrosch')
    h = Haltung(e.anims['strike'][1](.24)).rumpf(0, dreh=0).kopf(-4, neig=10, dreh=-8)
    drehung = -30
    # Rakete auf der Achse des Rohrs, dahinter Funkenschweif
    e.fig.stell(h)
    v = next(T for T in e.fig.teile if T.name == 'feuer').netz.v
    p = np.array([e.fig.punkt('brust', x) for x in v])
    achse = norm(e.fig.R['brust'] @ rot('x', -14) @ v3(0, -1, 0))
    vorn = p[np.argmax(p @ achse)] + achse * .05
    M = rot('z', drehung)
    extra = [(z.skaliert(1.15).matrix(M @ ausrichten((0, 0, 1), achse), M @ vorn + (.02, 0, 0)), st) for _, z, st in rakete(.24, .058, .3)]
    rg = np.random.default_rng(1)
    funken = sum((stein(rg.uniform(.006, .018), i, .3, 8).verschoben(*(M @ (vorn - achse * rg.uniform(.0, .45) + rg.normal(size=3) * .09))) for i in range(46)), Netz(np.zeros((0, 3)), []))
    extra.append((funken, S.glut('#ff7a1a', '#fff0b0', 14.)))
    return dict(gruppe=[(e.fig, h, (.26, 0), drehung)], stimmung='sturm', el=-2, hoehe=1.62, mitte=.90, extra=extra, fuell=1.4)
