"""Moorhexe: junge, bleiche Frau mit Geweihkrone, das nasse schwarze Haar bis zur Hüfte, schlammige Lumpen und Moosfladen.
Links ein krummer Ast mit Hirschschädel, die rechte Hand krallt den Fluch heran und schleudert ihn."""
from kit import *
from figuren.teile_e import *


def bau():
    zuege = ernst(Gesicht().wangen(.6, .75).nase(.05, -.2).zug((.62, -.45, -.62), (.40, .7, .34), (-.12, 0, 0)), 1., .3)
    fig = Mensch('frau', hoehe=1.80, haut=S.haut('#b9b2a4', '#8a7f86', '#4a4a42', .45, .55, falten=.10, adern=.7), formen=zuege, masse={'kopf': (1.10, 1.10), 'hals': (1.08, .95), 'hand': (1.45, 1.15), 'finger': (1.75, 1.0), 'oarm': (1.02, .90), 'uarm': (1.04, .88), 'brust': (1., .96), 'bauch': (1.02, .92), 'fuss': 1.05})
    f = fig.h / 1.8
    # Schlamm über den Augen, in Bahnen über Wangen und Kinn gelaufen
    bemalen(fig, [((0, -.8, .08), (.95, .8, .19), '#14130f', .95), ((.40, -.9, -.26), (.07, .5, .40), '#14130f', .9), ((.60, -.8, -.18), (.05, .5, .26), '#14130f', .8), ((0, -.95, -.80), (.06, .5, .24), '#14130f', .9), ((0, -1.1, -.54), (.19, .4, .06), '#2a2024', .8)])
    fig.teil('augen', fig.augen, S.auge('#c8d8a0', '#6a6660', 1.8))
    moor = S.tuch('#34332a', '#15140f', boden=.55, dreck=.8)
    lumpen = S.tuch('#4a4334', '#1e1a13', boden=.5, dreck=.8)
    moos = S.haar('#3d4a22', '#6d7a3a')
    # enges, hochgeschlossenes Leibchen, darüber kreuzweise gewickelte Binden
    hemd(fig, moor, .014, .25, .50, .045)
    v = fig.koerper.v
    for q in 'LR':
        t = fig.laengs('uarm.' + q)
        fig.teil('binde.' + q, fig.huelle(((fig.g('uarm.' + q) > .4) & (t < .86)) | ((fig.g('oarm.' + q) > .4) & (fig.laengs('oarm.' + q) > .55)), .010, .006, 2), S.tuch('#7a705c', '#3a3226', dreck=.9))
        a, b = fig.G['uarm.' + q]
        fig.starr('wickel.' + q, sum((ring((.044 - .014 * s) * f, .0065 * f, 18, 5, 1.6).matrix(ausrichten((0, 0, 1), richt(a, b) + (.16 * (-1) ** i, .1, 0)), a + (b - a) * s) for i, s in enumerate(np.linspace(.12, .84, 8))), LEER), 'uarm.' + q, S.tuch('#695f4b', '#2e281d', dreck=.9))
    hose(fig, moor, .010, 1.6)
    stiefel(fig, S.leder('#33281d', boden=.2), .35, .012)
    # Röcke: drei zerfetzte Lagen, die unterste schleift als Schleppe nach
    rock = fig.rock(.63, .0, weite=.10, falten=8, tiefe=.030, ab=.018, zipfel=.10, nv=24, nu=96, saat=4)

    def schleppe(n):
        t = np.clip(1 - n.v[:, 2] / fig.z(.45), 0, 1) ** 2
        hinten = glattstufe(-.05, .12, n.v[:, 1] / f)
        n.v[:, 1] += t * hinten * .34 * f
        n.v[:, 0] *= 1 - .18 * t * (1 - hinten)
        n.v[:, 2] = np.maximum(n.v[:, 2], .004)
        return n
    fig.teil('rock', schleppe(rock), moor, schwung=wehen(.03))
    fig.teil('rock2', schleppe(fig.rock(.62, .20, weite=.12, falten=7, tiefe=.024, ab=.030, zipfel=.42, nv=20, nu=84, saat=9)), lumpen, schwung=wehen(.035))
    # Teamfarbe: lange zerrissene Schärpe vorn und hinten, dazu der Schulterschleier
    tuch = S.tuch(team='haupt', dreck=.8)
    fig.teil('schaerpe_v', schleppe(fig.rock(.625, .10, weite=.13, falten=5, tiefe=.020, ab=.046, bogen=(-34, 46), zipfel=.34, nu=34, nv=22, saat=12)), tuch, schwung=wehen(.045))
    fig.teil('schaerpe_h', schleppe(fig.rock(.625, .06, weite=.13, falten=6, tiefe=.022, ab=.046, bogen=(120, 240), zipfel=.34, nu=44, nv=22, saat=15)), tuch, schwung=wehen(.045))
    fig.teil('gurt', fig.guertel(.628, .050, .012, ab=.052), S.leder('#2c2118'))
    schultern = (fig.g('brust', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'hals') > .5) & (v[:, 2] < fig.G['hals'][0][2] + .02 * f) & (v[:, 2] > fig.G['oarm.L'][0][2] - (.050 + .055 * np.sin(v[:, 0] / f * 60 + 1)) * f)
    for q in 'LR': schultern &= ~((fig.g('oarm.' + q) > .5) & (fig.laengs('oarm.' + q) > .42))
    schleier = fig.huelle(schultern, .030, .008, 8)
    fig.teil('schleier', schleier, tuch, fein=1)
    fig.teil('schleier_h', fig.umhang(.80, .36, .30, .40, .05, 5, .022, saat=8, zipfel=.30, nu=36), tuch, schwung=wehen(.05))
    pelz(fig, schleier, moos, .11, .0045, 420, (0, 0, -1), .35, .6, 4, 'moos', lambda p: (np.sin(p[:, 0] * 23 / f) + np.sin(p[:, 1] * 31 / f + 2) > .5) * 1.)
    pelz(fig, rock, moos, .11, .0045, 380, (0, 0, -1), .3, .6, 6, 'moos_unten', lambda p: (p[:, 2] < fig.z(.30)) * (np.sin(p[:, 0] * 17 / f) + np.sin(p[:, 1] * 13 / f + 1) > .4))
    # Knochen und Zähne an Schnüren um Hals und Gürtel
    hals = fig.G['hals'][0]
    bein = S.knochen()
    zaehne = LEER
    for t in np.linspace(-1, 1, 13):
        p = hals + v3(.105 * t, -.120 - .040 * (1 - t * t), -.075 - .085 * (1 - t * t) ** .8) * f
        zaehne = zaehne + drehteil([(.0005, -.055 - .02 * (1 - abs(t))), (.007, -.025), (.009, 0), (.004, .010)], 7).skaliert(f).gedreht('y', 25 * t).verschoben(*p)
    fig.starr('zaehne', zaehne, 'brust', bein)
    for i, (w, l) in enumerate(((-38, .20), (-30, .26), (52, .22), (60, .15))):
        p = v3(np.sin(np.radians(w)) * .185, -np.cos(np.radians(w)) * .185, 0) * f + (0, 0, fig.z(.62))
        fig.starr(f'knochen{i}', rohr([p, p + v3(0, -.01, -.05 * f)], .003, 5) + (rohr([(0, 0, 0), (.004, 0, -l * .5), (0, 0, -l)], [.012, .0075, .013], 8, 12)).skaliert(f).verschoben(*(p + v3(0, -.01, -.05 * f))), 'huefte', bein)
    # Haar: in schweren nassen Strähnen über Rücken und Schultern
    haar = S.haar('#12100f', '#2f2a28')
    haarkappe(fig, haar)
    langhaar(fig, haar, 330, .545, .0095, 40, 2, .6)
    # Geweihkrone auf einem Wulst aus Wurzeln und Moos
    m, h = kopfmass(fig)
    W = np.linspace(0, TAU, 40)
    kranz = sum((rohr(np.stack([np.sin(W) * h[0] * (1.10 + .05 * np.sin(W * 5 + i)), -np.cos(W) * h[1] * (1.08 + .05 * np.cos(W * 4 + i * 2)), h[2] * (.46 + .10 * np.sin(W * 3 + i * 2.1) - .10 * np.cos(W))], 1), .0095 * f, 6, deckel=False) for i in range(4)), LEER).verschoben(*m)
    fig.starr('kranz', kranz.genarbt(.003, 40), 'kopf', S.holz('#3e3022', '#17100a'))
    horn = S.knochen('#9c8a6c', '#54412a')
    fig.starr('geweih', geweih(.50 * f, .0175 * f, 4, 5, .72).skaliert(1.18).gedreht('x', 10).verschoben(*(m + h * (0, .05, .62))), 'kopf', horn)
    fig.starr('geweihmoos', R.straehnen(m + h * np.random.default_rng(4).normal(size=(160, 3)) * (.55, .5, .06) + h * (0, 0, .62), np.tile([0, .2, -.4], (160, 1)), .11 * f, .004, 6, 3, .8, .8, 3), 'kopf', moos)
    # Stab: krummer Ast, oben ein Hirschschädel mit kleinen Stangen, Schnüre mit Federn und Knochen
    z1 = .86
    k = 1.12
    ast = R.stiel(-.86, z1, .019, krumm=.05, knorrig=.020, saat=9) + rohr([(0, 0, z1 - .22), (.05, .02, z1 - .10), (.12, .02, z1 - .04), (.15, .0, z1 + .06)], [.013, .011, .008, .002], 7, 12)
    schaedel_, gebiss, hoehlen = tierschaedel(.33)
    lage = lambda n: n.gedreht('x', 28).gedreht('z', -90).verschoben(0, 0, z1 + .05)
    stangen = geweih(.26, .0095, 3, 2, .75).gedreht('x', -24).verschoben(0, .03, .035)
    schnuere = LEER
    federn = LEER
    for i, (w, l) in enumerate(((20, .22), (75, .30), (150, .18), (215, .27), (300, .24))):
        p = v3(np.cos(np.radians(w)) * .045, np.sin(np.radians(w)) * .045, z1 - .06)
        schnuere = schnuere + rohr([p, p + v3(0, 0, -l)], .0028, 5)
        federn = federn + (umriss([(0, -.13), (.016, -.08), (.018, -.02), (0, .01), (-.018, -.02), (-.013, -.08)], .003, .001) if i % 2 else rohr([(0, 0, 0), (.003, 0, -.05), (0, 0, -.10)], [.009, .006, .009], 7, 8)).gedreht('z', w).verschoben(*(p + v3(0, 0, -l)))
    vorher = len(fig.teile)
    gib(fig, 'L', [('stab', ast, S.holz('#4b3b2a', '#17100a', alt=.6)), ('schaedel', lage(schaedel_), bein), ('gebiss', lage(gebiss), S.knochen('#d2c4a2')), ('stangen', lage(stangen), horn), ('schnuere', schnuere, S.leder('#2c2118')), ('federn', federn, S.tuch('#2a2624', '#0f0d0c')), ('stabmoos', R.straehnen(np.random.default_rng(1).normal(size=(70, 3)) * (.03, .03, .05) + (0, 0, z1 - .05), np.tile([0, 0, -1.], (70, 1)), .14, .0045, 6, 3, .6, .9, 2), moos)], k)
    fallenlassen(fig, fig.teile[vorher:], 'L', (.55, -.85), (.12, 0))
    # Fluchlicht: matt in den Augenhöhlen, sammelt sich beim Ausholen in der rechten Hand (extra 'fluch')
    null = Haltung()
    null.boden = False
    c, M = fig.griff('L', null)
    for g in (1, -1):
        p = (c + M @ (lage(kugel(.001, 4, 3, (g * .031, -.030, .0))).v.mean(0) * k) - fig.ts['hand.L']) @ fig.R['hand.L']
        schwebend(fig, f'hohl{g}', kugel(.013, 10, 7), S.glut('#8a5ab8', '#dcc0ff', 4.5), 'hand.L', p)
        schwebend(fig, f'hohlschein{g}', kugel(.036, 14, 10), schein('#7a4aa8', 1.6, .55), 'hand.L', p)
    hand = fig.G['hand.R'][1] + fig.Q0['hand.R'].T @ v3(.065, 0, -.05) * f
    dunst = flamme('#d8b8ea', '#7d4aa0', '#2c1840', 2.2, .75)
    feuer(fig, ballen('hand.R', hand, .035 * f, 11, .26 * f, .055 * f, 3, -.8), dunst, 'fluch', 'fluch', .22, 5, lehnen=5.)
    schwebend(fig, 'fluchkern', stein(.030 * f, 7, .5, 10), S.glut('#a070d0', '#f0dcff', 5.), 'hand.R', hand, 'fluch', .22)

    ruhe = Haltung().rumpf(4, neig=4, dreh=-10).kopf(8, neig=-7, dreh=6).bein('L', vor=6, knie=8, seit=4, ein=-8).bein('R', vor=-6, knie=12, seit=5, ein=-12)
    ruhe.greif('L', (.42, -.54, -.12), (.10, -.04, 1), pol=(.9, .4, -.7)).greif('R', (.18, -.36, -.52), (.55, -.35, .75), pol=(.9, .8, -.4)).faust('L').faust('R', .32, .25)

    def schleichen(t):
        """Gleitet beinahe: kleine Schritte unter dem Rock, der Oberkörper bleibt ruhig, der Kopf hängt nach vorn."""
        h = A.gehen(ruhe, 17, 16, vorlage=7, dreh=9, wiegen=6, rahmen=.05, wind=.09)(t)
        return h.dreh('kopf', 'x', 6)

    # heranziehen: Hand krallt sich neben dem Gesicht zusammen, Leib dreht weg; schleudern: Arm lang nach vorn, Finger gespreizt
    ziehen = Haltung(ruhe).rumpf(10, dreh=-46).kopf(6, dreh=40).bein('L', vor=16, knie=24, seit=6).bein('R', vor=-16, knie=30, seit=8, ein=-24)
    ziehen.greif('R', (.34, -.12, .30), (.35, .30, .9), pol=(.8, .9, .3)).greif('L', (.05, -.68, .10), (.10, -.12, 1), pol=(.9, .3, -.6)).faust('R', .55, .45)
    ziehen.extra.update(fluch=1.3)
    werfen = Haltung(ruhe).rumpf(18, dreh=34).kopf(-10, dreh=-26).bein('L', vor=20, knie=30, seit=6).bein('R', vor=-28, knie=16, seit=8)
    werfen.greif('R', (-.12, -.96, .20), (.75, .10, .55), pol=(.9, .3, -.2)).greif('L', (.42, -.30, .02), (.35, .25, 1), pol=(.9, .7, -.4)).faust('R', -.08, -.1)
    werfen.extra.update(fluch=1.9, wind=-.05)
    nach = misch(werfen, ruhe, .75)
    nach.extra.update(fluch=.2)
    nur_sichtbar(fig, 'oarm.L', 'oarm.R', ab_elle=0)
    bodenhaftung(fig, schlaff=('rock', 'schaerpe', 'moos_unten'), dick=.32)
    return Einheit(fig, 2.3, satz(ruhe, schleichen, (A.folge((0, ruhe), (1, ziehen)), A.folge((0, ziehen), (.38, werfen), (.55, werfen), (1, nach))), A.fallen(ruhe, 'knie')), schritt=.42)
