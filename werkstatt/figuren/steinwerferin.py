"""Diebin: junge Frau mit Kopftuch und Halstuch, geschürztem Rock über Kniehosen, Wurfmesser am Bandelier und gefächert in der Linken."""
from .teile_c import *


def wurfmesser():
    """Schmales Messer ohne Parierstange, Griffpunkt im Ursprung."""
    schneide = klinge(.20, .036, .010, .5, 10, verjuengung=1.).verschoben(0, 0, .045)
    griff = zylinder((0, 0, -.065), (0, 0, .05), .010, .012, 8) + wickel(-.05, .04, .0115, 9)
    oese = ring(.013, .004, 12, 5).gedreht('x', 90).verschoben(0, 0, -.078)
    return [('klinge', schneide, S.eisen('#b4b7ba', '#5e6064', rost=.15)), ('griff', griff, S.leder('#2a1b12')), ('oese', oese, S.eisen())]


def halstuch(fig, stoff):
    """Halstuch: Dreieck um die Schultern, die Spitze hängt auf der Brust."""
    n = schulterkragen(fig, stoff, .875, .775, .035, .030, 7, 0, 0, .5, 'halstuch', nu=80, nv=10).netz
    a = np.arctan2(n.v[:, 0], -n.v[:, 1])
    t = np.clip((fig.z(.875) - n.v[:, 2]) / fig.z(.10), 0, 1)
    vorn = np.exp(-(a / .42) ** 2)
    n.v[:, 2] -= fig.h * .075 * vorn * t ** 1.4
    n.v[:, 1] -= .012 * vorn * t


