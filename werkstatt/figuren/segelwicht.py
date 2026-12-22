"""Goblin-Gleiter: ein Goblin hängt bäuchlings in den Riemen unter Schwingen aus Stangen, Tierhaut und Lumpen und wirft Speere."""
from kit import *
from figuren.teile_f import *
from figuren.dornwerfer import wurfspeer
BUG, NABE = v3(0, -.62, 1.02), v3(0, -.30, 1.06)      # Kielspitze und Knoten, von dem die Rippen ausgehen
RIPPEN = [v3(1.12, .02, 1.16), v3(1.02, .40, 1.12), v3(.70, .60, 1.07), v3(.36, .66, 1.04), v3(.02, .74, 1.02)]


def rippe(i, t):
    """Punkt auf Rippe i (gebogene Stange von der Nabe zur Flügelhinterkante)."""
    a, b = NABE, RIPPEN[i]
    return a + (b - a) * t + v3(0, 0, .10 * np.sin(np.pi * t) * (1 - i * .14))


def bespannung(i, saat):
    """Haut zwischen Rippe i und i + 1: vom Wind nach oben gebauscht, hinten eingerissen."""
    rg = np.random.default_rng(saat)
    risse = np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 7), rg.uniform(-.05, .03, 7))
    P = []
    for u, riss in zip(np.linspace(0, 1, 13), risse):
        bogen = np.sin(np.pi * u)
        P.append([rippe(i, s) * (1 - u) + rippe(i + 1, s) * u + v3(0, 0, .11 * bogen * np.sin(np.pi * min(1, t * .85))) for t in np.linspace(.03, 1, 12) for s in [t * (1 - (.17 - riss) * bogen * t ** 2)]])
    return gitter(np.array(P)).verdickt(.007)


def naht(i):
    """Grobe Stiche, mit denen die Haut an der Rippe hängt."""
    N = LEER
    for t in np.linspace(.12, .96, 13):
        p = rippe(i, t)
        N = N + ring(.020, .0045, 9, 5).gedreht('x', 90).matrix(ausrichten((0, 1, 0), RIPPEN[i] - NABE), p)
    return N


def gleiter():
    """Das Fluggerät: Kiel, je fünf Rippen, Bespannung aus Häuten und Tuch in Teamfarbe, Steuerschwanz, Riemenzeug."""
    w = Wesen([('huefte', None, (0, 0, 1.04), (0, .5, 1.02)), ('fl1.L', 'huefte', (.03, -.25, 1.06), (.55, .05, 1.16)), ('fl2.L', 'fl1.L', (.55, .05, 1.16), (1.12, .1, 1.16)), ('schwanz', 'huefte', (0, .62, 1.02), (0, 1.05, 1.02))])

    def fluegel(name, netz, stoff, **kw):
        """Links bauen, Gewichte weich vom Rumpf nach außen, rechts gespiegelt."""
        x = netz.v[:, 0]
        a, b = glattstufe(.02, .18, x), glattstufe(.45, .80, x)
        for q, n in (('.L', netz), ('.R', netz.gespiegelt())):
            n = n.kopie()
            n.w = np.zeros((len(n.v), len(w.namen)), np.float32)
            n.w[:, w.ix['huefte']], n.w[:, w.ix['fl1' + q]], n.w[:, w.ix['fl2' + q]] = 1 - a, a * (1 - b), a * b
            w.teil(name + q, n, stoff, **kw)

    def bauschen(ruhe, v, h, phase):
        k = glattstufe(.1, .9, np.abs(ruhe[:, 0])) * glattstufe(-.25, .6, ruhe[:, 1])
        return np.stack([0 * k, 0 * k, .035 * k * np.sin(TAU * phase - ruhe[:, 1] * 6 + ruhe[:, 0] * 4)], 1)
    holz_, seil, haut1, haut2 = S.holz('#5e452c', '#20140b'), S.tuch('#6e5e46', '#2c2318'), S.leder('#7a6044', '#33241a', '#a08058'), S.leder('#5c4632', '#241811', '#8a6a4a')
    for i in range(5):
        stange = rohr([rippe(i, t) for t in np.linspace(0, 1.03, 12)], [.021, .017, .009], 8).genarbt(.003, 18, i)
        if i < 4:
            fluegel(f'rippe{i}', stange, holz_)
            fluegel(f'bespannung{i}', bespannung(i, i), (haut1, S.tuch(team='haupt'), haut2, S.tuch(team='haupt'))[i], schwung=bauschen, kante=0)
        fluegel(f'naht{i}', naht(i), seil)
    flicken = LEER
    for i, u, t, b in ((0, .45, .62, .13), (2, .55, .5, .11)):
        g = np.array([[rippe(i, tt) * (1 - uu) + rippe(i + 1, tt) * uu + v3(0, 0, .11 * np.sin(np.pi * uu) * np.sin(np.pi * tt * .85) + .008) for tt in np.linspace(t - b, t + b, 5)] for uu in np.linspace(u - .22, u + .22, 5)])
        flicken = flicken + gitter(g).verdickt(.008)
    fluegel('flicken', flicken, S.fell('#6a5a46', '#8a7a60', '#2a2018'), schwung=bauschen)
    quer = rohr([(0, -.02, 1.02), (.45, .02, 1.10), (.86, .06, 1.15)], [.022, .014], 8, 10)
    fluegel('querholm', quer, holz_)
    kiel = rohr([BUG, (0, 0, 1.04), (0, 1.02, 1.03)], [.020, .027, .016], 9, 16).genarbt(.003, 16)
    mast = rohr([(0, -.02, 1.02), (0, .0, 1.36)], [.018, .012], 8)
    ruder = [gitter(np.array([[(s * (.03 + .22 * t), .72 + .40 * t - .05 * abs(np.sin(s * 5)), 1.035 + .03 * np.cos(s * 4) * t) for t in np.linspace(0, 1, 7)] for s in np.linspace(-1, 1, 13)])).verdickt(.007), S.tuch(team='haupt')]
    w.starr('kiel', kiel + mast, 'huefte', holz_)
    w.starr('ruder', ruder[0], 'schwanz', ruder[1], schwung=bauschen, kante=0)
    spann = lambda ziel: rohr([(0, 0, 1.34), (np.array([0, 0, 1.34]) + ziel) / 2 - v3(0, 0, .02), ziel], .005, 5)
    fluegel('spanntaue', spann((.86, .06, 1.17)), seil)
    taue = spann((0, -.60, 1.03)) + spann((0, .95, 1.03))
    for g in (1, -1):
        taue = taue + rohr([(g * .10, -.18, 1.04), (g * .13, -.20, .82), (g * .12, -.24, .62)], .009, 6, 8) + rohr([(g * .08, .22, 1.04), (g * .13, .20, .80), (g * .12, .18, .64)], .009, 6, 8)
    w.starr('taue', taue + R.wickel(-.05, .05, .030, 7).gedreht('x', 90).verschoben(0, -.30, 1.05), 'huefte', seil)
    # Steuerholz, an dem sich der Goblin hält, und Tierschädel am Bug
    buegel = rohr([(-.20, -.42, 1.02), (-.23, -.47, .74), (.23, -.47, .74), (.20, -.42, 1.02)], .014, 8)
    w.starr('buegel', buegel, 'huefte', holz_)
    w.starr('schaedel', totenschaedel().skaliert(.66).gedreht('x', 12).verschoben(0, -.60, 1.10), 'huefte', S.knochen())
    w.h = 1.22
    return w


