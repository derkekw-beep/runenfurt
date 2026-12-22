"""Werwolfkäfig: Eisenkäfig auf schwerem Schlitten, mit Ketten verzurrt und halb verhängt; dahinter drängt ein Werwolf gegen die Stäbe."""
from figuren.teile_lager import *
from figuren import zwingerwolf
B0, T0, U0, H0 = 1.46, 1.08, .30, 1.28     # Breite, Tiefe, Bodenhöhe, Käfighöhe


def schlitten(kaputt):
    kufen = []
    for y in (-T0 / 2 + .06, T0 / 2 - .06):
        P = kurve([(-B0 / 2 - .40, y, .34), (-B0 / 2 - .30, y, .12), (-B0 / 2 - .06, y, .06), (0, y, .055), (B0 / 2 + .16, y, .06)], 26)
        kufen.append(rohr(P, .062, 8, None, .8))
    quer = summe([balken((x, -T0 / 2 - .06, .17), (x, T0 / 2 + .06, .17), .11) for x in (-.62, 0, .62)])
    zug = rohr([(-B0 / 2 - .38, -T0 / 2 + .06, .32), (-B0 / 2 - .44, 0, .33), (-B0 / 2 - .38, T0 / 2 - .06, .32)], .035, 8, 9)
    boden_ = bretter(T0, B0 + .06, U0 - .04, .18, .07, 4, (5,) if kaputt else ()).gedreht('z', 90)
    T = [(summe(kufen).genarbt(.006, 9) + quer + zug, HOLZ()), (boden_, S.holz('#6e5840', '#33251a', achse=0))]
    T.append((summe([kasten(.10, .15, .02, .005).verschoben(x, y, .125) for x in (-.62, 0, .62) for y in (-T0 / 2 + .06, T0 / 2 - .06)]),
            ROSTEISEN()))
    T.append((kette((-B0 / 2 - .42, -.20, .32), (-1.16, -.74, .03), .10, .06, .014) + kette((-1.16, -.74, .03), (-.86, -.98, .03), 0, .06, .014),
            ROSTEISEN()))
    return T


def stab(x, y, z0, z1, biegung=0., richtung=(0, -1, 0), r=.018):
    """Gitterstab, in der Mitte ausgebeult."""
    d = np.asarray(richtung, float)
    return rohr([v3(x, y, z0), v3(x, y, z0 * .6 + z1 * .4) + d * biegung, v3(x, y, z0 * .4 + z1 * .6) + d * biegung, v3(x, y, z1)], r, 7, 12)


def gitter_(kaputt):
    """Eckpfosten, Rahmen und Stäbe; vorn sind zwei Stäbe von innen verbogen."""
    x, y, z0, z1 = B0 / 2, T0 / 2, U0, U0 + H0
    T = [kasten(.085, .085, H0, .012).verschoben(a * x, b * y, (z0 + z1) / 2) for a in (-1, 1) for b in (-1, 1)]
    for z in (z0 + .04, z0 + H0 * .52, z1 - .03):
        h = .075 if z != z0 + H0 * .52 else .05
        T += [kasten(B0, .055, h, .010).verschoben(0, b * y, z)
                for b in (-1, 1) if b > 0 or h > .05] + [kasten(.055, T0, h, .010).verschoben(a * x, 0, z) for a in (-1, 1)]
    rahmen = summe(T)
    n = 7
    st = []
    for i in range(1, n):
        u = -x + B0 * i / n
        beule = {3: .13, 4: .10}.get(i, .0)
        st.append(stab(u + {3: -.07, 4: .07}.get(i, 0), -y, z0, z1, beule))
        st.append(stab(u, y, z0, z1))
    for i in range(1, 6):
        v = -y + T0 * i / 6
        st += [stab(-x, v, z0, z1, .03 * (i % 2), (-1, 0, 0)), stab(x, v, z0, z1, .10 if kaputt and i in (2, 3) else 0., (1, 0, 0))]
    dach = [rohr([(-x, -y + T0 * i / 5, z1), (0, -y + T0 * i / 5, z1 + .03), (x, -y + T0 * i / 5, z1)], .020, 6, 9)
            for i in (2.3, 3.2, 4.1)] + [kasten(.07, T0 + .05, .035, .008).verschoben(a, 0, z1 + .03) for a in (-.50, .50)]
    dorn = [zylinder((a * x, b * y, z1), (a * x * 1.02, b * y * 1.03, z1 + .20), .035, .003, 8) for a in (-1, 1) for b in (-1, 1)]
    return [(rahmen + summe(dach) + summe(dorn), S.schwarzstahl(rost=1.)), (summe(st), S.eisen(farbe='#77797c', dunkel='#3a3a3c', rost=1.))]


