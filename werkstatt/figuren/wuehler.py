"""Grubenzwerg: rußiger Hauer mit geflochtenem Bart, Gugel unter der Eisenkappe und Arschleder; an einer Hakenstange über dem Rückengestell schwingt die Grubenlampe, in den Fäusten die Spitzhacke."""
from figuren.teile_i import *


def spitzhacke():
    """Schwere Hacke: geschmiedetes, leicht gebogenes Blatt, eine Seite Spitze, eine Seite Schaufelschneide; Keil im Auge."""
    eisen, holz = S.eisen('#8f8d88', '#3f3c38', rost=.7), S.holz('#73553a', '#2e1d11')
    w = np.linspace(0, 1, 14)
    bogen = lambda g, t: np.stack([g * .36 * t, 0 * t, .035 - .115 * t ** 1.9], 1)
    spitz = rohr(bogen(-1, w), np.interp(w, [0, .7, .93, 1], [.034, .025, .011, .002]), 4, 26, 1.)
    schar = rohr(bogen(1, w), np.interp(w, [0, .55, 1], [.034, .026, .016]), 4, 26, 1.)
    v = schar.v
    t = np.clip(v[:, 0] / .36, 0, 1)
    v[:, 1] *= 1 + 2.4 * t ** 2
    v[:, 2] = (v[:, 2] - (.035 - .115 * t ** 1.9)) * (1 - .72 * t ** 2) + (.035 - .115 * t ** 1.9)
    z = .50
    auge = kasten(.078, .070, .105, .014).verschoben(0, 0, .015) + kasten(.030, .020, .060, .004).verschoben(0, 0, .085)
    stiel_ = rohr([(0, 0, -.42), (0, 0, -.38), (.006, 0, -.1), (0, 0, .25), (0, 0, z + .05)], [.026, .021, .019, .020, .023], 10, 24, 1.3)
    return [('hackenblatt', (spitz + schar + auge).verschoben(0, 0, z), eisen), ('stiel', stiel_, holz), ('wickel', R.wickel(-.14, .02, .021, 9), S.leder('#33221a'))]


def grubenlampe():
    """Froschlampe aus Eisen und Horn, Aufhängung im Ursprung. → [(Name, Netz, Stoff)]"""
    eisen = S.schwarzstahl(rost=.7)
    haken = rohr([(0, 0, .0), (0, .012, -.025), (0, .010, -.05), (0, 0, -.075)], .0055, 6, 16) + ring(.022, .005, 14, 6).gedreht('x', 90).verschoben(0, 0, -.095)
    dach = drehteil([(.0, 0), (.022, -.004), (.030, -.022), (.070, -.055), (.074, -.066), (0, -.064)], 16).verschoben(0, 0, -.110)
    boden_ = zylinder((0, 0, -.318), (0, 0, -.290), .070, .062, 16, .005) + kugel((.030, .030, .012), 10, 5, (0, 0, -.32))
    staebe = summe(zylinder((np.cos(a) * .060, np.sin(a) * .060, -.292), (np.cos(a) * .060, np.sin(a) * .060, -.172), .0060, None, 6) for a in np.radians(np.arange(0, 360, 60)))
    reif = ring(.063, .005, 20, 6).verschoben(0, 0, -.232)
    glas = zylinder((0, 0, -.290), (0, 0, -.175), .046, .043, 14)
    return [('lampe', haken + dach + boden_ + staebe + reif, eisen), ('licht', glas, S.glut('#c8782c', '#ffd890', 3.2))]


