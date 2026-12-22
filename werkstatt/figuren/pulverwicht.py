"""Sprenggoblin: gedrungen, rußig, Kopfverband über einem Auge, ein Pulverfass auf dem Rücken, wirft eine schwere Bombe mit beiden Händen über den Kopf.
bau(rasend=True) ist derselbe mit brennender Lunte am Fass: ohne Bombe, mit erhobenen Armen (figuren/pulverwicht_k.py)."""
from kit import *
from figuren.teile_f import *


def kopfverband(fig):
    """Schmutzige Binden um den Kopf, eine quer über das rechte Auge."""
    m, h = kopfmass(fig)
    N = LEER
    for hoehe, kipp, neig in ((.42, -10, 4), (.58, -16, -8), (.20, 6, 24), (.74, -22, 6)):
        r = 1.05 if hoehe < .5 else 1.0 if hoehe < .7 else .86
        N = N + ring(r, .035, 34, 6, 3.2).skaliert(1, 1.04, 1).gedreht('x', kipp).gedreht('y', neig).verschoben(0, 0, hoehe)
    zipfel = gitter(np.array([[(.35 + .16 * u + .1 * v, 1.0 + .22 * v, .45 - .95 * v + .05 * np.sin(u * 6)) for v in np.linspace(0, 1, 7)] for u in np.linspace(0, 1, 4)])).verdickt(.03)
    fig.starr('verband', (N + zipfel).skaliert(*(h * (1.03, 1.05, 1.))).verschoben(*m), 'kopf', S.tuch('#8c8068', '#4a3a28', dreck=.9))


def flamme(k=1., saat=0):
    """Züngelnde Flamme über dem Ursprung."""
    rg = np.random.default_rng(saat)
    N = LEER
    for i in range(6):
        a, l = i / 6 * TAU, rg.uniform(.10, .20)
        x, y = .030 * np.cos(a), .030 * np.sin(a)
        N = N + rohr([(x * .4, y * .4, -.01), (x, y, l * .35), (x * .7 + .012, y * .7, l * .7), (x * .2 + .02, y * .2, l)], [.018, .030, .016, .001], 7, 10)
    return N.skaliert(k)


def zuengeln(ruhe, v, h, phase):
    """Flammen flackern: nach oben hin stärker."""
    z = ruhe[:, 2] - ruhe[:, 2].min()
    return np.stack([.22 * z * np.sin(TAU * phase * 2 + z * 30), .22 * z * np.cos(TAU * phase * 3 + z * 26), .18 * z * np.sin(TAU * phase * 3)], 1)


def pulverfass(fig, brennt):
    """Fass auf dem Rücken mit Tuchband in Teamfarbe, Spund und Lunte."""
    f = fig.h / 1.3
    ruecken = fig.koerper.v[fig.g('brust', 'bauch') > .5][:, 1].max()
    ort = np.array([0, ruecken + .225 * f, fig.G['brust'][1][2] - .10 * f])
    M = rot('x', 6)
    hoch, r = .62, .245
    profil = lambda t: r * (.80 + .20 * np.sin(np.pi * t))
    band = drehteil([(profil(t) + .006, (t - .5) * hoch) for t in np.linspace(.33, .67, 7)], 30, deckel=False).verdickt(-.008)
    teile = R.fass(hoch, r, S.holz('#5a3e26')) + [('fassband', band.genarbt(.004, 14), S.tuch(team='haupt'))]
    spund = zylinder((.06, 0, hoch / 2 - .02), (.06, 0, hoch / 2 + .03), .040, .034, 12, .006)
    lunte = [(.06, 0, hoch / 2 + .02), (.07, .01, hoch / 2 + .09), (.12, .0, hoch / 2 + .13), (.16, -.02, hoch / 2 + .10)]
    teile += [('spund', spund, S.eisen(rost=.8)), ('lunte', rohr(lunte, .011, 6, 12), S.tuch('#8a7a5a'))]
    trage(fig, 'brust', teile, ort, f, M)
    if brennt:
        trage(fig, 'brust', [('flamme', flamme(1.5).verschoben(*lunte[1]), S.glut('#ff6a14', '#ffe6a0', 12.), dict(schwung=zuengeln))], ort, f, M)
        risse = LEER
        rg = np.random.default_rng(2)
        for a in np.linspace(0, TAU, 9)[:8]:
            t0 = rg.uniform(.06, .60)
            risse = risse + rohr([((profil(t) + .002) * np.cos(a + .05 * np.sin(t * 40)), (profil(t) + .002) * np.sin(a + .05 * np.sin(t * 40)), (t - .5) * hoch) for t in np.linspace(t0, t0 + rg.uniform(.18, .32), 9)], [.001, .009, .001], 5)
        trage(fig, 'brust', [('risse', risse, S.glut('#ff5a10', '#ffc060', 8.))], ort, f, M)
    else:
        trage(fig, 'brust', [('glimmen', stein(.018, 2, .2, 8).verschoben(*lunte[-1]), S.glut('#ff7a20', '#ffd080', 8.))], ort, f, M)