def bau():
    w = gleiter()
    fig = goblin(1.12, wichthaut('#5a5a38', '#807a52', '#24281a', '#74462e'), Gesicht(goblingesicht()).ohren(.95, .10, 1.0), {'oschenkel': (.80, .88), 'uschenkel': (.84, .92)}, auge=('#d0a020', '#a89058', 1.), saat=41, zaehne=4, hauer=.08)
    f = fig.h / 1.3
    hose(fig, S.leder('#46321f'), .014, 1.5)
    hemd(fig, S.fell('#5a4632', '#8a7050', '#20160e'), .018, .35, .50)
    fig.teil('schurz_h', fig.rock(.56, .30, weite=.04, falten=5, zipfel=.10, bogen=(100, 260), nu=36, ab=.030), S.tuch(team='haupt'), schwung=wehen(.05))
    fig.teil('gurt', fig.guertel(.565, .06, ab=.040), S.leder('#33221a'))
    for q in 'LR':
        lederriemen(fig, q, breite=.05, ab=.036)
        binden(fig, 'uarm.' + q, S.tuch('#5a4c3c', '#2a221a'), .25, .95, 6, saat=2)
        binden(fig, 'uschenkel.' + q, S.tuch('#5a4c3c', '#2a221a'), .55, .95, 4, saat=3)
    kappe(fig, S.leder('#4a3120', '#1f130b'), S.leder('#2a1c12'), kipp=-24)
    gib(fig, 'R', fluechtig(wurfspeer(.95, .46), 'leer'), 1.12 * f)
    versatz = np.array([0, .16, .02])
    lage = Haltung().dreh('huefte', 'x', 58).rumpf(2).kopf(-66)
    lage.boden = False
    lage.bein('L', vor=12, knie=42, seit=10, fuss=-40).bein('R', vor=-10, knie=30, seit=9, fuss=-40)
    griff = np.array([.16, -.47, .74]) - versatz

    def haengen(h):
        return lege(fig, h, 'L', griff, (-1, 0, 0), pol=(1, .6, -.4)).faust('L').faust('R')

    def speer(h, ort, richtung):
        return lege(fig, h, 'R', np.asarray(ort) - versatz, richtung, pol=(1, .5, .3))
    ruhe = speer(haengen(Haltung(lage)), (-.30, -.42, .70), (.10, 1, .22))
    ausholen = speer(haengen(Haltung(lage).rumpf(-14, dreh=-34).kopf(-48, dreh=26).bein('L', vor=30, knie=60, seit=12, fuss=-40).bein('R', vor=-20, knie=50, seit=12, fuss=-40)), (-.40, .10, .80), (.10, 1, -.12))
    werfen_ = speer(haengen(Haltung(lage).rumpf(28, dreh=26).kopf(-70, dreh=-16).bein('L', vor=-14, knie=24, seit=10, fuss=-40).bein('R', vor=4, knie=34, seit=10, fuss=-40)), (-.12, -.70, .42), (-.1, .8, .5))
    werfen_.extra['leer'] = 1
    danach = misch(werfen_, ruhe, .7)
    danach.extra['leer'] = 1

    def pendeln(vor, schwung_):
        """Goblin schaukelt in den Riemen, Beine schlenkern nach."""
        def fn(t):
            s, c = np.sin(TAU * t), np.cos(TAU * t)
            k = Haltung(ruhe).dreh('huefte', 'x', vor + 3 * s)
            k.dreh('oschenkel.L', 'x', schwung_ * c).dreh('oschenkel.R', 'x', -schwung_ * c).dreh('uschenkel.L', 'x', schwung_ * s).dreh('uschenkel.R', 'x', -schwung_ * s).dreh('kopf', 'z', 8 * s)
            return k
        return fn

    def schweben(neig, rollen, biegen):
        """Der Gleiter wiegt sich, die Flügelspitzen federn."""
        def fn(t):
            s, c = np.sin(TAU * t), np.cos(TAU * t)
            k = Haltung().dreh('huefte', 'x', neig + 2 * c).dreh('huefte', 'y', rollen * s).dreh('schwanz', 'x', -5 * c)
            for q, g in (('.L', -1), ('.R', 1)):
                k.dreh('fl1' + q, 'y', g * biegen * c).dreh('fl2' + q, 'y', g * biegen * 1.4 * np.cos(TAU * t - .9))
            k.ort = np.array([0, 0, -.025 * c])
            return k
        return fn
    steigen = Haltung().dreh('huefte', 'x', -14).dreh('fl1.L', 'y', -7).dreh('fl1.R', 'y', 7).dreh('fl2.L', 'y', -8).dreh('fl2.R', 'y', 8)
    stossen = Haltung().dreh('huefte', 'x', 15).dreh('fl1.L', 'y', 5).dreh('fl1.R', 'y', -5).dreh('fl2.L', 'y', 6).dreh('fl2.R', 'y', -6)
    null = schweben(0, 0, 0)(.25)

    # Absturz: ein Holm bricht, der Gleiter kippt ab und begräbt den Goblin unter den Schwingen
    kippen = Haltung().dreh('huefte', 'x', 26).dreh('huefte', 'y', 40).dreh('fl2.L', 'y', -88).dreh('fl1.L', 'y', -30).dreh('fl1.R', 'y', 12).dreh('schwanz', 'x', 20)
    liegt = Haltung().dreh('huefte', 'x', 9).dreh('huefte', 'y', 8).dreh('fl1.L', 'y', 30).dreh('fl2.L', 'y', 24).dreh('fl1.R', 'y', -36).dreh('fl2.R', 'y', -14).dreh('schwanz', 'x', -34)
    schlaff = Haltung(lage).dreh('huefte', 'x', 26).rumpf(-4).kopf(-18, dreh=30).arm('L', vor=150, seit=30, beuge=30).arm('R', vor=165, seit=48, beuge=50).bein('L', vor=8, knie=14, seit=16, fuss=-50).bein('R', vor=16, knie=44, seit=12, fuss=-50)
    zappeln = Haltung(lage).arm('L', vor=100, seit=50, beuge=40).arm('R', vor=70, seit=60, beuge=30).bein('L', vor=50, knie=70, seit=16, fuss=-40).bein('R', vor=-20, knie=40, seit=14, fuss=-40)
    for k in (zappeln, schlaff):
        k.extra['leer'] = 1
        k.boden = False
    verbund = Verbund((w, None, None, None), (fig, w, 'huefte', versatz))
    verbund.h = 1.22
    liegt.ort = np.array([0, 0, -np.percentile(np.vstack(verbund.punkte(Gemeinsam(liegt, schlaff)))[:, 2], 1)])
    anims = {'idle': (6, zusammen(schweben(0, 5, 3), pendeln(0, 5))), 'walk': (6, zusammen(schweben(9, 7, 5), pendeln(8, 9))),
             'windup': (4, zusammen(A.folge((0, null), (1, steigen)), A.folge((0, ruhe), (1, ausholen)))),
             'strike': (5, zusammen(A.folge((0, steigen), (.42, stossen), (.6, stossen), (1, null)), A.folge((0, ausholen), (.40, werfen_), (.6, werfen_), (1, danach)))),
             'die': (6, zusammen(A.folge((0, null), (.35, kippen), (.75, liegt), (1, liegt)), A.folge((0, ruhe), (.3, zappeln), (.75, schlaff), (1, schlaff))))}
    return Einheit(verbund, 1.30, anims, flug=1.5)
