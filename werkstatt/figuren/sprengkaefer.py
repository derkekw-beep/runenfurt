"""Sprengskelett: rennt kopflos mit brennendem Pulverfass vor dem Bauch. Angekohlte Knochen, aufgerissener Kiefer, wehendes Halstuch in Teamfarbe."""
from kit import *
from figuren.teile_d import *


def pulverfass(h=.46, r=.185):
    """Fass um den Ursprung, Achse z: Bauch in abblätternder Teamfarbe, Stricke, brennende Lunte, Pulverspur am Spund."""
    hz, eis, seil = S.holz('#5a3e28', alt=.6), S.eisen(rost=1.3, dunkel='#3c3632'), S.tuch('#8a7452', '#4a3820')
    form = lambda t: r * (.80 + .20 * np.sin(np.pi * t))
    u = np.linspace(.335, .665, 9)
    farbe = drehteil([(form(t) + .009, (t - .5) * h) for t in u], 40, deckel=False).verdickt(.006)
    lunte = rohr([(0, 0, h * .46), (.03, -.02, h * .60), (.10, -.05, h * .68), (.17, -.04, h * .80), (.21, -.07, h * .96)], .011, 7, 18)
    z = np.linspace(-.40, .40, 2)
    stricke = sum((ring(form(.5 + q) + .012, .012, 34, 7).gedreht('x', w).verschoben(0, 0, q * h) for q, w in ((z[0], 5), (z[1], -6))), LEER())
    spund = zylinder((0, 0, h * .44), (0, 0, h * .50), .035, .030, 12, .004)
    return R.fass(h, r, hz, eis) + [('farbe', farbe, S.teammetall()), ('lunte', lunte, seil), ('stricke', stricke, seil), ('spund', spund, eis),
                                    ('funke', flamme(.036).verschoben(.215, -.072, h * 1.01), FUNKE())]


def bau():
    fig = gerippe(1.42, S.knochen('#a68f6a', '#33261a', '#0f0b08'), kopf=1.46, kiefer=1.46, hand=1.5, oschenkel=(.95, 1.5), uschenkel=(.98, 1.6))
    f = fig.h / 1.5
    augen(fig, S.glut('#ff4a10', '#ffb050', 5.), .0105)
    leder, fetzen_ = S.leder('#3a281c'), S.tuch('#3a3029', '#181310')
    fig.teil('schurz', fig.rock(.60, .40, weite=.05, falten=7, zipfel=.14, bogen=(-170, 170), ab=.028, nu=56, nv=12), fetzen_, schwung=wehen(.04))
    fig.teil('gurt', fig.guertel(.595, .045, ab=.034), leder)
    for g in (1, -1):
        fig.teil(f'trage{g}', riemen(fig, .82, g, .60, .045, .030), leder)

    # Halstuch mit langen Enden, die beim Rennen nach hinten stehen
    team = S.tuch(team='haupt')
    a, b = fig.G['hals']
    A = np.linspace(0, TAU, 40, endpoint=False)
    for i, (t, r, d) in enumerate(((.02, .098, .034), (.30, .088, .034), (.58, .074, .028))):
        c = a + (b - a) * t
        P = np.stack([np.cos(A) * r * 1.08, np.sin(A) * r * (1 + .06 * np.sin(A * 3 + i)), .018 * np.sin(A + i * 2) - .020 * np.sin(A)], 1) * f + c
        n = gitter(np.array([[p + (norm((p - c) * (1, 1, 0)) * np.cos(w) + v3(0, 0, 1) * np.sin(w)) * d * f * (1 + .18 * np.sin(k * .9 + i)) for w in np.linspace(0, TAU, 9, endpoint=False)] for k, p in enumerate(P)]), True, True)
        n.f = [q[::-1] for q in n.f]
        fig.starr('halstuch', n.genarbt(.008 * f, 16, i), {'hals': .5, 'brust': .5}, team)
    ort = a + (b - a) * .35 + v3(0, .10, 0) * f
    fig.starr('knoten', stein(.042 * f, 3, .3, 12).verschoben(*ort), {'hals': .5, 'brust': .5}, team)
    for i, (x, l, b) in enumerate(((.035, .60, .13), (-.035, .46, .11))):
        t, q = np.linspace(0, 1, 16), np.linspace(-.5, .5, 7)
        riss = np.random.default_rng(i).uniform(.80, 1.05, 7)
        P = np.array([[(x * (1 + 2.5 * tt) + qq * b * (.45 + .75 * tt), l * tt * (1 - (1 - e) * tt ** 3), -.03 - .10 * tt ** 1.6 + .014 * np.sin(qq * 9 + tt * 5 + i)) for qq, e in zip(q, riss)] for tt in t]) * f
        fig.starr('ende', gitter(P).verdickt(.006).verschoben(*ort), {'hals': .3, 'brust': .7}, team, schwung=flattertuch(ort[1], l * f, i))
    return einheit(fig)


