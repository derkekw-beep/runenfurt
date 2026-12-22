"""Schattenjägerin (Heldin): schwarzes Lederzeug, spitze Kapuze, eiserne Halbmaske, zerfetzter weiter Umhang, kurzer schwerer Recurvebogen, quer geschossen."""
from .teile_c import *


def halbmaske(fig, stoff):
    """Maske über Nase, Mund und Kinn, dem Gesicht abgenommen."""
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    w = (fig.g('kopf', 'kiefer') > .6) & (q[:, 2] < -.22 + .16 * np.exp(-(q[:, 0] / .22) ** 2)) & (q[:, 2] > -1.22) & (q[:, 1] < -.05)
    n = fig.huelle(w, .016, .008, 5)
    fig.teil('maske', n, stoff, fein=1)
    niete = sum((kugel(.035, 7, 5, (g * x, y, z)) for g in (1, -1) for x, y, z in ((.70, -.66, -.42), (.66, -.66, -.72), (.52, -.80, -.95))), LEER)
    schlitze = sum((kasten(.030, .05, .20, .01).gedreht('y', g * 14).verschoben(g * x, -1.12, -.80) for g in (1, -1) for x in (.09, .20)), LEER)
    trage(fig, 'kopf', [('nieten', niete, S.eisen()), ('schlitze', schlitze, S.glatt('#050505', .9))], m, h)


def lederstreifen(fig, stoff, n=15, laenge=.24):
    """Schurz aus schweren, genieteten Lederstreifen."""
    netz, niet = LEER, LEER
    for i in range(n):
        w = 360 * (i + .5) / n
        ort, R_ = koerperpunkt(fig, w, .605, .055), rot('z', w) @ rot('x', -9)
        L = laenge * (1 + .10 * np.sin(i * 2.4))
        netz = netz + umriss([(-.026, -L * .92), (0, -L), (.026, -L * .92), (.030, 0), (-.030, 0)], .010, .003).matrix(R_, ort)
        for z in (.35, .62, .86): niet = niet + kugel(.008, 6, 4, (0, -.006, -L * z)).matrix(R_, ort)
    for name, k, st in (('streifen', netz, stoff), ('streifennieten', niet, S.eisen())):
        k.w = fig._rockgewicht(k.v, fig.z(.605), fig.z(.605) - laenge, .7)
        fig.teil(name, k, st)


