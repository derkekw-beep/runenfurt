"""Eberreiter: Ork auf riesigem Kriegseber. Der Hammerkopf ist ein Stück Balken aus dem letzten Tor, das ihm im Weg stand."""
from kit import *
from figuren.teile_b import *


def kriegseber():
    """Wildeber mit hohem Buckel, doppelten Hauern, Borstenkamm, Stirnplatte und Decke in Teamfarbe."""
    w = Tier([('huefte', None, (0, .42, .80), (0, .08, .84)), ('brust', 'huefte', (0, .08, .84), (0, -.40, .86)), ('hals', 'brust', (0, -.40, .90), (0, -.70, .90)),
              ('kopf', 'hals', (0, -.72, .93), (0, -1.36, .56)), ('kiefer', 'kopf', (0, -.80, .76), (0, -1.28, .50)), ('schwanz', 'huefte', (0, .76, .88), (0, .86, .60)),
              ('vl1.L', 'brust', (.19, -.36, .68), (.19, -.36, .35)), ('vl2.L', 'vl1.L', (.19, -.36, .35), (.19, -.36, .12)), ('vl3.L', 'vl2.L', (.19, -.36, .12), (.19, -.45, 0)),
              ('hl1.L', 'huefte', (.17, .48, .76), (.20, .34, .48)), ('hl2.L', 'hl1.L', (.20, .34, .48), (.18, .62, .30)), ('hl3.L', 'hl2.L', (.18, .62, .30), (.18, .53, 0))],
             ['vl3.L', 'vl3.R', 'hl3.L', 'hl3.R'])
    m = w.m
    m.kugel('brust', (0, -.20, .84), (.30, .44, .35), .08)
    m.kugel('huefte', (0, .26, .77), (.265, .42, .28), .08)
    m.kugel('huefte', (0, .54, .79), (.225, .25, .24), .08)
    m.zug('brust', [(0, -.50, 1.08), (0, -.28, 1.14), (0, .02, 1.04)], [.10, .12, .09], .12)
    m.zug('hals', [(0, -.40, .90), (0, -.62, .90), (0, -.78, .88)], [.29, .24, .19], .08)
    m.kugel('brust', (.20, -.34, .78), (.11, .19, .27), .06, ('x', -10), paar=True)
    m.zug('vl1.L', [(.195, -.35, .60), (.19, -.36, .36)], [.112, .066], .04)
    m.zug('vl2.L', [(.19, -.36, .35), (.19, -.36, .13)], [.064, .044], .02)
    m.zug('vl3.L', [(.19, -.365, .12), (.19, -.40, .06)], [.050, .046], .02)
    m.kugel('hl1.L', (.17, .46, .72), (.125, .20, .24), .06, ('x', 16))
    m.zug('hl2.L', [(.195, .36, .50), (.185, .50, .39), (.18, .60, .31)], [.115, .080, .052], .04)
    m.zug('hl3.L', [(.18, .62, .30), (.18, .60, .13), (.18, .57, .06)], [.052, .042, .046], .02)
    m.zug('schwanz', [(0, .74, .88), (0, .86, .62)], [.032, .014], .03)
    M, o = kopfrahmen(w.G['kopf'])
    q = Muskeln(M, o)
    q.kugel('kopf', (0, .06, -.03), (.155, .18, .165), .06)
    q.zug('kopf', [(0, .14, .0), (0, .38, .005), (0, .58, -.005)], [.145, .108, .088], .05)
    q.kugel('kopf', (.105, .15, -.075), (.07, .13, .11), .05, paar=True)
    q.kugel('kopf', (.080, .17, .085), (.045, .075, .034), .03, paar=True)
    q.kugel('kopf', (.080, .45, -.040), (.034, .07, .040), .03, paar=True)
    q.zug('kiefer', [(0, .18, -.16), (0, .38, -.125), (0, .54, -.100)], [.095, .070, .050], .03)
    q.schnitt('kopf', (0, .50, -.080), (.13, .15, .009), .006)
    m.formen += q.formen
    fe = S.fell('#2f271f', '#5e4d3a', '#120d09', 1.7)
    w.leib('haut', fe, .0245, 1, .008, 9)
    kn, ei, haut_ = S.knochen('#b39c70', '#5c4527'), S.eisen(farbe='#77726c', dunkel='#3a3530', rost=1., rauh=.55), S.haut('#3d2a26', '#4a2e28', '#17100d', .7, .8, falten=.8)
    # Rüssel, Augen, Ohren
    ort = lambda x, y, z: o + M @ v3(x, y, z)
    scheibe = drehteil([(.060, 0), (.082, .008), (.084, .034), (.064, .048), (0, .042)], 20).skaliert(1.18, 1.05, 1).matrix(M @ ausrichten((0, 0, 1), (0, 1, 0)), ort(0, .630, .000))
    w.starr('ruessel', scheibe, 'kopf', haut_)
    w.starr('nase', sum((kugel((.017, .012, .022), 8, 6).matrix(M, ort(g * .036, .680, .000)) for g in (1, -1)), LEER), 'kopf', S.glatt('#080504', .8))
    w.starr('augen', sum((kugel(.020, 10, 8, ort(g * .122, .190, .060)) for g in (1, -1)), LEER), 'kopf', S.auge('#8a2a10', '#4a2018', .7))
    for g in (1, -1):
        w.starr(f'ohr{g}', ohr(.21, .062, .7).gedreht('x', 22).gedreht('y', g * 46).verschoben(*ort(g * .115, -.02, .10)), 'kopf', fe)
        # Hauer: großes Paar nach außen und oben, kleines darüber
        w.starr(f'hauer{g}', rohr([ort(g * .065, .44, -.095), ort(g * .150, .49, -.070), ort(g * .215, .50, .050), ort(g * .190, .43, .200)], [.032, .033, .025, .002], 9, 16).genarbt(.0015, 40), 'kiefer', kn)
        w.starr(f'hauer_k{g}', rohr([ort(g * .080, .33, -.060), ort(g * .145, .35, -.010), ort(g * .160, .34, .095)], [.024, .021, .002], 8, 10), 'kopf', kn)
    # Klauen
    for k, y in (('vl3', -.42), ('hl3', .55)):
        klaue = sum((drehteil([(.044, 0), (.046, .012), (.026, .085), (0, .095)], 10).skaliert(.72, 1.35, 1).verschoben(.19 + d - (.01 if k == 'hl3' else 0), y, 0) for d in (-.030, .030)), LEER)
        w.paar('klaue_' + k, klaue, k, S.fels('#2c251e', '#120e0b', skala=3.))
    # Fell: Borstenkamm auf dem Rücken, struppige Flanken
    kamm = lambda v: np.exp(-(v[:, 0] / .055) ** 2) * (v[:, 2] > .92) * (v[:, 1] < .45) * (v[:, 1] > -.95)
    borsten = S.haar('#17110c', '#5a4a38')
    w.teil('kamm', zotteln(w.netz, lambda v: .13 + .12 * np.exp(-((v[:, 1] + .45) / .35) ** 2), .009, 420, (0, .9, .5), kamm, 1, .2, .9, 3), borsten, kante=0)
    flanke = lambda v: (v[:, 2] > .34) * (v[:, 1] > -.95) * (.35 + .65 * (v[:, 1] < -.35)) * (1 - .8 * ((v[:, 2] > .8) & (v[:, 1] > -.2) & (v[:, 1] < .5)))
    w.teil('zotteln', zotteln(w.netz, .11, .010, 1300, (0, .8, -.8), flanke, 2, .3, .30, 3), borsten, kante=0)
    # Decke, Stirnplatte, Schulterschirme, Kettenzügel
    tuch = w.decke([(-.24, 0, 0), (.10, 0, 0), (.50, 0, 0)], lambda u: .46 + .05 * np.sin(u * 8), .82, .035, 28, 18, .020, 4, .10, saat=4)
    w.teil('decke', tuch, S.tuch(team='haupt'), schwung=w.faltenwurf(tuch, oben=.8, bein=.07))
    a, y = np.radians(np.linspace(-62, 62, 11)), np.linspace(.02, .42, 9)
    ri = np.sin(a)[None, :, None] * M[:, 0] + np.cos(a)[None, :, None] * M[:, 2]
    p, r = w.schuppe(np.array([[ort(0, b, -.02)] for b in y]), np.repeat(ri, 9, 0), .014, .010, .009, 'kopf')
    w.starr('stirnplatte', p, 'kopf', ei)
    w.starr('stirnrand', r, 'kopf', ei)
    dornen = sum((zylinder(ort(0, b, .10 - .10 * b), ort(0, b - .07, .28 - .16 * b), .024, .001, 8) for b in (.04, .15, .26)), LEER)
    w.starr('stirndornen', dornen, 'kopf', S.eisen(rost=.5))
    for g in (1, -1):
        a, y = np.radians(np.linspace(28, 92, 8)), np.linspace(-.58, -.22, 8)
        ri = np.stack([g * np.sin(a), 0 * a, np.cos(a)], 1)[None].repeat(8, 0)
        p, r = w.schuppe(np.array([[(0, b, .82)] for b in y]), ri, .035, .012, .010)
        w.teil(f'schulterschirm{g}', p, S.leder('#3e2a1b'))
        w.teil(f'schulterrand{g}', r, ei)
        niete = w.auflegen(np.array([(0, b, .82) for b in (-.50, -.40, -.30)] * 2), np.array([(g * np.sin(c), 0, np.cos(c)) for c in np.radians((45, 72)) for _ in range(3)]), .042)
        w.teil(f'niete{g}', w.vom_leib(sum((kugel(.018, 8, 6, x) for x in niete), LEER)), ei)
        K = kurve([ort(g * .118, .38, -.06), (g * .30, -.78, .92), (g * .27, -.50, 1.12), (g * .08, -.34, 1.38)], 26)
        kette = sum((ring(.020, .0060, 8, 4).skaliert(.8, 1.35, 1).gedreht('y', 90 * (i % 2)).matrix(ausrichten((0, 1, 0), K[i + 1] - K[i]), K[i]) for i in range(25)), LEER)
        n = w.vom_leib(kette, 5)
        t = np.clip(1 - np.arange(len(n.v)) / len(n.v) * 2.5, 0, 1)[:, None]
        n.w = n.w * (1 - t) + w.w_starr(len(n.v), 'kopf') * t
        w.teil(f'zuegel{g}', n, ei)
    # Rohes Sattelfell
    fellsitz = w.decke([(-.16, 0, 0), (.34, 0, 0)], .8, .84, .055, 12, 12, 0, 1, bis=58, dicke=.03)
    w.teil('sattelfell', fellsitz, S.fell('#6a5a48', '#9a8a70', '#2c2219'))
    q = Netz(fellsitz.v, fellsitz.f, fellsitz.w)
    w.teil('sattelzotteln', zotteln(q, .08, .010, 260, lambda v: np.stack([np.sign(v[:, 0]), 0 * v[:, 0] + .2, 0 * v[:, 0] - .6], 1), lambda v: v[:, 2] > .95, 3, .3, .5, 3), S.haar('#5a4a38', '#a39276'), kante=0)
    w.verdeckt(lambda v: (v[:, 1] > -.12) & (v[:, 1] < .32) & (v[:, 2] > .80))
    return w


