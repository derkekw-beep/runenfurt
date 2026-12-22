"""Axtwerfer: Waldhüne mit geschorenen Schläfen, Haarknoten und mächtigem Backenbart, das grobe Tuch über eine Schulter geschlagen; trägt eine gewaltige Doppelaxt auf der Schulter und schleudert sie flach aus der Drehung."""
from figuren.teile_i import *


def wurfaxt():
    """Doppelaxt, so breit wie ein Wagenrad: zwei Mondblätter, eiserne Tülle, armdicker Eschenstiel mit Lederwicklung."""
    eisen, holz = S.eisen('#989b9c', '#42454a', rost=.55), S.holz('#6a4e34', '#2a1b10')
    a = np.radians(np.linspace(-64, 64, 15))
    schneide = np.stack([.045 + .275 * np.cos(a) ** .55 * (.96 + .04 * np.cos(5 * a)), .335 * np.sin(a)], 1)
    rand = [(-.01, -.050), (.075, -.056), (.120, -.110)] + [tuple(p) for p in schneide] + [(.120, .110), (.075, .056), (-.01, .050)]
    blatt = umriss(rand, .042, .009)
    blatt.v[:, 1] *= np.clip(1.08 - blatt.v[:, 0] / .33, .08, 1)
    kopf_ = blatt + blatt.gedreht('z', 180) + zylinder((0, 0, -.085), (0, 0, .085), .042, .038, 14, .008) + dorn_(.13).verschoben(0, 0, .085)
    z = .74
    stiel_ = rohr([(0, 0, -.62), (.008, 0, -.2), (0, 0, .25), (0, 0, z)], [.030, .024, .024, .024], 10, 24, 1.2)
    ringe = summe(ring(.030, .007, 16, 6, 1.7).verschoben(0, 0, q) for q in (-.60, .42, .58))
    return [('axtblatt', kopf_.verschoben(0, 0, z), eisen), ('axtstiel', stiel_, holz), ('axtringe', ringe, S.schwarzstahl(rost=.5)),
            ('axtwickel', R.wickel(-.44, -.12, .0255, 13) + R.wickel(-.06, .12, .0255, 9), S.leder('#33221a'))]


def dorn_(l):
    return drehteil([(.026, 0), (.022, l * .35), (.010, l * .8), (0, l)], 8, deckel=False)


