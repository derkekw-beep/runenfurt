"""Feuermagier: kahler, von Brandnarben gezeichneter Mann. Die Unterarme sind zu Kohle verbrannt und glühen, in den Händen brennt es.
Verkohlte Robe, Lederharnisch mit Kette, schwerer versengter Fellkragen. Schleudert Feuerbälle aus der Hand; zwischen den Würfen brennt der nächste schon."""
from kit import *
from figuren.teile_e import *


def bau():
    zuege = Gesicht().kantig(1.).alt(.75).nase(.1, .25, .25).braue(.7, .6)
    fig = Mensch('mann', hoehe=1.84, haut=brandhaut(ab=.37, bis=.45, achse=0), formen=zuege, masse={'kopf': 1.18, 'hals': (.85, 1.15), 'hand': 1.42, 'oarm': (1., 1.12), 'uarm': (1., 1.18), 'brust': (1., 1.12, 1.1), 'schluessel': (1.12, 1.1), 'oschenkel': (.93, 1.05), 'uschenkel': (.93, 1.05), 'fuss': 1.15})
    f = fig.h / 1.8
    fig.teil('augen', fig.augen, S.auge('#e07a20', '#b89a80', 1.4))
    robe = versengt('#4b382c', .10, .85)
    hemd(fig, robe, .020, .92, .50, .0)
    hose(fig, S.leder('#2c211a'), .012, 1.5)
    stiefel(fig, S.leder('#2a1f18', boden=.10), .5, .016)
    fig.teil('robe', fig.rock(.62, .035, weite=.20, falten=10, tiefe=.034, ab=.026, zipfel=.16, nv=24, nu=110, schlitz=12), robe, schwung=wehen(.04))
    # Überwurf in Teamfarbe: Brust- und Rückenbahn, unten verbrannt
    tuch = S.tuch(team='haupt')
    for name, bogen, tief, saat in (('bahn_v', (-40, 40), .17, 2), ('bahn_h', (132, 228), .13, 5)):
        fig.teil(name, fig.rock(.60, tief, weite=.21, falten=7, tiefe=.026, ab=.044, bogen=bogen, zipfel=.20, nu=40, nv=22, saat=saat), tuch, schwung=wehen(.045))
    v = fig.koerper.v
    winkel = np.abs(np.degrees(np.arctan2(v[:, 0], -v[:, 1])))
    rumpf = (fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R', 'huefte') > .55) & (v[:, 2] > fig.z(.575)) & (v[:, 2] < fig.G['hals'][0][2]) & ((np.abs(v[:, 0]) < .115 * f))
    fig.teil('latz', fig.huelle(rumpf, .034, .008, 8), tuch, fein=1)
    # Gurtzeug: breiter Gürtel, Kreuzriemen, Kohlenbecken als Schnalle
    leder = S.leder('#3a281b')
    eisen = S.eisen(rost=.9, dunkel='#3b3734')
    fig.teil('gurt', fig.guertel(.605, .075, .014, ab=.050), leder)
    fig.teil('gurt2', fig.guertel(.572, .030, .012, ab=.054), leder)
    bauch = np.array([0, fig.G['bauch'][0][1] - .185 * f, fig.z(.603)])
    trage(fig, 'huefte', [('becken', ring(.052, .012, 24, 8).gedreht('x', 90), eisen), ('kohle', stein((.043, .018, .043), 3, .6, 14), S.lava('#15100e', skala=26., staerke=7., breit=.12)), ('steg', kasten(.10, .012, .014, .004) + kasten(.014, .012, .10, .004), eisen)], bauch, 1.15 * f)
    # Fellkragen, vom Feuer angefressen, darüber eiserner Halsreif mit Kette
    schulter = (fig.g('brust', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'hals') > .5) & (v[:, 2] > fig.G['oarm.L'][0][2] - .075 * f) & (v[:, 2] < fig.G['hals'][0][2] + .035 * f)
    for q in 'LR': schulter &= ~((fig.g('oarm.' + q) > .5) & (fig.laengs('oarm.' + q) > .30))
    decke = fig.huelle(schulter, .042, .010, 10)
    zotte = S.fell('#2a201a', '#5a4636', '#0c0806')
    fig.teil('kragen', decke, zotte)
    pelz(fig, decke, zotte, .140, .0072, 1700, (0, .12, -1), .75, .45, 3)
    hals = fig.G['hals'][0]
    trage(fig, 'brust', [('reif', ring(.108, .017, 40, 8, 1.3).skaliert(1., 1.08, 1.), eisen)], hals + (0, -.012 * f, .030 * f), f, rot('x', 12))
    kette = LEER
    for i, t in enumerate(np.linspace(-1, 1, 25)):
        p = hals + np.array([.150 * t, -.165 - .035 * (1 - t * t), -.045 - .155 * (1 - t * t) ** .8]) * f
        kette = kette + ring(.0135, .0042, 10, 5, 1.).skaliert(1.35, 1, 1).gedreht('x', 90 * (i % 2) + 20).gedreht('y', 55 * t).verschoben(*p)
    fig.starr('kette', kette, 'brust', eisen)
    # Rest eines Barts, Augenbrauen fort; Riemen um die Oberarme
    schopf(fig, S.haar('#17110d', '#3a2c22'), BART, .11, .0045, 700, (0, -.3, -1), .5, .30, .5, 2, 'bart', 40, haengt=True)
    for q in 'LR':
        a, b = fig.G['oarm.' + q]
        for t in (.80, .90): fig.starr('riemen', ring(.062 * f, .010 * f, 22, 6, 1.6).matrix(ausrichten((0, 0, 1), b - a), a + (b - a) * t), 'oarm.' + q, leder)
    # Feuer: beide Hände brennen; über der Rechten wächst der Feuerball (extra 'ball')
    griff = {}
    for q in 'LR':
        g = 1 if q == 'L' else -1
        a, b = fig.G['hand.' + q]
        griff[q] = b + fig.Q0['hand.' + q].T @ v3(-g * .055, 0, -.01) * f
        feuer(fig, ballen('hand.' + q, griff[q], .045 * f, 9, .25 * f, .055 * f, 4 + g, -.4) + [('uarm.' + q, a + (fig.G['uarm.' + q][0] - a) * t, .13 * f, .040 * f, (0, 0, 1)) for t in (.05, .28, .5)], name='handfeuer' + q, saat=7 + g)
    funken(fig, 'hand.R', griff['R'], 9, .13, .55, .007, saat=1)
    funken(fig, 'hand.L', griff['L'], 7, .13, .50, .007, saat=5)
    kern = np.array([0, 0, .13]) * f
    schwebend(fig, 'ballkern', stein(.085 * f, 5, .5, 14), S.lava('#3a1408', '#ff7a1c', 14., 9., .3), 'hand.R', griff['R'], 'ball', 0., kern)
    schwebend(fig, 'ballschein', kugel(.20 * f, 20, 14), schein('#ff6a14', 2.0, .6), 'hand.R', griff['R'], 'ball', 0., kern)
    oben = griff['R'] + (0, 0, 0)
    feuer(fig, [('hand.R', oben, h, b, d) for _, o, h, b, d in ballen('hand.R', oben, 0, 13, .52 * f, .105 * f, 9, -.9)], name='ballfeuer', schluessel='ball', grund=0., saat=11)

    ruhe = Haltung().rumpf(6, dreh=6).kopf(-15).bein('L', vor=14, knie=16, seit=9, ein=-12).bein('R', vor=-10, knie=16, seit=9, ein=-14)
    ruhe.greif('L', (.34, -.50, -.34), (.95, -.25, .15), pol=(.9, .6, -.6)).greif('R', (.30, -.46, -.26), (.95, -.20, .25), pol=(.9, .6, -.6)).faust('L', .30, .15).faust('R', .28, .15)
    ruhe.extra.update(ball=.0)

    # Anschlag: Feuerball hinter der Schulter, die Linke zielt; Wurf über den Kopf, dann schwingt der Arm quer durch
    an = Haltung(ruhe).rumpf(-8, dreh=-40).kopf(-6, dreh=34).bein('L', vor=22, knie=16, seit=8).bein('R', vor=-22, knie=24, seit=10, ein=-30)
    an.greif('R', (.52, .20, .46), (.55, .75, .1), pol=(.9, .8, -.4)).greif('L', (.20, -.86, .18), (.9, -.1, .4), pol=(.8, .2, -1)).faust('L', .05, .05).faust('R', .35, .2)
    an.extra.update(ball=1., wind=.02)
    wurf = Haltung(ruhe).rumpf(6, dreh=8).kopf(-8).bein('L', vor=34, knie=30, seit=8).bein('R', vor=-26, knie=16, seit=8)
    wurf.greif('R', (.10, -.82, .46), (.8, .3, .55), pol=(.9, .3, -.2)).greif('L', (.45, -.30, -.10), (.9, -.3, .2)).faust('R', .05, .0).faust('L', .3, .2)
    wurf.extra.update(ball=1.25, wind=.05)
    aus = Haltung(wurf).rumpf(24, dreh=38).kopf(-24, dreh=-26).greif('R', (-.22, -.90, -.18), (.7, .1, .7), pol=(.9, .3, .2)).greif('L', (.52, .20, -.30), (.6, .6, .3))
    aus.extra.update(ball=.0, wind=-.05)
    nur_sichtbar(fig, 'oarm.L', 'oarm.R', ab_elle=0)
    bodenhaftung(fig, schlaff=('robe', 'bahn'), dick=.32)
    return Einheit(fig, 2.3, satz(ruhe, A.gehen(ruhe, 27, 34, vorlage=7, dreh=9, wiegen=4, wind=.09), (A.folge((0, ruhe), (1, an)), A.folge((0, an), (.28, wurf), (.45, aus), (.62, aus), (1, misch(aus, an, .8)))), A.fallen(ruhe, 'vorn')), halt='windup', schritt=.52)