def balkenhammer():
    """Torbalken mit Eisenbändern auf schwerem Stiel; am Balken hängt noch ein Türbeschlag."""
    hz, ei = S.holz('#5a4430', '#22160d', achse=0), S.eisen(rost=.9)
    z = .84
    kopf = kasten(.54, .21, .20, .022).genarbt(.006, 14).verschoben(0, 0, z)
    band = sum((kasten(.055, .232, .222, .010).verschoben(x, 0, z) for x in (-.21, -.05, .05, .21)), LEER)
    band = band + kasten(.32, .016, .050, .004).verschoben(-.02, -.116, z) + ring(.050, .010, 14, 6).gedreht('x', 90).verschoben(.11, -.13, z - .03)
    naegel = sum((kugel(.013, 6, 5, (x, g * .118, z + dz)) for x in (-.21, .21) for g in (1, -1) for dz in (-.07, 0, .07)), LEER)
    dorn = sum((zylinder((g * .26, y, z + b), (g * .37, y, z + b), .024, .002, 8) for g in (1, -1) for y, b in ((-.05, .045), (.05, .045), (0, -.05))), LEER)
    return [('balken', kopf, hz), ('baender', band + naegel + dorn, ei), ('stiel', R.stiel(-.42, z + .16, .024, knorrig=.006), S.holz('#4a3524')), ('wickel', R.wickel(-.34, .12, .024, 16), S.leder('#33221a'))]


