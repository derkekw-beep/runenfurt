"""Wachturm: der Bogenschütze steht zwischen den Zinnen im vollen Auszug, feindliche Pfeile stecken im Mauerwerk, darunter hängt das Banner."""
from karten import *
from figuren.aussenturm import schuetze
from figuren.teile_c import bogen_an, bogenschuss
from figuren.teile_tuerme import bruchstein, eckstein, moertel, altholz, fuer_karte, kragring, rundkrone, rundturm, wandfackel, wappentuch

RAD, H = 1.0, 2.15


def krone():
    """Oberer Teil des Turms in Feldmaß, Mauerwerk wie beim Bergfried."""
    st = bruchstein(.12)
    mauer_, kern = rundturm(RAD, H, lage=.175, block=.30, saat=2)
    T = [(mauer_, st), (kern, moertel()), (kragring(RAD, 20, H + .02, .13, .11, .24, .5), eckstein()), (rundkrone(RAD + .14, H + .02, .20, .30, 9, 4, weg=(0,), breit=.36, versatz=-90), st), (boden_rund(RAD, H + .06, .08), altholz(1))]
    for w in (-34, 38): T += [(n.gedreht('z', w), s) for n, s in wappentuch((0, -RAD - .20, H + .18), .58, 1.15, risse=.22, saat=50 + w, bild=.9)]
    T += [(n.gedreht('z', 2), s) for n, s in wandfackel((0, -RAD - .02, H - .74), 1.3, 3)]
    pfeile = []
    for a, z, w in ((-12, H - .20, -112), (14, H - .42, -98), (-60, H + .30, -120)):
        for _, n, _s in R.pfeil(.80)[:1] + R.pfeil(.80)[2:]: pfeile.append(n.skaliert(-.62, .62, -.62).verschoben(0, 0, .02).gedreht('x', w + 180).verschoben(0, -RAD - .44, z).gedreht('z', a))
    return T + [(summe(pfeile), S.holz('#9a8462', '#4a3a26'))]


def szene():
    f, ruhe, _ = schuetze()
    f.teile = [t for t in f.teile if t.name not in ('bogen', 'griff', 'sehne')]          # hier mit gespannter Sehne und Pfeil
    bogen_an(f, 1.70, .18, .03, (.024, .010), holz=S.holz('#5a3a22'), pfeil=.86)
    stand = Haltung().dreh('huefte', 'z', -34).rumpf(2, dreh=-34).kopf(4, neig=5, dreh=58).bein('L', vor=20, seit=12, knie=18, ein=-4).bein('R', vor=-14, seit=12, knie=10, ein=-24)
    zug = bogenschuss(f, ruhe, stand, (-.03, -.80, 1.44), (-.085, .015, 1.50), (.10, 0, 1))[0](1.)
    k = 1.62
    return dict(gruppe=[(f, zug, (-.08, -1.02, (H + .24) * k), 32, 1.08)], stimmung='sturm', el=-5, hoehe=3.5, mitte=(H + .24) * k + .62, fuell=2.2, glanz=1.1, extra=fuer_karte(krone(), k, (0, 0, 0)))
