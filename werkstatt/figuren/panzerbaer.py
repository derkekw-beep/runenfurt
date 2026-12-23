"""Minotaurus: Stiermensch mit weit ausladenden Hörnern, gesprengten Ketten und riesiger Doppelaxt; schlägt sie in den Boden, dass die Erde bebt."""
from kit import *
from figuren.teile_b import *


def stierkopf(fig, M, ort, mass, fell, haut_):
    """Stierschädel mit breiter Stirn, Unterkiefer an 'kiefer', Nasenring, Hörnern mit Eisenbändern."""
    q = Muskeln(M, ort, mass)
    q.kugel('kopf', (0, .05, .000), (.122, .125, .118), .04)
    q.kugel('kopf', (0, .055, .080), (.108, .085, .050), .04)
    q.zug('kopf', [(0, .15, .015), (0, .26, -.010), (0, .345, -.022)], [.104, .092, .088], .04)
    q.kugel('kopf', (0, .360, -.024), (.104, .055, .070), .03)
    q.kugel('kopf', (.058, .380, .008), (.036, .040, .034), .02, paar=True)
    q.zug('kopf', [(.112, .100, .070), (.084, .134, .096), (.042, .172, .102)], [.026, .026, .017], .012, paar=True)   # zornige Brauenwülste
    q.zug('kopf', [(.030, .20, .092), (.034, .30, .072)], [.014, .012], .02, paar=True)
    q.kugel('kopf', (.080, .16, -.050), (.040, .085, .055), .03, paar=True)
    q.zug('kopf', [(.105, .00, .085), (.150, .00, .092)], [.052, .046], .03, paar=True)
    q.schnitt('kopf', (.056, .416, .010), (.018, .022, .014), .008, ('z', -30), paar=True)
    q.schnitt('kopf', (.092, .168, .074), (.026, .022, .021), .008, paar=True)
    q.schnitt('kopf', (0, .33, -.092), (.085, .10, .011), .006)
    ku = Muskeln(M, ort, mass)
    ku.zug('kiefer', [(.062, .10, -.105), (.052, .23, -.116), (.036, .330, -.106)], [.046, .038, .034], .03, paar=True)
    ku.kugel('kiefer', (0, .335, -.114), (.062, .040, .028), .03)
    pt = lambda x, y, z: np.asarray(ort) + mass * (M @ v3(x, y, z))
    kopf = q.netz(.0088 * mass, 1)
    kopf.w = fig.w_starr(len(kopf.v), 'kopf')
    fig.teil('stierschaedel', kopf, fell)
    fig.starr('stierkiefer', ku.netz(.0095 * mass, 1), 'kiefer', fell)
    fig.starr('flotzmaul', kugel((.078, .024, .042), 16, 10).matrix(M * mass, pt(0, .401, -.024)), 'kopf', haut_)
    fig.starr('nuestern', sum((kugel((.015, .014, .011), 8, 6).matrix(M * mass, pt(g * .050, .421, -.002)) for g in (1, -1)), LEER), 'kopf', S.glatt('#060403', .8))
    fig.starr('augen', sum((kugel(.0145 * mass, 10, 8, pt(g * .0785, .158, .0565)) for g in (1, -1)), LEER), 'kopf', S.auge('#a8441a', '#5a2416', 1.5))
    zaehne = sum((kasten(.014, .010, .020, .003).matrix(M * mass, pt(.0155 * i, .362 - .003 * i * i, -.094)) for i in range(-3, 4)), LEER)
    fig.starr('stierzaehne', zaehne, 'kiefer', S.knochen())
    eisen = S.eisen(rost=.9, farbe='#7d7973')
    fig.starr('nasenring', ring(.036, .0070, 20, 8).gedreht('y', 90).gedreht('z', 90).matrix(M @ rot('x', 78) * mass, pt(0, .424, -.054)), 'kopf', S.bronze())
    for g in (1, -1):
        bahn = [pt(g * .13, .00, .088), pt(g * .30, -.01, .085), pt(g * .435, .06, .140), pt(g * .455, .17, .270), pt(g * .385, .25, .400)]
        K = kurve(bahn, 26)
        r = np.interp(np.linspace(0, 1, 26), [0, .2, .55, .85, 1], np.array([.054, .050, .038, .018, .002]) * mass)
        fig.starr(f'horn{g}', rohr(K, r, 12).genarbt(.0022, 34, 1), 'kopf', S.knochen('#6e5d46', '#2c2118'))
        for i in (5, 8):
            fig.starr(f'hornband{g}{i}', ring(r[i] * 1.10, .0085 * mass, 20, 7, 1.7).matrix(ausrichten((0, 0, 1), K[i + 1] - K[i]), K[i]), 'kopf', eisen)
        o = ohr(.155, .042, .8).skaliert(mass)
        fig.starr(f'stierohr{g}', o.gedreht('y', g * 104).gedreht('z', g * 14).matrix(M @ np.stack([v3(1, 0, 0), v3(0, -1, 0), v3(0, 0, 1)], 1), pt(g * .118, -.005, .020)), 'kopf', fell)
    return kopf


