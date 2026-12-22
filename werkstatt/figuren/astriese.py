"""Goblin-Oger: schwerer, buckliger Oger mit Hauern und entwurzeltem Baumstamm; im Weidenkorb auf seinem Rücken stehen zwei Speergoblins."""
from kit import *
from figuren.teile_f import *
from figuren.dornwerfer import speergoblin, wurf
KORB_B, KORB_T, KORB_H = .50, .33, .74      # Halbmaße und Höhe des Korbs


def baumkeule(laenge=1.95, griff=.46):
    """Junger Baum mit Wurzelballen als Keule: unten Griff mit Lederband, oben Wurzelstümpfe, Eisenband und Nägel."""
    z1 = laenge - griff
    rg = np.random.default_rng(12)
    stamm_ = rohr([(0, 0, -griff), (0, 0, 0), (.03, .01, z1 * .5), (0, 0, z1 * .85), (0, 0, z1)], [.052, .050, .066, .110, .150, .120], 16, 30).genarbt(.016, 7, 3)
    wurzeln = LEER
    for i in range(13):
        a, z, l = i * 2.4, z1 * rg.uniform(.80, 1.02), rg.uniform(.16, .34)
        d = v3(np.cos(a), np.sin(a), rg.uniform(-.1, .9))
        p = v3(np.cos(a) * .08, np.sin(a) * .08, z)
        wurzeln = wurzeln + rohr([p, p + d * l * .5 + rg.normal(size=3) * .03, p + d * l + rg.normal(size=3) * .06 - (0, 0, .05)], [.048, .032, .012], 8, 9).genarbt(.006, 14, i)
    eisen_ = sum((ring(.118, .016, 26, 6, 2.4).verschoben(0, 0, z) for z in (z1 * .62, z1 * .74)), LEER)
    for i in range(12):
        a, z = rg.uniform(0, TAU), z1 * rg.uniform(.64, .92)
        e = v3(np.cos(a), np.sin(a), 0)
        eisen_ = eisen_ + zylinder(e * .08 + (0, 0, z), e * .235 + (0, 0, z + .02), .016, .002, 7)
    return [('stamm', stamm_ + wurzeln, S.holz('#5a4530', '#20150c')), ('beschlag', eisen_, S.eisen(rost=1., dunkel='#2c2a28')), ('wickel', R.wickel(-.24, .20, .056, 11), S.leder('#33221a'))]


def korb(fig):
    """Geflochtener Tragkorb auf dem Rücken, über den Rand hängt Tuch in Teamfarbe. → Ort des Korbbodens in Ruhelage"""
    ruecken = fig.koerper.v[fig.g('brust') > .5][:, 1].max()
    ort = np.array([0, ruecken + KORB_T * .80, fig.G['brust'][1][2] - .50])
    w = np.linspace(0, TAU, 48, endpoint=False)

    def rand(z, k=1.):
        q = (.80 + .20 * z / KORB_H) * k
        return np.stack([np.sin(w) * KORB_B * q, np.cos(w) * KORB_T * q, np.full(48, z)], 1)
    wand = gitter(np.stack([rand(z) for z in np.linspace(0, KORB_H, 10)], 1), True).verdickt(.02)
    ruten = LEER
    for i, z in enumerate(np.linspace(.02, KORB_H, 19)):
        q = rand(z)
        q[:, :2] *= (1 + .028 * np.sin(np.arange(48) * TAU / 6 + (i % 2) * np.pi))[:, None]
        ruten = ruten + rohr(np.vstack([q, q[:1]]), .017 + .006 * (i in (0, 18)), 5, deckel=False)
    staebe = sum((rohr([rand(-.02)[i], rand(KORB_H + .05)[i]], .017, 6) for i in range(0, 48, 3)), LEER)
    tuch_ = []
    for a, b, l, saat in ((-1.15, 1.15, .50, 1), (1.45, 2.65, .40, 2), (3.62, 4.83, .44, 3)):
        g = []
        for u in np.linspace(a, b, 26):
            aus = v3(np.sin(u) * KORB_B, np.cos(u) * KORB_T, 0)
            n = norm(v3(np.sin(u) / KORB_B, np.cos(u) / KORB_T, 0))
            lang = l * (1 + .12 * np.sin(u * 9 + saat) + .06 * np.sin(u * 31))
            g.append([aus * .90 + (0, 0, KORB_H - .10), aus * .93 + (0, 0, KORB_H + .035)] + [aus * (1.03 - .10 * t) + n * (.03 + .022 * np.sin(u * 14 + saat) * t) + (0, 0, KORB_H + .04 - lang * t) for t in np.linspace(0, 1, 8)])
        tuch_.append(gitter(np.array(g)[::-1]).verdickt(.010))
    M = rot('x', -10)
    trage(fig, 'brust', [('korbwand', wand, S.holz('#4a3822', '#1c130a')), ('korbruten', ruten, S.holz('#7a6038', '#35240f', achse=0)), ('korbstaebe', staebe, S.holz('#5e4a2c', '#24180c')), ('korbtuch', sum(tuch_, LEER), S.tuch(team='haupt'))], ort, 1., M)
    return ort


