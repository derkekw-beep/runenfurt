"""Wolfsreiter: sehniger Goblin-Jäger auf einem Riesenwolf. Er wirft eine Bola mit Steingewichten, der Wolf springt zu."""
from kit import *
from figuren.teile_b import *

K = 1.36   # Riesenwolf: Widerrist 1,36 m


def riesenwolf():
    def p(*a):
        return tuple(K * x for x in a)
    w = Tier([('huefte', None, p(0, .38, .80), p(0, .05, .83)), ('brust', 'huefte', p(0, .05, .83), p(0, -.36, .84)), ('hals', 'brust', p(0, -.34, .86), p(0, -.60, .98)),
              ('kopf', 'hals', p(0, -.62, 1.02), p(0, -1.03, .84)), ('kiefer', 'kopf', p(0, -.71, .93), p(0, -.98, .80)),
              ('schwanz1', 'huefte', p(0, .54, .82), p(0, .74, .62)), ('schwanz2', 'schwanz1', p(0, .74, .62), p(0, .88, .36)),
              ('vl1.L', 'brust', p(.12, -.31, .60), p(.12, -.31, .22)), ('vl2.L', 'vl1.L', p(.12, -.31, .22), p(.12, -.33, .07)), ('vl3.L', 'vl2.L', p(.12, -.33, .07), p(.12, -.42, 0)),
              ('hl1.L', 'huefte', p(.11, .36, .74), p(.13, .23, .52)), ('hl2.L', 'hl1.L', p(.13, .23, .52), p(.12, .50, .29)),
              ('hl3.L', 'hl2.L', p(.12, .50, .29), p(.12, .46, .07)), ('hl4.L', 'hl3.L', p(.12, .46, .07), p(.12, .36, 0))],
             ['vl3.L', 'vl3.R', 'hl4.L', 'hl4.R'])
    m = w.m
    m.mass = K
    m.kugel('brust', (0, -.16, .74), (.165, .31, .225), .07)
    m.kugel('huefte', (0, .16, .785), (.130, .30, .155), .07)
    m.kugel('huefte', (0, .40, .80), (.130, .18, .140), .06)
    m.zug('brust', [(0, -.36, .94), (0, -.18, .945), (0, .05, .92)], [.075, .075, .060], .07)
    m.kugel('brust', (0, -.36, .73), (.125, .13, .18), .07)
    m.zug('hals', [(0, -.30, .86), (0, -.46, .92), (0, -.62, .98)], [.175, .150, .115], .07)
    m.kugel('brust', (.112, -.28, .74), (.060, .125, .20), .05, ('x', -12), paar=True)
    m.zug('vl1.L', [(.12, -.29, .60), (.12, -.31, .42), (.12, -.31, .23)], [.074, .054, .040], .04)
    m.zug('vl2.L', [(.12, -.31, .22), (.12, -.325, .08)], [.041, .038], .02)
    m.kugel('vl3.L', (.12, -.375, .040), (.056, .080, .042), .03)
    m.kugel('hl1.L', (.112, .35, .66), (.072, .15, .20), .05, ('x', 20))
    m.zug('hl2.L', [(.13, .26, .55), (.125, .39, .40), (.12, .485, .30)], [.085, .056, .034], .04)
    m.zug('hl3.L', [(.12, .50, .29), (.12, .485, .18), (.12, .465, .08)], [.037, .032, .035], .02)
    m.kugel('hl4.L', (.12, .415, .040), (.052, .080, .040), .03)
    m.zug('schwanz1', [(0, .52, .82), (0, .74, .62)], [.040, .055], .04)
    m.zug('schwanz2', [(0, .74, .62), (0, .88, .36)], [.055, .012], .04)
    fell = S.fell('#3a352f', '#7a7060', '#16120e', 1.4)
    M, o = kopfrahmen(w.G['kopf'])
    wolfskopf(w, M, o, K * 1.10, fell, m)
    w.leib('haut', fell, .030, 1)
    # Krallen
    for k, y in (('vl3', -.44), ('hl4', .35)):
        kr = sum((rohr([p(.12 + d, y + .02 + abs(d) * .4, .030), p(.12 + d, y - .012 + abs(d) * .4, .026), p(.12 + d, y - .036 + abs(d) * .4, .004)], [.013, .011, .001], 6, 6) for d in (-.036, -.012, .012, .036)), LEER)
        w.paar('krallen_' + k, kr, k, S.fels('#1c1814', '#0c0a08', skala=4.))
    # Fell in drei Lagen: Rücken, Halskrause, Bauch und Rute
    dunkel, hell = S.haar('#1e1a17', '#5c5346'), S.haar('#4a4136', '#93866f')
    v = lambda x: x / K
    n = w.netz
    nicht_kopf = lambda q: 1 - glattstufe(-.66, -.72, v(q[:, 1]))
    ruecken = lambda q: (v(q[:, 2]) > .42) * nicht_kopf(q) * (.25 + 1. * (v(q[:, 2]) > .74)) * (1 - .8 * ((np.abs(v(q[:, 1]) + .02) < .17) & (v(q[:, 2]) > .8)))
    w.teil('fell_r', zotteln(n, lambda q: .085 + .06 * (v(q[:, 1]) > .5), .012, 1150, (0, 1, -.45), ruecken, 1, .25, .28, 3), dunkel, kante=0)
    krause = lambda q: np.exp(-((v(q[:, 1]) + .47) / .15) ** 2) * (v(q[:, 2]) > .60)
    w.teil('krause', zotteln(n, .20, .015, 720, (0, 1, -.55), krause, 2, .22, .55, 3), hell, kante=0)
    unten = lambda q: ((v(q[:, 2]) < .62) & (v(q[:, 2]) > .30)) * .8 + (v(q[:, 1]) > .62) * 1.4
    w.teil('fell_u', zotteln(n, .12, .013, 620, (0, .55, -1), unten, 3, .22, .25, 3), hell, kante=0)
    wangen = lambda q: np.exp(-((v(q[:, 1]) + .70) / .06) ** 2) * (np.abs(v(q[:, 0])) > .05)
    w.teil('backenbart', zotteln(n, .10, .010, 200, (0, 1, -.5), wangen, 4, .2, .5, 3), hell, kante=0)
    # Satteldecke in Teamfarbe, Fellsattel, Halsriemen mit Knochen
    tuch = w.decke([(-.24 * K, 0, 0), (0, 0, 0), (.30 * K, 0, 0)], lambda u: .60 * K + .04 * np.sin(u * 9), .80 * K, .035, 26, 18, .018, 4, .13, saat=5)
    w.teil('decke', tuch, S.tuch(team='haupt'), schwung=w.faltenwurf(tuch, oben=1.05, bein=.08))
    sitz = w.decke([(-.13 * K, 0, 0), (.17 * K, 0, 0)], .8, .80 * K, .055, 10, 12, 0, 1, bis=70, dicke=.03)
    w.teil('sattel', sitz, S.leder('#4a3222'))
    le = S.leder('#33221a')
    w.teil('bauchgurt', w.riemen((0, -.02 * K, .74 * K), (0, 1, 0), .035, .050), le)
    am_hals, achse = v3(0, -.45, .90) * K, norm(v3(0, -.26, .12))
    w.teil('halsband', w.riemen(am_hals, achse, .034, .062, .016), le)
    knochen = LEER
    for x in np.radians(np.linspace(110, 250, 7)):
        quer = np.sin(x) * v3(1, 0, 0) + np.cos(x) * norm(v3(0, 0, 1) - achse * achse[2])
        P = w.auflegen(am_hals[None], quer[None], .085)[0]
        knochen = knochen + rohr([P + (0, 0, .02), P + (np.sin(x) * .02, -.02, -.05), P + (np.sin(x) * .01, -.01, -.13)], [.016, .013, .001], 7, 7)
    w.starr('fangkette', knochen, 'hals', S.knochen())
    return w