def rueckengestell(fig):
    """Tragegestell mit Sack, Seilrolle und Holzkeilen; daran die gebogene Stange, von der vor der Schulter die Lampe hängt."""
    f = fig.h / 1.8
    hinten = fig.koerper.v[fig.g('brust') > .6, 1].max() / f + .050
    holz, sack = S.holz('#5e4730', '#2a1b10'), S.tuch('#7a6a50', '#33291c', dreck=.7)
    gestell = summe(balken_((g * .16, hinten + .03, .72), (g * .18, hinten + .02, 1.62), .020) for g in (1, -1)) + summe(balken_((-.20, hinten + .035, z), (.20, hinten + .035, z), .016) for z in (.82, 1.16, 1.50))
    beutel = kugel((.205, .135, .235), 26, 18, (0, hinten + .17, 1.13))
    beutel = beutel.aufgeblasen(.030 * fraktal(beutel.v, 5, 3, 2) - .015 * np.abs(np.sin(beutel.v[:, 0] * 30)) * glattstufe(1.2, 1.36, beutel.v[:, 2]))
    rolle = summe(zopf(np.stack([np.cos(w := np.linspace(0, TAU, 40)) * (.135 + .012 * (i % 2)), 0 * w, np.sin(w) * (.095 + .012 * (i % 2))], 1) + (0, hinten + .10 + .040 * i, 1.50), .020, 14, 56, 1.) for i in range(2))
    schnur = summe(rohr([(g * .10, hinten + .02, 1.37), (g * .12, hinten + .20, 1.375), (g * .11, hinten + .315, 1.13), (g * .09, hinten + .20, .90), (g * .08, hinten + .03, .88)], .008, 6, 26) for g in (1, -1))
    haken_ort = v3(.40, -.34, 1.86)
    stange = rohr([(.17, hinten + .02, 1.05), (.18, hinten + .02, 1.60), (.20, hinten - .04, 1.86), (.30, -.10, 1.97), (.40, -.32, 1.90), haken_ort], [.017, .016, .015, .013, .011, .008], 8, 40)
    for name, n, st in (('gestell', gestell, holz), ('sack', beutel, sack), ('seilrolle', rolle, S.tuch('#8a7a5c', '#3f3322', dreck=.6)), ('schnur', schnur, S.leder('#3a281a')), ('lampenstange', stange, S.schwarzstahl(rost=.6))):
        fig.starr(name, n.skaliert(f), 'brust', st)
    for name, n, st in grubenlampe():
        fig.starr(name, n.skaliert(1.2 * f).verschoben(*(haken_ort * f)), 'brust', st, schwung=pendelt(fig, 'brust', haken_ort * f, 14))
    for g in (1, -1):
        riemen(fig, f'tragriemen{g}', [(g * .15, .20, 1.40), (g * .17, .06, 1.52), (g * .19, -.10, 1.45), (g * .22, -.20, 1.22), (g * .26, -.02, 1.0), (g * .20, .16, .94)], S.leder('#4a3020'), .048, .045)


def balken_(a, b, r):
    return zylinder(a, b, r, r * .9, 7, .004)