def ork():
    fig = Mensch('mann', hoehe=1.70, haut=S.goblinhaut('#545742', '#64503e', '#25281c', fleck=.8, falten=1., dreck=.9), formen=orkgesicht(),
                 masse={'kopf': (1.22, 1.32, 1.3), 'hals': (.55, 1.55), 'hand': 1.55, 'oarm': (1.04, 1.5), 'uarm': (1.08, 1.45), 'brust': (1.06, 1.30, 1.22), 'schluessel': (1.22, 1.3), 'bauch': (.92, 1.22, 1.25), 'huefte': (1., 1.12), 'oschenkel': (.86, 1.22), 'uschenkel': (.86, 1.18), 'fuss': 1.2})
    fig.teil('augen', fig.augen, S.auge('#b06a18', '#a89868', .5))
    m, h = kopfmass(fig)
    hauer = sum((rohr([(g * .26, -1.02, -.86), (g * .33, -1.17, -.70), (g * .34, -1.16, -.40)], [.085, .070, .006], 8, 8) for g in (1, -1)), LEER)
    trage(fig, 'kopf', [('hauer', hauer, S.knochen()), ('ohrring', ring(.13, .028, 12, 6).gedreht('y', 90).verschoben(1.22, .1, -.30), S.bronze())], m, h)
    haare(fig, S.haar('#14100c', '#3a2e22'), .30, .010, 170, bereich='iro', krause=.1, schwer=.9)
    le, ei = S.leder('#4a3222'), S.eisen(farbe='#77726c', dunkel='#3a3530', rost=1., rauh=.55)
    hose(fig, S.leder('#3a2a1e'), .016, 1.6)
    stiefel(fig, S.leder('#2c1e15'), .55, .02)
    v = fig.koerper.v
    # Wams aus Fell, ärmellos, dazu Schultergurt und Eisenschulter in Teamfarbe
    hemd(fig, S.fell('#4a3b2c', '#7a664c', '#1c140d'), .024, .0, .50)
    q = Netz(fig.teile[-1].netz.v, fig.teile[-1].netz.f, fig.teile[-1].netz.w)
    fig.teil('fellrand', zotteln(q, .075, .010, 420, (0, .1, -1), lambda v: (v[:, 2] > .76 * fig.h) * 1. + (v[:, 2] < .54 * fig.h) * .7, 5, .3, .4, 3), S.haar('#3c2f23', '#8a7658'), kante=0)
    fig.teil('gurt', fig.guertel(.575, .10, .016, ab=.036), le)
    fig.starr('schnalle', drehteil([(.062, 0), (.066, .010), (.030, .024), (0, .026)], 16).matrix(ausrichten((0, 0, 1), (0, -1, 0)), (0, -fig._bund(.575 * fig.h, np.linspace(0, TAU, 16, endpoint=False), .05)[0], .575 * fig.h)), 'huefte', ei)
    schulterplatte(fig, S.teammetall(), .150, 3, 'L', rand=ei, stachel=3)
    schulterplatte(fig, le, .125, 2, 'R')
    schienen(fig, le, ('uarm',), .016, .25, .95)
    for q_ in 'LR':
        a, b = fig.G['uarm.' + q_]
        band = sum((ring(.062 - .006 * i, .008, 18, 6, 1.6).matrix(ausrichten((0, 0, 1), b - a), a + (b - a) * (.40 + .20 * i)) for i in range(3)), LEER)
        fig.starr('armband' + q_, band, 'uarm.' + q_, ei)
    nur_sichtbar(fig, 'kopf', 'kiefer', 'hals', 'brust', 'schluessel.L', 'schluessel.R', *[k + q_ for q_ in ('.L', '.R') for k in ('oarm', 'uarm', 'hand', 'fingA', 'fingB', 'fingC', 'daumA', 'daumB')])
    return fig


