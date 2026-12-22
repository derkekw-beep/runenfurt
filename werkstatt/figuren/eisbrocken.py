"""Eisgolem: wandelnder Gletscherbruch mit einem Kamm aus Eisschollen. Im Eis steckt noch der Ritter, der ihm begegnet ist: Schädel, Schwert und Schild. Stößt mit dem Eisdorn der rechten Faust; zersplittert am Ende."""
from kit import *
from figuren.teile_g import *


def gerippe():
    w = Wesen([('huefte', None, (0, 0, .44), (0, 0, .60)), ('brust', 'huefte', (0, 0, .60), (0, -.06, 1.10)), ('kopf', 'brust', (0, -.14, 1.06), (0, -.28, 1.30)),
               ('oarm.L', 'brust', (.38, 0, 1.03), (.54, -.03, .74)), ('uarm.L', 'oarm.L', (.54, -.03, .74), (.58, -.13, .42)), ('hand.L', 'uarm.L', (.58, -.13, .42), (.58, -.18, .22)),
               ('oschenkel.L', 'huefte', (.18, 0, .44), (.23, -.04, .27)), ('uschenkel.L', 'oschenkel.L', (.23, -.04, .27), (.24, .0, .10)), ('fuss.L', 'uschenkel.L', (.24, .0, .10), (.25, -.15, .0))])
    w.fuss = ['fuss.L', 'fuss.R']
    return w


