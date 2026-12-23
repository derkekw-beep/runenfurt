"""Kanonenriese: rußgeschwärzter Hüne mit einem geschmiedeten Belagerungsrohr auf der Schulter, Pulverfass auf dem Rücken, Kugeln im Netz. Feuert aus dem Stand, der Rückstoß wirft ihn zurück."""
from kit import *
from figuren.teile_g import *


def rohr_teile():
    """Bombarde um den Drehpunkt auf der Schulter: Mündung nach −y, Pulverkammer nach +y."""
    leg = rot('x', 90)   # +z → −y
    lauf = drehteil([(0, -.52), (.085, -.52), (.115, -.50), (.118, -.18), (.150, -.13), (.156, .05), (.160, .60), (.158, .80), (.192, .84), (.196, .90), (.176, .92), (.128, .92), (.120, .30), (0, .28)], 30, deckel=False)
    n = np.arctan2(lauf.v[:, 1], lauf.v[:, 0])
    lauf.v[:, :2] *= (1 - .022 * (np.cos(n * 13) > .82))[:, None]
    reifen = summe(ring(r, .020, 30, 7, 1.5).verschoben(0, 0, z) for r, z in ((.118, -.44), (.120, -.30), (.156, -.10), (.158, .08), (.160, .26), (.161, .44), (.161, .62)))
    knauf = kugel((.05, .05, .06), 12, 8, (0, 0, -.56)) + zylinder((0, .10, -.36), (0, .165, -.36), .022, .016, 10)
    buegel = ring(.062, .015, 18, 7).gedreht('x', 90).verschoben(0, -.205, .52) + ring(.062, .015, 18, 7).gedreht('x', 90).verschoben(0, -.19, .08)
    seil = summe(ring(.166, .014, 26, 6).verschoben(0, 0, .155 + .027 * i) for i in range(3))
    schwarz = S.eisen('#5d5f64', '#26272b', rost=.75, rauh=.5)
    farbring = drehteil([(.158, .66), (.171, .665), (.171, .785), (.158, .79)], 30, deckel=False)
    seele = drehteil([(.124, .905), (.119, .40)], 24, deckel=False)
    teile = [(lauf, schwarz, 'rohr'), (reifen, S.eisen(rost=1.1, dunkel='#3c3632'), 'reifen'), (knauf, schwarz, 'knauf'), (buegel, S.eisen(rost=.8), 'buegel'),
             (seil, S.tuch('#8a7550', '#4c3d26'), 'seil'), (farbring, S.teammetall(), 'farbring'), (seele, S.glatt('#060504', .95), 'seele')]
    return [(z.matrix(leg), st, name) for z, st, name in teile]


class Rohr:
    """Lage des Rohrs auf der rechten Schulter. extra: 'rohr' Neigung in Grad, 'stoss' Rückstoß in Metern, 'dreh' Seitenwinkel, 'fall' 0..1 (Tod: rutscht zu Boden)."""
    def __init__(s, fig):
        s.fig = fig
        s.sitz = fig.G['oarm.R'][0] + v3(-.035, .02, .215)

    def lage(s, h, phase=0.):
        M = rot('z', h.extra.get('dreh', 0)) @ rot('x', -h.extra.get('rohr', 0))
        t = s.fig.punkt('brust', s.sitz) + M @ v3(0, h.extra.get('stoss', 0), 0)
        f = h.extra.get('fall', 0)
        if f:
            M = rot('z', h.extra.get('dreh', 0) - 38 * f) @ rot('x', -h.extra.get('rohr', 0) * (1 - f))
            t = t * (1 - f) + v3(-.62, -.25, .175) * f
        return M, t

    def halten(s, h):
        """Beide Hände ans Rohr."""
        s.fig.stell(h)
        M, t = s.lage(h)
        fass_an(s.fig, h, 'R', t + M @ v3(-.03, -.09, -.21), M @ v3(-1, -.25, 0), pol=(1, -.2, -.9))
        return fass_an(s.fig, h, 'L', t + M @ v3(.02, -.52, -.225), M @ v3(1, .2, 0), pol=(.5, -.2, -1))


