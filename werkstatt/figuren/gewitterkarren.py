"""Sturmkanone: schwerer Karren mit grünspanigem Kupferrohr, um das dicke Wicklungen liegen, hinten zwei Funkenspulen auf Porzellan, vorn zwei Fanghörner.
Ein Lenker in Brandschürze und Lederhaube stemmt sich gegen die Schubstange und legt den Schalthebel um."""
from figuren.teile_i import *
from figuren.teile_geraet import Geraet, WEG, gezimmert, rad

RAD, BETT = .56, .60                                        # Radhalbmesser, Höhe der Lafette (m)
ACHSE = v3(0, -.06, RAD)
ROHR = v3(0, -.10, 1.06)                                    # Lager des Rohrs
STANGE = v3(.34, 1.10, .98)                                 # Schubstange hinten
HEBEL = v3(-.34, .74, .92)                                  # Drehpunkt des Schalthebels
STAND = v3(.0, 1.60, 0)
MITTE = v3(0, -.26, 0)
KUPFER = dict(farbe='#8a5434', dunkel='#3a2418', rost=.10, rauh=.40)


def gruenspan():
    """Altes Kupfer: braunrot, in den Vertiefungen und in Läufern grünspanig."""
    b = S.Bau('gruenspan')
    grob, fein, mulde = b.rausch(4, 5, .65), b.rausch(38, 4), b.hoehlung(.05)
    c = b.misch(b.stufe(fein, .35, .70), '#9a5f3c', '#5a3422')
    alt = b.math('MAXIMUM', b.stufe(grob, .50, .62), b.stufe(mulde, .85, .55))
    c = b.misch(b.math('MULTIPLY', alt, .75), c, '#4c6a5c')
    return b.fertig(c, .48, metall=b.math('SUBTRACT', .85, b.math('MULTIPLY', alt, .6)), relief=fein, relief_staerke=.18, relief_weit=.004)


def blitz(a, b, saat, r=.010, unruhe=.16, n=9, aeste=2):
    """Gezackter Lichtbogen von a nach b."""
    rg = np.random.default_rng(saat)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    t = np.linspace(0, 1, n)[:, None]
    P = a + (b - a) * t + rg.normal(size=(n, 3)) * L * unruhe * np.sin(np.pi * t) ** .6 * .5
    N = [rohr(P, np.interp(np.linspace(0, 1, n), [0, .5, 1], [r, r, r * .5]), 5)]
    for _ in range(aeste):
        i = rg.integers(2, n - 2)
        d = norm(b - a + rg.normal(size=3) * L * .9) * L * rg.uniform(.2, .4)
        Q = P[i] + d * np.linspace(0, 1, 5)[:, None] + rg.normal(size=(5, 3)) * L * .04 * np.linspace(0, 1, 5)[:, None]
        N.append(rohr(Q, [r * .6, r * .5, r * .4, r * .3, r * .1], 4))
    return summe(N)


