"""Barbarenlager: großes Firstzelt aus Fellen und Segeltuch mit gekreuzten Tierkopfgiebeln, halbrunde Palisade dahinter, Lagerfeuer, Schilde und Beute davor."""
from figuren.teile_lager import *
B0, T0, H0 = 1.42, 1.34, 1.36
ZELT = (.14, .20, 0)       # Ort des Zelts
FEUER = (-.70, -.78, 0)


def tierkopf(saat=0):
    """Geschnitzter Wolfskopf am Giebelbalken, schaut nach -y, Hals nach unten."""
    P = [(0, .06, -.16), (0, .05, -.02), (0, -.01, .08), (0, -.12, .10), (0, -.24, .055)]
    k = rohr(P, [.052, .058, .070, .050, .030], 9, 16, .8)
    u = rohr([(0, -.02, .03), (0, -.12, .015), (0, -.20, -.02)], [.036, .026, .014], 7, 8, .8)
    o = summe([rohr([(s * .035, .02, .13), (s * .060, .05, .20), (s * .055, .10, .25)], [.022, .018, .003], 6, 8) for s in (-1, 1)])
    return (k + u + o).genarbt(.008, 16, saat)


def felle(kaputt):
    """Felle über First und Schultern des Zelts, darunter das gestreifte Segeltuch in Teamfarbe."""
    f1, f2 = S.fell('#5a4632', '#8a7050', '#20160e'), S.fell('#6e6252', '#a39680', '#2c241a')
    T = []
    for i, (y, breit, tief, st) in enumerate(((-.44, .40, .50, f1), (.14, .50, .40, f2), (.60, .36, .54, f1))):
        if kaputt and i == 1: continue
        g = []
        for u in np.linspace(-1, 1, 17):
            sp = []
            for v in np.linspace(-1, 1, 27):
                a = abs(v) * tief * (1 - .16 * abs(np.sin(u * 5 + i)) - .22 * u * u)
                sp.append((np.sign(v) * (B0 / 2 * a ** .95 + .05), y + u * breit / 2 * (1 - .22 * abs(v) + .10 * np.sin(v * 7 + i)),
                        H0 * (1 - a) - .075 * H0 * np.sin(np.pi * a) + .045))
            g.append(sp)
        N = gitter(np.array(g)).verdickt(.03)
        zott = []
        for s in (-1, 1):
            zott.append(pelz(N, 520, .13, .011, (s * .8, 0, -.8), i * 3 + s + 1, lambda v, s=s: (v[:, 0] * s > -.01) & (v[:, 2] > .3)))
        T.append((N, st))
        T.append((summe(zott), S.haar('#4a3a2a', '#8a7458') if st is f1 else S.haar('#6a5e4e', '#a89a84')))
    return T


def zelt(kaputt):
    tuch, segel = S.tuch('#7d6f58', '#40362a', dreck=.8), TEAM()
    N = firstzelt(B0, T0, H0, [segel, tuch, segel, tuch, segel], 2, .34, (3,) if kaputt else (), .026, .08, .10 if kaputt else 0.)
    N.append((firstgestaenge(B0, T0, H0, .042, .40, kaputt).genarbt(.008, 9), HOLZ()))
    N += felle(kaputt)
    koepfe = []
    for s in (-1, 1):
        if kaputt and s > 0: continue
        r = norm(v3(-s * B0 / 2 * 1.06, 0, H0 + .06))
        koepfe.append(tierkopf(s).skaliert(1.25).gedreht('y',
                np.degrees(np.arctan2(r[0], r[2])) * .8).verschoben(*(v3(0, -T0 / 2 - .07, H0) + r * .50)))
    N.append((summe(koepfe).genarbt(.004, 20), ALTHOLZ()))
    N.append((wicklung((0, -T0 / 2 - .06, H0 + .01), .085, (0, 1, 0), 4, .016), STRICK()))
    N.append((schaedel((0, -T0 / 2 - .15, H0 - .24), 0, 1.3, 12), S.knochen()))
    geweih = summe([rohr([(s * .05, -T0 / 2 - .12, H0 - .14), (s * .20, -T0 / 2 - .14, H0 - .06), (s * .32, -T0 / 2 - .18, H0 + .10)],
            [.024, .020, .005], 7, 10) + rohr([(s * .20, -T0 / 2 - .14, H0 - .06), (s * .26, -T0 / 2 - .22, H0 - .02)], [.016, .004], 6, 6)
            for s in (-1, 1)])
    N.append((geweih, S.knochen('#9a8762', '#54402a')))
    s_, p_ = leinen_abspannung([((s * B0 * .40, y, H0 * .22), (s * (B0 / 2 + .20), y + .02, .02)) for s in (-1, 1) for y in (-.42, .1, .55)])
    return an(N + [(s_, STRICK()), (p_, HOLZ())], ZELT, -7)