def bola():
    """Drei Steine in Lederschlingen an geflochtenen Riemen."""
    riemen, steine, wickel = LEER, LEER, LEER
    for i in range(3):
        a = TAU * i / 3
        aus = v3(np.cos(a), np.sin(a), 0)
        e = aus * (.10 + .03 * i) + v3(0, 0, -.52 - .05 * i)
        riemen = riemen + rohr([(0, 0, .02), aus * .015 + (0, 0, -.14), aus * .05 + (0, 0, -.34), e], .0085, 6, 10)
        steine = steine + stein((.068, .068, .062), 3 + i, .3, 12).verschoben(*e)
        wickel = wickel + ring(.066, .010, 16, 5, 1.6).verschoben(*e) + ring(.066, .010, 16, 5, 1.6).gedreht('x', 90).gedreht('z', 40 * i).verschoben(*e)
    le = S.leder('#6a4a30')
    return [('riemen', riemen, le), ('steine', steine, S.fels('#6a655c', '#322f2a', skala=4.)), ('schlingen', wickel, le)]


def jaeger():
    """Goblin: sehnig, Stirnband mit Federn, Fellüberwurf, Köcher mit kurzen Speeren."""
    fig = Mensch('mann', hoehe=1.40, haut=S.goblinhaut('#575f39', '#75603c', '#272d19', falten=.8), formen=goblingesicht(),
                 masse={'kopf': (1.40, 1.50, 1.55), 'hals': (.8, .95), 'hand': 1.55, 'oarm': (1.10, .98), 'uarm': (1.16, 1.06), 'oschenkel': (.86, .98), 'uschenkel': (.84, 1.0), 'fuss': 1.35, 'brust': (.95, 1.02), 'bauch': (.95, .92, .95), 'schluessel': (1.0, 1.0)})
    fig.teil('augen', fig.augen, S.auge('#c89a18', '#b8a060', .8))
    m, h = kopfmass(fig)
    le, dunkel = S.leder('#5c452c'), S.leder('#33221a')
    hauer = sum((rohr([(g * .24, -1.02, -.80), (g * .27, -1.16, -.70), (g * .28, -1.18, -.50)], [.055, .045, .005], 7, 8) for g in (1, -1)), LEER)
    # Stirnband, struppiger Haarkamm und drei Federn
    trage(fig, 'kopf', [('hauer', hauer, S.knochen())], m, h * 1.02)
    k = fig.koerper
    stirn = k.teil((fig.g('kopf') > .9) & (np.abs(k.v[:, 0]) < h[0] * .92))
    fig.teil('stirnband', strick(stirn, m[2] + .56 * h[2], .010, .0, 60, .014), dunkel)
    haare(fig, S.haar('#15110d', '#40342a'), .20, .009, 150, bereich='iro', krause=.25, schwer=.5)
    feder = umriss([(0, 0), (.024, .10), (.034, .22), (.020, .35), (0, .39), (-.020, .34), (-.030, .20), (-.020, .08)][::-1], .004, .001, lambda x, z: .5 * z * z)
    for i, (a, n) in enumerate(((-52, .9), (-30, 1.15), (-8, 1.))):
        fig.starr(f'feder{i}', feder.skaliert(n * .8).gedreht('x', -46).gedreht('y', a).verschoben(*(m + h * (-.55, .80, .40))), 'kopf', S.tuch(team='haupt') if i == 1 else S.tuch('#2c2824', '#0f0d0c'))
    hose(fig, S.leder('#4a3626', boden=.05), .016, 1.45)
    hemd(fig, le, .016, .0, .52)
    fig.teil('schurz', fig.rock(.55, .40, weite=.06, falten=6, zipfel=.08, ab=.030, nu=40, nv=8, beine=1.), dunkel)
    fig.teil('gurt', fig.guertel(.555, .055, ab=.034), dunkel)
    schulterplatte(fig, S.leder('#4a3222'), .115, 2, 'L')
    schienen(fig, dunkel, ('uarm', 'uschenkel'), .014, .25, .95)
    # Fellüberwurf
    ueber = fig.umhang(.83, .52, .34, .52, .10, 5, .02, zipfel=.10)
    ueber.w = fig.w_starr(len(ueber.v), 'brust')
    fig.teil('ueberwurf', ueber, S.fell('#5a4a38', '#8a785e', '#241a12'))
    halb = Netz(ueber.v[:len(ueber.v) // 2], [t for t in ueber.f if max(t) < len(ueber.v) // 2], ueber.w[:len(ueber.v) // 2])
    if halb.normalen()[:, 1].sum() < 0:
        halb.f = [t[::-1] for t in halb.f]
    fig.teil('ueberzotteln', zotteln(halb, .075, .009, 330, (0, .15, -1), None, 4, .25, .45, 3), S.haar('#4a3c2c', '#94836a'), kante=0)
    # Köcher mit Wurfspeeren schräg über dem Rücken
    f = fig.h / 1.8
    k = drehteil([(.055, -.26), (.060, -.24), (.070, .20), (.076, .22), (.068, .20), (.0, .10)], 14)
    sp = sum((zylinder((x, y, -.1), (x * 1.6, y * 1.6, .52 + .05 * i), .0085, .0085, 6) for i, (x, y) in enumerate(((.02, .01), (-.025, .015), (0, -.028)))), LEER)
    kl = sum((klinge(.15, .050, .014, .9, 5, verjuengung=1.).verschoben(x * 1.6, y * 1.6, .51 + .05 * i) for i, (x, y) in enumerate(((.02, .01), (-.025, .015), (0, -.028)))), LEER)
    ort = v3(-.03 * f, fig.koerper.v[fig.g('brust') > .8, 1].max() + .10 * f, 1.20 * f)
    trage(fig, 'brust', [('koecher', k, dunkel), ('speere', sp, S.holz()), ('speerspitzen', kl, S.eisen(rost=.8))], ort, 1.05 * f, rot('y', 26))
    nur_sichtbar(fig, 'kopf', 'kiefer', 'hals', 'brust', 'schluessel.L', 'schluessel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R', 'uschenkel.L', 'uschenkel.R', *[k_ + q for q in ('.L', '.R') for k_ in ('oarm', 'uarm', 'hand', 'fingA', 'fingB', 'fingC', 'daumA', 'daumB')])
    return fig


def bau():
    w, fig = riesenwolf(), jaeger()
    sitz = reitsitz(66, 34, 96, 18).rumpf(24, dreh=6).kopf(-26, dreh=-4).greif('L', (-.05, -.62, -.52), (-.3, -.5, .8), pol=(1., .2, -.3)).faust('L').faust('R')
    lauert = Haltung(sitz).greif('R', (.40, -.36, -.42), (.2, -.85, .4), pol=(1, .4, -.4))
    schwung(lauert, 'b', (0, 0, -1), weg=0)
    g = Gespann(w, fig, (0, .05, .99 * K - (.52 * 1.40)), 'brust', [Haengt('b', bola(), 'R')], hoehe=2.06)
    ruhe = Haltung().dreh('hals', 'x', 4).dreh('kopf', 'x', 6).dreh('kiefer', 'x', 10)

    def wolf_ruhe(t):
        s = np.sin(TAU * t)
        k = Haltung(ruhe).dreh('hals', 'x', 3 * s).dreh('kopf', 'z', 9 * np.sin(TAU * t + .7)).dreh('kiefer', 'x', 5 * s)
        return k.dreh('schwanz1', 'z', 8 * np.sin(TAU * t + 1.5)).dreh('schwanz2', 'z', 10 * np.sin(TAU * t + 1))

    def kreist(basis, ort, runden, hoehe, vor=0.):
        """Bola schwingt im Kreis, die Hand gibt nach."""
        def fn(t):
            k, f = Haltung(basis), TAU * t * runden
            k.greif('R', np.array(ort) + .06 * np.array([np.cos(f), np.sin(f), 0]), (.10 * np.cos(f), .10 * np.sin(f), 1), pol=(1, .5, .1))
            k.dreh('huefte', 'x', -vor * np.sin(TAU * t)).dreh('brust', 'x', vor * .7 * np.sin(TAU * t + .8)).wurzel(0, 0, .03 * np.sin(TAU * t))
            k.extra['wind'] = .05 + vor * .01
            return schwung(k, 'b', (np.cos(f), np.sin(f), hoehe), weg=0)
        return fn

    def baumelt(t):
        k = A.stehen(lauert, 1.5)(t)
        return schwung(k, 'b', (.10 * np.sin(TAU * t), .14 * np.cos(TAU * t), -1), weg=0)

    holt_aus = Haltung(sitz).rumpf(6, dreh=-26).kopf(-14, dreh=22).greif('R', (.42, .10, .62), (.35, .5, .8), pol=(1, .5, .1))
    schwung(holt_aus, 'b', (.55, .85, .15), weg=0)
    los = Haltung(sitz).rumpf(30, dreh=10).kopf(-26, dreh=-6).greif('R', (.12, -.60, .62), (0, -.55, .8), pol=(1, .3, .1))
    schwung(los, 'b', (.05, -.9, .45), weg=0)
    leer = Haltung(sitz).rumpf(40, dreh=24).kopf(-32, dreh=-18).greif('R', (-.05, -.92, .02), (-.1, -.9, .1), pol=(1, .3, -.1)).faust('R', .25, .2)
    schwung(leer, 'b', (0, -1, 0), weg=1)
    zurueck = Haltung(lauert)
    schwung(zurueck, 'b', (0, 0, -1), weg=1)
    # Wolf: Ducken, Sprung
    duckt = Haltung(ruhe).dreh('huefte', 'x', 9).dreh('brust', 'x', 3).dreh('hals', 'x', 6).dreh('kopf', 'x', -8).dreh('kiefer', 'x', 12).wurzel(0, .16, 0)
    for q in 'LR':
        duckt.dreh('vl1.' + q, 'x', -34).dreh('vl2.' + q, 'x', 20).dreh('hl1.' + q, 'x', -24).dreh('hl2.' + q, 'x', 30).dreh('hl3.' + q, 'x', -22).dreh('hl4.' + q, 'x', 14)
    springt = Haltung(ruhe).dreh('huefte', 'x', -20).dreh('brust', 'x', 6).dreh('hals', 'x', 8).dreh('kopf', 'x', 2).dreh('kiefer', 'x', 34).dreh('schwanz1', 'x', 40).wurzel(0, -.55, .10)
    for q, a in (('L', 1.), ('R', .75)):
        springt.dreh('vl1.' + q, 'x', -58 * a).dreh('vl2.' + q, 'x', 12).dreh('vl3.' + q, 'x', -18).dreh('hl1.' + q, 'x', 40 * a).dreh('hl2.' + q, 'x', -14).dreh('hl3.' + q, 'x', 16).dreh('hl4.' + q, 'x', 28)
    beisst = Haltung(ruhe).dreh('huefte', 'x', 6).dreh('hals', 'x', 16).dreh('kopf', 'x', -6).dreh('kiefer', 'x', 2).wurzel(0, -.46, 0)
    for q, a in (('L', 1.), ('R', .6)):
        beisst.dreh('vl1.' + q, 'x', -30 * a).dreh('hl1.' + q, 'x', 20 * a).dreh('hl4.' + q, 'x', 10)
    trab = gang(w, ruhe, 'trab', (30, 28), (28, 30), (62, 50), 4, .03, ruecken=2, wind=.06)
    hatz = Haltung(ruhe).dreh('hals', 'x', 8).dreh('kopf', 'x', -10).dreh('kiefer', 'x', 14).dreh('schwanz1', 'x', 44)
    lauf = gang(w, hatz, 'sprung', (58, 44), (46, 54), (84, 78), 6, ruecken=17, hub=.20, wind=.16)
    F = A.folge
    ende = liegend((60, 52), (.4, -1, 0))
    schwung(ende, 'b', (.6, -.8, 0), weg=0)
    anims = {'idle': (4, mit_reiter(wolf_ruhe, baumelt)), 'walk': (8, mit_reiter(trab, kreist(sitz, (.36, -.24, .58), 1, .05, 2))),
             'windup': (4, mit_reiter(F((0, ruhe), (1, duckt)), F((0, lauert), (1, holt_aus)))),
             'strike': (6, mit_reiter(F((0, duckt), (.34, springt), (.60, beisst), (1, ruhe)), F((0, holt_aus), (.26, los), (.40, leer), (.70, leer), (1, zurueck)))),
             'run': (8, mit_reiter(lauf, kreist(Haltung(sitz).rumpf(38, dreh=4).kopf(-36), (.32, -.20, .66), 2, .10, 6))),
             'die': (6, mit_reiter(sturz(w, ruhe, -1, 'hals'), abwurf(lauert, (-1.0, -.35), 140, ende=ende)))}
    return Einheit(g, 2.4, anims, schritt=1.05)
