"""Moorschleim (groß): turmhoher Haufen aus zähem Moor, der einen toten Krieger halb verdaut mit sich trägt – Gerippe, Schild, Schwert und zerbrochenes Feldzeichen ragen heraus. Bäumt sich auf und klatscht nieder."""
from kit import *
from figuren.teile_g import *


def bau():
    s = Schleim([('huefte', None, (0, 0, 0), (0, 0, .40)), ('brust', 'huefte', (0, 0, .40), (0, -.04, .85)), ('kopf', 'brust', (0, -.04, .85), (0, -.10, 1.18)),
                 ('oarm.L', 'brust', (.34, -.14, .62), (.56, -.38, .40)), ('uarm.L', 'oarm.L', (.56, -.38, .40), (.58, -.64, .10))], 1.25)
    f = s.w.form
    f('huefte', 'kugel', (0, .05, .13), (.64, .60, .17))
    f('huefte', 'kugel', (0, .08, .36), (.50, .45, .32))
    f('brust', 'kugel', (.02, .06, .70), (.38, .33, .33))
    f('kopf', 'kugel', (.06, .02, 1.02), (.25, .23, .23))
    f('oarm.L', 'kapsel', (.30, -.12, .62), (.56, -.38, .38), .17, .11)
    f('uarm.L', 'kapsel', (.56, -.38, .38), (.58, -.64, .10), .11, .13)
    for x, y, r in ((.52, .34, .20), (-.56, .22, .17), (-.30, -.48, .15), (.16, -.56, .13), (-.18, .58, .18)):
        f('huefte', 'kugel', (x, y, .07), (r, r, .11))
    s.leib(schleimhaut(), weichheit=.17, feinheit=.036, rauh=.030, rauh_skala=4.5, streuung=.14)
    s.glimmen((.70, .66))
    # der Krieger: Oberkörper eines Skeletts, ein Arm greift nach draußen
    h = (Haltung()
         .rumpf(20, dreh=-14).kopf(-26, neig=10, dreh=16).arm('R', vor=118, seit=30, beuge=24, hand=(-30, 0, 0)).arm('L', vor=30, seit=44, beuge=60)
         .faust('R', .3, .2).faust('L', .5, .5))
    n, _ = gerippeteil(h, lambda q: q.g('huefte', 'oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R') < .5)
    s.ding('gerippe', n.verschoben(-.02, -.22, -.42), 'brust', S.knochen('#b3a274', '#5b5030', '#1c1c0e'), liegt=62)
    # Schild in Teamfarbe, Schwert, Helm, Pfeile, Feldzeichen
    rost = S.eisen(rost=1.1, dunkel='#36342c')
    s.dinge([(a, z.matrix(rot('z', 58) @ rot('x', -22), (.40, -.18, .60)), st) for a, z, st, *_ in R.rundschild(.30, .07, True, rost)], 'huefte', liegt=60)
    s.dinge([(a, z.skaliert(1.05).matrix(rot('y', -146) @ rot('x', 24), (-.46, .14, .88)), st) for a, z, st, *_ in R.schwert(.85, .062, .22, .18, eis=rost, zier=S.bronze(rost=.8))], 'huefte', liegt=50)
    kalotte = drehteil([(.150, -.03), (.155, .0), (.140, .07), (.09, .125), (0, .145)], 22, deckel=False).verdickt(.010) + ring(.153, .012, 24, 6, 1.6)
    s.ding('helm', kalotte.gedreht('x', 28).gedreht('y', -34).verschoben(-.20, .20, 1.02), 'brust', rost, liegt=20)
    for i, (p, d) in enumerate((((.24, .30, .80), (.5, .8, .7)), ((.14, .34, .92), (.2, .9, .9)), ((-.34, -.22, .52), (-.9, -.5, .7)))):
        s.dinge([(a, z.skaliert(.9).verschoben(0, 0, -.63).gedreht('x', 180).matrix(ausrichten((0, 0, 1), d), p), st) for a, z, st, *_ in R.pfeil(.70, rost)], 'huefte')
    stange, rand = S.holz('#4a3826'), S.tuch(team='haupt')
    P0, r_ = np.array([.16, .26, .62]), norm(v3(.20, .34, 1))
    mast = rohr([P0 + r_ * t for t in (0, .3, .6, .98)], [.022, .021, .020, .018], 8) + rohr([P0 + r_ * .90 + v3(-.30, .02, .03), P0 + r_ * .90 + v3(.24, -.02, -.04)], .013, 6)
    s.dinge([('mast', mast, stange)], 'brust', liegt=48)
    oben = P0 + r_ * .90
    fahne = lappen(.50, .56, 4, .035, .35, 3, 18, 12, .9)
    s.dinge([('fahne', fahne.verschoben(*(oben + v3(-.03, -.025, 0))), rand)], 'brust', liegt=80)
    w = s.w
    w.h = 1.25

    ruhe = Haltung()
    ruhe.extra.update(hoch=1., vor=.04, welle=.02, lache=0.)
    auf = (Haltung(ruhe)
           .dreh('oarm.L', 'x', -78).dreh('oarm.R', 'x', -70).dreh('uarm.L', 'x', -34).dreh('uarm.R', 'x', -40).dreh('oarm.L', 'y', -16)
           .dreh('oarm.R', 'y', 16))
    auf.extra.update(hoch=1.30, vor=-.16, welle=.05)
    platsch = Haltung(ruhe).dreh('oarm.L', 'x', -34).dreh('oarm.R', 'x', -34).dreh('uarm.L', 'x', -14).dreh('uarm.R', 'x', -14).dreh('brust', 'x', 12)
    platsch.extra.update(hoch=.74, vor=.46, welle=.09)
    nach_ = Haltung(ruhe)
    nach_.extra.update(hoch=.92, vor=.16, welle=.06)

    def wabern(t):
        k = Haltung(ruhe)
        k.extra.update(hoch=1 + .035 * np.sin(TAU * t), vor=.04 + .03 * np.sin(TAU * t + 1.4), welle=.030)
        return k.dreh('brust', 'y', 2 * np.sin(TAU * t))

    def kriechen(t):
        """Schiebt sich in Wellen vor: strecken, überhängen, nachziehen; die Arme krallen abwechselnd."""
        k = Haltung(ruhe)
        a = np.sin(TAU * t)
        k.extra.update(hoch=1 + .13 * np.sin(2 * TAU * t), vor=.12 + .13 * np.sin(2 * TAU * t - 1.1), welle=.05)
        for q, g in (('L', 1), ('R', -1)):
            k.dreh('oarm.' + q, 'x', -20 - 26 * g * a).dreh('uarm.' + q, 'x', -12 + 20 * g * a)
        return k.dreh('brust', 'y', 7 * a).dreh('kopf', 'y', 4 * a)

    def zerfliessen(t):
        k = Haltung(ruhe)
        b = A.weg(t)
        k.extra.update(lache=b, vor=.10 * (1 - b), hoch=1 - .1 * b, welle=.04)
        return k.dreh('oarm.L', 'y', -20 * b).dreh('oarm.R', 'y', 20 * b)
    schlag = A.folge((0, ruhe), (1, auf)), A.folge((0, auf), (.38, platsch), (.55, platsch), (1, nach_))
    return Einheit(w, 1.76, {'idle': (4, wabern), 'walk': (8, kriechen), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, zerfliessen)}, schritt=.55)
