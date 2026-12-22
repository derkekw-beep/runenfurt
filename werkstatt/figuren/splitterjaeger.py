"""Alter Jäger: breiter Graubart in schwerem Pelzmantel und Fellmütze, Büchse mit Trichterlauf aus der Hüfte, Bälge und Fangeisen am Gepäck."""
from .teile_c import *


def trichterbuechse():
    """Kurze Büchse mit weitem Trichter: Lauf entlang z, Griff im Ursprung, Oberseite -y, Schloss rechts (+x)."""
    holz, messing, eisen = S.holz('#5a3820', '#21120a'), S.bronze(farbe='#93703e', dunkel='#4a331a'), S.eisen('#7c7e82', '#38393c', rost=.5)
    lauf = drehteil([(0, .06), (.034, .06), (.034, .20), (.029, .24), (.027, .44), (.034, .54), (.055, .61), (.082, .645), (.086, .655), (.076, .655), (.050, .60), (.026, .52), (0, .50)], 20, deckel=False).verschoben(0, -.034, 0)
    ringe = sum((ring(r, .006, 20, 6, 1.6).verschoben(0, -.034, z) for z, r in ((.215, .035), (.455, .029), (.555, .040), (.60, .053))), LEER)
    schaft = rohr([(0, .075, -.40), (0, .055, -.26), (0, .010, -.09), (0, 0, .06), (0, -.002, .22), (0, -.006, .40)], [.050, .046, .031, .031, .031, .022], 10, 24, quer=.82, auf=(0, 1, 0)) + kasten(.056, .135, .06, .016).verschoben(0, .078, -.40)
    schloss = kasten(.012, .05, .15, .004).verschoben(.032, -.004, .08) + rohr([(.040, .0, .04), (.044, -.050, .01), (.040, -.085, .045), (.040, -.082, .075)], [.009, .008, .007, .006], 6, 12) + kasten(.022, .035, .030, .005).verschoben(.038, -.035, .115) + kasten(.018, .008, .045, .002).gedreht('x', -20).verschoben(.038, -.070, .115)
    abzug = rohr([(0, .034, .07), (0, .070, .03), (0, .060, -.05)], .007, 6, 10)
    schnur = sum((ring(.034, .006, 16, 6).skaliert(.95, 1.35, 1).verschoben(0, -.014, .30 + .012 * i) for i in range(4)), LEER)
    return [('lauf', lauf, messing), ('ringe', ringe + schloss + abzug, eisen), ('schaft', schaft, holz), ('schnur', schnur, S.leder('#2a1c12')), ('muendung', kugel((.066, .066, .004), 16, 6, (0, -.034, .630)), S.glatt('#060504', .95))]


def balg(b=.13, h=.34):
    """Abgezogener Fuchsbalg: Aufhängung im Ursprung, hängt nach -z; mit Läufen und Lunte."""
    r = [(-.02, 0), (-.05, -.05), (-.10, -.06), (-.06, -.10), (-.062, -.20), (-.11, -.24), (-.055, -.25), (-.02, -.27), (-.035, -.36), (-.022, -.46), (0, -.50), (.022, -.46), (.035, -.36), (.02, -.27), (.055, -.25), (.11, -.24), (.062, -.20), (.06, -.10), (.10, -.06), (.05, -.05), (.02, 0)]
    return umriss([(x * b / .13, z * h / .5) for x, z in r], .018, .006, lambda x, z: 1.5 * x * x)


def fangeisen(r=.15):
    """Tellereisen: zwei gezähnte Bügel, Feder und Kette."""
    zahn = sum((zylinder((np.cos(a) * r, 0, np.sin(a) * r), (np.cos(a) * r * .74, -.004, np.sin(a) * r * .74), .013, .001, 5) for a in np.linspace(0, TAU, 18, endpoint=False)), LEER)
    federn = sum((kasten(.12, .012, .032, .004).verschoben(g * (r + .05), .004, 0) for g in (1, -1)), LEER)
    return ring(r, .011, 36, 7).gedreht('x', 90) + zahn + federn + zylinder((0, .012, 0), (0, -.004, 0), .045, .045, 16) + kasten(r * 2, .012, .028, .003).verschoben(0, .012, 0)


