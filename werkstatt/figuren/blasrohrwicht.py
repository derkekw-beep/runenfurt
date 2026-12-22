"""Blasrohrgoblin: hagerer Alter mit Aschestreifen, Krähenschädel als Kopfputz und Federmantel; bläst Giftpfeile aus einem langen Rohr."""
from kit import *
from figuren.teile_f import *


def blasrohr(vorn=1.12, hinten=.17):
    """Bambusrohr entlang z, Mundstück unten bei -hinten."""
    z = np.linspace(-hinten, vorn, 60)
    knoten = np.abs((z * 5.2) % 1 - .5) > .44
    r = .0165 + .004 * knoten + .003 * (z > vorn - .05)
    rohr_ = drehteil([(.009, z[0])] + list(zip(r, z)) + [(.010, z[-1]), (.009, z[-1] - .03)], 14)
    mund = drehteil([(.010, 0), (.022, .004), (.024, .02), (.018, .05)], 12).verschoben(0, 0, -hinten - .01)
    federn = LEER
    for i, w in enumerate((-40, 10, 60)):
        federn = federn + feder(.17, .040, .15).gedreht('x', 180).gedreht('y', 12 * (i - 1)).gedreht('z', w).verschoben(.024, 0, vorn - .12)
    wickel_ = R.wickel(-.04, .05, .019, 7) + R.wickel(.36, .44, .019, 7) + R.wickel(vorn - .16, vorn - .11, .021, 5)
    for n in (rohr_, wickel_, federn):      # gewachsenes Holz ist nie ganz gerade
        n.v[:, 0] += .035 * (n.v[:, 2] - .2) ** 2
    return [('rohr', rohr_, S.holz('#8a6d40', '#3e2a16')), ('mundstueck', mund, S.knochen()), ('wickel', wickel_, S.leder('#33221a')), ('federn', federn, S.tuch(team='haupt'))]


def kraehenbalg(fig, dunkel):
    """Krähenschädel als Kopfputz: Schnabel über der Stirn, zerzauste Schwungfedern nach hinten."""
    m, h = kopfmass(fig)
    ort, k = m + h * (0, -.22, 1.02), h[0]
    schaedel_ = kugel((.62, .78, .50), 20, 14).genarbt(.03, 5)
    schnabel = rohr([(0, -.45, .02), (0, -1.05, .02), (0, -1.65, -.12), (0, -2.02, -.42)], [.34, .27, .15, .01], 12, 16, quer=.72)
    unten = rohr([(0, -.40, -.22), (0, -1.0, -.26), (0, -1.45, -.38)], [.18, .13, .01], 10, 12, quer=.9)
    hoehlen = kugel((.10, .17, .17), 12, 8, (.52, -.34, .06)) + kugel((.10, .17, .17), 12, 8, (-.52, -.34, .06))
    trage(fig, 'kopf', [('kraehenschaedel', schaedel_ + unten, S.knochen()), ('schnabel', schnabel, S.knochen('#4a4238', '#1d1814')), ('augenhoehlen', hoehlen, S.glatt('#0b0908', .9)),
                        ('kinnriemen', ring(1.03, .05, 34, 6, 2.2).skaliert(1, 1.08, 1).gedreht('x', 68).verschoben(0, .30, -.95), S.leder('#33221a'))], ort, k)
    rg = np.random.default_rng(6)
    teile = {True: LEER, False: LEER}
    for i in range(26):
        x = rg.uniform(-1, 1)
        l = rg.uniform(.16, .30) * fig.h / 1.3
        f = feder(l, .050, .18).gedreht('x', -58 - rg.uniform(0, 55)).gedreht('z', -x * 42 + rg.normal() * 8).verschoben(*(ort + k * v3(.62 * x, .45 + .25 * (1 - x * x), .30 - .5 * abs(x) - .02 * i)))
        teile[i % 3 == 0] += f
    fig.starr('balgfedern', teile[False], 'kopf', dunkel)
    fig.starr('balgfedern2', teile[True], 'kopf', S.tuch(team='haupt'))