def bau():
    zuege = Gesicht().kantig(.9).braue(.9, .3).nase(.30, .40, .10).wangen(.6, .5).mund(0, 0, .6)

    # Alte Tätowierung auf dem bloßen Wurfarm, verwischtes Blaugrün
    def ranken(b, x, y, z):
        winkel = b.math('MULTIPLY', b.math('ADD', y, .02), 9.)
        welle = b.math('SINE', b.math('ADD', b.math('MULTIPLY', x, 34.), winkel))
        linien = b.stufe(b.math('ABSOLUTE', b.math('ADD', welle, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(16, 3), .5), .9))), .30, .16)
        return b.math('MULTIPLY', linien, b.stufe(x, -.30, -.34))
    haut_ = bemalt(S.haut('#a77f66', '#96523e', '#4c3225', .6, .8, falten=.5), ranken, '#232f30', .75)
    fig = Mensch('mann', hoehe=1.90, haut=haut_, formen=zuege, masse={
        'kopf': 1.04, 'hals': (.60, 1.65), 'schluessel': (1.34, 1.45), 'oarm': (1.05, 1.62), 'uarm': (1.06, 1.58), 'hand': 1.48,
        'brust': (1.05, 1.36, 1.40), 'bauch': (.98, 1.22, 1.28), 'huefte': (1., 1.12), 'oschenkel': (.84, 1.26), 'uschenkel': (.84, 1.30), 'fuss': 1.30})
    finger_eng(fig, .3)
    f = fig.h / 1.8
    team, leder, pelz = S.tuch(team='haupt', dreck=.5), S.leder('#3d2a1c', '#190e08'), S.fell('#3c3126', '#6e5e48', '#15100c')
    fig.teil('augen', fig.augen, S.auge('#5e6a4a', '#c0b49c'))
    # Haarstreifen vom Scheitel in einen Knoten und Zopf, Schläfen geschoren; dicker hängender Schnauzbart
    haar = S.haar('#33261c', '#6e563e')
    m, h = kopfmass(fig)
    x, y, z = kopfraum(fig)
    streifen = (np.abs(x) < .62 - .10 * z) & (z > .25) & (y > -.72) & (fig.g('kopf') > .5)
    kopfhaut = next(t for t in fig.teile if t.name == 'haut')

    def stoppeln(b, x, y, z):
        oben = b.math('MULTIPLY', b.math('SUBTRACT', z, m[2]), 1 / h[2])
        nah = b.math('ADD', oben, b.math('MULTIPLY', b.math('SUBTRACT', y, m[1]), .75 / h[1]))
        return b.math('MULTIPLY', b.stufe(nah, .02, .30), b.math('ADD', .55, b.math('MULTIPLY', b.rausch(260, 2), .6)))
    kopfhaut.stoff = bemalt(kopfhaut.stoff, stoppeln, '#2a211b', .8)
    rg = np.random.default_rng(3)
    ort = fig.koerper.v[streifen][rg.integers(0, streifen.sum(), 210)]
    knoten = m + v3(0, .72, .98) * h
    P = np.stack([ort + (knoten - ort) * t + norm(ort - m) * (.022 * np.sin(np.pi * t) + .006) * f for t in np.linspace(0, 1, 6)], 1)
    fig.starr('schopf', straenge(P, np.interp(np.linspace(0, 1, 6), [0, .2, 1], [.5, 1., .8]) * .0075 * f), 'kopf', haar)
    fig.starr('knoten', (zopf([knoten + v3(0, -.03, .02) * f, knoten + v3(0, .06, .05) * f, knoten + v3(0, .09, -.06) * f, knoten + v3(0, .10, -.24) * f], .026 * f, 4, 44, .5)), 'kopf', haar)
    fig.starr('knotenband', (ring(.034, .012, 16, 7).gedreht('x', 60)).skaliert(f).verschoben(*(knoten + v3(0, .008, .022) * f)), 'kopf', S.leder('#5a3a26'))
    strang = []
    for i in range(300):
        g = 1 if i % 2 else -1
        a = rg.uniform(.02, .52)
        p = np.array([(g * a, -1.10 + a * .24, -.56 - .10 * a), (g * (a + .08), -1.17 + a * .12, -.70), (g * (a + .16), -1.04 + a * .10, -.95 - .2 * a), (g * (a + .18), -.96, -1.12 - rg.uniform(.1, .4) * (1 + a))]) * h + m
        strang.append(p + rg.normal(size=3) * .003 * f)
    fig.teil('schnauzbart', kopfgewicht(fig, straenge(np.stack(strang), np.array([.7, 1.15, .95, .15]) * .0056 * f), 1.4, .3), haar)
    backen = (fig.g('kopf', 'kiefer') > .4) & (np.abs(x) > .50) & (y < .10) & (y > -.85) & (z < -.10 - .25 * (np.abs(x) < .8)) & (z > -1.15)
    fell(fig, haar, fig.koerper, .070, .0055, 420, (0, -.25, -1), backen, 8, .25, .5, 'backenbart')
    brauen(fig, haar, .12, .05, .0052, 120)
    # Kleidung: Hose, Fellschurz, darüber das große Tuch: Rock und Bahn über der linken Schulter
    hose(fig, S.tuch('#4a4030', '#211b13', boden=.3), .016, 1.8)
    fig.teil('tuchrock', fig.rock(.59, .30, weite=.12, falten=12, tiefe=.026, ab=.030, zipfel=.03, nu=84, nv=14), team, schwung=faellt(fig, .035))
    v = fig.koerper.v
    bahn = (fig.g(*RUMPF) > .55) & (v[:, 2] > fig.z(.57)) & (v[:, 2] < fig.G['hals'][0][2] - .02 * f) & (v[:, 0] * .95 + .20 * f > v[:, 2] - fig.z(.62))
    fig.teil('tuchbahn', drapiert(fig, bahn, .030, .011, 12, .016, 8., (1, 0, .8)), team)
    fig.teil('lederhemd', fig.huelle((fig.g(*RUMPF) > .55) & (v[:, 2] > fig.z(.57)) & (v[:, 2] < fig.z(.70)), .016, .008, 6), leder, fein=1)
    kragen = schulterkragen(fig, pelz, .850, .715, .05, .050, 7, 0, .02, .85, 'schulterfell', .012, 56, 8, 5, 84)
    aussen = np.arange(len(kragen.netz.v)) < len(kragen.netz.v) // 2
    ueber = kragen.netz.v[:, 0] > -.01 * f + .03 * f * np.sin(kragen.netz.v[:, 2] * 40)              # nur die linke Schulter
    fell(fig, pelz, kragen.netz, .105, .0088, 640, lambda p: norm(p * (1, 1, 0)) * .6 + (0, 0, -1), aussen & ueber, 6, .4, .5, 'fellzotteln')
    kragen.netz = kragen.netz.teil(ueber)
    fig.teil('gurt', fig.guertel(.598, .115, .020, ab=.046), S.leder('#2e1d13'))
    trage(fig, 'huefte', [('schnalle', ring(.054, .012, 20, 7).gedreht('x', 90) + kasten(.016, .018, .100, .004), S.eisen(rost=.6))], vorn(fig, .598, .074), f)
    trage(fig, 'huefte', tasche(.13, .14, .060, S.leder('#4e3422')), koerperpunkt(fig, 62, .575, .070), f, rot('z', 62))
    # Rechter Wurfarm bloß mit eisernen Reifen, links Lederschiene
    a, b = fig.G['oarm.R']
    fig.starr('oberarmreif', summe(ring(.092, .0095, 26, 7, 2.).verschoben(0, 0, .13 + .030 * i) for i in range(2)).skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a), 'oarm.R', S.eisen(rost=.5))
    schienen(fig, leder, ('uarm',), .022, .22, .95, 'L')
    schienen(fig, S.leder('#4a3020'), ('uarm',), .016, .55, .98, 'R')
    fellstiefel(fig, S.leder('#33221a', boden=.14), pelz, n=300)
    haut_weg(fig, fuesse(fig) | (fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'huefte') > .7))
    fuehre(fig, 'R', wurfaxt(), 1.12, sichtbar='axt')

    # Ruhe: die Axt liegt mit dem Stiel auf der rechten Schulter, das Blatt ragt hinter dem Kopf auf
    ruhe = Haltung().rumpf(8, dreh=-6).kopf(-6, dreh=6).bein('L', vor=14, knie=16, seit=14, ein=-12).bein('R', vor=-8, knie=16, seit=14, ein=-24)
    ruhe.greif('R', (-.02, -.46, .02), (.22, .86, .50), pol=(1, .2, -.7)).arm('L', vor=6, seit=26, beuge=34, ein=20).faust('R').faust('L', .55, .5)
    ruhe.extra['axt'] = 1.
    gang = A.gehen(ruhe, 32, 48, arme=0, vorlage=5, dreh=6, wiegen=6.5, beuge=20, wind=.07)
    # Ausholen: ganz eingedreht, der Leib tief, die Axt an langen Armen hinter der rechten Hüfte
    aus = Haltung(ruhe).dreh('huefte', 'z', -34).rumpf(20, dreh=-62).kopf(-10, dreh=66).bein('L', vor=30, knie=38, seit=13, ein=16).bein('R', vor=-14, knie=52, seit=17, ein=-26)
    aus.greif('R', (.52, .58, -.46), (.80, .62, .06), pol=(1, .3, .2)).mitgreifen('L', -.34, (.6, -.4, -.8)).faust('L')
    durch = Haltung(ruhe).dreh('huefte', 'z', 6).rumpf(16, dreh=-4).kopf(-8, dreh=2).bein('L', vor=42, knie=42, seit=13).bein('R', vor=-28, knie=30, seit=17, ein=-26)
    durch.greif('R', (.42, -.78, -.02), (.80, -.62, .10), pol=(1, .5, .2)).arm('L', vor=-6, seit=50, beuge=46)
    los = Haltung(durch).dreh('huefte', 'z', 20).rumpf(22, dreh=26).kopf(-12, dreh=-24)
    los.greif('R', (-.02, -.96, .20), (-.10, -.98, .16), pol=(1, .5, .2)).arm('L', vor=-30, seit=58, beuge=40).faust('R', .25, .2)
    los.extra['axt'] = 0.
    nach_ = Haltung(los).dreh('huefte', 'z', 14).rumpf(26, dreh=34).kopf(-14, dreh=-34).greif('R', (-.50, -.74, .06), (-.7, -.6, .2), pol=(1, .5, .2)).faust('R', .15, .15)
    fangen = Haltung(ruhe).rumpf(6, dreh=-4).kopf(-6, dreh=2).bein('L', vor=26, knie=26, seit=14).bein('R', vor=-14, knie=22, seit=15, ein=-24)
    fangen.greif('R', (.24, -.86, .26), (.1, -.3, 1), pol=(1, .4, -.3)).faust('R', .15, .1)
    fangen.extra['axt'] = 0.
    wurf = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.22, durch), (.36, los), (.60, nach_), (1, fangen))
    tod = liegt(fig, ruhe, 'hinten', ((.90, .30, -.10), (.9, .4, 0)))
    return Einheit(fig, 2.5, satz(ruhe, gang, wurf, tod, (4, 8, 4, 6, 6)), schritt=.62)
