"""Fürst: gealterter Landesherr mit Eisenkrone, langem grauem Haar, schwerem Pelzumhang und Kriegsarmbrust im Anschlag."""
from kit import *
from figuren.teile_a import *


def krone():
    """Schlichte, zerkratzte Goldkrone im Einheitskopf: Reif mit gestuften Blättern und dunklen Steinen."""
    gold = S.gold(farbe='#c0924a', dunkel='#6a4a20', rost=.12)
    reif = drehteil([(1.05, .30), (1.09, .33), (1.09, .60), (1.12, .64)], 40, deckel=False).verdickt(.07)
    blaetter = []
    for i in range(8):
        hoch = .62 if i % 2 == 0 else .34
        blatt = umriss([(-.20, 0), (.20, 0), (.10, hoch * .45), (.17, hoch * .62), (0, hoch), (-.17, hoch * .62), (-.10, hoch * .45)],
                       .06, .02)
        blaetter.append(blatt.gedreht('x', 6).verschoben(0, -1.09, .60).gedreht('z', i * 45))
    steine_ = summe(kugel((.075, .04, .095), 10, 7, (0, -1.13, .46)).gedreht('z', i * 45) for i in range(8))
    return [('krone', reif + summe(blaetter), gold), ('steine', steine_, S.glatt('#3a0f12', .25))]


def kriegsarmbrust():
    """Schwere Armbrust mit Stahlbogen, Fußbügel und Winde; Griff im Ursprung, Mündung oben."""
    hz, eis, zier = S.holz('#503420', '#1f120a'), S.schwarzstahl(rost=.45), S.bronze(farbe='#8a6636', dunkel='#3d2a18')
    x = np.linspace(-1, 1, 25)
    bogen = np.stack([x * .40, 0 * x + .004, .47 - .15 * np.abs(x) ** 1.7], 1)
    schaft = kasten(.052, .062, .66, .014).verschoben(0, .004, .17) + kasten(.046, .092, .15, .022).verschoben(0, .026, -.19)
    buegel = rohr([(-.045, 0, .48), (-.060, 0, .56), (0, 0, .62), (.060, 0, .56), (.045, 0, .48)], .009, 7, 20)
    bund = summe(ring(.036, .008, 16, 6, 1.6).skaliert(1, 1.15, 1).verschoben(0, .004, z) for z in (.42, .45, .30))
    winde = zylinder((-.075, .010, -.13), (.075, .010, -.13), .016, .016, 10) + zylinder((.075, .010, -.13), (.085, .010, -.13), .030, .030,
        12) + kasten(.010, .012, .15, .003).verschoben(.090, .010, -.08)
    sehne = rohr([bogen[0], (0, -.036, .13), bogen[-1]], .0042, 6)
    bolzen = zylinder((0, -.042, .13), (0, -.042, .56), .0085, .0085, 7) + klinge(.075, .034, .014, .9, 4).verschoben(0, -.042, .55)
    abzug = rohr([(0, .03, -.03), (0, .085, -.05), (0, .095, -.16)], .008, 6, 10)
    platten = summe(kasten(.004, .045, .20, .002).verschoben(g * .028, .004, .18) for g in (1, -1))
    return [('schaft', schaft, hz), ('bogen', rohr(bogen, .010 + .012 * (1 - np.abs(x)), 8, None, 1.5, auf=(0, 1, 0)), eis),
            ('beschlag', buegel + bund + winde + abzug, eis),
            ('zier', platten, zier), ('sehne', sehne, S.tuch('#b5a88c', '#6b604a')), ('bolzen', bolzen, S.eisen(rost=.3))]


def anschlag(ruhe):
    """Schaft an die Schulter, über den Bolzen zielen; Rückstoß reißt die Mündung hoch."""
    a = Haltung(ruhe).greif('R', (-.12, -.54, -.17), (-.02, -1, .05), pol=(1, .3, -.5)).mitgreifen('L', .34)
    a.rumpf(6, dreh=-14).kopf(12, neig=8, dreh=12).bein('R', vor=-16, knie=14, seit=8).bein('L', vor=16, knie=18, seit=7)
    b = Haltung(a).greif('R', (-.12, -.44, -.12), (-.02, -.96, .26), pol=(1, .3, -.5)).rumpf(-5, dreh=-20)
    return A.folge((0, ruhe), (.7, a), (1, a)), A.folge((0, a), (.12, b), (.45, b), (1, a))


