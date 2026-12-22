"""Bogenschütze: hagerer Söldner in Gugel mit gezacktem Schulterkragen, mannshoher Langbogen, Köcher auf dem Rücken."""
from .teile_c import *


def bau():
    fig = Mensch('mann', hoehe=1.74, haut=S.haut('#a87c5e', '#8f5844', '#4c3024', falten=.35, dreck=.6), formen=Gesicht().alt(.45).nase(.25, .1, .25).kantig(.5),
                 masse={'kopf': 1.18, 'hals': (.95, 1.05), 'hand': 1.28, 'oarm': (1., 1.0), 'uarm': (1., 1.02), 'brust': (1., 1.04, 1.06), 'schluessel': (1.08, 1.05), 'oschenkel': (.94, 1.04), 'uschenkel': (.94, 1.08), 'fuss': 1.15})
    nur_haut(fig, *KOPF, *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#5a5a3a', '#b8ac98'))
    haare(fig, S.haar('#3d2c1e', '#6a4f35'), .055, .0062, 460, 'unten', 'bart', krause=.5)
    haare(fig, S.haar('#3d2c1e', '#6a4f35'), .035, .0055, 90, 'unten', 'schnauz', krause=.4)
    brauen(fig, S.haar('#33241a', '#5a432e'), .11, .06, .0040, 190)

    # Beine: verwaschene Wollhose, Wadenwickel, derbe Schuhe
    erde, leder = S.tuch('#4b4335', '#2a241b', boden=.35), S.leder('#4a3222', boden=.12)
    hose(fig, erde, .016, 1.95)
    wadenwickel(fig, S.tuch('#7a6c55', '#463b2c', boden=.4), .16, 1.0, 7, .017)
    stiefel(fig, leder, .10, .020)

    # Kittel mit Schoß, darüber die Gugel in Teamfarbe
    wolle = S.tuch('#565a42', '#2f3225')
    hemd(fig, wolle, .022, 1.9, .50, .0)
    fig.teil('schoss', fig.rock(.61, .36, weite=.09, falten=8, ab=.030, tiefe=.014, zipfel=.03, nu=80), wolle, schwung=wehen(.02))
    fig.teil('gurt', fig.guertel(.60, .045, ab=.045), S.leder('#33221a'))
    gugel = S.tuch(team='haupt')
    haube(fig, gugel, 1.02, .30, .38)
    schulterkragen(fig, gugel, .845, .665, .055, .036, 9, 17, .055, .75)
    m, h = kopfmass(fig)
    zipfel = rohr([m + (0, h[1] * 1.40, h[2] * .62), m + (0, h[1] * 1.92, h[2] * .48), m + (.02, h[1] * 1.95, -h[2] * .5), m + (.03, h[1] * 1.9, -h[2] * 2.3)], [.050, .036, .022, .012], 10, 20)
    zipfel.w = fig.w_starr(len(zipfel.v), 'kopf')
    b = glattstufe(m[2] + h[2] * .3, m[2] - h[2] * 1.6, zipfel.v[:, 2])
    zipfel.w[:, IX['kopf']], zipfel.w[:, IX['brust']] = 1 - b, b
    fig.teil('zipfel', zipfel, gugel, schwung=wehen(.05))

    # Köcher quer auf dem Rücken, Messer, Tasche, Armschiene am Bogenarm
    riemen(fig, (-.085, .80), (.10, .60), S.leder('#33221a'), .040, .010, .026)
    trage(fig, 'brust', koecher(.52, .062, 11, feder='#a89a80'), (.10, .185, .575 * fig.h), 1.12, rot('y', -24) @ rot('x', 6))
    trage(fig, 'huefte', tasche(.11, .12), koerperpunkt(fig, -52, .60, .075), 1., rot('z', -52))
    trage(fig, 'huefte', [(n, z.gedreht('x', 180), s) for n, z, s in R.dolch()[1:]] + [('scheide', kasten(.045, .022, .25, .008).verschoben(0, 0, -.17), S.leder('#2c1d13'))], koerperpunkt(fig, 62, .605, .075), 1.15, rot('z', 62) @ rot('y', 12))
    schienen(fig, S.leder('#5e3f28'), ('uarm',), .030, .12, .88, 'L')
    bogen_an(fig, 1.95, .16, 0., (.024, .010), 1.35, S.holz('#7a5532', '#3a2413'), pfeil=.86)

    # Ruhe: Bogen wie einen Stab abgestellt, Gewicht auf einem Bein
    ruhe = Haltung().rumpf(3, dreh=12).kopf(4, dreh=-10).bein('L', vor=16, seit=9, knie=10, ein=-14).bein('R', vor=-6, seit=6, knie=6, ein=-10)
    ruhe.greif('L', (.42, -.52, -.30), (.05, -.02, 1), pol=(1, .4, -.6)).arm('R', vor=-6, seit=14, ein=20, beuge=34).faust('L').faust('R', .45, .4)
    f = fig.h / 1.8
    stand = Haltung().dreh('huefte', 'z', -34).rumpf(-3, dreh=-34).kopf(0, neig=5, dreh=58).bein('L', vor=16, seit=12, knie=8, ein=-4).bein('R', vor=-14, seit=12, knie=8, ein=-24)
    schuss = bogenschuss(fig, ruhe, stand, (-.03 * f, -.80 * f, 1.49 * f), (-.085 * f, .015 * f, 1.53 * f), tief=(.02, .05, -.22), greifen=(-.20 * f, .12 * f, 1.62 * f))

    # Marsch: Bogen waagerecht in der hängenden Hand
    marsch = Haltung(ruhe).rumpf(6).kopf(2).greif('L', (.12, -.12, -.93), (.05, -1, .16)).arm('R', vor=4, seit=10, beuge=24)
    return Einheit(fig, 2.0, satz(ruhe, A.gehen(marsch, 30, 46, arme=26, vorlage=4), schuss, sterben(ruhe)), 'windup', .55)