def verhang(kaputt):
    """Plane in Teamfarbe über dem hinteren Drittel des Dachs, an der rechten Seite herabhängend."""
    z1 = U0 + H0 + .06
    x0, x1 = -.60, B0 / 2 + .03
    bahn = []
    for v in np.linspace(0, 1, 26):       # quer zum Wagen: hinten → vorn
        y = T0 / 2 + .02 - v * T0 * .46
        sp = []
        for u in np.linspace(0, 1, 30):
            s = u * (x1 - x0 + .86)
            if s < x1 - x0: p = (x0 + s + .03 * np.sin(v * 7), y,
                    z1 + .05 * abs(np.sin(s * 5.2)) * .4 - .045 * np.sin(np.pi * ((v * 2.3 + .1) % 1)) + .014 * np.sin(s * 20 + v * 9))
            else: q = s - (x1 - x0); p = (x1 + .035 + .035 * np.sin(v * 15 + q * 3) * (q / .6 + .2), y + .02 * np.sin(q * 9), z1 - .01 - q)
            sp.append(p)
        bahn.append(sp)
    hinten = haengetuch((x0 + .02, T0 / 2 + .05, z1 - .01), (x1, T0 / 2 + .05, z1 - .01), .5, 3, .2, .02)
    T = [(gitterlappen(bahn, 6, .20 if not kaputt else .46, .014, .03 if not kaputt else .16), TEAM()), (hinten, TEAM())]
    T += an(standarte((0, 0, 0), 1.95, .50, .78, 0, 3, True, 0, .03), (B0 / 2 + .16, T0 / 2 - .10), -6) if not kaputt else []
    T.append((seil([(x0 + .10, -T0 / 2 - .04, z1 - .05), (x0 + .12, 0, z1 + .06), (x0 + .10, T0 / 2 + .04, z1 - .02)],
            .014) + seil([(x1 - .16, -T0 / 2 - .04, z1 - .03), (x1 - .15, 0, z1 + .06), (x1 - .16, T0 / 2 + .04, z1 - .02)], .014), STRICK()))
    return T


def ketten(kaputt):
    """Kette vor dem Tor mit dickem Schloss, davor die Reste der Mahlzeiten."""
    y, z0 = -T0 / 2 - .05, U0
    m = z0 + H0 * .30
    T = [kette((-B0 / 2, y, m + .10), (.02, y - .02, m), .05, .062,
            .015)] + ([kette((.02, y - .02, m), (B0 / 2, y, m + .12), .05, .062, .015)] if not kaputt else [kette((.02, y - .02, m),
            (.10, y - .16, .10), .0, .062, .015)])
    schloss = [(kasten(.16, .07, .17, .02).verschoben(.02, y - .035, m), S.bronze(rost=.6)),
            (ring(.055, .014, 16, 6).gedreht('x', 90).verschoben(.02, y - .035, m + .10), ROSTEISEN())]
    knochen_ = schaedel((-.74, -.90, .08), 24, 1.1) + summe([knochenstueck((x, yy, .04), (x + .16 * np.cos(w), yy + .16 * np.sin(w), .05), .013)
            for x, yy, w in ((-.56, -1.0, .4), (-.60, -.86, 2.3), (.34, -.80, 1.), (.66, -.92, -.5))])
    fleisch = stein((.10, .07, .05), 4, .4, 12).verschoben(.24, -.98, .05)
    return [(summe(T), ROSTEISEN()), (knochen_, S.knochen()), (fleisch, S.haut('#6a2a22', '#4a1814', '#240c0a', falten=.6, glanz=.3))] + schloss