def kanone():
    """Das Rohr (nach -y, Lager im Ursprung) als [(Netz, Stoff, glühend)]."""
    kupfer, dunkel, porzellan = gruenspan(), S.schwarzstahl(rost=.6), S.glatt('#a89a80', .35)
    dreh = lambda n: n.gedreht('x', 90)                                                       # +z → -y
    rohr_ = drehteil([(0, -.62), (.13, -.61), (.185, -.55), (.200, -.42), (.200, -.18), (.150, -.12), (.150, .62), (.165, .66), (.185, .72), (.215, .78), (.215, .84), (.150, .86), (.135, .80), (.125, .40), (0, .38)], 30)
    wicklungen = []
    for z0, z1, r, n in ((-.08, .16, .172, 7), (.24, .54, .166, 9)):
        wicklungen.append(summe(ring(r, .0165, 30, 7).verschoben(0, 0, z) for z in np.linspace(z0, z1, n)))
    flansche = summe(drehteil([(.13, -.018), (.222, -.018), (.228, 0), (.222, .018), (.13, .018)], 30, deckel=False).verschoben(0, 0, z) for z in (-.115, .20, .585))
    flansche = flansche + summe(kugel(.013, 6, 4, (np.cos(a) * .206, np.sin(a) * .206, z + .02)) for z in (-.115, .20, .585) for a in np.radians(np.arange(0, 360, 45)))
    baender = summe(ring(.203, .017, 30, 7, 2.).verschoben(0, 0, z) for z in (-.50, -.22))
    # Fanghörner: zwei gebogene Eisen, deren Spitzen sich vor der Mündung gegenüberstehen
    hoerner = summe(rohr([(g * .19, 0, .60), (g * .26, 0, .82), (g * .28, 0, 1.02), (g * .19, 0, 1.20), (g * .085, 0, 1.24)], [.032, .030, .027, .022, .012], 9, 24) for g in (1, -1))
    kugeln = summe(kugel(.040, 12, 9, (g * .085, 0, 1.24)) for g in (1, -1))
    fuesse_ = summe(drehteil([(.030, -.05), (.052, -.04), (.034, -.015), (.052, .01), (.034, .035), (.050, .055), (.028, .07)], 14).gedreht('y', g * 74).verschoben(g * .205, 0, .60) for g in (1, -1))
    glueht = summe(ring(.160, .017, 24, 5).verschoben(0, 0, z) for z in (.20 - .02, .20 + .02, .585 + .03, -.115 + .03))
    form = [(.055, -.34), (.40, -.30), (.46, .02), (.40, .30), (.26, .38), (.17, .22), (.055, .20)]
    schild_ = [umriss(form, .030, .010), umriss([(-x, z) for x, z in form][::-1], .030, .010)]
    blende = summe(schild_).verschoben(0, -.16, 0)
    rand = summe(rohr([(g * x, -.178, z) for x, z in form[:-1]], .013, 6, 26) for g in (1, -1))
    rand = rand + summe(kugel(.016, 7, 5, (g * x, -.182, z)) for g in (1, -1) for x, z in ((.12, -.28), (.36, -.24), (.40, .02), (.34, .26)))
    return [(dreh(rohr_), kupfer, 0), (dreh(summe(wicklungen)), S.eisen(**KUPFER), 0), (dreh(flansche + baender + hoerner), dunkel, 0), (dreh(kugeln), S.eisen(**KUPFER), 0), (dreh(fuesse_), porzellan, 0),
            (blende, S.teammetall(), 0), (rand, dunkel, 0), (dreh(glueht), S.glut('#4a6ec8', '#cfe0ff', 5.), 1)]


def spulen():
    """Zwei stehende Funkenspulen hinter dem Rohr: Porzellanfuß, Kupferdraht, abgeflachte Kugel obenauf; Kabel zum Rohr."""
    draht, porzellan, dunkel = [], [], []
    for g in (1, -1):
        o = v3(g * .235, .44, BETT + .05)
        porzellan.append(drehteil([(.11, 0), (.125, .02), (.085, .05), (.120, .08), (.080, .11), (.112, .14), (.070, .17)], 18).verschoben(*o))
        draht.append(summe(ring(.070 + .010 * np.sin(np.pi * i / 13), .0125, 20, 6).verschoben(0, 0, .19 + .0255 * i) for i in range(14)).verschoben(*o))
        draht.append(drehteil([(0, .535), (.06, .54), (.105, .57), (.120, .615), (.105, .66), (.05, .69), (0, .695)], 20).verschoben(*o))
        dunkel.append(zylinder((0, 0, .15), (0, 0, .56), .050, None, 12).verschoben(*o))
        dunkel.append(rohr([o + (0, -.03, .58), o + (g * .07, -.22, .52), o + (g * .02, -.42, .30), v3(g * .12, -.02, ROHR[2] + .10)], .017, 7, 22))
    return [(summe(draht), S.eisen(**KUPFER)), (summe(porzellan), S.glatt('#a89a80', .35)), (summe(dunkel), S.leder('#2a1d15', '#0e0906'))]


