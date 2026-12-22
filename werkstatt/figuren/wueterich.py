"""Berserker: sehnig, tief geduckt unter einem Bärenfell; Haar mit Kalk zu Stacheln gesteift, das Gesicht schwarz. Schlägt mit zwei Beilen in schneller Folge."""
from figuren.teile_i import *


def beil(saat=0):
    """Kurzes Wurfbeil mit hochgezogener Schneide, der Stiel mit Riemen umwickelt."""
    rand = [(-.016, -.028), (.050, -.026), (.085, -.055), (.118, -.095), (.146, -.060), (.158, .010), (.156, .072), (.138, .118), (.098, .070), (.050, .030), (-.016, .030)]
    n = umriss(rand, .026, .007)
    n.v[:, 1] *= np.clip(1.08 - n.v[:, 0] / .165, .10, 1)
    auge = zylinder((0, 0, -.045), (0, 0, .050), .026, .024, 12, .005) + kasten(.040, .036, .056, .008).verschoben(-.028, 0, 0)
    stiel_ = rohr([(-.016, 0, -.19), (.004, 0, -.07), (0, 0, .12), (0, 0, .345)], [.019, .0155, .0155, .017], 9, 16, 1.2)
    return [('blatt', (n + auge).verschoben(0, 0, .30), S.eisen('#8f9294', '#403f40', rost=.95)), ('stiel', stiel_, S.holz('#5d432b', '#24160c')),
            ('wickel', R.wickel(-.13, .07, .0165, 9), S.leder('#33221a'))]