def gesicht(fig, v):
    return Gesicht().unterkiefer(1.25).nase(-.45, 1.3, 0, .6).braue(1.5, 1.).stirn(1.2).wangen(.4, .9).mund(.7, 1., .7).kinn(.2, .8, .3).ohren(.35, .05, .5)(fig, v)


def oger():
    haut_ = wichthaut('#6a604a', '#92866a', '#38322a', '#84503e', matsch=.45, falten=1.1)
    masse = {'kopf': (.98, 1.12, 1.12), 'hals': (.45, 1.6), 'brust': (1.02, 1.42, 1.45), 'bauch': (1.0, 1.52, 1.62), 'huefte': (1., 1.40, 1.35), 'schluessel': (1.30, 1.55), 'oarm': (1.20, 1.70), 'uarm': (1.30, 1.82), 'hand': 1.85, 'oschenkel': (.76, 1.42), 'uschenkel': (.74, 1.50), 'fuss': 1.55}
    fig = goblin(3.0, haut_, gesicht, masse, (beule('bauch', .35, (.15, .14, .12), (0, -.075, -.03)), beule('brust', .90, (.19, .11, .11), (0, .055, .030))), auge=('#c07818', '#a88a60', .8), saat=51, zaehne=6)
    # Hauer, Nasenring, Halseisen mit Ketten zum Korb
    m, h = kopfmass(fig)
    hauer = LEER
    for g in (1, -1):
        p = lippe(fig, g * .42, -.84) + (0, .12 * h[1], 0)
        hauer = hauer + rohr([p, p + h * (g * .10, -.22, .10), p + h * (g * .16, -.20, .48), p + h * (g * .10, -.10, .72)], [.105 * h[0], .10 * h[0], .07 * h[0], .004], 9, 14)
    fig.starr('hauer', hauer, 'kiefer', S.knochen('#b8a578', '#5a4424'))
    fig.starr('nasenring', ring(.17 * h[0], .035 * h[0], 20, 8).gedreht('x', 78).verschoben(*(nase(fig) + h * (0, .10, -.20))), 'kopf', S.eisen(rost=.8))
    # Kleidung: Fellschurz, Tuch in Teamfarbe, breiter Gurt mit Schädeln
    hose(fig, S.fell('#4a3a2a', '#7a6448', '#1a120b'), .016, .62)
    fig.teil('fellrock', fig.rock(.60, .33, weite=.05, falten=9, zipfel=.10, ab=.022, nu=80), S.fell('#54422f', '#86704f', '#1d140c'), schwung=ueber_bein(fig, .03))
    for nm, bogen, tief in (('schurz', (-36, 36), .20), ('schurz_h', (140, 220), .26)):
        fig.teil(nm, fig.rock(.61, tief, weite=.07, falten=5, zipfel=.08, bogen=bogen, nu=30, ab=.040), S.tuch(team='haupt'), schwung=ueber_bein(fig, .05, .045))
    fig.teil('gurt', fig.guertel(.605, .075, ab=.050, dicke=.018), S.leder('#33221a'))
    vorn = fig.koerper.v[(fig.g('huefte', 'bauch') > .5) & (np.abs(fig.koerper.v[:, 2] - fig.z(.60)) < .06)][:, 1].min()
    trage(fig, 'huefte', [('gurtschaedel', totenschaedel(.012), S.knochen())], (0, vorn - .13, fig.z(.605)), 1.15)
    for q in 'LR':
        lederriemen(fig, q, breite=.055, ab=.022)
        binden(fig, 'uarm.' + q, S.leder('#3a2a1c'), .30, .92, 6, .012, 3)
        binden(fig, 'uschenkel.' + q, S.tuch('#5a4c3c', '#2a221a'), .45, .92, 6, .009, 4)
    schulterplatte(fig, S.teammetall(), .150, 2, 'L', hoch=.015)
    fig.starr('halseisen', ring(.21, .030, 34, 8, 1.7).skaliert(1, 1.02, 1).gedreht('x', 22).verschoben(0, fig.G['hals'][0][1] - .01, m[2] - 1.35 * h[2]), 'brust', S.eisen(rost=1.))
    return fig