def bau(rasend=False):
    grob = Gesicht().nase(.55, .9, .5, 0).kinn(.4, .7, .3).unterkiefer(1.).braue(1.1, .9).stirn(1.1).wangen(.2, 1.).mund(.6, 1., .8).ohren(.95, -.12, .45)
    haut_ = wichthaut('#58593a', '#7d7550', '#23261a', '#7e4430', russ=.6)
    masse = {'kopf': (1.34, 1.55, 1.55), 'bauch': (.86, 1.20, 1.30), 'brust': (.88, 1.08, 1.05), 'oarm': (1.02, 1.12), 'uarm': (1.08, 1.22), 'hand': 1.6, 'oschenkel': (.66, 1.14), 'uschenkel': (.68, 1.20), 'fuss': 1.45, 'hals': (.5, 1.2)}
    fig = goblin(1.3, haut_, grob, masse, (beule('bauch', .3, (.13, .13, .11), (0, -.030, -.01)),), auge=('#d8a020', '#b89a60', 1.), saat=11, zaehne=5, hauer=.14)
    f = fig.h / 1.3
    hose(fig, S.leder('#443021', boden=.16), .016, 1.45)
    fig.teil('schuerze', fig.rock(.70, .24, weite=.07, falten=4, tiefe=.010, bogen=(-50, 50), nu=30, ab=.028), S.leder('#5a3f28', '#20130a', boden=.2), schwung=wehen(.015))
    fig.teil('schurz_h', fig.rock(.56, .24, weite=.06, falten=6, zipfel=.07, bogen=(62, 298), nu=54, ab=.030), S.tuch(team='haupt'), schwung=wehen(.03))
    fig.teil('gurt', fig.guertel(.565, .06, ab=.040), S.leder('#33221a'))
    schulterplatte(fig, S.teammetall(), .098, 2, 'LR')
    for q in 'LR':
        lederriemen(fig, q, breite=.05, ab=.030)
        schienen(fig, S.leder('#33221a'), ('uarm',), .014, .30, .95, q)
        binden(fig, 'uschenkel.' + q, S.tuch('#6a5c48', '#2a221a'), .50, .95, 5, .008, 2)
    kopfverband(fig)
    pulverfass(fig, rasend)
    for x in (-.115, .125):
        trage(fig, 'huefte', [(n, z, st) for n, z, st in R.bombe(.042)[:3]], fig.G['huefte'][1] + f * v3(x, -.125, -.10), f)
    ruhe = Haltung().rumpf(34).kopf(-34, dreh=8).bein('L', vor=34, knie=46, seit=15).bein('R', vor=20, knie=46, seit=15, ein=-14)
    if rasend:
        return rasender(fig, ruhe)
    kugel_r = .125 * f

    def halten(h, ort, stiel=(.25, -.45, 1)):
        """Bombe mit beiden Händen: rechts sitzt sie an der Handfläche, links greift gegenüber."""
        h.greif('R', ort, stiel, pol=(1, .4, -.5))
        fig.stell(h)
        g = fig.griff('R')[0]
        m = fig.punkt('hand.R', kern)
        B_ = fig.Gq['brust']
        return lege(fig, h, 'L', 2 * m - g, B_ @ (np.asarray(stiel, float) * (1, 1, 1)), pol=(1, .4, -.5))
    ort = (-.02, -.66, -.50)
    probe = Haltung(ruhe).greif('R', ort, (.25, -.45, 1), pol=(1, .4, -.5))
    fig.stell(probe)
    g = fig.griff('R')[0]
    m = np.array([0, g[1] - .01 * f, g[2] + .02 * f])
    m[0] = g[0] + kugel_r * .98
    kern = fig.R['hand.R'].T @ (m - fig.ts['hand.R'])
    for n, z, st in R.bombe(kugel_r):
        fig.an_pose('wurf' + n, z.verschoben(*m), 'hand.R', st, probe, schwung=weg_wenn('leer'))
    for q in 'LR':
        ruhe.faust(q, .35, .5)
    halten(ruhe, ort)
    hoch = halten(Haltung(ruhe).rumpf(-22).kopf(14).bein('L', vor=38, knie=34, seit=12).bein('R', vor=-18, knie=36, seit=14), (.0, .02, 1.02), (.2, .5, .9))
    mitte = halten(Haltung(ruhe).rumpf(10).kopf(-8).bein('L', vor=36, knie=36, seit=12).bein('R', vor=-20, knie=26, seit=12), (.0, -.62, .72), (.2, -.2, 1))
    tief = halten(Haltung(ruhe).rumpf(56).kopf(-40).bein('L', vor=54, knie=58, seit=12).bein('R', vor=-28, knie=22, seit=12), (.10, -.92, .10), (.2, -.8, .6))
    tief.extra['leer'] = 1
    ende = misch(tief, ruhe, .7)
    ende.extra['leer'] = 1
    gang = A.gehen(Haltung(ruhe).rumpf(30), 26, 50, vorlage=4, wiegen=8, beuge=34, dreh=8, seit=9, rahmen=0)
    return Einheit(fig, 1.50, satz(ruhe, gang, (A.folge((0, ruhe), (1, hoch)), A.folge((0, hoch), (.22, mitte), (.42, tief), (.6, tief), (1, ende))), tod(fig, ruhe, 'vorn', 0, 'leer'), (4, 8, 4, 5, 6)), schritt=.52)