def karren():
    """Lafette, Räder, Spulen, Rohr, Hebel und Lichtbögen. h: roll (Grad), ab (0..1 Rad bricht), ruck (Rohrrücklauf 0..1), glut (0..1), bogen (0 aus, sonst Nummer), hebel (Grad)."""
    ruecklauf = lambda h: (rot('x', -4), ROHR + v3(0, .13 * h['ruck'], .01 * h['ruck']))
    holz = [kasten(.12, 1.75, .17, .018).verschoben(g * .26, .10, BETT - .06) for g in (1, -1)] + [kasten(.76, .13, .14, .016).verschoben(0, y, BETT - .05) for y in (-.62, .30, .86)]
    holz += [kasten(.60, .60, .06, .012).verschoben(0, .52, BETT + .02), kasten(.52, .20, .20, .016).verschoben(0, .78, BETT + .10)]
    wangen = [umriss([(-.46, 0), (.34, 0), (.30, .16), (.14, .22), (.10, .48), (-.12, .50), (-.22, .22), (-.42, .14)], .085, .012).gedreht('z', 90).verschoben(g * .27, -.10, BETT + .02) for g in (1, -1)]
    eisen = [zylinder((-.36, 0, 0), (.36, 0, 0), .050, None, 16, .008).verschoben(*ROHR)] + [ring(.075, .020, 18, 7, 1.8).gedreht('y', 90).verschoben(g * .315, ROHR[1], ROHR[2]) for g in (1, -1)]
    eisen += [kasten(.145, .06, .20, .008).verschoben(g * .26, y, BETT - .06) for g in (1, -1) for y in (-.70, -.32, .20, .66)] + [kasten(.15, .16, .20, .012).verschoben(g * .34, ACHSE[1], RAD + .01) for g in (1, -1)]
    eisen += [rohr([(g * .27, .84, BETT), (g * .31, 1.02, BETT + .16), STANGE * (g, 1, 1)], [.030, .028, .026], 9, 16) for g in (1, -1)] + [zylinder(STANGE * (-1, 1, 1) - (.05, 0, 0), STANGE + (.05, 0, 0), .024, None, 12, .005)]
    eisen += [zylinder(HEBEL + (.0, .0, 0), HEBEL + (.12, .0, 0), .034, None, 12, .005), kasten(.05, .14, .26, .008).verschoben(-.30, .76, BETT + .20)]
    achse = kasten(1.30, .12, .12, .016).verschoben(*ACHSE)
    # Plane in Teamfarbe über dem Gerätekasten, seitlich herabhängend, dazu ein Wimpeltuch vorn an der Lafette
    u = np.linspace(-1, 1, 22)
    seite = lambda x, y: np.clip(x * .62, -.33, .33) + np.sign(x) * .015 * np.sin(y * 20 + x * 5)
    hoch = lambda x, y: BETT + .225 - max(0, abs(x) * .62 - .33) * 1.25 + .012 * np.sin(x * 9 + y * 6) - (.02 if abs(x) < .3 else 0)
    P = np.array([[(seite(x, y), .60 + .36 * y, hoch(x, y)) for y in np.linspace(0, 1, 9)] for x in u])
    vorn_ = np.array([[(x * .36, -.705 - .025 * np.sin(np.pi * t) - .014 * np.sin(x * 8 + 2 * t), BETT + .02 - (.36 + .07 * np.sin(x * 6 + 1)) * t) for t in np.linspace(0, 1, 10)] for x in np.linspace(-1, 1, 20)])
    plane = (gitter(P[::-1]) + zerfetzt(gitter(vorn_), BETT - .05, 4, .10)).verdickt(.011)
    kette = rohr([(-.26, -.70, BETT - .10), (-.10, -.76, BETT - .28), (.12, -.76, BETT - .27), (.26, -.70, BETT - .10)], .013, 6, 24)
    stuecke = [(n, st) for n, st in gezimmert(holz + wangen + [achse], ('#5c4531', '#20150e'))] + [(summe(eisen) + kette, S.schwarzstahl(rost=.8)), (plane, S.tuch(team='haupt', dreck=.5))] + spulen()
    stuecke += [(n, st, (lambda h: (ruecklauf(h)[0], ruecklauf(h)[1]) if h['glut'] > .3 else WEG) if g else ruecklauf) for n, st, g in kanone()]
    # Schalthebel
    griff = zylinder((0, 0, 0), (0, 0, .40), .018, .014, 9) + kugel((.034, .034, .040), 12, 8, (0, 0, .42))
    stuecke.append((griff, S.eisen('#8c8a86', '#3d3a36', rost=.5), lambda h: (rot('x', h['hebel']), HEBEL)))
    # Lichtbögen zwischen den Spulen und an den Fanghörnern, drei wechselnde Formen
    licht = S.glut('#7fa0ff', '#f0f6ff', 14.)
    kopf = lambda g: v3(g * .235, .44, BETT + .665)
    mund = lambda g: rot('x', -4) @ v3(g * .085, -1.24, 0) + ROHR
    for i in range(3):
        n = blitz(kopf(1), kopf(-1), 11 + i, .008, .17) + blitz(kopf(1 - 2 * (i % 2)) + (0, -.05, .03), ROHR + (0, .36, .20), 21 + i, .006, .17, 8, 1) + blitz(mund(1), mund(-1), 31 + i, .008, .24, 8, 1)
        stuecke.append((n, licht, lambda h, i=i: (np.eye(3), (0, 0, 0)) if h['bogen'] == i + 1 else WEG))
    schuss_ = blitz(mund(1), mund(0) + (-.10, -1.05, .06), 51, .024, .20, 11, 4) + blitz(mund(-1), mund(0) + (.12, -.95, -.03), 57, .020, .22, 11, 4)
    stuecke.append((schuss_, licht, lambda h: (np.eye(3), (0, 0, 0)) if h['bogen'] == 4 else WEG))
    for g in (1, -1):
        def lage(h, g=g):
            b = h['ab'] if g > 0 else 0.
            return rot('y', 80 * b) @ rot('x', h['roll']), ACHSE * (1, 1, 1 - .86 * b) + v3(g * (.60 + .22 * b), .10 * b, 0)
        for n, st in zip(rad(RAD, .125, 10, g + 4), (S.holz('#644930', '#22150c'), S.eisen(rost=.9))):
            stuecke.append((n, st, lage))
    return Geraet(stuecke)


