"""Nordkrieger: Hüne unter dem Fell eines Wolfs, dessen Schädel ihm als Haube dient; langes Kettenhemd, geflochtener Bart, übermannshohe Breitaxt."""
from figuren.teile_i import *
from figuren.teile_a import mantel


def breitaxt():
    """Dänenaxt: langer Eschenstiel, dünnes, weit ausladendes Blatt mit Kerben, Flechtband um den Schaft."""
    eisen, holz = S.eisen('#a3a6a8', '#4c4f53', rost=.45), S.holz('#6e5236', '#2c1c10')
    rand = [(-.018, -.040), (.060, -.042), (.110, -.085), (.170, -.180), (.215, -.235), (.255, -.205), (.283, -.120), (.292, 0),
            (.285, .115), (.262, .190), (.228, .222), (.165, .130), (.105, .062), (.055, .040), (-.018, .040)]
    n = umriss(rand, .030, .008)
    n.v[:, 1] *= np.clip(1.05 - n.v[:, 0] / .30, .09, 1)
    z = .86
    auge = zylinder((0, 0, -.065), (0, 0, .065), .034, .031, 14, .007) + kasten(.055, .046, .075, .010).verschoben(-.040, 0, 0)
    stiel_ = rohr([(0, 0, -.72), (.006, 0, -.30), (0, 0, .2), (0, 0, z + .09)], [.024, .021, .021, .020], 10, 26, 1.2)
    ringe = summe(ring(.026, .006, 16, 6, 1.6).verschoben(0, 0, a) for a in (-.68, .60, .70))
    return [('blatt', (n + auge).verschoben(0, 0, z), eisen), ('stiel', stiel_, holz), ('ringe', ringe, S.schwarzstahl(rost=.5)),
            ('wickel', R.wickel(-.52, -.28, .0225, 13) + R.wickel(-.10, .10, .0225, 11), S.leder('#33221a'))]


