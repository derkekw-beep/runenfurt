"""Wachkiste: die Kiste ist geborsten, der Deckel aufgeschlagen, die Grenzwache steigt über die zersplitterte Vorderwand."""
from karten import *

BREIT, TIEF, HOCH = .80, .56, .86      # halbe Breite, halbe Tiefe, Höhe der Kiste (m)


def kiste():
    """Eisenbeschlagene Kiste: drei heile Wände, zersplitterte Vorderwand, Deckel an der Rückwand hochgeklappt."""
    rg = np.random.default_rng(4)
    holz_, eisen_ = [], []
    lagen = [(i + .5) * HOCH / 4 for i in range(4)]                  # vier liegende Bretter je Wand
    for z in lagen:
        holz_.append(kasten(2 * BREIT, .05, HOCH / 4 - .012, .010).verschoben(0, TIEF, z))
        holz_ += [kasten(.05, 2 * TIEF, HOCH / 4 - .012, .010).verschoben(g * BREIT, 0, z) for g in (1, -1)]
    for x in np.linspace(-BREIT + .09, BREIT - .09, 9):              # Vorderwand: nur spitze Stümpfe, in der Mitte am tiefsten
        k = .10 + .50 * abs(x / BREIT) ** 2.4 + rg.uniform(0, .08)
        stumpf = umriss([(-.085, 0), (.085, 0), (.085, k * rg.uniform(.6, .9)), (.02, k * 1.1), (-.03, k * .8), (-.085, k)], .045, .006)
        holz_.append(stumpf.verschoben(x, -TIEF, 0))
    for gx in (1, -1):                                               # Eckeisen und Bänder
        for gy in (1, -1):
            eisen_.append(kasten(.12, .12, HOCH + .03, .012).verschoben(gx * BREIT, gy * TIEF, HOCH / 2))
        eisen_ += [kasten(.075, 2 * TIEF, .07, .008).verschoben(gx * BREIT, 0, z) for z in (.12, HOCH - .05)]
        eisen_.append(ring(.085, .014, 18, 7).gedreht('y', 90).verschoben(gx * (BREIT + .045), 0, HOCH * .58))
    deckel = summe(kasten(.27, .05, 1.02, .010).verschoben(x, 0, .51) for x in np.linspace(-BREIT + .13, BREIT - .13, 6))
    baender = summe(kasten(.10, .075, 1.05, .010).verschoben(x, 0, .52) for x in (-.52, .52))
    for teil, liste in ((deckel, holz_), (baender, eisen_)):
        liste.append(teil.gedreht('x', -20).verschoben(0, TIEF + .03, HOCH))
    for i in range(7):                                               # weggesprengte Bretter davor
        ort = (rg.uniform(-1.1, 1.1), -TIEF - rg.uniform(.20, .70), .04 + .03 * rg.uniform())
        brett = kasten(.16, .035, rg.uniform(.35, .75), .008).gedreht('x', 86 + rg.normal() * 6)
        holz_.append(brett.gedreht('z', rg.uniform(-80, 80)).verschoben(*ort))
    for i in range(12):                                              # Splitter in der Luft
        s = kasten(.04 + .04 * rg.uniform(), .016, .14 + .20 * rg.uniform(), .004)
        for achse in 'xyz':
            s = s.gedreht(achse, rg.uniform(0, 180))
        holz_.append(s.verschoben((-1) ** i * rg.uniform(.62, 1.05), rg.uniform(.0, .4), rg.uniform(1.0, 2.0)))
    return [(summe(holz_), S.holz('#7a5a3a', '#2f1d10')), (summe(eisen_), S.eisen(rost=.8))]


def szene():
    e = fig('speerwache')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(12, dreh=-10).kopf(0, dreh=8)
    h.bein('L', vor=60, knie=44, seit=8).bein('R', vor=-10, knie=10, seit=9, ein=-18)
    h.greif('R', (.46, -.30, -.10), (-.16, -.20, 1), pol=(1, .4, -.4)).greif('L', (.62, -.42, -.12), (.16, 0, 1), pol=(1, .3, -.8))
    truhe = [(n.gedreht('z', -24), st) for n, st in kiste()]
    return dict(gruppe=[(e.fig, h, (-.06, -.22, .10), 8)], stimmung='sturm', el=9, hoehe=2.55, mitte=1.04, extra=truhe, belichtung=1.25,
                fuell=1.5)