def bau():
    fig = oger()
    boden_ = korb(fig)
    gib(fig, 'R', baumkeule(), 1.0)
    ruhe = Haltung().rumpf(34, dreh=6).kopf(-32, dreh=-6).bein('L', vor=20, knie=26, seit=12).bein('R', vor=0, knie=26, seit=13, ein=-16)
    ruhe.greif('R', (.22, -.36, -.62), (.38, -.30, .85), pol=(1, .5, -.3)).arm('L', vor=16, seit=24, beuge=46).faust('R').faust('L', .7, .6)
    hoch = Haltung(ruhe).rumpf(-8, dreh=-22).kopf(4, dreh=18).greif('R', (-.02, .02, .92), (-.05, .85, .55), pol=(1, .3, .2)).mitgreifen('L', -.17, pol=(1, .2, .2)).bein('L', vor=26, knie=20, seit=12).bein('R', vor=-12, knie=34, seit=14)
    mitte = Haltung(hoch).rumpf(16, dreh=0).kopf(-10).greif('R', (-.08, -.66, .52), (-.02, -.40, .92), pol=(1, .3, .2))
    tief = Haltung(ruhe).rumpf(50, dreh=10).kopf(-38).greif('R', (-.24, -.82, -.12), (-.05, -.88, .44), pol=(1, .3, 0)).mitgreifen('L', -.17, pol=(1, .2, 0)).bein('L', vor=54, knie=54, seit=14).bein('R', vor=-24, knie=30, seit=14)
    ende = misch(tief, ruhe, .7)
    gang = A.gehen(Haltung(ruhe).rumpf(32), 26, 36, arme=20, vorlage=6, wiegen=6, beuge=18, dreh=9, seit=8, rahmen=.05)
    # Besatzung
    besatzung, haltungen = [], []
    for i, (x, farbe) in enumerate(((.20, None), (-.21, wichthaut('#55592f', '#7c7848', '#222715', '#6e4430')))):
        g, h = speergoblin(1.20, 0, 61 + i, farbe, True)
        h = Haltung(h).dreh('huefte', 'x', -20).dreh('huefte', 'z', 16 if i == 0 else -20)
        h.boden = False
        besatzung.append((g, fig, 'brust', boden_ + rot('x', -10) @ v3(x, .02 - .05 * i, .17)))
        haltungen.append(h)
    h1, h2 = haltungen
    aus, los = wurf(h1)
    spaeh = Haltung(h2).kopf(-10, dreh=-30)

    def wippen(h, takt, k=1.):
        """Goblins federn im Korb mit."""
        def fn(t):
            n = Haltung(h)
            n.dreh('huefte', 'x', 4 * k * np.sin(TAU * t * takt)).dreh('huefte', 'y', 3 * k * np.cos(TAU * t)).dreh('kopf', 'z', 10 * np.sin(TAU * t))
            n.ort = np.array([0, 0, .02 * k * np.sin(TAU * t * takt + .6)])
            return n
        return fn

    def ohne_boden(fn):
        def g(t):
            h = fn(t)
            h.boden = False
            return h
        return g

    def fallen_(h, seite):
        def fn(t):
            b = A.weg(t)
            n = Haltung(h)
            n.frei('R').arm('R', vor=60 + 60 * b, seit=30, beuge=40).frei('L').arm('L', vor=90, seit=40 * b, beuge=30)
            n.extra['leer'] = 1
            return n.dreh('huefte', 'x', 30 * b).dreh('huefte', 'z', seite * 30 * b)
        return fn
    sturz = tod(fig, ruhe, 'vorn', 40)
    anims = {'idle': (4, zusammen(A.stehen(ruhe, 2.2, 1.2), wippen(h1, 1, .4), wippen(h2, 1, .4))), 'walk': (8, zusammen(gang, wippen(h1, 2), wippen(h2, 2))),
             'windup': (4, zusammen(A.folge((0, ruhe), (1, hoch)), ohne_boden(aus), wippen(spaeh, 1, .5))),
             'strike': (6, zusammen(A.folge((0, hoch), (.22, mitte), (.42, tief), (.60, tief), (1, ende)), ohne_boden(los), wippen(spaeh, 1, 2.))),
             'die': (6, zusammen(sturz, fallen_(h1, 1), fallen_(h2, -1)))}
    verbund = Verbund((fig, None, None, None), *besatzung)
    return Einheit(verbund, 3.70, anims, schritt=.46, ppu=48)