def bau():
    zuege = Gesicht().kantig(.7).braue(1.1, .6).nase(.18, .25, .12).wangen(.7, .8).mund(0, 0, .8)
    fig = Mensch('mann', hoehe=1.92, haut=S.haut('#b48a6e', '#a05c48', '#5a3a2c', .5, .7, falten=.45), formen=zuege, masse={
        'kopf': 1.08, 'hals': (.72, 1.45), 'schluessel': (1.26, 1.3), 'oarm': (1., 1.40), 'uarm': (1., 1.38), 'hand': 1.40,
        'brust': (1.02, 1.26, 1.28), 'bauch': (1., 1.18, 1.22), 'huefte': (1., 1.14), 'oschenkel': (.92, 1.22), 'uschenkel': (.92, 1.26), 'fuss': 1.26})
    f = fig.h / 1.8
    team, kette, leder = S.tuch(team='haupt'), S.kette('#70747a'), S.leder('#3f291b', '#1a0f08')
    pelz, bart = S.fell('#48443e', '#6f695f', '#24211e', 1.5), S.haar('#8a7048', '#c4a878')
    fig.teil('augen', fig.augen, S.auge('#7da0ac', '#c4b8a2'))
    # Wollrock in Teamfarbe, darüber das Kettenhemd
    hose(fig, S.tuch('#443a2e', '#1f1a14', boden=.3), .016, 1.8)
    fig.teil('wollrock', fig.rock(.60, .265, weite=.13, falten=10, tiefe=.024, ab=.030, zipfel=.03, nu=72, nv=14), team, schwung=faellt(fig, .035))
    unten = hemd(fig, S.tuch('#5c4e3a', '#2a2218'), .012, 1.6, .55, .010)
    unten.netz = unten.netz.teil(np.abs(unten.netz.v[:, 0]) > .24 * f)                                  # nur die Ärmel schauen aus dem Kettenhemd
    hemd(fig, kette, .022, 1.12, .46, .0)
    fig.teil('kettenschoss', fig.rock(.60, .405, weite=.075, falten=12, tiefe=.010, ab=.040, nu=60, nv=9, zipfel=.012), kette, schwung=faellt(fig, .010, .044))
    fig.teil('schaerpe', fig.guertel(.612, .100, .016, ab=.050), team)
    fig.teil('gurt', fig.guertel(.602, .050, .016, ab=.064), leder)
    trage(fig, 'huefte', [('schnalle', ring(.046, .011, 20, 7).gedreht('x', 90) + kasten(.013, .014, .085, .003), S.bronze())], vorn(fig, .602, .090), f)
    trage(fig, 'huefte', tasche(.12, .13, .055, S.leder('#4e3422')), koerperpunkt(fig, -64, .60, .066), f, rot('z', -64))
    # Umhang, Wolfsfell, Haube
    mantel(fig, team, .80, .10, .40, .74, .12, .06, 0, (.45, .16), .05, nu=40, nv=18, falten=6, zipfel=.08)
    grau = S.fell('#57524a', '#8a8375', '#2c2925', 2.)
    pelzumhang(fig, pelz, grau, unten=.50, haare=880)
    wolfshaube(fig, pelz, grau)
    vollbart(fig, bart, .15, 190, spitz=.25)
    m, h = kopfmass(fig)
    zoepfe, ringe = [], []
    for g in (1, -1):
        P = [m + v3(g * .26, -.90, -1.15) * h, m + v3(g * .34, -1.12, -1.65) * h, m + v3(g * .36, -1.18, -2.2) * h, m + v3(g * .34, -1.10, -2.8) * h]
        zoepfe.append(zopf(P, .021 * f, 4, 40, .7))
        ringe.append(ring(.017 * f, .0055 * f, 14, 6, 2.6).verschoben(*(P[2] * .35 + P[3] * .65)))
    fig.teil('bartzoepfe', kopfgewicht(fig, summe(zoepfe), 1.5, .30), bart)
    fig.teil('bartringe', kopfgewicht(fig, summe(ringe), 1.5, .30), S.bronze())
    # Arme und Beine
    schienen(fig, leder, ('uarm',), .020, .20, .95)
    for q in 'LR':
        a, b = fig.G['uarm.' + q]
        reifen_ = summe(ring(.056 - .008 * i, .0065, 22, 6, 2.2).verschoben(0, 0, .075 + .062 * i) for i in range(3))
        fig.starr('reif' + q, reifen_.skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a), 'uarm.' + q, S.eisen(rost=.5))
    wadenwickel(fig, S.tuch('#6f624d', '#352c20', boden=.35), .15, .98, 7, .018)
    stiefel(fig, S.leder('#33221a', boden=.14), .22, .016)
    fig.teile = [t for t in fig.teile if not t.name.startswith('sohle')]
    haut_weg(fig, ~(fig.g('kopf', 'kiefer', 'hals', *HAENDE) > .02))
    gib_fest(fig, 'R', breitaxt(), 1.12)

    # Ruhe: aufrecht, die Axt schräg vor dem Leib, beide Hände am Stiel
    ruhe = Haltung().rumpf(6, dreh=-10).kopf(-2, dreh=10).bein('L', vor=16, knie=14, seit=11, ein=-10).bein('R', vor=-10, knie=14, seit=12, ein=-26)
    ruhe.greif('R', (.20, -.50, -.30), (.42, -.18, .88), pol=(1, .4, -.6)).mitgreifen('L', -.40, (1, .3, -.6)).faust('R').faust('L')
    # Lauf: Axt an der rechten Hüfte geführt, das Blatt nach hinten
    lauf = Haltung(ruhe).rumpf(12, dreh=-18).kopf(-8, dreh=16).greif('R', (.30, .02, -.58), (.35, .85, .38), pol=(1, .7, 0)).mitgreifen('L', -.46, (1, .2, -.7))
    gang = A.gehen(lauf, 44, 74, vorlage=16, dreh=9, wiegen=3, beuge=18, rahmen=.07, wind=.12)
    # Schlag: tief hinter der rechten Schulter ausgeholt, dann in weitem Bogen schräg von oben durchgezogen
    aus = Haltung(ruhe).dreh('huefte', 'z', -16).rumpf(-8, dreh=-44).kopf(2, dreh=46).bein('L', vor=22, knie=18, seit=11).bein('R', vor=-18, knie=30, seit=15, ein=-30)
    aus.greif('R', (.42, .06, .50), (.42, .62, .55), pol=(1, .3, .1)).mitgreifen('L', -.42, (.9, -.2, -.2))
    oben = Haltung(ruhe).rumpf(6, dreh=-4).kopf(0).bein('L', vor=34, knie=26, seit=11).bein('R', vor=-24, knie=22, seit=14, ein=-26)
    oben.greif('R', (.02, -.62, .62), (.05, -.10, 1), pol=(1, .2, 0)).mitgreifen('L', -.42, (.9, 0, -.4))
    tief = Haltung(ruhe).dreh('huefte', 'z', 10).rumpf(34, dreh=30, neig=-6).kopf(-18, dreh=-24).bein('L', vor=50, knie=54, seit=12).bein('R', vor=-30, knie=22, seit=14, ein=-26)
    tief.greif('R', (-.34, -.80, -.34), (-.42, -.85, -.18), pol=(1, .2, .2)).mitgreifen('L', -.42, (1, .4, -.2))
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.18, oben), (.40, tief), (.62, tief), (1, misch(tief, ruhe, .7)))
    tod = liegt(fig, ruhe, 'knie', ((.45, -.75, -.10), (.9, -.5, 0)), None, 60)
    return Einheit(fig, 2.6, satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6)), schritt=.80)