def labrys():
    """Doppelaxt: zwei geschweifte Blätter auf eisenbeschlagenem Schaft."""
    ei = S.eisen(rost=.75, farbe='#94969a')
    a = np.linspace(-1, 1, 15)
    schneide = [(.34 * (1 - .16 * t * t) + .02 * np.sin(9 * t), .34 * t) for t in a]
    rand = [(-.01, -.085), (.10, -.105), (.20, -.20)] + schneide + [(.20, .20), (.10, .105), (-.01, .085)]
    blatt = umriss(rand, .050, .014)
    blatt.v[:, 1] *= np.clip(1.15 - blatt.v[:, 0] / .34, .10, 1)
    z = .92
    kopf = blatt.verschoben(.035, 0, z) + blatt.gedreht('z', 180).verschoben(-.035, 0, z)
    kopf = kopf + kasten(.095, .085, .21, .014).verschoben(0, 0, z) + zylinder((0, 0, z + .10), (0, 0, z + .30), .030, .002, 8)
    stiel_ = R.stiel(-.62, z + .06, .027, knorrig=.004, n=12)
    baender = sum((ring(.029, .008, 14, 6, 2.6).verschoben(0, 0, b) for b in (.30, .55, .74, -.58)), LEER)
    return [('blaetter', kopf, ei), ('stiel', stiel_, S.holz('#4e3725')), ('beschlag', baender, S.eisen(rost=1.)), ('wickel', R.wickel(-.46, .20, .027, 20), S.leder('#2c1e15'))]


