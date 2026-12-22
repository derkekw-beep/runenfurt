"""Kriegstrommler: ein Schlegel fällt eben aufs Fell, der andere steht hoch; hinter ihm marschieren die Banner."""
from karten import *


def szene():
    e = fig('trommelschlaeger')
    h = Haltung(e.anims['walk'][1](.26)).rumpf(-8, dreh=8).kopf(12, dreh=-14)
    b1, t1 = banner_stange(-1.45, 3.4, 3.1, 8), banner_stange(1.55, 4.2, 3.3, -6)
    return dict(gruppe=[(e.fig, h, (.0, 0), 22)], stimmung='burg', el=9, hoehe=2.12, mitte=1.12, extra=b1 + t1, fuell=1.5, saat=6)


def banner_stange(x, y, hoch, neigt):
    """Feldzeichen: Stange mit Querholz, zerrissene Bahn, Rinderschädel obenauf."""
    holz = zylinder((0, 0, 0), (0, 0, hoch), .035, .030, 8) + zylinder((-.42, 0, hoch - .25), (.42, 0, hoch - .25), .024, .022, 8)
    u, v = np.linspace(-1, 1, 14), np.linspace(0, 1, 20)
    P = np.array([[(.38 * a, .05 * np.sin(a * 3 + b * 5) - .02, hoch - .27 - 1.25 * b * (1 - .10 * np.sin(a * 11 + 1))) for b in v] for a in u])
    tuch = gitter(P).verdickt(.01)
    hoerner = summe([rohr([(0, 0, hoch + .06), (g * .16, 0, hoch + .10), (g * .27, -.02, hoch + .28)], [.040, .032, .006], 8, 12) for g in (1, -1)]) + kugel((.075, .09, .13), 12, 9, (0, -.05, hoch))
    setz = lambda n: n.gedreht('y', neigt).verschoben(x, y, 0)
    return [(setz(holz), S.holz('#4a3726')), (setz(tuch), S.tuch(team='haupt')), (setz(hoerner), S.knochen())]
