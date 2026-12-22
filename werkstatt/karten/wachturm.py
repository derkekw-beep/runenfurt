"""Wachturm: der Bogenschütze steht zwischen den Zinnen im vollen Auszug, feindliche Pfeile stecken im Mauerwerk, darunter hängt das Banner."""
from karten import *
from figuren.aussenturm import schuetze
from figuren.teile_c import bogen_an, bogenschuss, koecher, koerperpunkt, riemen, schulterkragen
from figuren.teile_tuerme import bruchstein, eckstein, moertel, altholz, fuer_karte, gemischt, kragring, rundkrone, rundturm, wandfackel, wappentuch

RAD, H = 1.0, 2.15


def krone():
    """Oberer Teil des Turms in Feldmaß, Mauerwerk wie beim Bergfried."""
    st = bruchstein(.12)
    mauer_, kern = rundturm(RAD, H, saat=2)
    T = gemischt(mauer_, saat=2, moos=.12) + [(kern, moertel()), (kragring(RAD, 20, H + .02, .13, .11, .24, .5), eckstein()), (rundkrone(RAD + .14, H + .02, .20, .34, 8, 4, breit=.38, versatz=22.5), st), (boden_rund(RAD, H + .06, .08), altholz(1))]
    T += wappentuch((0, -RAD - .20, H + .14), .74, 1.00, risse=.20, saat=5, bild=.72)
    for w in (-37, 37): T += [(n.gedreht('z', w), s) for n, s in wandfackel((0, -RAD - .02, H - .62), 1.3, 3)]
    schaft, federn = R.pfeil(.80)[0][1], R.pfeil(.80)[2][1]
    pfeile = summe([(schaft + federn).skaliert(.62).gedreht('x', w).verschoben(0, -RAD - .40, z).gedreht('z', a) for a, z, w in ((-22, H - .28, -70), (24, H - .72, -84), (-52, H + .32, -62))])
    return T + [(pfeile, S.holz('#9a8462', '#4a3a26'))]


def szene():
    f, ruhe, _ = schuetze()
    f.teile = [t for t in f.teile if t.name not in ('bogen', 'griff', 'sehne')]          # hier mit gespannter Sehne und Pfeil
    bogen_an(f, 1.62, .18, .03, (.024, .010), holz=S.holz('#5a3a22'), pfeil=.86)
    leder = S.leder('#4a3020')
    schulterkragen(f, S.kette(), .855, .70, .05, .050, 5, 0, 0, .8, 'kettenkragen')
    riemen(f, (.10, .80), (-.12, .60), leder, .050, .012, .075)
    trage(f, 'huefte', koecher(.50, .062, 9, leder), koerperpunkt(f, -110, .42, .10), 1., rot('y', -14) @ rot('x', 10))
    stand = Haltung().dreh('huefte', 'z', -34).rumpf(2, dreh=-34).kopf(-14, neig=5, dreh=58).bein('L', vor=20, seit=12, knie=18, ein=-4).bein('R', vor=-14, seit=12, knie=10, ein=-24)
    zug = bogenschuss(f, ruhe, stand, (-.03, -.80, 1.46), (-.085, .015, 1.50), (.10, 0, 1))[0](1.)
    k = 1.62
    return dict(gruppe=[(f, zug, (-.20, -1.16, (H + .22) * k), 30, 1.10)], stimmung='sturm', el=-7, hoehe=4.7, mitte=(H + .22) * k + .74, fuell=2.6, glanz=1.1, extra=fuer_karte(krone(), k, (0, 0, 0)))