def bau():
    gesicht = Gesicht().wangen(.45, .55).braue(.2, .5).kinn(.0, -.1, .1).nase(-.05, .1, .05).mund(0, 0, .5)
    fig = Mensch('frau', hoehe=1.60, haut=S.haut('#b8896a', '#a2634c', '#5c3a29', fleck=.35, falten=.08, dreck=.7), formen=gesicht,
                 masse={'kopf': 1.18, 'hand': 1.28, 'oarm': (1., .96), 'uarm': (1., 1.0), 'brust': (.98, .98, .94), 'bauch': (1., .97), 'schluessel': (1., .98), 'oschenkel': (.98, 1.0), 'uschenkel': (1., 1.04), 'fuss': 1.14})
    nur_haut(fig, *KOPF, 'uarm.L', 'uarm.R', *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#4f6a4a', '#c8bda8'))
    braun = S.haar('#4a2a18', '#7a4a2a')
    brauen(fig, S.haar('#33200f', '#573a22'), .14, .09)
    haar = langhaar(fig, braun, .16, 260, .0080, 88, -.80, .030, .95)
    team = S.tuch(team='haupt')

    # Kopftuch: straffe Haube über dem Haaransatz, Knoten und zwei Zipfel im Nacken
    m, h = kopfmass(fig)

    def ueber_rand(v, hoch=0.):
        q = (v - m) / h
        return q[:, 2] > hoch + .40 - .55 * glattstufe(-.7, .9, q[:, 1])
    fig.teil('kopftuch', fig.huelle((fig.g('kopf') > .5) & ueber_rand(fig.koerper.v), .024, .008, 8), team, fein=1)
    haar.netz = haar.netz.teil(~ueber_rand(haar.netz.v, .18))
    knoten = m + h * (0, 1.12, -.12)
    zipfel = sum((umriss([(-.022, 0), (.022, 0), (.055, -.17), (.0, -.22), (-.045, -.15)], .006, .001).gedreht('x', 16).gedreht('y', g * 26) for g in (1, -1)), LEER) + kugel((.034, .026, .028), 10, 7)
    trage(fig, 'kopf', [('zipfel', zipfel, team)], knoten, 1.15)
    halstuch(fig, team)

    # Hemd mit aufgekrempelten Ärmeln, Lederwams, Kniehose, geschürzter Rock
    leinen = S.tuch('#8c8069', '#4f4534')
    hemd(fig, leinen, .020, 1.18, .50, .0)
    leder = S.leder('#5a3d28', '#28180e')
    w = (fig.g('brust', 'bauch', 'huefte') > .5) & (fig.koerper.v[:, 2] > fig.z(.60)) & (fig.koerper.v[:, 2] < fig.z(.80)) & (np.abs(fig.koerper.v[:, 0]) < .125 * fig.h)
    fig.teil('mieder', fig.huelle(w, .030, .009, 9), leder, fein=1)
    schnur = sum((rohr([koerperpunkt(fig, g * 9, z, .045), koerperpunkt(fig, 0, z + .008, .052), koerperpunkt(fig, -g * 9, z + .018, .045)], .0045, 6, 8) for z in np.linspace(.64, .765, 7) for g in (1, -1)), LEER)
    fig.teil('schnuerung', fig.mit_gewicht(schnur, 3, ['bauch', 'brust']), S.tuch('#b3a384'))
    hose(fig, S.tuch('#4a4136', '#26211a', boden=.2), .024, 1.25, 8)
    wadenwickel(fig, S.tuch('#776a54', '#40362a', boden=.35), .24, 1.0, 5, .014)
    stiefel(fig, S.leder('#46301f', boden=.1), .10, .016)
    rock = fig.rock(.60, .33, weite=.12, falten=8, ab=.036, tiefe=.018, nu=88, nv=18, zipfel=.03, beine=.9)
    a = np.arctan2(rock.v[:, 0], -rock.v[:, 1])
    rock.v[:, 2] += np.exp(-((a - .9) / .55) ** 2) * (fig.z(.60) - rock.v[:, 2]) * .62      # links hochgesteckt
    fig.teil('rock', rock, team, schwung=ueber_beine(fig, wehen(.035)))
    fig.teil('gurt', fig.guertel(.603, .040, ab=.042), S.leder('#2c1d13'))

    # Bandelier mit Messern, Beutel, Diebesgut
    riemen(fig, (-.075, .82), (.09, .625), S.leder('#33221a'), .046, .010, .046)
    messer = {n: LEER for n in ('klinge', 'griff', 'oese')}
    for ww, z in ((-8, .765), (8, .738), (24, .708), (40, .675)):
        for n, netz, st in wurfmesser(): messer[n] = messer[n] + netz.skaliert(.72).gedreht('x', 180).matrix(rot('z', ww) @ rot('y', 28), koerperpunkt(fig, ww, z, .074))
    for n, netz, st in wurfmesser(): fig.starr('gurtmesser_' + n, messer[n], 'brust', st)
    beutel = kugel((.050, .042, .058), 14, 10).genarbt(.007, 18).verschoben(0, 0, -.075) + ring(.017, .008, 12, 6, 1.4).verschoben(0, 0, -.018)
    trage(fig, 'huefte', [('beutel', beutel, S.leder('#7a5a3a', '#3a2616'))], koerperpunkt(fig, 74, .60, .075), 1.3)
    trage(fig, 'huefte', [('beutel2', beutel, S.leder('#4a3424', '#1f130b'))], koerperpunkt(fig, -112, .60, .070), 1.1)
    schienen(fig, leder, ('uarm',), .020, .45, .98)

    # Wurfmesser: eins in der Rechten (fliegt beim Wurf), drei gefächert in der Linken
    fuehre(fig, 'R', wurfmesser(), 1.62, sichtbar='messer')
    faecher = {n: LEER for n in ('klinge', 'griff', 'oese')}
    for i, w in enumerate((-24, 0, 24)):
        for n, netz, st in wurfmesser(): faecher[n] = faecher[n] + netz.gedreht('y', w).verschoben(0, .007 * (i - 1), 0)
    gib_los(fig, 'L', [(n + 'faecher', faecher[n], st) for n, netz, st in wurfmesser()], 1.25)

    # Ruhe: Gewicht auf einem Bein, Messer locker erhoben
    ruhe = Haltung().dreh('huefte', 'y', 4).rumpf(4, neig=-5, dreh=-14).kopf(2, neig=5, dreh=14).bein('L', vor=20, seit=10, knie=22, ein=-22).bein('R', vor=-6, seit=5, knie=4, ein=-16)
    ruhe.greif('R', (.16, -.52, -.12), (-.30, -.15, 1), pol=(1, .4, -.8)).greif('L', (.34, -.36, -.62), (.25, -.75, .55), pol=(1, .4, -.5)).faust('R', .85, .7).faust('L', .85, .7)
    ruhe.extra['messer'] = 1

    # Wurf aus der Schulter, danach schwingt der Arm durch
    aus = Haltung(ruhe).setz('huefte').dreh('huefte', 'z', -34).rumpf(-14, dreh=-34).kopf(0, neig=4, dreh=60).bein('L', vor=48, seit=8, knie=42, ein=6, fuss=-10).bein('R', vor=-8, seit=9, knie=24, ein=-24)
    aus.greif('R', (.52, .42, .52), (.10, .55, .85), pol=(1, .3, .1)).greif('L', (.12, -.80, .10), (.25, -.45, .85), pol=(1, .2, -.4))
    vorn = Haltung(ruhe).setz('huefte').dreh('huefte', 'z', 16).rumpf(24, dreh=26).kopf(-10, dreh=-30).bein('L', vor=38, seit=9, knie=36, ein=4)
    aufsetzen(fig, vorn, 'R', -30, 10, -18)
    vorn.greif('R', (-.12, -.96, .18), (-.1, -.9, .35), pol=(1, .2, .1)).greif('L', (.52, .10, -.45), (.4, -.5, .7), pol=(1, .4, -.2)).faust('R', .15, .1)
    tief = Haltung(vorn).rumpf(30, dreh=36).kopf(-16, dreh=-36).greif('R', (-.42, -.80, -.30), (-.3, -.9, 0), pol=(1, .2, .1)).faust('R', .25, .2)
    vorn.extra['messer'] = tief.extra['messer'] = 0
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.08, vorn), (.28, vorn), (.55, tief), (1, misch(tief, ruhe, .7)))
    leicht = Haltung(ruhe).setz('huefte').rumpf(12, dreh=0).kopf(-6)
    return Einheit(fig, 1.75, satz(ruhe, A.gehen(leicht, 38, 58, vorlage=8, dreh=10, wiegen=2, seit=3, beuge=14, rahmen=.13, wind=.08), schlag, sterben(ruhe, 'seite')), 'idle', .66)