def lenker():
    """Stämmiger Mann in Brandschürze und schweren Handschuhen, Lederhaube mit geschwärzten Augengläsern hochgeschoben, versengter Backenbart."""
    zuege = Gesicht().kantig(.5).nase(.22, .5, .05).braue(.9, .3).wangen(.3, .3).alt(.35)
    fig = Mensch('mann', hoehe=1.76, haut=S.haut('#a47a62', '#96543f', '#40291f', .6, .95, falten=.5), formen=zuege, masse={
        'kopf': 1.18, 'hals': (.66, 1.35), 'schluessel': (1.12, 1.2), 'oarm': (1., 1.34), 'uarm': (1., 1.34), 'hand': 1.45,
        'brust': (1., 1.20, 1.24), 'bauch': (1., 1.22, 1.34), 'huefte': (1., 1.14), 'oschenkel': (.88, 1.18), 'uschenkel': (.88, 1.22), 'fuss': 1.26})
    f = fig.h / 1.8
    leder, hemd_ = S.leder('#5a3e28', '#1f130b', boden=.15), S.tuch('#6a5c48', '#2c241a', dreck=.7)
    fig.teil('augen', fig.augen, S.auge('#6a7a80', '#c8bca4'))
    bart = S.haar('#3a2c22', '#7a6650')
    x, y, z = kopfraum(fig)
    backen = (fig.g('kopf', 'kiefer') > .4) & (y < .15) & (z < -.35 - .30 * (np.abs(x) < .5)) & (z > -1.2) & ~((np.abs(x) < .30) & (z > -.80) & (y < -.6))
    fell(fig, bart, fig.koerper, .050, .0065, 330, (0, -.3, -1), backen, 4, .3, .5, 'bart')
    brauen(fig, bart, .10, .05, .0050, 60)
    m, h = kopfmass(fig)
    haube_ = drehteil([(1.10, -.30), (1.12, .05), (1.06, .48), (.80, .86), (.40, 1.05), (0, 1.10)], 30, deckel=False).verdickt(.06)
    p = haube_.v
    haube_ = haube_.teil(~((p[:, 1] < -.55) & (p[:, 2] < .30) & (np.abs(p[:, 0]) < .86)))                    # Gesicht frei
    klappen = summe(umriss([(-.40, -1.0), (.10, -1.02), (.34, -.30), (.36, .15), (-.42, .15)], .07, .02).gedreht('z', g * 84).verschoben(g * 1.10, .08, 0) for g in (1, -1))
    naht = rohr([(0, -1.02, .42), (0, -.62, .90), (0, 0, 1.12), (0, .70, .92), (0, 1.10, .20)], .035, 6, 24) + ring(1.10, .045, 36, 6, 1.8).verschoben(0, 0, .34)
    glaeser = summe(drehteil([(.23, 0), (.25, .05), (.21, .16), (.17, .17)], 16, deckel=False).verdickt(.02).matrix(ausrichten((0, 0, 1), (g * .24, -.92, .30)), (g * .30, -1.02, .52)) for g in (1, -1))
    linsen = summe(kugel((.17, .17, .05), 12, 6).matrix(ausrichten((0, 0, 1), (g * .24, -.92, .30)), (g * .335, -1.13, .555)) for g in (1, -1))
    sitz = lambda n: n.skaliert(*(h * 1.08)).verschoben(*(m + v3(0, .004, .012) * f))
    fig.starr('lederhaube', sitz(haube_ + klappen + naht), 'kopf', S.leder('#4a3020', '#180e08'))
    fig.starr('brille', sitz(glaeser), 'kopf', S.bronze())
    fig.starr('linsen', sitz(linsen), 'kopf', S.glatt('#0c0e10', .15))
    hose(fig, S.tuch('#40372c', '#1b1610', boden=.35), .018, 1.9)
    hemd(fig, hemd_, .018, 1.35, .46, .0)
    fig.teil('schoss', fig.rock(.60, .36, weite=.10, falten=9, tiefe=.02, ab=.028, zipfel=.03, nu=60, nv=10), S.tuch(team='haupt', dreck=.55), schwung=faellt(fig, .03))
    v = fig.koerper.v
    latz = (fig.g(*RUMPF) > .5) & (v[:, 1] < .02 * f) & (np.abs(v[:, 0]) < (.13 + .05 * glattstufe(1.25, 1.05, v[:, 2] / f)) * f) & (v[:, 2] > fig.z(.57)) & (v[:, 2] < fig.z(.80))
    fig.teil('latz', fig.huelle(latz, .030, .010, 10), leder, fein=1)
    fig.teil('schuerze', fig.rock(.60, .22, weite=.14, falten=3, tiefe=.014, ab=.046, bogen=(-66, 66), nu=34, nv=16, zipfel=.03), leder, schwung=faellt(fig, .02, .036))
    fig.teil('gurt', fig.guertel(.600, .065, .016, ab=.052), S.leder('#2a1a10'))
    schulterkragen(fig, S.tuch(team='haupt', dreck=.5), .845, .765, .04, .032, 6, 7, .03, .7, 'halstuch', .008)
    handschuh(fig, S.leder('#33241a', '#100a06'), .45, .013)
    stiefel(fig, S.leder('#2b1c13', boden=.2), .55, .016)
    fig.teile = [T for T in fig.teile if not T.name.startswith('sohle')]
    haut_weg(fig, ~(fig.g('kopf', 'kiefer', 'hals', 'oarm.L', 'oarm.R', 'uarm.L', 'uarm.R') > .02))
    return fig