def bau():
    fig = Mensch('frau', hoehe=1.78, haut=S.haut('#a98f80', '#86685c', '#4e3a32', fleck=.2, falten=.1, dreck=.5), formen=Gesicht().wangen(.5, .6).braue(.45, 1.1).nase(.1),
                 masse={'kopf': 1.13, 'hand': 1.28, 'oarm': (1.02, 1.06), 'uarm': (1.02, 1.08), 'brust': (1., 1.0, .98), 'schluessel': (1.14, 1.05), 'oschenkel': (.98, 1.06), 'uschenkel': (.98, 1.12), 'fuss': 1.14})
    nur_haut(fig, *KOPF, *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#a8c0cc', '#b9b2a6', .9))
    brauen(fig, S.haar('#171311', '#2f2823'), .14, .15)
    schwarz = S.leder('#2a2522', '#120f0e', '#6a5a4c', .55)
    dunkel = S.leder('#1d1917', '#0c0a09', '#5a4a3c', .50)
    stahl = S.schwarzstahl(kante=1.)
    halbmaske(fig, stahl)
    schwarz = S.haar('#1a1614', '#3a312b')
    schlaefenhaar(fig, schwarz, .26, 130)
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    fig.teil('haaransatz', fig.huelle((fig.g('kopf') > .6) & (q[:, 2] > .36 + .16 * np.exp(-(q[:, 0] / .30) ** 2)), .012, .006, 4), schwarz)

    # Hohe Stiefel, Beintaschen, Wams aus Lederplatten
    hose(fig, S.tuch('#26231f', '#131110'), .012, 1.5)
    stiefel(fig, dunkel, .98, .020)
    schienen(fig, schwarz, ('oschenkel',), .034, .30, .98)
    schienen(fig, stahl, ('uschenkel',), .036, -.05, .60)
    hemd(fig, dunkel, .018, 1.92, .50, .03)
    brustplatte(fig, schwarz, .032, True, 9)
    for i, z in enumerate((.700, .672, .644)): fig.teil(f'leibriemen{i}', fig.guertel(z, .026, .009, .050), dunkel)
    lederstreifen(fig, schwarz)
    fig.teil('gurt', fig.guertel(.608, .055, ab=.056), S.leder('#3a2a1e'))
    trage(fig, 'huefte', [('schnalle', kasten(.075, .020, .065, .010) + kasten(.012, .030, .05, .004), S.eisen())], koerperpunkt(fig, 0, .608, .072))
    schulterplatte(fig, schwarz, .112, 4, 'LR', stahl, stachel=0)
    schulterplatte(fig, stahl, .120, 1, 'L', stahl, stachel=3)
    schienen(fig, stahl, ('uarm',), .032, .10, .86)
    handschuh(fig, dunkel, .20, .008)

    # Kapuze, zerfetzter Umhang in Teamfarbe
    team = S.tuch(team='haupt')
    haube(fig, S.tuch('#23201e', '#100e0d'), 1.08, .46, .50, hals=.62)
    schulterkragen(fig, team, .862, .735, .050, .052, 8, 13, .05, .70, nv=12)
    fig.teil('umhang', fig.umhang(.815, .085, .50, 1.12, .20, 7, .045, zipfel=.22, nu=64, nv=26), team, schwung=wehen(.10))

    # Kreuzriemen mit Wurfmessern, Köcher quer im Kreuz, Bogen
    riemen(fig, (-.085, .81), (.095, .62), S.leder('#3a2a1e'), .042, .010, .058)
    messer = LEER
    for i, (w, z) in enumerate(((-12, .755), (6, .725), (24, .695))):
        messer = messer + R.dolch(eis=stahl)[0][1].skaliert(.55).gedreht('x', 180).matrix(rot('z', w) @ rot('y', 38), koerperpunkt(fig, w, z, .085))
    fig.starr('wurfmesser', messer, 'brust', S.eisen())
    trage(fig, 'huefte', koecher(.50, .062, 11, dunkel, '#4a4038', S.eisen(rost=.4)), v3(.24, .165, .585 * fig.h), 1.1, rot('y', -72) @ rot('x', -8))
    bogen_an(fig, 1.50, .30, .19, (.027, .011), 1.7, S.holz('#2c211a', '#0f0b08', alt=.1), S.knochen('#a8977a', '#5a4630'), (.16, .30, .90, .96), pfeil=.80, spitze=stahl, feder='#3a332c', griff=S.leder('#5a3a22'))

    # Ruhe: lauernd, Bogen quer vor dem Leib, Pfeil auf der Sehne
    f = fig.h / 1.8
    lauern = Haltung().dreh('huefte', 'z', -14).rumpf(14, dreh=-10).kopf(-6, dreh=20).bein('L', vor=30, seit=14, knie=34, ein=-12).bein('R', vor=-10, seit=13, knie=32, ein=-28)
    ruhe = setze(fig, Haltung(lauern), 'L', (.16 * f, -.46 * f, .92 * f), (-.88, -.20, .45), (.9, .3, -.5))
    setze(fig, ruhe, 'R', (-.02 * f, -.19 * f, .98 * f), (-.88, -.20, .45), (1, .4, -.4)).faust('L').faust('R', .85, .5)
    ruhe.extra.update(sehne=1, pfeil=1)

    # Angriff: tiefer Ausfallschritt, Bogen fast waagerecht
    stand = Haltung().dreh('huefte', 'z', -40).rumpf(10, dreh=-30).kopf(-4, neig=-6, dreh=62).bein('L', vor=44, seit=12, knie=46, ein=4)
    aufsetzen(fig, stand, 'R', -32, 14, -14)
    schuss = bogenschuss(fig, ruhe, stand, (-.02 * f, -.86 * f, 1.30 * f), (-.13 * f, .02 * f, 1.35 * f), (-.86, 0, .50), tief=(.06, .10, -.16), halb=.40, greifen=(-.10 * f, .24 * f, .98 * f), pol=(1, .4, .5))

    def pirsch(t):
        k = A.gehen(lauern, 40, 52, vorlage=8, dreh=5, wiegen=2, seit=6, beuge=26, wind=.24)(t)
        return _bogen_mit(fig, k, f)
    return Einheit(fig, 2.4, satz(ruhe, pirsch, schuss, sterben(ruhe, 'vorn')), 'windup', .66)


def _bogen_mit(fig, k, f):
    """Bogen beim Pirschen tief vor dem Körper führen, unabhängig vom Schwung der Schultern."""
    fig.stell(k)
    z = fig.P['bauch'][2] - .02 * f
    y = fig.P['bauch'][1]
    setze(fig, k, 'L', (.20 * f, y - .40 * f, z), (-.80, -.10, .60), (.9, .3, -.5))
    setze(fig, k, 'R', (-.02 * f, y - .16 * f, z + .04 * f), (-.80, -.10, .60), (1, .4, -.4)).faust('L').faust('R', .85, .5)
    k.extra.update(sehne=1, pfeil=1)
    return k