def koerper(z):
    T = [(dreck(1.38, 14, .05), ERDE())]
    if z == 'truemmer':
        seite = [(n.verschoben(0, T0 / 2, -U0).gedreht('x', 90), s) for n, s in gitter_(True)]
        T += an([(Netz(n.v * (1, 1, .30), n.f), s) for n, s in seite], (.05, .62, .10), 8, .92, (4, 3)) + schlitten(True)[:2]
        T += [(plane(.52, .20, 3, streck=(1.3, .8)).verschoben(.46, .10, .20), TEAM()),
                (summe([balken((-.9, -.62, .06), (-.2, -.86, .10), .11), balken((.3, -.80, .08), (.92, -.42, .14), .10)]), KOHLE())]
        return T + [(schaedel((-.74, -.90, .08), 24, 1.1), S.knochen()), (kette((-.6, -.95, .03), (.25, -1.02, .03), 0, .062, .015), ROSTEISEN())]
    kaputt = z == 'schaden'
    T += schlitten(kaputt) + gitter_(kaputt) + verhang(kaputt) + ketten(kaputt)
    # Stroh auf dem Käfigboden
    rg = np.random.default_rng(3)
    w = np.c_[rg.uniform(-.66, .66, 150), rg.uniform(-.48, .48, 150), np.full(150, U0 + .01)]
    T.append((R.straehnen(w, np.c_[rg.normal(size=(150, 2)), np.full(150, .08)], .24, .010, 4, 3, .4, .5, 2), S.haar('#54472c', '#80704a')))
    if kaputt: T.append((summe([balken((.84, -.86, .06), (1.18, -.30, .08), .08), stamm((-.95, -.42, .05), (-.60, -.66, .06), .03, 0, 4)]), KOHLE()))
    return T


def wolf():
    """Der Gefangene: halb aufgerichtet am Gitter, rüttelt daran und schlägt nach draußen."""
    e = zwingerwolf.bau()
    f = e.fig
    for t in f.teile:       # heller Pelz an Kopf und Schultern, damit er sich hinter dem Gitter abhebt
        if t.name in ('maehne', 'backenfell', 'schulterfell', 'armfell'): t.stoff = S.haar('#6e6252', '#beb09a')
    basis = Haltung(e.anims['idle'][1](0)).rumpf(20, dreh=-14).kopf(-20, dreh=16).setz('kiefer').dreh('kiefer', 'x', 22)
    basis.bein('L', vor=62, knie=84, seit=22, ein=-10).bein('R', vor=30, knie=74, seit=20, ein=-10)
    basis.greif('L', (.30, -.46, .34), (0, 0, 1), pol=(1, .3, -.4)).faust('L', .75, .6)

    def ruettelt(t):
        """Links krallt er sich fest, rechts greift die Pranke zwischen den Stäben hindurch ins Freie."""
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        k = Haltung(basis).rumpf(20 + 7 * s, dreh=-14 + 6 * c, neig=4 * s).kopf(-20 - 8 * s, dreh=16 + 12 * c).setz('kiefer').dreh('kiefer', 'x',
                22 + 12 * s)
        k.greif('R', (.02 + .10 * c, -.90 - .08 * s, -.02 + .10 * s), (.6, -.5, .6), 'welt', (1, .1, .3)).faust('R', .25 + .15 * c, .1)
        return k
    return f, ruettelt


def bau():
    f, ruettelt = wolf()
    return Bauwerk(koerper, 1.85, Oben(f, {'idle': (6, ruettelt)}, (-.02, -.16, U0 + .01), .80, dirs=1), feuer=[(.4, .1, 1.2), (-.5, -.3, .5)])