def bau():
    fig = zwerg(1.34)
    f = fig.h / 1.8
    kopfhaut = next(t for t in fig.teile if t.name == 'haut')
    m, h = kopfmass(fig)

    def russ(b, x, y, z):
        """Grubenstaub: überall fleckig, um die Augen und auf den Unterarmen am dichtesten."""
        fleck = b.stufe(b.math('ADD', b.math('MULTIPLY', b.rausch(9, 5, .65), .7), b.math('MULTIPLY', b.rausch(40, 3), .3)), .44, .60)
        augen = b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', z, m[2] + .03 * h[2])), .42 * h[2], .12 * h[2])
        return b.math('MAXIMUM', b.math('MULTIPLY', fleck, .8), b.math('MULTIPLY', augen, .75))
    kopfhaut.stoff = bemalt(kopfhaut.stoff, russ, '#1c1714', .85)
    team, leder, wolle = S.tuch(team='haupt', dreck=.55), S.leder('#3d2a1c', '#170d08', '#6e5238', boden=.2), S.tuch('#5b4d3a', '#241c13', boden=.3, dreck=.7)
    fig.teil('augen', fig.augen, S.auge('#8a7a4a', '#d8ccb4'))
    # Bart: rostbraun, voll, unten in zwei Zöpfe gefasst
    bart = S.haar('#6b3f22', '#b07a48')
    vollbart(fig, bart, .24, 420, .0085, 1.1, .30, .11)
    brauen(fig, bart, .12, .06, .0060, 150, .026)
    P = lambda g: [m + v3(g * .22, -1.02, -1.35) * h, m + v3(g * .27, -1.30, -1.85) * h, m + v3(g * .28, -1.34, -2.35) * h, m + v3(g * .26, -1.22, -2.85) * h]
    fig.teil('bartzoepfe', kopfgewicht(fig, summe(zopf(P(g), .036 * f, 4, 44, .7) for g in (1, -1)), 1.5, .4), bart)
    fig.teil('bartringe', kopfgewicht(fig, summe(ring(.030, .009, 14, 6, 2.6).skaliert(f).verschoben(*(np.array(P(g)[2]) * .4 + np.array(P(g)[3]) * .6)) for g in (1, -1)), 1.5, .4), S.eisen(rost=.4))
    # Kleidung
    hose(fig, S.tuch('#4a4034', '#1d1812', boden=.35, dreck=.7), .020, 1.9)
    hemd(fig, wolle, .020, 1.25, .46, .0)
    fig.teil('kittel', fig.rock(.60, .30, weite=.13, falten=9, tiefe=.022, ab=.030, nu=64, nv=12, zipfel=.03), wolle, schwung=faellt(fig, .03))
    fig.teil('arschleder', fig.rock(.60, .20, weite=.13, falten=2, tiefe=.012, ab=.050, bogen=(112, 248), nu=26, nv=14, zipfel=.03), leder, schwung=faellt(fig, .025, .036))
    fig.teil('gurt', fig.guertel(.595, .085, .020, ab=.060), S.leder('#2a1a10'))
    trage(fig, 'huefte', [('schnalle', kasten(.080, .016, .070, .008) + kasten(.012, .024, .085, .003), S.eisen(rost=.6))], vorn(fig, .595, .085), f)
    keile = summe(kasten(.030, .030, .15, .006).gedreht('y', -10 + 9 * i).verschoben(.048 * (i - 1), -.01, -.05) for i in range(3))
    trage(fig, 'huefte', [('eisenkeile', keile, S.eisen(rost=.8))] + tasche(.16, .08, .055, S.leder('#4e3422')), koerperpunkt(fig, 58, .575, .075), f, rot('z', 58))
    # Gugel in Teamfarbe mit Schulterkragen und Zipfel
    haube(fig, team, 1.02, .02, .20, .0, .30, 'gugel', 2, .030)
    kappe = drehteil([(1.52, .36), (1.54, .40), (1.33, .48), (1.29, .62), (1.20, .92), (.92, 1.24), (.50, 1.43), (0, 1.48)], 36, deckel=False)
    kappe = kappe.aufgeblasen(-.30 * np.maximum(fraktal(kappe.v, 1.7, 2, 6) - .45, 0)).verdickt(.05) + summe(kugel((.055, .055, .045), 8, 6, (np.sin(a) * 1.33, -np.cos(a) * 1.33, .55)) for a in np.radians(np.arange(0, 360, 36)))
    grat = rohr([(0, -1.30, .60), (0, -.95, 1.24), (0, 0, 1.50), (0, .95, 1.24), (0, 1.30, .60)], .05, 8, 24, 1.5)
    fig.starr('eisenkappe', (kappe + grat).skaliert(*h).gedreht('x', 5).verschoben(*(m + v3(0, .02, -.01) * f)), 'kopf', S.eisen('#6f6b65', '#2e2b27', rost=.9, rauh=.55))
    schulterkragen(fig, team, .815, .655, .06, .046, 8, 9, .03, .85, 'gugelkragen', .010)
    rueckengestell(fig)
    schienen(fig, leder, ('uarm',), .020, .25, .95)
    buckel_ = S.leder('#4a3222', '#1d1109')
    for q in 'LR':
        k = fig.G['uschenkel.' + q][0]
        kappe = kugel((.105, .060, .115), 14, 10).verschoben(0, -.062, 0) + ring(.098, .011, 20, 6, 2.2).verschoben(0, .0, .055) + ring(.092, .011, 20, 6, 2.2).verschoben(0, 0, -.055)
        fig.starr('knieleder.' + q, kappe.skaliert(f * 1.12).verschoben(*k), {'oschenkel.' + q: .5, 'uschenkel.' + q: .5}, buckel_)
    wadenwickel(fig, S.tuch('#7a6a52', '#33291d', boden=.5), .10, .98, 5, .020)
    stiefel(fig, S.leder('#2b1c13', boden=.25), .25, .020)
    haut_weg(fig, ~(fig.g('kopf', 'kiefer', *HAENDE) > .02))
    gib_fest(fig, 'R', spitzhacke(), 1.22)

    # Ruhe: breit und vorgebeugt, die Hacke quer vor dem Bauch
    ruhe = Haltung().rumpf(10, dreh=-8).kopf(-8, dreh=8).bein('L', vor=12, knie=18, seit=14, ein=-16).bein('R', vor=-6, knie=18, seit=14, ein=-22)
    ruhe.greif('R', (.02, -.72, -.42), (.80, -.05, .60), pol=(1, .3, -.5)).mitgreifen('L', -.36, (1, .2, -.6)).faust('R').faust('L')
    # Gang: hastiges Watscheln, der Oberkörper pendelt, die Hacke auf der rechten Schulter
    lauf = Haltung(ruhe).rumpf(16, dreh=-4).kopf(-12, dreh=4).greif('R', (.10, -.52, -.08), (.35, .72, .60), pol=(1, .1, -.7)).arm('L', vor=4, seit=24, beuge=52, ein=16).frei('L').faust('L', .8, .6)
    gang = A.gehen(lauf, 52, 78, arme=30, vorlage=16, dreh=12, wiegen=11, beuge=22, rahmen=.03, wind=.08)
    # Hacken: ganz über den Kopf nach hinten, dann senkrecht in den Boden vor den Füßen
    aus = Haltung(ruhe).rumpf(-20, dreh=-8).kopf(12, dreh=8).bein('L', vor=22, knie=20, seit=14).bein('R', vor=-20, knie=30, seit=16, ein=-24)
    aus.greif('R', (.02, -.02, .86), (-.10, .90, .20), pol=(1, .1, .2)).mitgreifen('L', -.36, (1, .1, .2))
    oben = Haltung(ruhe).rumpf(6, dreh=-2).kopf(0).bein('L', vor=28, knie=30, seit=14).bein('R', vor=-20, knie=26, seit=16, ein=-24)
    oben.greif('R', (-.10, -.66, .62), (0, -.40, .92), pol=(1, .1, .1)).mitgreifen('L', -.36, (1, .1, -.1))
    tief = Haltung(ruhe).rumpf(44, dreh=4).kopf(-30).bein('L', vor=44, knie=58, seit=15).bein('R', vor=-18, knie=34, seit=17, ein=-24)
    tief.greif('R', (-.18, -.80, -.34), (0, -.92, -.36), pol=(1, .2, .1)).mitgreifen('L', -.36, (1, .3, .1))
    hieb = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.18, oben), (.38, tief), (.62, tief), (1, misch(tief, ruhe, .75)))
    tod = liegt(fig, ruhe, 'seite', ((.55, -.75, -.10), (.4, -1, 0)))
    return Einheit(fig, 1.6, satz(ruhe, gang, hieb, tod, (4, 8, 4, 6, 6)), schritt=.36)