def bau():
    fell = S.fell('#43342a', '#776350', '#1a120d', 1.5)
    haut_ = S.haut('#6a4c3a', '#5a3a2c', '#2c1c14', .7, .7, falten=.9)
    fig = Mensch('mann', hoehe=1.90, haut=haut_, fein=1,
                 masse={'kopf': 1., 'hals': (.60, 2.0), 'hand': 1.50, 'oarm': (1.06, 1.68), 'uarm': (1.08, 1.60), 'brust': (1.06, 1.58, 1.50), 'schluessel': (1.42, 1.45), 'bauch': (.98, 1.36, 1.34), 'huefte': (1., 1.25),
                        'oschenkel': (.82, 1.42), 'uschenkel': (.84, 1.22), 'fuss': (1.30, 1.10), 'zeh': (.8, 1.1)})
    kopflos(fig, haut_)
    ohne_fuss = fig.koerper.teil((fig.g('kopf', 'kiefer') < .35) & (fig.g('zeh.L', 'zeh.R') < .45))
    fig.t_haut.netz = ohne_fuss
    rich = norm(v3(0, -1, -.42))
    hoch = np.cross(v3(1, 0, 0), rich)
    M = np.stack([v3(1, 0, 0), rich, hoch * np.sign(hoch[2])], 1)
    mass = 1.10
    ort = fig.G['kiefer'][0] + v3(0, -.02, .075) - mass * M @ v3(0, .06, -.045)
    kopf = stierkopf(fig, M, ort, mass, fell, S.haut('#2e2220', '#3c2824', '#120c0a', .5, .6, glanz=.35))
    wulst = halswulst(fig, ort + M @ v3(0, .02, .0), .215, .150, fell)
    # Hufe
    f = fig.h / 1.8
    for q in 'LR':
        a, b = fig.G['zeh.' + q]
        d = norm((b - a) * (1, 1, 0))
        huf = sum((drehteil([(.054, 0), (.058, .014), (.046, .085), (.030, .110)], 14).skaliert(.80, 1.42, 1.05).verschoben(x, 0, 0) for x in (-.034, .034)), LEER)
        M_ = np.stack([np.cross(-d, v3(0, 0, 1)), -d, v3(0, 0, 1)], 1)
        fig.starr('huf' + q, huf.skaliert(1.12 * f).matrix(M_ * np.array([1, 1, 1.]), (a + b) / 2 * (1, 1, 0)), 'zeh.' + q, S.fels('#26201a', '#0f0c0a', skala=3.))
    # Fell: zottige Läufe, Nacken- und Schultermähne, Stirnlocke, Bart
    dunkel, hell = S.haar('#1a120d', '#4e3b2b'), S.haar('#2a1d14', '#6a523c')
    k, h = fig.koerper, fig.h
    nh = lambda *a: fig.g(*a)
    laeufe = nh('uschenkel.L', 'uschenkel.R') * 1.3 + nh('oschenkel.L', 'oschenkel.R') * .8 + nh('fuss.L', 'fuss.R') * .9
    fig.teil('lauffell', zotteln(k, lambda v: np.minimum(.11 + .07 * (v[:, 2] < .16 * h), .95 * v[:, 2]), .014, 1050, (0, .35, -1), lambda v: laeufe, 1, .25, .24, 3), dunkel, kante=0)
    fig.teil('maehne', zotteln(wulst, .22, .017, 330, (0, .8, -.7), None, 2, .25, .7, 4), hell, kante=0)
    ruecken = nh('brust', 'schluessel.L', 'schluessel.R', 'hals') * (.10 + 1. * (k.v[:, 1] > .0)) * glattstufe(.70 * h, .84 * h, k.v[:, 2])
    fig.teil('nackenfell', zotteln(k, lambda v: .10 + .10 * glattstufe(.76 * h, .84 * h, v[:, 2]), .015, 620, (0, .7, -1), lambda v: ruecken, 3, .25, .35, 3), hell, kante=0)
    p = lambda v: (v - ort) @ M / mass
    locke = lambda v: 1. * (p(v)[:, 2] > .080) * (p(v)[:, 1] < .07) * (np.abs(p(v)[:, 0]) < .075) + .35 * (p(v)[:, 1] < .0)
    vorn = M @ v3(0, .8, -.4)
    fig.teil('stirnlocke', zotteln(kopf, .095, .012, 170, vorn, locke, 4, .4, .35, 4), hell, kante=0)
    unterarm = nh('uarm.L', 'uarm.R') * (.2 + (k.v[:, 1] > -.03))
    fig.teil('armfell', zotteln(k, .075, .011, 380, lambda v: np.stack([np.sign(v[:, 0]) * .45, 0 * v[:, 0] + .45, 0 * v[:, 0] - .9], 1), lambda v: unterarm, 5, .25, .28, 3), dunkel, kante=0)
    kinn = ort + mass * M @ v3(0, .36, -.13)
    bart = schnur(kinn - (.03, .06, 0), kinn + (.03, 0, 0), .24, (0, .1, -1), .010, 46, 6, .03, .15, .6, 5)
    bart.w = fig.w_starr(len(bart.v), 'kiefer')
    fig.teil('bart', bart, hell, kante=0)
    # Kriegsschurz in Teamfarbe, breiter Eisengurt, Schulterpanzer, Riemen
    ei, le = S.eisen(rost=.9, farbe='#7d7973', dunkel='#45403b'), S.leder('#3c2819')
    vorn_ = fig.rock(.572, .24, weite=.13, falten=6, tiefe=.018, ab=.046, bogen=(-52, 52), nu=34, nv=16, zipfel=.08)
    hint = fig.rock(.572, .20, weite=.17, falten=7, tiefe=.018, ab=.046, bogen=(112, 248), nu=40, nv=16, zipfel=.10, saat=3)
    fig.teil('schurz', vorn_, S.tuch(team='haupt'), schwung=wehen(.03))
    fig.teil('schurz_h', hint, S.tuch(team='haupt'), schwung=wehen(.04))
    fig.teil('lederschurz', fig.rock(.572, .40, weite=.055, falten=8, tiefe=.012, ab=.020, nu=64, nv=9, beine=.9, zipfel=.05), le)
    fig.teil('gurt', fig.guertel(.575, .12, .018, ab=.034), le)
    fig.teil('gurtband', fig.guertel(.575, .032, .014, ab=.050), ei)
    vor = -fig._bund(.575 * h, np.linspace(0, TAU, 16, endpoint=False), .056 * f)[0]
    schnalle = drehteil([(.105, 0), (.112, .012), (.095, .026), (.050, .034), (.040, .050), (0, .054)], 24).matrix(ausrichten((0, 0, 1), (0, -1, 0)), (0, vor, .575 * h))
    fig.starr('schnalle', schnalle, 'huefte', S.bronze())
    schulterplatte(fig, S.teammetall(), .185, 4, 'L', rand=ei, stachel=3)
    schulterplatte(fig, le, .160, 2, 'R', stachel=0)
    v = k.v
    quer = np.abs(v[:, 0] * .62 + (v[:, 2] - .755 * h)) < .032 * f * 1.3
    fig.teil('brustriemen', fig.huelle(quer & (nh('brust', 'bauch', 'schluessel.L', 'schluessel.R') > .5), .020, .012, 4), le)
    # Halseisen, Armschellen, gerissene Ketten
    hm = fig.G['hals'][0] + v3(0, -.01, -.015)
    fig.starr('halseisen', ring(.232, .024, 34, 8, 2.2).skaliert(1, .95, 1).gedreht('x', 26).verschoben(*hm), {'hals': .35, 'brust': .65}, ei)
    glied = ring(.034, .0100, 10, 6).skaliert(.75, 1.28, 1).gedreht('x', 90)
    for q, g in (('L', 1), ('R', -1)):
        a, b = fig.G['uarm.' + q]
        d, e = norm(b - a), a + (b - a) * .80
        fig.starr('schelle' + q, ring(.090, .020, 24, 8, 2.6).matrix(ausrichten((0, 0, 1), d), e) + ring(.090, .009, 24, 6).matrix(ausrichten((0, 0, 1), d), e + d * .035) + ring(.090, .009, 24, 6).matrix(ausrichten((0, 0, 1), d), e - d * .035), 'uarm.' + q, ei)
    gib(fig, 'R', labrys(), 1.10)
    ketten = [Haengt('k' + q, [('kette', sum((glied.gedreht('z', 90 * (i % 2)).verschoben(0, 0, -.03 - .062 * i) for i in range(z)), LEER), ei)], q, (-.20, y, 0)) for q, z, y in (('L', 7, .085), ('R', 4, -.085))]
    figur = MitKetten(fig, ketten)
    figur.h = 1.86
    # Haltungen
    ruhe = Haltung().rumpf(24, dreh=12).kopf(-14, dreh=-10).bein('L', vor=32, knie=46, seit=16, ein=-14).bein('R', vor=4, knie=44, seit=17, ein=-18).faust('L').faust('R').dreh('kiefer', 'x', 4)
    ruhe.greif('R', (.16, -.52, -.46), (.30, .50, .82), pol=(1, .5, -.6)).arm('L', vor=24, seit=30, ein=16, beuge=52)
    hoch = Haltung(ruhe).rumpf(-16, dreh=-10).kopf(10, dreh=8).setz('kiefer').dreh('kiefer', 'x', 24).greif('R', (-.12, -.16, .84), (.08, .92, .35), pol=(1, .3, .2)).mitgreifen('L', -.32, pol=(1, .3, .2))
    hoch.bein('L', vor=26, knie=26, seit=16).bein('R', vor=-10, knie=36, seit=18)
    ueber = Haltung(hoch).rumpf(14, dreh=0).greif('R', (-.14, -.66, .60), (0, -.30, .95), pol=(1, .2, .1)).mitgreifen('L', -.32, pol=(1, .2, .1))
    erdstoss = Haltung(ruhe).rumpf(58, dreh=6).kopf(-34, dreh=-4).setz('kiefer').dreh('kiefer', 'x', 28).bein('L', vor=82, knie=92, seit=20, ein=-10).bein('R', vor=0, knie=76, seit=22, ein=-14).wurzel(0, -.30, 0)
    erdstoss.greif('R', (-.16, -.80, -.42), (-.02, -.93, -.34), 'welt', (1, .3, .1)).mitgreifen('L', -.32, pol=(1, .3, .1))
    schleift = Haltung(ruhe).rumpf(54, dreh=-6).kopf(-10, dreh=4).setz('kiefer').dreh('kiefer', 'x', 12).greif('R', (.46, .42, -.60), (.30, .92, .16), 'welt', (1, .5, -.1)).arm('L', vor=30, seit=34, beuge=82)
    stampft = A.gehen(ruhe, 28, 46, arme=20, vorlage=4, dreh=9, wiegen=7, seit=15, beuge=26)
    stuermt = A.gehen(schleift, 46, 84, arme=40, vorlage=6, dreh=12, wiegen=5, seit=11, beuge=34, wind=.14)

    def schnaubt(t):
        s = np.sin(TAU * t)
        return A.stehen(ruhe, 3.2)(t).dreh('kopf', 'z', 7 * np.sin(TAU * t + .9)).dreh('kopf', 'x', 4 * s).dreh('kiefer', 'x', 3 * s)

    F = A.folge
    kniet = Haltung(ruhe).rumpf(50, neig=8, dreh=-8).kopf(20, dreh=-10).bein('L', vor=58, knie=112, seit=18).bein('R', vor=28, knie=112, seit=18)
    liegt = Haltung(ruhe).setz('huefte').dreh('huefte', 'x', 80).dreh('huefte', 'z', 10).rumpf(4, neig=6, dreh=0).kopf(-24, neig=8, dreh=34).setz('kiefer').dreh('kiefer', 'x', 16)
    liegt.bein('L', vor=14, knie=26, seit=20).bein('R', vor=-2, knie=14, seit=16).greif('R', (.50, -.55, -.25), (.25, -1, 0), 'welt', (1, 0, .3)).frei('L').arm('L', vor=150, seit=30, beuge=30).faust('L', .4, .3)
    tod = umfallen(fig, (0, ruhe), (.34, kniet), (.80, liegt), (1, liegt))
    anims = satz(ruhe, zehenstand(stampft, 50), (zehenstand(F((0, ruhe), (1, hoch)), 50), zehenstand(F((0, hoch), (.20, ueber), (.40, erdstoss), (.68, erdstoss), (1, misch(erdstoss, ruhe, .7))), 50)), tod, lauf=zehenstand(stuermt, 50))
    anims['idle'] = (4, zehenstand(schnaubt, 50))
    return Einheit(figur, 2.9, {n: (z, _pendeln(fn, n)) for n, (z, fn) in anims.items()}, schritt=.62)


def _pendeln(fn, name):
    """Kettenenden hängen und schwingen dem Schritt nach."""
    weit = {'idle': .06, 'walk': .30, 'run': .8, 'windup': .5, 'strike': .5, 'die': .1}[name]

    def g(t):
        k = fn(t)
        for q, p in (('L', 0.), ('R', .4)):
            schwung(k, 'k' + q, (weit * .4 * np.sin(TAU * (t + p)), weit * np.cos(TAU * (t + p)) + weit * .4, -1))
        return k
    return g


class MitKetten:
    """Figur mit frei hängenden Ketten an den Händen."""

    def __init__(s, fig, ketten):
        s.fig, s.ketten, s.h = fig, ketten, fig.h
        s.teile = fig.teile + [t for k in ketten for t in k.teile]

    def punkte(s, h, phase=0.):
        r = s.fig.punkte(h, phase)
        for k in s.ketten:
            r += k.punkte(s.fig, h, phase)
        return [np.maximum(v, (-9, -9, 0)) for v in r]   # Schurz und Ketten bleiben auf dem Boden liegen