def bau():
    zuege = Gesicht().alt(.8).braue(.4, .4).nase(.02, 0, .15).wangen(.4, .4)
    fig = Mensch('mann', hoehe=1.8, haut=S.haut('#b28c72', '#96594a', '#5a4030', .6, .5, falten=.6), formen=zuege, masse={
        'kopf': 1.14, 'hals': (.85, 1.0), 'schluessel': (1.05, 1.05), 'hand': 1.32, 'oarm': (.98, 1.05), 'uarm': (.98, 1.08),
        'brust': (.97, 1.04, 1.08),
        'bauch': (.95, 1.06, 1.12), 'oschenkel': (.98, 1.05), 'uschenkel': (.98, 1.08), 'fuss': 1.2})
    f = fig.h / 1.8
    samt, team, leder = S.tuch('#352a2c', '#151012', dreck=.7, boden=.2), S.tuch(team='haupt'), S.leder('#35241a')
    gold = S.gold(farbe='#a67d38', dunkel='#4f3516', rost=.25)
    pelz, haar = S.fell('#6e6252', '#b3a68e', '#241c15'), S.haar('#55514b', '#8d877c')
    fig.teil('augen', fig.augen, S.auge('#4c5a62', '#a39a88'))
    # Langer Fürstenrock mit Borte, darunter Kettenzeug
    hose(fig, samt, .014, 1.9)
    stiefel(fig, S.leder('#291b13', boden=.12), .60, .014, spitz=.03)
    hemd(fig, S.kette('#6b6e72'), .012, 1.55, .50, .012)
    hemd(fig, samt, .022, .95, .50, .0)
    fig.teil('rock', fig.rock(.61, .20, weite=.13, falten=9, tiefe=.022, ab=.036, schlitz=0, nu=64, nv=18, zipfel=.02), samt,
             schwung=faellt(fig, .03, .022))
    fig.teil('gurt', fig.guertel(.600, .055, .014, ab=.044), leder)
    trage(fig, 'huefte', [('schnalle', ring(.036, .009, 20, 7).gedreht('x', 90) + kugel((.018, .012, .018), 10, 7), gold)],
          vorn(fig, .60, .062), f)
    schienen(fig, leder, ('uarm',), .018, .20, .92)
    handschuh(fig, S.leder('#3d2a1c'), .12, .010)
    # Amtskette
    v = [(-.13, -.10, 1.40), (-.09, -.15, 1.30), (0, -.18, 1.24), (.09, -.15, 1.30), (.13, -.10, 1.40)]
    riemen(fig, 'amtskette', v, gold, .016, .040)
    p, a = auf_rumpf(fig.koerper.verdickt(0.), 0, 1.225 * f)
    trage(fig, 'brust', [('schild', kugel((.034, .012, .042), 14, 8), gold)], p[0] + a[0] * .050 * f, f)
    # Umhang in Teamfarbe mit Pelzkragen und Pelzsaum
    mantel(fig, team, .790, .035, .50, 1.00, .16, .105, 0, None, .04, 6, falten=6, ftiefe=.040, zipfel=.03)
    um = next(t for t in fig.teile if t.name == 'mantel').netz
    saum = um.teil(um.v[:, 2] < fig.z(.095))
    fell(fig, pelz, saum, .060, .009, 200, (0, .2, -1), None, 3, .3, .5, 'pelzsaum').schwung = wehen(.04, fig.z(.835))
    pelzkragen(fig, pelz, .275, .165, .048, .085, 740, .0105, 1)
    # Haar, Bart, Krone
    gekaemmt(fig, haar, 240, .52, .012, ziel=(0, 1.0, -.6), schritte=7, haengen=5)
    haare(fig, haar, .19, .0055, 250, 'unten', 'bart', krause=.14, schwer=.5)
    haare(fig, haar, .055, .0045, 110, 'unten', 'schnauz', krause=.15)
    haare(fig, haar, .009, .0030, 60, 'unten', 'braue', krause=.2)
    m, h = kopfmass(fig)
    trage(fig, 'kopf', krone(), m + (0, 0, .10) * h, h * 1.13)
    haut_weg(fig, fuesse(fig) | (fig.g('kopf', 'kiefer', 'hals') < .3))
    gib(fig, 'R', kriegsarmbrust(), 1.32, dreh=-90)
    ruhe = Haltung().rumpf(8, dreh=-8).kopf(2, dreh=4).bein('L', vor=12, knie=12, seit=6).bein('R', vor=-8, knie=12, seit=7, ein=-20)
    ruhe.greif('R', (-.02, -.42, -.56), (-.42, -.72, .30), pol=(1, .5, -.4)).mitgreifen('L', .30).faust('R').faust('L', .8)
    gang = A.hinken(ruhe, schritt=22, heben=26, wiegen=3, dreh=5, vorlage=4, beuge=10, wind=.04)
    tod = sterben(fig, ruhe, 'seite', ((.70, -.50, -.10), (.3, -1, 0)))
    return Einheit(fig, 2.15, satz(ruhe, gang, anschlag(ruhe), tod, (4, 8, 4, 5, 6)), halt='windup', schritt=.48)