def bau():
    mann, wagen_ = lenker(), karren()
    fig = Gespann(2.06, (wagen_, 1.), (mann, 1.))
    leer = {'roll': 0., 'ab': 0., 'ruck': 0., 'glut': 0., 'bogen': 0, 'hebel': -38.}

    def bild(h, wagen_h=None, kipp=(0., 0.), schub=0., steht=STAND, links=True, rechts='stange'):
        w = {**leer, **(wagen_h or {})}
        M, t = geschoben(rot('y', kipp[0]) @ rot('x', kipp[1]), (0, schub, 0), ACHSE * (1, 1, 0) + (-.55, 0, 0))
        if links:
            setze(mann, h, 'L', M @ (STANGE * (.80, 1, 1)) + t - steht, (-1, .1, .1), pol=(1, .4, -.7)).faust('L')
        if rechts == 'stange':
            setze(mann, h, 'R', M @ (STANGE * (-.80, 1, 1)) + t - steht, (1, .1, .1), pol=(1, .4, -.7)).faust('R')
        elif rechts == 'hebel':
            griff = rot('x', w['hebel']) @ v3(0, 0, .40) + HEBEL
            setze(mann, h, 'R', M @ griff + t - steht, M @ rot('x', w['hebel']) @ v3(0, 0, 1), pol=(1, .3, -.3)).faust('R')
        return [(w, M, t + MITTE), (h, np.eye(3), steht + MITTE)]
    steht_ = Haltung().rumpf(16).kopf(-8).bein('L', vor=20, seit=9, knie=22).bein('R', vor=-14, seit=11, knie=18, ein=-16)
    stemmt = Haltung().rumpf(38).kopf(-32).bein('L', vor=6, seit=8, knie=20).bein('R', vor=-16, seit=8, knie=16, ein=-10)
    gang_ = A.gehen(stemmt, 28, 40, vorlage=6, dreh=4, wiegen=5, beuge=14)

    def gang(t):
        rumpelt = np.sin(2 * TAU * t)
        return bild(gang_(t), {'roll': 108 * t}, (1.0 * np.sin(TAU * t + .6), 1.2 * rumpelt), 0., STAND + (0, .04, 0))

    def ruhe(t):
        return bild(A.stehen(steht_, 1.6)(t), {'bogen': 0})
    duckt = Haltung(steht_).rumpf(24, dreh=-8).kopf(-4, dreh=16, neig=-8).bein('L', vor=30, seit=9, knie=36).bein('R', vor=-18, seit=12, knie=26, ein=-18)

    def laedt(t):
        """Der Hebel geht langsam zurück, die Wicklungen glimmen auf, Bögen springen zwischen den Spulen."""
        a = A.weg(t)
        return bild(misch(steht_, duckt, a), {'glut': t, 'bogen': int(t * 7) % 3 + 1 if t > .3 else 0, 'hebel': -38 + 66 * a}, rechts='hebel')

    def schuss(t):
        r = np.interp(t, [0, .08, .20, .45, 1], [0, .1, 1, .55, 0])
        h = Haltung(duckt).rumpf(-14 * r).kopf(16 * r, dreh=20 * r)
        return bild(h, {'roll': 14 * r, 'ruck': r, 'glut': 1. - t * 1.5, 'bogen': 4 if t < .3 else 2 if t < .5 else 0, 'hebel': np.interp(t, [0, .08, 1], [28, -46, -38])}, (0, -4.5 * r), .14 * r, STAND + (0, .10 * r, 0), rechts='hebel')
    stuerzt = liegt(mann, steht_, 'hinten')

    def tod(t):
        b = A.weg(np.clip(t / .7, 0, 1))
        return bild(stuerzt(t), {'roll': -18 * b, 'ab': b, 'bogen': [0, 2, 3, 1, 0, 0][min(5, int(t * 5.9))], 'hebel': -38 - 30 * b}, (17 * b, 6 * b), 0., STAND + v3(-.10, .18, 0) * b, False, None)
    anims = {'idle': (4, ruhe), 'walk': (8, gang), 'windup': (4, laedt), 'strike': (6, schuss), 'die': (6, tod)}
    return Einheit(fig, 2.3, anims, schritt=.512)