def bau():
    w, fig = kriegseber(), ork()
    gib(fig, 'R', balkenhammer(), 1.08)
    sitz = reitsitz(50, 42, 74, 26).rumpf(12, dreh=4).kopf(-6, dreh=0).greif('L', (-.10, -.50, -.46), (-.4, -.3, .85), pol=(1., .3, -.4)).faust('L').faust('R')
    schulter = Haltung(sitz).greif('R', (.16, -.36, -.26), (.38, .55, .75), pol=(1, .3, -.8))
    schleppt = Haltung(sitz).rumpf(26, dreh=-10).kopf(-22, dreh=8).greif('R', (.48, .30, -.42), (.42, .85, .32), pol=(1, .6, -.1))
    hoch = Haltung(sitz).rumpf(-16, dreh=-16).kopf(8, dreh=12).greif('R', (-.02, -.10, .86), (.10, .85, .52), pol=(1, .3, .3)).mitgreifen('L', -.30)
    mitte = Haltung(hoch).rumpf(8, dreh=0).greif('R', (.05, -.72, .55), (.05, -.35, .94), pol=(1, .2, .1)).mitgreifen('L', -.30)
    tief = Haltung(sitz).rumpf(44, neig=-14, dreh=6).kopf(-30, dreh=-4).greif('R', (.32, -.86, -.30), (.02, -.98, -.42), 'welt', (1, .2, -.2)).mitgreifen('L', -.30)
    g = Gespann(w, fig, (0, .06, 1.07 - .87 * 1.70 / 1.8 * .90), 'brust', hoehe=1.98)
    ruhe = Haltung().dreh('hals', 'x', 4).dreh('kopf', 'x', 4)

    def eber_ruhe(t):
        s = np.sin(TAU * t)
        k = Haltung(ruhe).dreh('hals', 'x', 5 * s).dreh('kopf', 'z', 8 * np.sin(TAU * t + 1.2)).dreh('kiefer', 'x', 4 + 4 * s)
        scharrt = max(0, np.sin(TAU * t))
        return k.dreh('vl1.L', 'x', -14 * scharrt).dreh('vl2.L', 'x', 34 * scharrt)

    senkt = Haltung(ruhe).dreh('hals', 'x', 20).dreh('kopf', 'x', 12).dreh('huefte', 'x', 5).wurzel(0, .10, 0)
    for q in 'LR':
        senkt.dreh('vl1.' + q, 'x', -12).dreh('vl2.' + q, 'x', 22).dreh('hl1.' + q, 'x', -8).dreh('hl2.' + q, 'x', 12)
    wirft = Haltung(ruhe).dreh('hals', 'x', -26).dreh('kopf', 'x', -22).dreh('kiefer', 'x', 20).dreh('huefte', 'x', -5).wurzel(0, -.26, 0)
    for q, a in (('L', 1), ('R', .6)):
        wirft.dreh('vl1.' + q, 'x', -24 * a).dreh('vl3.' + q, 'x', 16).dreh('hl1.' + q, 'x', 20 * a).dreh('hl3.' + q, 'x', 8)
    lauf = gang(w, Haltung(ruhe).dreh('hals', 'x', 6), 'galopp', (46, 36), (38, 42), (78, 58), 7, ruecken=11, hub=.10, wind=.14, zusatz=lambda k, t: k.dreh('kiefer', 'x', 7))

    def rasen(t):
        k, s = Haltung(schleppt), np.sin(TAU * t)
        k.dreh('huefte', 'x', -7 * s).dreh('brust', 'x', 5 * np.sin(TAU * t + .9)).wurzel(0, 0, .05 * np.sin(TAU * t - .5))
        k.ik['R']['ort'] = k.ik['R']['ort'] + np.array([0, .05 * s, .06 * np.sin(TAU * t - .8)])
        k.extra['wind'] = .10
        return k
    F = A.folge
    anims = {'idle': (4, mit_reiter(eber_ruhe, A.stehen(schulter, 1.8))), 'walk': (8, mit_reiter(lauf, rasen)),
             'windup': (4, mit_reiter(F((0, ruhe), (1, senkt)), F((0, schulter), (1, hoch)))),
             'strike': (6, mit_reiter(F((0, senkt), (.32, wirft), (.55, wirft), (1, ruhe)), F((0, hoch), (.18, mitte), (.40, tief), (.62, tief), (1, misch(tief, schulter, .8))))),
             'die': (6, mit_reiter(sturz(w, ruhe, 1, 'hals'), abwurf(schulter, (1.05, -.25), 230, ende=liegend((60, 50), (.5, -1, 0)))))}
    return Einheit(g, 2.3, anims, schritt=1.25)