def schwarzgesicht(fig, haut_):
    """Ruß vom Kinn bis zur Stirn, darin helle Fingerbahnen; geronnenes Blut an Unterarmen und Brust."""
    m, h = kopfmass(fig)
    f = fig.h / 1.8

    def russ(b, x, y, z):
        grenze = b.math('ADD', z, b.math('MULTIPLY', b.math('ABSOLUTE', x), .8))
        flaeche = b.math('MULTIPLY', b.stufe(grenze, m[2] + .075 * f, m[2] + .060 * f), b.stufe(z, m[2] - .16 * f, m[2] - .14 * f))
        bahnen = b.stufe(b.math('SINE', b.math('MULTIPLY', x, 250 / f)), .72, .92)
        bahnen = b.math('MULTIPLY', bahnen, b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', z, m[2] - .045 * f)), .045 * f, .035 * f))
        return b.math('MULTIPLY', b.math('MULTIPLY', flaeche, b.math('SUBTRACT', 1., b.math('MULTIPLY', bahnen, .8))), b.stufe(y, m[1] + .02 * f, m[1] - .02 * f))

    def blut(b, x, y, z):
        spritzer = b.stufe(b.rausch(17, 4, .6, .7), .56, .62)
        brust = b.math('MULTIPLY', b.stufe(y, -.03 * f, -.08 * f), b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', z, fig.z(.74))), .16 * f, .06 * f))
        arme = b.stufe(b.math('ABSOLUTE', x), abs(fig.G['uarm.L'][0][0]) - .06 * f, abs(fig.G['uarm.L'][0][0]) + .06 * f)
        return b.math('MULTIPLY', spritzer, b.math('MAXIMUM', brust, arme))
    return bemalt(bemalt(haut_, blut, '#3f100b', .9), russ, '#191513', .92)


def bau():
    zuege = Gesicht().wangen(1.1, .8).braue(1.2, 1.0).nase(.15, .1, .25).kinn(.25, .1, .1).mund(.2, .2, .9)
    fig = Mensch('mann', hoehe=1.76, haut=S.haut('#a98069', '#8f5342', '#4b3027', .6, .85, falten=.4), formen=zuege, masse={
        'kopf': 1.14, 'hals': (.80, 1.15), 'schluessel': (1.18, 1.08), 'oarm': (1.06, 1.16), 'uarm': (1.08, 1.20), 'hand': 1.44,
        'brust': (1.02, 1.06, 1.05), 'bauch': (1., .88, .86), 'oschenkel': (.95, 1.04), 'uschenkel': (.96, 1.10), 'fuss': 1.24})
    f = fig.h / 1.8
    fig.t_haut.stoff = schwarzgesicht(fig, fig.t_haut.stoff)
    team, leder, pelz = S.tuch(team='haupt'), S.leder('#3f2a1c', '#190f08'), S.fell('#3a2a1e', '#6b5238', '#120b07')
    fig.teil('augen', fig.augen, S.auge('#b8c4c4', '#d8d0bc', .5))
    kalkhaar(fig, S.haar('#a59c88', '#d2c9b2'))
    haare(fig, S.haar('#6a5f50', '#a59a84'), .075, .0050, 260, 'unten', 'bart', krause=.55)
    # Hüfttuch in Teamfarbe mit langen Fetzen vorn und hinten
    hose(fig, S.tuch('#3f362b', '#1d1812', boden=.35), .012, 1.55)
    for a, b, unten in ((-46, 46, .20), (128, 232, .16)):
        bahn = zerfetzt(fig.rock(.575, unten, weite=.12, falten=6, tiefe=.026, ab=.040, bogen=(a, b), nu=36, nv=20, zipfel=.14, beine=.95), fig.z(.42), 3, .13)
        fig.teil(f'bahn{a}', bahn, team, schwung=faellt(fig, .06))
    fig.teil('hüfttuch', fig.rock(.590, .440, weite=.045, falten=7, tiefe=.016, ab=.030, zipfel=.05, nu=60, nv=9), team, schwung=faellt(fig, .02))
    fig.teil('gurt', fig.guertel(.592, .060, .018, ab=.044), leder)
    knochen_ = [zylinder((0, 0, 0), (0, 0, -.115), .010, .008, 8) + kugel((.018, .012, .014), 8, 6, (0, 0, -.120)) + kugel((.017, .012, .013), 8, 6, (0, 0, .004)) for _ in range(3)]
    trage(fig, 'huefte', [('knochen', summe(k.gedreht('y', w).verschoben(x, 0, 0) for k, w, x in zip(knochen_, (-10, 4, 14), (-.035, 0, .034))), S.knochen())], koerperpunkt(fig, 44, .580, .062), f, rot('z', 44))
    # Bärenfell: schwerer Buckel über Schultern und Rücken, vorn mit den Tatzen verknotet
    pelzumhang(fig, pelz, S.fell('#33251a', '#57422e', '#160e09', 2.), oben=.862, unten=.40, weite=.15, haare=1350, laenge=.135, dicke=.0125, offen=110, mitarm=.85)
    # Armwickel in Teamfarbe, Wadenwickel, Fußlappen
    wadenwickel(fig, team, .25, 1.0, 6, .014, knochen='uarm')
    wadenwickel(fig, S.tuch('#5f513e', '#2d2419', boden=.4), .30, 1.0, 6, .016)
    stiefel(fig, S.leder('#33231a', boden=.15), .10, .014)
    haut_weg(fig, fuesse(fig) | (fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'huefte') > .7))
    gib_fest(fig, 'R', beil(), 1.42)
    gib_fest(fig, 'L', beil(1), 1.42)

    def geduckt(vor=36, dreh=0, linkes=44, rechtes=-6):
        h = Haltung().rumpf(vor, dreh=dreh).kopf(-vor * .92, dreh=-dreh * .8).faust('R').faust('L')
        return h.bein('L', vor=linkes, knie=58, seit=15, ein=-8).bein('R', vor=rechtes, knie=50, seit=17, ein=-20)
    ruhe = geduckt()
    ruhe.greif('R', (.54, -.30, -.52), (.40, -.55, .74), pol=(1, .5, .1)).greif('L', (.50, -.44, -.42), (.20, -.70, .66), pol=(1, .5, .1))

    def lauern(t):
        """Bebt vor Ungeduld: flacher schneller Atem, der Kopf ruckt."""
        k = A.stehen(ruhe, 3.5, 2.5)(t)
        return k.dreh('kopf', 'z', 9 * np.sin(TAU * t + 1)).dreh('kopf', 'y', 5 * np.sin(2 * TAU * t))
    renn = Haltung(ruhe).rumpf(40).kopf(-38).greif('R', (.52, .42, -.40), (.55, .55, .55), pol=(1, .3, .4)).greif('L', (.52, .42, -.40), (.55, .55, .55), pol=(1, .3, .4))
    gang = A.gehen(renn, 50, 88, vorlage=14, dreh=12, wiegen=6, beuge=34, seit=7, rahmen=.18, wind=.14)
    # Zwei Hiebe dicht hintereinander: rechts von oben, links hinterher
    aus = geduckt(8, -26, 30, -20).greif('R', (.34, .20, .80), (.10, .80, .55), pol=(1, .2, .2)).greif('L', (.62, .10, -.10), (.60, .55, .55), pol=(1, .3, .2))
    eins = geduckt(44, 22, 58, -34).greif('R', (-.10, -.88, -.30), (-.20, -.90, -.30), pol=(1, .2, .2)).greif('L', (.42, .18, .72), (.15, .80, .50), pol=(1, .2, .2))
    zwei = geduckt(48, -24, 58, -34).greif('L', (-.10, -.88, -.34), (-.20, -.90, -.30), pol=(1, .2, .2)).greif('R', (.60, .10, -.10), (.60, .40, .60), pol=(1, .3, .2))
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.26, eins), (.36, eins), (.62, zwei), (.74, zwei), (1, misch(zwei, ruhe, .7)))
    tod = liegt(fig, ruhe, 'vorn', ((.55, -.60, -.10), (.3, -1, 0)), ((.80, .25, -.10), (.4, .9, 0)), 60)
    anims = satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6))
    anims['idle'] = (4, lauern)
    return Einheit(fig, 2.2, anims, schritt=.86)