def federmantel(fig, dunkel, n=84, saat=0):
    """Krähenfedern über Schultern und Rücken, dazwischen gefärbte in Teamfarbe."""
    v, a = fig.koerper.v, fig.koerper.normalen()
    oben, f = fig.G['hals'][0][2], fig.h / 1.3
    m = (fig.g('brust', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R') > .6) & ((v[:, 1] > -.02 * f) | (np.abs(v[:, 0]) > .10 * f)) & (v[:, 2] > oben - .17 * f)
    rg = np.random.default_rng(saat)
    i = rg.choice(np.where(m)[0], n)
    i = i[np.argsort(v[i, 2])]
    for nm, st, auswahl in (('federmantel', dunkel, [j for n_, j in enumerate(i) if n_ % 5 > 1]), ('federmantel2', S.tuch(team='haupt'), [j for n_, j in enumerate(i) if n_ % 5 < 2])):
        N, w = LEER, []
        for j in auswahl:
            d = norm(a[j] * .45 + (v[j, 0] * 2.2, .25, -.95))
            q = norm(a[j] - d * (a[j] @ d))
            k = feder(rg.uniform(.13, .20) * f, .048 * f, .12).matrix(np.stack([np.cross(q, d), q, d], 1), v[j] + a[j] * .014 * f)
            N = N + k
            w.append(np.repeat(fig.koerper.w[j][None], len(k.v), 0))
        N.w = np.vstack(w)
        fig.teil(nm, N, st, schwung=wehen(.012))


def backen(fig):
    """Aufgeblasene Wangen: h.extra['backen'] 0..1."""
    m, h = kopfmass(fig)
    p = (fig.koerper.v - m) / h
    b = sum(np.exp(-(((p - (g * .55, -.72, -.62)) / (.34, .5, .30)) ** 2).sum(1))[:, None] * v3(g * .34, -.16, 0) for g in (1, -1)) * h * (fig.g('kopf', 'kiefer') > .5)[:, None]
    return lambda ruhe, v, h_, phase: h_.extra.get('backen', 0.) * b @ fig.R['kopf'].T


def bau():
    alt = Gesicht(goblingesicht()).ohren(1.05, .02, .85).wangen(1.2, .6).mund(.55)
    haut_ = wichthaut('#434b30', '#6f6c4c', '#1b2116', '#5f4030', falten=1.4, bemalung='#a89e88')
    fig = goblin(1.3, haut_, alt, {'brust': (.98, .84), 'bauch': (1.04, .80, .80), 'hals': (1.35, .85), 'kopf': (1.32, 1.36, 1.5), 'oarm': (1.12, .80), 'uarm': (1.2, .88), 'oschenkel': (.80, .82), 'uschenkel': (.82, .88)}, auge=('#c8b84a', '#9a9070', 1.), saat=3, zaehne=3)
    dunkel = S.tuch('#26221f', '#0f0d0c', dreck=.3)
    fig.t_haut.schwung = backen(fig)
    hose(fig, S.leder('#3f3022', boden=.12), .012, .55)
    for nm, bogen in (('schurz', (-34, 34)), ('schurz_h', (132, 228))):
        fig.teil(nm, fig.rock(.55, .32, weite=.04, falten=5, zipfel=.10, bogen=bogen, nu=26, ab=.030), S.tuch(team='haupt'), schwung=ueber_bein(fig, .03))
    fig.teil('gurt', fig.guertel(.545, .04, ab=.034), S.leder('#33221a'))
    federmantel(fig, dunkel)
    zahnkette(fig, 11, .11, 4)
    kraehenbalg(fig, dunkel)
    for q in 'LR':
        binden(fig, 'uschenkel.' + q, S.leder('#3a2a1c'), .55, .95, 4, saat=2)
    # Kalebasse mit Gift und Pfeilköcher am Gürtel
    hue = fig.G['huefte'][1]
    kalebasse = drehteil([(0, -.062), (.040, -.045), (.050, -.015), (.034, .020), (.024, .036), (.028, .056), (.012, .078), (.010, .095), (0, .096)], 18)
    trage(fig, 'huefte', [('kalebasse', kalebasse, S.holz('#7a5a2c', '#3a2612'))], hue + (.135, .00, -.09), 1.05, rot('y', -14))
    pfeile = sum((zylinder((x, y, .02), (x * 1.5, y * 1.5, .15), .003, n=5) + kugel((.011, .011, .017), 8, 6, (x * 1.55, y * 1.55, .155)) for x, y in ((.014, 0), (-.012, .010), (0, -.014), (-.004, .018))), LEER)
    trage(fig, 'huefte', [('pfeilkoecher', drehteil([(0, -.09), (.026, -.088), (.030, .06), (.024, .06)], 12), S.leder('#4a3422')), ('pfeile', pfeile, S.tuch('#9a9078'))], hue + (-.135, -.02, -.06), 1.1, rot('y', 16) @ rot('x', 14))
    gib(fig, 'R', blasrohr(), 1.05)
    ruhe = Haltung().rumpf(30, dreh=-8).kopf(-30, dreh=10).bein('L', vor=44, knie=62, seit=12).bein('R', vor=8, knie=56, seit=16, ein=-18)
    ruhe.greif('R', (.02, -.42, -.36), (.40, -.42, .80)).mitgreifen('L', .36).faust('R').faust('L', .85)
    lauf = Haltung(ruhe).rumpf(36, dreh=6).kopf(-36).frei('L').arm('L', vor=48, seit=34, beuge=50).faust('L', .3, .2).greif('R', (.16, -.10, -.80), (.02, -1, .72))

    def anschlag(vor, neig=0., schub=.0):
        h = Haltung(ruhe).rumpf(vor, dreh=0).kopf(-vor + neig).bein('L', vor=58, knie=74, seit=10).bein('R', vor=-14, knie=72, seit=10, ein=-10)
        mund = ablage(fig, h, 'kopf', lippe(fig, 0, -.74))
        d = norm(v3(0, -1, .05))
        lege(fig, h, 'R', mund + d * (.17 + schub), d, pol=(.9, .1, -.9))
        return h.mitgreifen('L', .36, pol=(.6, -.2, -1))
    ziel, stoss = anschlag(20), anschlag(34, 4)
    ziel.extra['backen'] = 1.
    zurueck = anschlag(10, -4)
    return Einheit(fig, 1.40, satz(ruhe, A.gehen(lauf, 40, 70, arme=16, vorlage=4, wiegen=3, beuge=44, dreh=9), (A.folge((0, ruhe), (.7, ziel), (1, ziel)), A.folge((0, ziel), (.30, stoss), (.45, stoss), (.72, zurueck), (1, ziel))), tod(fig, ruhe, 'seite', 0), (4, 6, 4, 5, 6)), halt='windup', schritt=.72)