def rasender(fig, ruhe):
    """Brennende Lunte: rennt schreiend mit hochgerissenen Armen, springt zum Schluss mit dem Fass voran."""
    auf = Haltung(ruhe).rumpf(16).kopf(-20).greif('R', (.45, -.10, .80), (.3, -.2, 1), pol=(1, .2, 0)).greif('L', (.45, -.10, .80), (.3, -.2, 1), pol=(1, .2, 0)).dreh('kiefer', 'x', 24)
    for q in 'LR':
        auf.faust(q, .15, .1)
    lauf_ = A.gehen(auf, 46, 95, vorlage=12, wiegen=7, beuge=30, dreh=10, seit=7, rahmen=.12)

    def rennen(t):
        k = lauf_(t)
        for q, p in (('L', 0), ('R', .5)):
            k.ik[q]['ort'] = k.ik[q]['ort'] + np.array([.16 * np.sin(TAU * (t + p)), 0, .10 * np.cos(TAU * 2 * (t + p))])
        return k

    def zappeln(t):
        k = A.stehen(auf, 3, 4)(t)
        for q, p in (('L', 0), ('R', .5)):
            k.ik[q]['ort'] = k.ik[q]['ort'] + np.array([.12 * np.sin(TAU * (t + p)), 0, .06 * np.cos(TAU * (t + p))])
        return k
    ducken = Haltung(auf).rumpf(48).kopf(-44).greif('R', (.35, .45, -.30), (.2, -.8, .5)).greif('L', (.35, .45, -.30), (.2, -.8, .5)).bein('L', vor=62, knie=92, seit=14).bein('R', vor=40, knie=92, seit=14)
    sprung = Haltung(auf).rumpf(-26).kopf(-4).greif('R', (.70, -.30, .55), (.6, -.2, .8)).greif('L', (.70, -.30, .55), (.6, -.2, .8)).bein('L', vor=62, knie=70, seit=22).bein('R', vor=-36, knie=66, seit=18)
    sprung.boden = False
    sprung.wurzel(0, -.12, .16)
    landen = Haltung(auf).rumpf(52).kopf(-46).greif('R', (.30, -.85, -.10), (0, -.8, .6)).greif('L', (.30, -.85, -.10), (0, -.8, .6)).bein('L', vor=66, knie=86, seit=16).bein('R', vor=30, knie=90, seit=16)
    folge_ = A.folge((0, ducken), (.30, sprung), (.46, sprung))
    zurueck = A.folge((.46, landen), (.70, landen), (1, misch(landen, auf, .6)))
    return Einheit(fig, 1.50, satz(zappeln(0), rennen, (A.folge((0, auf), (1, ducken)), lambda t: folge_(t) if t < .50 else zurueck(t)), tod(fig, auf, 'vorn', 0), (4, 6, 4, 6, 6)) | {'idle': (4, zappeln)}, schritt=.80)