def beiwerk(kaputt):
    T = feuerstelle(.86)
    T = an(T, FEUER)
    spiess = [stamm((-.34, 0, -.05), (-.30, 0, .46), .018, 0, 1), stamm((.34, 0, -.05), (.30, 0, .46), .018, 0, 2),
            stamm((-.42, 0, .42), (.42, 0, .42), .014, 0, 3)]
    braten = rohr([(-.17, 0, .42), (-.05, 0, .42), (.08, 0, .425), (.18, 0, .42)], [.030, .075, .068, .024], 10, 14).genarbt(.012, 12)
    T += an([(summe(spiess), HOLZ()), (braten, S.leder('#6e3a20', '#2a120a', '#a8683c'))], FEUER, 24)
    T += an(schild('rund', .98), (.52, -.98, .23), -16, 1.,
            (-24, 0)) + (an(schild('rund', .92), (.86, -.82, .22), 18, 1., (-26, 6)) if not kaputt else an(schild('rund', .92), (.92, -.98, .05),
            18, 1., (-84, 0)))
    T += an(ohne_namen(R.grossaxt(1.15)), (.30, -.90, .02), 0, .9, (-14, 12)) + an(tonne(.80), (.98, -.36)) + an(kiste(.40, .28, .24, 2),
            (-1.02, -.18), 62)
    speere = [zylinder((x, y, 0), (.02 + x * .1, y * .1, 1.10), .016, .013, 7) for x, y in ((-.18, -.10), (.18, -.08), (0, .18))]
    klingen_ = [klinge(.20, .07, .014).matrix(ausrichten((0, 0, 1), v3(.02 - x * .9, -y * .9, 1.1)), v3(.02 + x * .1, y * .1, 1.09))
            for x, y in ((-.18, -.10), (.18, -.08), (0, .18))]
    T += an([(summe(speere), HOLZ()), (summe(klingen_), S.eisen(rost=.6)), (wicklung((.01, 0, .92), .06, (0, 0, 1), 3, .012), STRICK())],
            (-1.00, -.52), 0, .92)
    return T


def wall(kaputt):
    w = np.radians(np.linspace(-14, 194, 40))
    P = np.stack([1.24 * np.cos(w), .22 + 1.02 * np.sin(w)], 1)
    fehlt = (3, 4, 5, 6, 19, 20) if kaputt else ()
    T = [(palisade(P, .84, .066, 5, fehlt, 5.), HOLZ())]
    if kaputt: T.append((summe([stamm((1.20, .10, .05), (.92, -.42, .12), .06, .2, 4), stamm((1.34, .36, .04), (1.24, -.26, .06), .06, .2, 5),
            stamm((1.12, .30, -.05), (1.10, .26, .34), .062, 0, 6)]), KOHLE()))
    quer = kurve([(1.17 * np.cos(q), .22 + .95 * np.sin(q), .52) for q in np.radians(np.linspace(20 if kaputt else -10, 190, 9))], 40)
    T.append((rohr(quer, .034, 7), HOLZ()))
    T.append((schaedel((-1.22, .02, .86), -20, 1.1) + schaedel((1.20, .42, .86) if not kaputt else (1.0, -.62, .08), 24, 1.1), S.knochen()))
    return T


def koerper(z):
    T = [(dreck(1.44, 11, .06), ERDE())]
    if z == 'truemmer':
        tuch, f = S.tuch('#7d6f58', '#40362a', dreck=.8), S.fell('#5a4632', '#8a7050', '#20160e')
        w = np.radians(np.linspace(-14, 194, 40))
        T += [(palisade(np.stack([1.24 * np.cos(w), .22 + 1.02 * np.sin(w)], 1), .30, .066, 5, (3, 4, 5, 6, 12, 13, 19, 20, 21, 27, 28), 9.),
                KOHLE())]
        T += an([(plane(.74, .36, 3, streck=(1.1, .9)), TEAM()), (plane(.50, .34, 7).verschoben(.46, -.30, .03), tuch),
                (plane(.46, .36, 9).verschoben(-.36, .26, .03), f)], ZELT, 10)
        T += [(summe([stamm((-.80, -.30, .10), (.62, .42, .46), .042, 0, 1), stamm((.86, -.52, .08), (-.24, .60, .44), .042, 0, 2)]), HOLZ()),
                (summe([stamm((-.10, -.78, .06), (.36, .56, .42), .042, 0, 3), stamm((-1.0, .1, .06), (-.42, -.62, .10), .06, .2, 4)]), KOHLE())]
        T += an([(tierkopf(1).skaliert(1.3).gedreht('x', -60), ALTHOLZ())], (.42, -.86, .14), 30) + an(schild('rund', .98), (-.40, -.86, .06), 14,
                1., (-80, 6)) + an(feuerstelle(.86, aus=True), FEUER)
        return T + [(schaedel((.02, -1.02, .09), -14, 1.2), S.knochen())]
    kaputt = z == 'schaden'
    T += wall(kaputt) + zelt(kaputt) + beiwerk(kaputt)
    if kaputt: T.append((summe([stamm((.10, .30, .62), (.74, .10, .80), .030, 0, 8), stamm((.12, .62, .60), (.80, .44, .30), .030, 0, 9)]), KOHLE()))
    T.append((steine((0, 0), 1.35, 20, (.03, .06), 5, .02), S.fels('#5a544a', '#24201c')))
    return T


def bau():
    x, y, _ = FEUER
    f = Flammen(zungen((x, y, .07), .20, .50, 9, 3), 3)
    return Bauwerk(koerper, 1.9, Oben(f, flackern(5), dirs=1), feuer=[(.4, .1, .8), (-.1, .5, 1.2)], licht=[(x, y, .25, .7)])