def flattertuch(y0, l, i):
    """Tuchende, das vom Knoten weg nach hinten schlägt; steht es, hängt es herab (h.extra['wind'])."""
    def fn(ruhe, v, h, phase):
        t = np.clip((ruhe[:, 1] - y0) / l, 0, 1)
        haengen = 1 - min(1., h.extra.get('wind', 0.) * 9)
        s = np.sin(TAU * phase * 2 - t * 6 + i * 1.7) * t
        return np.stack([.030 * s, -haengen * t * l * .55, -haengen * t * l * .75 + .045 * s], 1)
    return fn


def einheit(fig):
    for n, z, st, *o in pulverfass():
        fig.starr(n, z, 'brust', st, schwung=zwischen_haenden(fig, (0, -.045, .10)))
    halt = dict(pol=(1, .5, -.35))
    ruhe = Haltung().rumpf(-6, neig=3).kopf(14, neig=-6)
    ruhe.bein('L', vor=26, knie=34, seit=10).bein('R', vor=-2, knie=30, seit=12, ein=-15)
    for q in 'LR':
        ruhe.greif(q, (-.10, -.66, -.50), (-.75, -.45, .55), **halt).faust(q, .35, .3)
    ruhe.dreh('kiefer', 'x', 12)
    ruhe.extra['kipp'] = 14
    lauf = Haltung(ruhe).rumpf(8).kopf(-6).dreh('kiefer', 'x', 14)

    hoch = Haltung(ruhe).rumpf(-22).kopf(-22).dreh('kiefer', 'x', 16).bein('L', vor=34, knie=52, seit=10).bein('R', vor=8, knie=50, seit=12, ein=-15)
    vor = Haltung(ruhe).rumpf(34).kopf(-34).dreh('kiefer', 'x', 16).bein('L', vor=52, knie=30, seit=8).bein('R', vor=-46, knie=14, seit=8, ein=-10)
    for q in 'LR':
        hoch.greif(q, (-.16, -.22, .78), (-.6, .3, .6), pol=(1, -.2, .2))
        vor.greif(q, (-.12, -.92, .12), (-.7, -.3, .6), pol=(1, .2, -.1))
    hoch.extra['kipp'], vor.extra['kipp'] = -20, 60
    vor.wurzel(0, -.12, 0)
    schlag = A.folge((0, ruhe), (1, hoch)), A.folge((0, hoch), (.32, vor), (.7, vor), (1, misch(vor, ruhe, .5)))
    gang = A.gehen(lauf, 46, 96, vorlage=16, dreh=12, wiegen=6, seit=5, beuge=12, rahmen=.03, wind=.13)
    return Einheit(fig, 1.5, satz(ruhe, gang, schlag, hinfallen(fig, ruhe, 'vorn', ('dauben',)), atmen=3.), schritt=.95)