def bau():
    w = gerippe()
    eis, tief, firn = gletscher(), gletscher('#557a8a', '#0f2b3a', .30, .5), gletscher('#a9bfc7', '#4a7080', .75, .2)
    f = w.form
    f('brust', 'kugel', (0, 0, .88), (.25, .19, .28))
    f('huefte', 'kugel', (0, 0, .54), (.20, .15, .14))
    f('oarm.L', 'kapsel', (.34, 0, 1.02), (.54, -.03, .74), .10, .08)
    f('uarm.L', 'kapsel', (.54, -.03, .74), (.58, -.13, .42), .08, .07)
    f('oschenkel.L', 'kapsel', (.17, 0, .44), (.23, -.04, .27), .10, .09)
    w.koerper('kern', tief, .05, .032, .02, 7, schwung=verloeschen)
    s = Stuecke(w, .45, 8)
    b = lambda sx, sy, sz, saat: block(sx, sy, sz, saat, .025, .34, 6)
    # Rumpf: kantige Schollen
    for g, a in ((1, 2), (-1, 6)):
        s.neu('brust', b(.33, .24, .40, a).gedreht('y', g * 12).gedreht('z', g * 16).verschoben(g * .20, -.17, .92), eis)
        s.neu('brust', b(.22, .34, .36, a + 1).gedreht('y', -g * 8).verschoben(g * .32, .03, .90), tief)
        s.neu('huefte', b(.22, .30, .20, a + 2).verschoben(g * .19, 0, .54), eis)
    s.neu('brust', b(.44, .22, .24, 11).verschoben(0, -.14, .68), tief)
    s.neu('brust', b(.52, .26, .48, 12).verschoben(0, .16, .90), eis)
    # Schollenkamm, nach hinten brechend wie eine gefrorene Welle
    rg = np.random.default_rng(9)
    for i, x in enumerate(np.linspace(-.42, .42, 8)):
        l = (.86 - .95 * abs(x) ** 1.15) * rg.uniform(.85, 1.1)
        n = zapfen(l, .125, 20 + i, 5, .05).skaliert(1., .62, 1.)
        s.neu('brust', richte(n, (x * .95, .14, .92), (x * .95, .50, 1), rg.uniform(-14, 14)), eis if i % 3 else firn)
        if i % 2:
            s.neu('brust', richte(zapfen(l * .62, .10, 40 + i, 5, .06).skaliert(1, .7, 1), (x * .8, .26, .84), (x * 1.0, 1.05, 1)), tief)
    # Kopf: Eisblock, aus dem der Schädel des Ritters starrt
    d = np.load(HIER + '/basis/schaedel.npz')
    schaedel = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']])
    m = (schaedel.v.max(0) + schaedel.v.min(0)) / 2
    schaedel = schaedel.verschoben(*-m).skaliert(1.28).gedreht('x', 8).verschoben(0, -.335, 1.215)
    licht = S.glut('#5fc0e8', '#d8f4ff', 3.)
    augen = kugel(.018, 8, 6, (.042, -.420, 1.235)) + kugel(.018, 8, 6, (-.042, -.420, 1.235))
    s.neu('kopf', b(.36, .27, .37, 14).verschoben(0, -.215, 1.215), eis, (schaedel, S.knochen('#a9b2ae', '#5a6a70', '#1c2a30')), (augen, licht))
    s.neu('kopf', b(.35, .32, .15, 15).gedreht('x', 14).verschoben(0, -.255, 1.385), eis)
    for i, (x, y, l) in enumerate(((-.13, -.16, .26), (.0, -.12, .36), (.12, -.17, .28))):
        s.neu('kopf', richte(zapfen(l, .075, 60 + i, 5, .04).skaliert(1, .7, 1), (x, y, 1.33), (x * 1.2, .55, 1)), eis)
    for i, (x, l) in enumerate(((-.15, .20), (-.105, .12), (.115, .11), (.155, .17))):
        s.neu('kopf', richte(zapfen(l, .028, 65 + i, 5, .04), (x, -.29, 1.08), (0, -.06, -1)), firn)
    # Arme: links Faust mit Schild im Eis, rechts ein langer Dorn
    for q, g in (('.L', 1), ('.R', -1)):
        s.neu('oarm' + q, b(.27, .30, .28, 16 + g).gedreht('y', -g * 26).verschoben(g * .45, 0, .95), eis)
        for i, (r, h, z) in enumerate(((.10, .34, (.75, 0, 1)), (.085, .26, (1, .5, .8)), (.085, .25, (1, -.45, .9)))):
            s.neu('oarm' + q, richte(zapfen(h, r, 70 + i + g, 5, .05), (g * .46, .02 * i, .98), (g * z[0], z[1], z[2])), firn if i == 0 else tief)
        s.neu('uarm' + q, b(.23, .25, .36, 24 + g).gedreht('x', -14).verschoben(g * .565, -.08, .59), eis)
        for i in range(3 if g < 0 else 0):
            s.neu('uarm' + q, richte(zapfen(.24 - .03 * i, .055, 80 + i + g, 5, .05), (g * .64, -.03 - .02 * i, .70 - .11 * i), (g * 1, .35, .55)), firn)
        s.neu('oschenkel' + q, b(.24, .28, .22, 28 + g).verschoben(g * .215, -.02, .36), tief)
        s.neu('uschenkel' + q, b(.27, .30, .23, 32 + g).verschoben(g * .24, -.01, .20), eis)
        s.neu('fuss' + q, b(.31, .43, .13, 36 + g).verschoben(g * .245, -.08, .063), firn)
    s.neu('hand.L', b(.27, .28, .24, 41).verschoben(.58, -.16, .33), eis)
    s.neu('hand.R', b(.24, .25, .22, 42).verschoben(-.58, -.15, .36), eis)
    s.neu('hand.R', richte(zapfen(.62, .105, 43, 6, .02), (-.58, -.15, .36), (0, -.62, -.42)), eis)
    s.neu('hand.R', richte(zapfen(.36, .065, 44, 5, .05), (-.52, -.18, .36), (.16, -.62, -.30)), firn)
    s.neu('hand.R', richte(zapfen(.30, .065, 45, 5, .05), (-.64, -.18, .34), (-.2, -.62, -.36)), tief)
    # Schild und Schwert des Ritters
    rost = S.eisen(rost=.9, dunkel='#3d4144')
    sch = R.rundschild(.31, .075, True, rost)
    lage = rot('z', 66) @ rot('x', -10)
    teile = [(n.matrix(lage, (.715, -.13, .55)), st) for _, n, st, *_ in sch if len(n.v)]
    s.neu('uarm.L', teile[0][0], teile[0][1], *teile[1:])
    schwert = R.schwert(.85, .062, .22, .18, eis=rost, zier=S.bronze(rost=.6))
    lage = rot('y', 148) @ rot('x', 14)
    teile = [(n.skaliert(1.15).matrix(lage, (-.34, .10, 1.46)), st) for _, n, st, *_ in schwert]
    s.neu('brust', teile[0][0], teile[0][1], *teile[1:])
    s.fertig()
    # steif gefrorene Reste des Waffenrocks
    team = S.tuch(team='haupt')
    haengetuch(w, 'rock_v', lappen(.46, .42, 4, .035, .28, 1), 'huefte', (0, -.215, .60), team, 0, .7, .012)
    haengetuch(w, 'rock_h', lappen(.50, .44, 4, .035, .28, 2), 'huefte', (0, .225, .60), team, 180, .7, .012)
    haengetuch(w, 'umhang', lappen(.62, .66, 5, .05, .32, 3, 22, 14, .85), 'brust', (.02, .40, 1.06), team, 180, .6, .012)
    w.h = 1.50

    ruhe = (Haltung()
            .dreh('brust', 'x', 8).dreh('kopf', 'x', -6).dreh('oarm.R', 'x', -6).dreh('oarm.L', 'x', -14).dreh('uarm.L', 'x', -16)
            .dreh('oschenkel.L', 'x', -8).dreh('uschenkel.L', 'x', 10).dreh('fuss.L', 'x', -2))
    zurueck = (Haltung(ruhe)
               .dreh('brust', 'z', -44).dreh('brust', 'x', -4).dreh('kopf', 'z', 38).dreh('oarm.R', 'x', 62).dreh('oarm.R', 'y', 12)
               .dreh('uarm.R', 'x', -84).dreh('oarm.L', 'x', -30).dreh('uarm.L', 'x', -30).dreh('oschenkel.R', 'x', 16).dreh('oschenkel.L', 'x', -10)
               .dreh('uschenkel.L', 'x', 14))
    stoss = (Haltung(ruhe)
             .dreh('brust', 'z', 42).dreh('brust', 'x', 18).dreh('kopf', 'z', -34).dreh('kopf', 'x', -12).dreh('oarm.R', 'x', -84)
             .dreh('oarm.R', 'y', -8).dreh('uarm.R', 'x', 26).dreh('oarm.L', 'x', 40).dreh('uarm.L', 'x', -30).dreh('oschenkel.L', 'x', -34)
             .dreh('uschenkel.L', 'x', 40).dreh('fuss.L', 'x', -6).dreh('oschenkel.R', 'x', 26).dreh('uschenkel.R', 'x', 8).dreh('fuss.R', 'x', -34))
    stoss.ort = v3(0, -.12, 0)

    def stehen(t):
        return Haltung(ruhe).dreh('brust', 'x', 1.5 * np.sin(TAU * t)).dreh('kopf', 'z', 3 * np.sin(TAU * t))
    schlag = A.folge((0, ruhe), (1, zurueck)), A.folge((0, zurueck), (.36, stoss), (.58, stoss), (1, misch(stoss, ruhe, .7)))
    return Einheit(w, 2.15, {'idle': (4, stehen), 'walk': (8, nach(stapfen(ruhe, 15, 24, 9, 13, 10, 2), lambda k: k.dreh('uarm.R', 'x', -24))), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerbrechen(ruhe))}, schritt=.32)