def bau():
    fig = Mensch('mann', hoehe=1.8, haut=S.haut('#8d6a50', '#7a4636', '#2c211b', .75, 1., falten=.5), formen=formen(Gesicht().unterkiefer(1.1).nase(-.2, 1.2).braue(1.4, .9).wangen(.5, .7).kinn(.3, .9), ((0, -.09, .60), (.12, .10, .08), (0, -.018, 0))),
                 masse={'huefte': (1., 1.24, 1.3), 'bauch': (1., 1.32, 1.42), 'brust': (1.12, 1.45, 1.5), 'hals': (.5, 1.7), 'kopf': .98, 'schluessel': (1.36, 1.5), 'oarm': (1.18, 1.6), 'uarm': (1.18, 1.75), 'hand': 1.75,
                        'oschenkel': (.80, 1.45), 'uschenkel': (.80, 1.5), 'fuss': (1.35, 1.5)})
    f = fig.h / 1.8
    fig.teil('augen', fig.augen, S.auge('#6a5a30', '#a89878'))
    tuch, leder, dunkel, rost = S.tuch(team='haupt'), S.leder('#4e3726', boden=.12), S.leder('#241913', '#0f0a07'), S.eisen(rost=.95, dunkel='#3a3633')
    # Kleidung: Wams in Teamfarbe, darüber versengte Lederschürze
    hemd(fig, tuch, .020, .42, .50, .015, 9)
    fig.teil('rock', fig.rock(.60, .27, weite=.08, falten=9, zipfel=.05, ab=.040, nu=64, nv=14), tuch, schwung=wehe(.02))
    hose(fig, S.tuch('#3d352c', '#1b1612', boden=.3), .016, 1.7)
    stiefel(fig, leder, .62, .022, breit=1.1)
    fig.teil('schuerze', fig.rock(.62, .30, weite=.05, falten=5, tiefe=.012, zipfel=.03, bogen=(-40, 40), nu=28, nv=12, ab=.060, dicke=.012), S.leder('#5b3d26', '#1a100a'), schwung=wehe(.012))
    v = fig.koerper.v / fig.h
    latz = (fig.g('bauch', 'brust', 'huefte') > .5) & (v[:, 1] < -.02) & (v[:, 2] > .55) & (v[:, 2] < .765) & (np.abs(v[:, 0]) < .115 - .15 * np.maximum(v[:, 2] - .66, 0))
    fig.teil('latz', fig.huelle(latz, .036, .012, 12), S.leder('#5b3d26', '#1a100a'), fein=1)
    fig.teil('gurt', fig.guertel(.60, .075, .02, ab=.072), dunkel)
    rumpf = fig.g('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R') > .5
    for name, g in (('riemen1', 1), ('riemen2', -1)):
        fig.teil(name, fig.huelle(rumpf & (np.abs(v[:, 2] - .72 - 1.05 * g * v[:, 0]) < .022) & (v[:, 2] > .59) & (v[:, 2] < .84), .048, .014, 10), dunkel, fein=1)
    # Schulterpolster unter dem Rohr, Eisen am linken Arm
    polster = (fig.g('schluessel.R', 'oarm.R', 'brust', 'hals') > .5) & (v[:, 0] < -.02) & (v[:, 2] > .745) & (fig.laengs('oarm.R') < .40)
    fig.teil('polster', fig.huelle(polster, .055, .03, 12), S.leder('#6e5236', '#2a1b10'), fein=1)
    schienen(fig, rost, ('uarm',), .024, .28, .92)
    # Kopf: Bundhaube und Eisenkappe
    m, h = kopfmass(fig)
    helm(fig, 'haube', S.leder('#3a281b', '#120b07'), zu=1.0)
    trage(fig, 'kopf', [('kappe', drehteil([(1.02, .22), (1.05, .34), (.95, .66), (.62, .95), (.0, 1.06)], 28, deckel=False).verdickt(.07), rost), ('wulst', ring(1.05, .065, 30, 7).verschoben(0, 0, .26), rost)], m + v3(0, 0, .02) * f, tuple(h * 1.13), rot('x', 6))
    haare(fig, S.haar('#1c1410', '#3a2a20'), .028, .006, 220, 'unten', 'bart', krause=.5)
    # Pulverfass auf dem Rücken, Kugelnetz an der Hüfte
    hinten = fig.koerper.v[rumpf & (np.abs(v[:, 2] - .70) < .05), 1].max()
    trage(fig, 'brust', R.fass(.50, .175, S.holz('#50371f', '#1f130a'), rost), (.10 * f, hinten + .17 * f, .70 * fig.h), f, rot('y', 62) @ rot('x', 4))
    seite = fig.koerper.v[(fig.g('huefte', 'oschenkel.L') > .5) & (np.abs(v[:, 2] - .52) < .03), 0].max()
    kugeln = summe(kugel(.078, 14, 10, p) for p in ((0, 0, 0), (.02, -.13, .03), (.03, -.05, -.13)))
    netz = summe(rohr([(0, -.05, .30), (.09, y, .07), (.11, y * 1.1, -.08), (.03, y * .6, -.22)], .008, 6, 14) for y in (-.21, -.12, -.03, .06)) + ring(.105, .008, 20, 5).skaliert(1, 1.4, 1).verschoben(.02, -.07, .04) + ring(.10, .008, 20, 5).skaliert(1, 1.3, 1).verschoben(.03, -.06, -.10)
    trage(fig, 'huefte', [('kugeln', kugeln, S.schwarzstahl(rauh=.55, rost=.5)), ('netz', netz, S.tuch('#7a6644', '#3c2f1c'))], (seite + .10 * f, .05 * f, .485 * fig.h), f)
    # das Rohr
    r = Rohr(fig)
    for netz_, st, name in rohr_teile():
        ding(fig, name, netz_.skaliert(1.08 * f), st, r.lage)
    blitz = kugel((.15, .34, .15), 26, 18, (0, -.22, 0))
    blitz = blitz.verformt(lambda v: v * (1 + .55 * fraktal(v, 7., 3, 4)[:, None] * np.array([1.2, .5, 1.2])))
    ding(fig, 'blitz', blitz, S.glut('#ff7a1c', '#ffe2a0', 9., 5.), lambda h, p: (r.lage(h)[0] * max(1e-4, h.extra.get('feuer', 0)), r.lage(h)[1] + r.lage(h)[0] @ v3(0, -1.04 * f, 0)))

    ruhe = (Haltung()
            .rumpf(8, dreh=-24).kopf(-4, neig=12, dreh=20).faust('L', .35, .1).faust('R', .4, .2).bein('L', vor=20, knie=20, seit=11)
            .bein('R', vor=-14, knie=16, seit=13, ein=-18))
    ruhe.extra.update(rohr=20, stoss=0, dreh=0, feuer=0)
    ziel = Haltung(ruhe).rumpf(10, dreh=-30).kopf(2, neig=14, dreh=24).bein('L', vor=36, knie=42, seit=13).bein('R', vor=-20, knie=30, seit=14, ein=-20)
    ziel.extra.update(rohr=3)
    knall = Haltung(ziel).rumpf(-14, dreh=-34).kopf(6, neig=16, dreh=26).bein('L', vor=30, knie=22, seit=13).bein('R', vor=-26, knie=34, seit=14, ein=-20)
    knall.extra.update(rohr=17, stoss=.17, feuer=1.)
    aus = Haltung(knall)
    aus.extra.update(rohr=22, stoss=.12, feuer=0)
    sinkt = aufliegen(fig, A.fallen(ruhe, 'vorn'), fuesse=55)

    def gang(t):
        k = A.gehen(ruhe, 22, 34, vorlage=7, dreh=5, wiegen=7, seit=11, beuge=16, wind=.02)(t)
        k.extra.update(rohr=24 + 4 * np.sin(2 * TAU * t + .6), dreh=3 * np.sin(TAU * t))
        return r.halten(k)

    def tod(t):
        k = sinkt(t)
        k.extra['fall'] = A.weg(np.clip((t - .15) / .7, 0, 1))
        return k
    anims = satz(ruhe, gang, (nach(A.folge((0, ruhe), (1, ziel)), r.halten), nach(A.folge((0, ziel), (.12, knall), (.34, aus), (.6, aus), (1, ziel)), r.halten)), tod, (4, 8, 4, 5, 6))
    anims['idle'] = (4, nach(anims['idle'][1], r.halten))
    return Einheit(fig, 3.2, anims, halt='windup', schritt=.44, ppu=48)
