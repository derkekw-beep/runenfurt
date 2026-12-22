"""Armbrustschützin: Söldnerin mit Eisenhut und Kettenhaube, gestepptem Rock, schwerer Stahlarmbrust und großer Pavese auf dem Rücken."""
from .teile_c import *


def armbrust_schwer(holz, stahl):
    """Belagerungsarmbrust: Säule entlang z (Mündung oben), Griff im Ursprung, Oberseite -y. Bogen und Sehne kommen getrennt, weil sie sich spannen."""
    saeule = kasten(.050, .062, .50, .012).verschoben(0, .004, .20) + kasten(.046, .085, .20, .020).gedreht('x', -7).verschoben(0, .018, -.20) + kasten(.040, .050, .14, .014).verschoben(0, .010, -.06)
    beschlag = kasten(.058, .070, .03, .006).verschoben(0, .004, .12) + kasten(.060, .072, .05, .006).verschoben(0, .004, .40) + zylinder((-.030, -.028, .085), (.030, -.028, .085), .018, .018, 12, .003)
    buegel = ring(.062, .0095, 22, 7).skaliert(1, 1.15, 1).gedreht('x', 90).verschoben(0, .004, .515)
    abzug = rohr([(0, .035, .02), (0, .075, -.02), (0, .085, -.16)], [.008, .007, .006], 7, 10)
    bund = sum((rohr([(-.034, y, .43), (.034, -y, .385)], .009, 6) for y in (-.034, .034)), LEER) + sum((rohr([(.034, y, .43), (-.034, -y, .385)], .009, 6) for y in (-.034, .034)), LEER)
    return [('saeule', saeule, holz), ('beschlag', beschlag + buegel + abzug, stahl), ('bund', bund, S.tuch('#8a7a5c'))]


def armbrust_an(fig, k=1.2, spann=.80, holz=None, stahl=None):
    """Armbrust in die rechte Faust; extra['sehne'] 1 gespannt, extra['pfeil'] 1 Bolzen liegt auf."""
    holz, stahl = holz or S.holz('#5a3c24', '#26160b'), stahl or S.schwarzstahl(rost=.5)
    fuehre(fig, 'R', armbrust_schwer(holz, stahl), k, achse=1)
    x = np.linspace(-1, 1, 23)
    r = np.interp(np.abs(x), [0, 1], [.021, .010])

    def stand(h):
        s = h.extra.get('sehne', 0.)
        z = .415 - (.10 + .07 * s) * np.abs(x) ** 1.7
        P = np.stack([x * spann / 2 * (1 - .05 * s), 0 * x + .002, z], 1)
        return P, v3(0, -.036, .32 * (1 - s) + .095 * s)

    def welt(fn): return lambda h, phase: (lambda lage, st: lage[0] + fn(h, *st).v * k @ lage[1].T)(waffenlage(fig, 'R', h, 1), stand(h))
    stahlbogen = lambda h, P, nuss: rohr(P, r, 8, None, 1.7, auf=(0, 1, 0))
    sehne = lambda h, P, nuss: rohr([P[0], nuss + (-.012, 0, 0), nuss + (.012, 0, 0), P[-1]], .0055, 6)
    ruhe = Haltung()
    beweglich(fig, 'stahlbogen', stahlbogen(ruhe, *stand(ruhe)), welt(stahlbogen), stahl)
    beweglich(fig, 'sehne', sehne(ruhe, *stand(ruhe)), welt(sehne), S.glatt('#b8ab8c', .8))
    schaft = zylinder((0, -.042, .10), (0, -.042, .52), .0095, .0095, 7) + umriss([(.004, 0), (.024, .01), (.024, .07), (.004, .10)], .004).verschoben(0, -.042, .12) + umriss([(.004, 0), (.024, .01), (.024, .07), (.004, .10)], .004).gedreht('z', 180).verschoben(0, -.042, .12)
    spitze = klinge(.075, .034, .018, .9, 4, verjuengung=1.).verschoben(0, -.042, .51)
    for name, netz, st in (('bolzen', schaft, S.holz('#8a7050')), ('bolzenspitze', spitze, S.eisen())):
        beweglich(fig, name, netz, (lambda netz: lambda h, phase: (lambda c, F: c + netz.v * k * (h.extra.get('pfeil', 0.) > .5) @ F.T)(*waffenlage(fig, 'R', h, 1)))(netz), st)