def fellmuetze(fig, fell):
    """Leder obenauf, breiter Pelzrand, Ohrenklappen."""
    m, h = kopfmass(fig)
    kappe = drehteil([(1.12, .20), (1.16, .55), (1.10, .95), (.82, 1.28), (.40, 1.42), (0, 1.44)], 28, deckel=False).verdickt(.05).genarbt(.03, 3)
    trage(fig, 'kopf', [('kappe', kappe, S.leder('#4c3524', '#21150c'))], m, h)
    rand = ring(1.14, .17, 40, 10, 1.7).verschoben(0, 0, .34).skaliert(1, 1.02, 1)
    klappen = sum((kugel((.13, .40, .62), 14, 10).gedreht('x', -8).verschoben(g * 1.13, .10, -.30) for g in (1, -1)), LEER)
    n = (rand + klappen).skaliert(*h).verschoben(*m)
    n.w = fig.w_starr(len(n.v), 'kopf')
    fig.teil('pelzrand', n, fell)
    pelz(fig, n, fell, .055, 460, (0, .3, -.6), .0110, stehen=.9, name='pelzrand_haar')


def bau():
    gesicht = Gesicht().alt(.95).nase(.45, .8, .15).braue(1.0, .3).wangen(-.2, .7).kinn(.1, .4)
    fig = Mensch('mann', hoehe=1.76, haut=S.haut('#a5755a', '#8c4c3c', '#4a2c20', falten=.75, dreck=.6), formen=gesicht,
                 masse={'kopf': 1.22, 'hals': (.80, 1.2), 'hand': 1.38, 'oarm': (.96, 1.25), 'uarm': (.96, 1.25), 'brust': (.98, 1.16, 1.22), 'bauch': (.98, 1.22, 1.45), 'huefte': (1., 1.10), 'schluessel': (1.12, 1.1), 'oschenkel': (.88, 1.18), 'uschenkel': (.88, 1.28), 'fuss': 1.30})
    nur_haut(fig, *KOPF, *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#6f8790', '#bfb3a0'))
    grau = S.haar('#8d8880', '#cfcabc')
    haare(fig, grau, .30, .0125, 480, 'unten', 'bart', krause=.30, schwer=.65)
    haare(fig, grau, .12, .0100, 120, 'unten', 'schnauz', krause=.25, schwer=.9)
    brauen(fig, grau, .10, .05, .0060, 150, .036, .05)
    fell = S.fell('#4b3a2a', '#947a58', '#1b120b')

    # Hose, hohe Pelzstiefel mit Verschnürung
    hose(fig, S.tuch('#4d4537', '#2a251c', boden=.3), .022, 1.6)
    stiefel(fig, S.leder('#4a3222', boden=.14), .70, .026)
    for q in 'LR':
        k = 'uschenkel.' + q
        n = fig.huelle((fig.g(k) > .4) & (fig.laengs(k) > .22) & (fig.laengs(k) < .78), .036, .010, 8)
        fig.teil('gamasche.' + q, n, fell)
        pelz(fig, n, fell, .042, 200, (0, .1, -1), .0095, name='gamasche_haar.' + q)
    wadenwickel(fig, S.leder('#2e1f14'), .26, .80, 4, .050)

    # Schwerer Mantel in Teamfarbe mit Pelzkragen, Pelzsaum und Pelzstulpen
    mantel = S.tuch(team='haupt')
    hemd(fig, mantel, .034, 1.75, .50, .0)
    schoss = fig.rock(.60, .27, weite=.13, falten=5, ab=.046, tiefe=.012, bogen=(9, 351), nu=80, nv=18, dicke=.016)
    fig.teil('schoss', schoss, mantel, schwung=wehen(.02))
    saum = schoss.teil(schoss.v[:, 2] < fig.z(.315)).aufgeblasen(.010)
    fig.teil('saum', saum, fell, schwung=None)
    pelz(fig, saum, fell, .050, 320, (0, 0, -1), .0110, name='saum_haar')
    for q in 'LR':
        k = 'uarm.' + q
        n = fig.huelle((fig.g(k) > .4) & (fig.laengs(k) > .62) & (fig.laengs(k) < .98), .046, .012, 6)
        fig.teil('stulpe.' + q, n, fell)
        pelz(fig, n, fell, .040, 170, richt(*fig.G[k]), .0090, name='stulpe_haar.' + q)
    kragen = schulterkragen(fig, fell, .87, .715, .055, .058, 6, 0, 0, .8, 'pelzkragen', .016, nu=72)
    pelz(fig, kragen.netz, fell, .095, 800, (0, .15, -1), .0130, stehen=.75, name='kragen_haar')
    fellmuetze(fig, fell)
    fig.teil('gurt', fig.guertel(.595, .070, ab=.070), S.leder('#2c1d13'))
    trage(fig, 'huefte', [('schnalle', kasten(.10, .020, .085, .010), S.bronze())], koerperpunkt(fig, 0, .595, .088))

    # Gepäck: Bälge an der Seite, Fangeisen auf dem Rücken, Pulverhorn, Messer
    fuchs, hase = S.fell('#7c4a26', '#b98a58', '#2c170b'), S.fell('#6f675a', '#a59c8a', '#2a2620')
    for w, st, k in ((108, fuchs, 1.15), (72, hase, .92)):
        n = balg(.15 * k, .46 * k).matrix(rot('z', w) @ rot('x', -10), koerperpunkt(fig, w, .59, .105))
        n.w = fig._rockgewicht(n.v, fig.z(.59), fig.z(.30), .7)
        fig.teil(f'balg{w}', n, st)
        pelz(fig, n, st, .038, 200, (0, 0, -1), .0085, name=f'balg_haar{w}')
    riemen(fig, (.085, .81), (-.10, .61), S.leder('#5a3c26'), .052, .012, .072)
    trage(fig, 'brust', [('fangeisen', fangeisen(.155), S.eisen('#6e6c6a', '#2e2a28', rost=1.)), ('eisenkette', sum((ring(.020, .005, 10, 5).skaliert(.8, 1.3, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(.02 * np.sin(i), .0, -.19 - .040 * i) for i in range(7)), LEER), S.eisen(rost=1.))], v3(0, .245, .735 * fig.h), 1.15, rot('z', 180) @ rot('y', 25) @ rot('x', 10))
    horn = rohr([(0, 0, 0), (.03, -.01, -.09), (.10, -.01, -.16), (.20, 0, -.15)], [.042, .036, .024, .008], 12, 18)
    trage(fig, 'huefte', [('horn', horn, S.knochen('#9c8a66', '#4a3820')), ('hornring', ring(.042, .007, 18, 6), S.bronze())], koerperpunkt(fig, -58, .63, .105), 1.2, rot('z', 230))
    fuehre(fig, 'R', trichterbuechse(), 1.62)

    # Ruhe: breitbeinig, Büchse quer im Arm
    f = fig.h / 1.8
    ruhe = Haltung().rumpf(0, dreh=6).kopf(6, dreh=-8).bein('L', vor=12, seit=14, knie=8).bein('R', vor=-6, seit=13, knie=8, ein=-24)
    ruhe.greif('R', (-.05, -.44, -.60), (-.74, -.22, .64), pol=(1, .5, -.6)).mitgreifen('L', .46).faust('R').faust('L', .75, .7)

    # Schuss aus der Hüfte: Oberkörper stemmt sich dagegen, der Rückstoß reißt den Lauf hoch
    stand = Haltung(ruhe).dreh('huefte', 'z', -22).rumpf(12, dreh=-12).kopf(4, dreh=30).bein('L', vor=34, seit=14, knie=34, ein=-4)
    aufsetzen(fig, stand, 'R', -24, 15, -22)
    zurueck = Haltung(ruhe).dreh('huefte', 'z', -30).rumpf(-16, dreh=-24).kopf(8, dreh=44).bein('L', vor=20, seit=14, knie=8, ein=-4)
    aufsetzen(fig, zurueck, 'R', -22, 16, -22)

    def anschlag(ort, stiel, koerper=stand):
        return setze(fig, Haltung(koerper), 'R', np.array(ort) * f, stiel, (1, .7, -.1)).mitgreifen('L', .50, (.6, .2, -1)).faust('L', .7, .7)
    heben = anschlag((-.22, -.16, .95), (.06, -1, .02))
    ziel = anschlag((-.215, -.10, 1.02), (.06, -1, .06))
    stoss = anschlag((-.24, .06, 1.12), (.08, -.86, .52), zurueck)
    ab = anschlag((-.22, -.08, 1.0), (.06, -1, .16))
    marsch = Haltung(ruhe).rumpf(5, dreh=0).kopf(2).greif('R', (-.08, -.40, -.34), (-.16, .60, .78), pol=(.8, .4, -1)).frei('L').arm('L', vor=8, seit=20, beuge=30).faust('L', .6, .5)
    return Einheit(fig, 2.35, satz(ruhe, A.gehen(marsch, 25, 36, arme=20, vorlage=2, wiegen=7, dreh=9, beuge=12, seit=9), (A.folge((0, heben), (1, ziel)), A.folge((0, ziel), (.09, stoss), (.36, stoss), (.8, ab), (1, heben))), sterben(ruhe, 'hinten')), 'windup', .46)