def pavese(b=.62, h=1.02):
    """Setzschild mit Mittelgrat: Außenseite -y, Mitte im Ursprung, bemalt in Teamfarbe mit abgeblättertem hellem Balkenkreuz."""
    woelb = lambda x: .30 * x * x - .075 * np.exp(-(x / .075) ** 2)
    xs, zs = np.linspace(-b / 2, b / 2, 27), np.linspace(-h / 2, h / 2, 11)
    rund = lambda x, z: z + (.035 * (1 - (2 * x / b) ** 2) * np.sign(z) if abs(abs(z) - h / 2) < 1e-6 else 0)
    platte = gitter(np.array([[(x, woelb(x), rund(x, z)) for z in zs] for x in xs])).verdickt(-.020)
    rand = [(x, rund(x, -h / 2)) for x in xs] + [(b / 2, z) for z in zs[1:-1]] + [(x, rund(x, h / 2)) for x in xs[::-1]] + [(-b / 2, z) for z in zs[::-1][1:]]
    rahmen = rohr([(x, woelb(x) + .008, z) for x, z in rand], .015, 7, deckel=False)
    streif = lambda x0, x1, z0, z1: gitter(np.array([[(x, woelb(x) - .024, z) for z in np.linspace(z0, z1, 3)] for x in np.linspace(x0, x1, 15)])).verdickt(-.006)
    kreuz = streif(-b * .46, b * .46, .10, .19) + streif(-.045, .045, -h * .44, .10) + streif(-.045, .045, .19, h * .44)
    return [('pavese', platte, S.teammetall()), ('rahmen', rahmen, S.eisen(rost=.8)), ('kreuz', kreuz, S.glatt('#a89c84', .8))]


def bau():
    fig = Mensch('frau', hoehe=1.72, haut=S.haut('#b58a6e', '#a06650', '#5a3a2a', falten=.15, dreck=.55), formen=Gesicht().wangen(.35, .5).braue(.35, .5).nase(.12, .1, .12).kinn(.05, .3),
                 masse={'kopf': 1.18, 'hand': 1.28, 'oarm': (.98, 1.14), 'uarm': (.98, 1.15), 'brust': (1., 1.03, 1.0), 'bauch': (1., 1.05), 'schluessel': (1.10, 1.08), 'oschenkel': (.93, 1.05), 'uschenkel': (.93, 1.12), 'fuss': 1.18})
    nur_haut(fig, *KOPF, *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#4a5a62', '#c2b8a6'))
    brauen(fig, S.haar('#4a2c1c', '#6e4528'), .14, .10)

    # Beine: Kettenbeinlinge, Eisenschienen, hohe Stiefel
    stahl, leder = S.eisen(rost=.55), S.leder('#4a3222', boden=.12)
    hose(fig, S.tuch('#4a4238', '#28221b'), .014, 1.7)
    stiefel(fig, leder, .72, .022, stulpe=.05)
    schienen(fig, stahl, ('uschenkel',), .040, -.06, .62, 'L')

    # Gesteppter Rock mit Kettenkragen, Brustblech, Schürze in Teamfarbe
    stepp = steppstoff('#8c7b5e', '#54452f')
    hemd(fig, stepp, .030, 1.88, .50, .01)
    fig.teil('schoss', fig.rock(.615, .345, weite=.09, falten=6, ab=.038, tiefe=.010, nu=80, dicke=.014), stepp, schwung=ueber_beine(fig, wehen(.012), .022))
    schurz = S.tuch(team='haupt')
    for name, bogen in (('schurz', (-62, 62)), ('schurz_h', (118, 242))): fig.teil(name, fig.rock(.60, .33, weite=.12, falten=5, ab=.060, bogen=bogen, zipfel=.03, nu=30), schurz, schwung=ueber_beine(fig, wehen(.025), .062))
    fig.teil('gurt', fig.guertel(.605, .055, ab=.062), S.leder('#33221a'))
    brustplatte(fig, stahl, .044, False, 14)
    schulterkragen(fig, S.kette(), .85, .745, .02, .040, 5, 0, 0, .8, 'kettenkragen')
    helm(fig, 'haube', S.kette(), 1.2)
    helm(fig, 'kessel', stahl, S.leder('#33221a'), 1.24, hebe=.10)
    schulterplatte(fig, stahl, .098, 2, 'L')
    handschuh(fig, S.leder('#5a3f2a'), .35, .010)

    # Pavese auf dem Rücken, Bolzenköcher und Spannhaken am Gürtel
    trage(fig, 'brust', pavese(), (0, .255, .665 * fig.h), 1.06, rot('x', 7) @ rot('z', 180))
    riemen(fig, (.075, .80), (-.09, .62), S.leder('#33221a'), .045, .012, .062)
    trage(fig, 'huefte', koecher(.27, .062, 9, S.leder('#5a3f2a'), '#9c8c70'), koerperpunkt(fig, -78, .45, .11), 1., rot('y', -8))
    trage(fig, 'huefte', [('haken', rohr([(0, 0, 0), (0, -.01, -.12), (.03, -.02, -.17), (.05, -.03, -.13)], .010, 7, 14) + rohr([(-.035, 0, 0), (-.035, -.01, -.12), (-.005, -.02, -.17), (.015, -.03, -.13)], .010, 7, 14), stahl)], koerperpunkt(fig, 30, .60, .08), 1.1, rot('z', 30))
    armbrust_an(fig, 1.32)

    # Ruhe: Armbrust schräg vor dem Leib, breiter Stand
    ruhe = Haltung().rumpf(3, dreh=10).kopf(2, dreh=-12).bein('L', vor=14, seit=12, knie=12).bein('R', vor=-10, seit=11, knie=10, ein=-24)
    ruhe.greif('R', (-.02, -.40, -.56), (-.62, -.52, .58), pol=(1, .5, -.6)).mitgreifen('L', .34).faust('R').faust('L', .8, .8)
    ruhe.extra.update(sehne=1, pfeil=1)

    # Anschlag: Schaft an der Wange, vorderes Bein trägt
    f = fig.h / 1.8
    stand = Haltung(ruhe).dreh('huefte', 'z', -14).rumpf(9, dreh=-20).kopf(8, neig=14, dreh=30).bein('L', vor=30, seit=9, knie=26, ein=-6).bein('R', vor=-22, seit=12, knie=10, ein=-26)

    def anschlag(ort, stiel, koerper=stand, **extra):
        k = setze(fig, Haltung(koerper), 'R', np.array(ort) * f, stiel, (1, .4, -.35)).mitgreifen('L', .36, (.5, .2, -1))
        k.extra.update(extra)
        return k
    heben = anschlag((-.13, -.36, 1.30), (.02, -1, -.16), sehne=1, pfeil=1)
    ziel = anschlag((-.095, -.33, 1.50), (.01, -1, .0), sehne=1, pfeil=1)
    stoss = anschlag((-.11, -.20, 1.54), (.02, -1, .30), Haltung(stand).rumpf(-7, dreh=-28).kopf(4, neig=8, dreh=32), sehne=0, pfeil=0)
    ab = anschlag((-.12, -.32, 1.36), (.02, -1, -.05), sehne=0, pfeil=0)

    # Marsch: Armbrust schussbereit an der Hüfte
    marsch = Haltung(ruhe).rumpf(8, dreh=0).kopf(0).greif('R', (.24, -.22, -.80), (-.05, -1, .10), pol=(.8, .7, -.6)).frei('L').arm('L', vor=6, seit=16, beuge=26).faust('L', .6, .5)
    return Einheit(fig, 2.1, satz(ruhe, A.gehen(marsch, 27, 40, arme=24, vorlage=3, wiegen=5, beuge=12, seit=7), (A.folge((0, heben), (1, ziel)), A.folge((0, ziel), (.07, stoss), (.30, stoss), (.75, ab), (1, heben))), sterben(ruhe, 'knie')), 'windup', .50)
