"""Rammbock: zwei Barbaren rennen mit einem eisenbeschlagenen Eichenstamm an, vorn ein geschmiedeter Widderkopf. Rechts vorn ein kahler, rußbemalter Schläger, links hinten ein langmähniger im Fellüberwurf."""
from figuren.teile_i import *
from figuren.teile_geraet import Geraet, Mannschaft, kettenstrang

VORN, HINTEN, R_ = -1.45, 1.25, .175                        # Stamm liegt längs y, Mitte im Ursprung
KAHL, MAEHNE = v3(-.50, -.30, 0), v3(.50, .52, 0)           # wo die beiden stehen
TRAGHOEHE = .90
GRIFFE = {'kahl': (('L', -.225, -.52), ('R', -.225, -.92)), 'maehne': (('R', .225, .28), ('L', .225, -.12))}


def widderkopf():
    """Geschmiedeter Rammkopf: keilförmige Schnauze, niedrige Stirn, zwei gerollte Hörner. Spitze nach -y, Ansatz bei y = 0."""
    P = [(0, .06, .02), (0, -.12, .02), (0, -.30, -.01), (0, -.46, -.06), (0, -.55, -.085)]
    schaedel = rohr(P, [.215, .205, .165, .115, .070], 14, 26, 1.0)
    schaedel.v[:, 0] *= np.interp(schaedel.v[:, 1], [-.55, -.30, 0], [.95, .82, 1.])
    schaedel = schaedel.genarbt(.010, 9, 3)
    brauen_ = summe(rohr([(g * .03, -.30, .135), (g * .10, -.25, .150), (g * .155, -.14, .120)], [.028, .036, .026], 8, 12) for g in (1, -1))
    nuestern = summe(kugel((.022, .016, .014), 8, 6, (g * .036, -.560, -.070)) for g in (1, -1))
    hoerner = []
    for g in (1, -1):
        w = np.radians(np.linspace(100, -300, 20))
        t = np.linspace(0, 1, 20)
        r = .150 * (1 - .55 * t)
        Q = np.stack([g * (.13 + .16 * t ** 1.1), -.02 - np.cos(w) * r, .055 + np.sin(w) * r], 1)
        hoerner.append(horn(Q, np.array([.066, .060, .050, .036, .010]), 10, 48, .14, 15))
    return schaedel + brauen_ + nuestern + summe(hoerner)


def rammbock():
    """Der Stamm mit Kopf, Eisenbändern, Tragbügeln und einem Tuchwickel in Teamfarbe."""
    holz = rohr([(0, HINTEN, 0), (.012, .5, .008), (-.010, -.4, -.006), (0, VORN + .1, 0)], [R_ * .92, R_, R_ * 1.02, R_], 16, 44).genarbt(.018, 5.5, 4)
    v = holz.v
    a = np.arctan2(v[:, 0], v[:, 2])
    v[:, [0, 2]] *= (1 + .030 * np.sin(a * 9 + 3 * fraktal(v, 1.4, 3, 2)))[:, None]                     # rissige Borke
    aeste = summe(rohr([(x * .7, y, z * .7), (x * 1.25, y - .03, z * 1.25)], [.050, .036], 9, 5) for x, y, z in ((.13, .92, .13), (-.15, .20, .10), (.05, -.62, .17), (-.10, .74, -.14)))
    scheibe = zylinder((0, HINTEN - .005, 0), (0, HINTEN + .012, 0), R_ * .90, None, 18)
    baender = summe(ring(R_ * 1.07, .026, 32, 6, 2.0).gedreht('x', 90).verschoben(0, y, 0) for y in (-1.28, -1.02, -.10, .62, 1.06))
    naegel = summe(kugel(.016, 6, 4, (np.cos(w) * R_ * 1.16, y, np.sin(w) * R_ * 1.16)) for y in (-1.28, -1.02, -.10, .62, 1.06) for w in np.radians(np.arange(20, 380, 60)))
    buegel = []
    for griffe in GRIFFE.values():
        for _, x, y in griffe:
            buegel.append(rohr([(x * .62, y + .13, 0), (x, y + .11, .0), (x, y - .11, .0), (x * .62, y - .13, 0)], .0165, 8, 18))
    kette = kettenstrang([(-.05, -1.28, -.20), (-.02, -.70, -.36), (.03, -.10, -.21)], .060, .012)
    u = np.linspace(0, TAU, 40, endpoint=False)
    weit = lambda q, t: R_ * 1.09 + .010 * np.sin(5 * q + 9 * t) + .010 * np.sin(t * 21)
    wickel = gitter(np.array([[(np.sin(q) * weit(q, t), .14 + .36 * t + .02 * np.sin(q * 3), np.cos(q) * weit(q, t)) for t in np.linspace(0, 1, 13)] for q in u]), True).verdickt(.010)
    bahn = lambda x, y: gitter(np.array([[(x, y + .10 * s + .012 * np.sin(8 * t + s * 5), -R_ * .9 - (.30 + .06 * np.sin(s * 9)) * t) for t in np.linspace(0, 1, 9)] for s in np.linspace(-1, 1, 9)]))
    zipfel = summe(zerfetzt(bahn(x, y), -.34, 3, .10).verdickt(.007) for x, y in ((-.06, .32), (.07, .40)))
    return [(holz + aeste, S.holz('#7b5d42', '#35241a', achse=1)), (scheibe, S.holz('#a07c50', '#5a3e24', achse=1)), (baender + naegel + summe(buegel), S.schwarzstahl(rost=.8)), (kette, S.eisen(rost=.9)),
            (widderkopf().verschoben(0, VORN + .06, 0), S.eisen('#625d57', '#292521', rost=1., rauh=.58)), (wickel + zipfel, S.tuch(team='haupt'))]


def grundkerl(haut_, zuege, hoehe, dick):
    """Halbnackter Hüne mit Hose, Kilt in Teamfarbe, Gurt und Fellstiefeln."""
    fig = Mensch('mann', hoehe=hoehe, haut=haut_, formen=zuege, masse={
        'kopf': 1.16, 'hals': (.66, 1.5), 'schluessel': (1.22, 1.35), 'oarm': (1., 1.46 * dick), 'uarm': (1., 1.42 * dick), 'hand': 1.40,
        'brust': (1., 1.24 * dick, 1.28 * dick), 'bauch': (.96, 1.12 * dick, 1.18 * dick), 'huefte': (1., 1.10), 'oschenkel': (.88, 1.24), 'uschenkel': (.90, 1.28), 'fuss': 1.26})
    hose(fig, S.tuch('#4a3f31', '#221b14', boden=.35), .015, 1.7)
    fig.teil('kilt', fig.rock(.585, .315, weite=.11, falten=10, tiefe=.024, ab=.026, zipfel=.06, nu=64, nv=11), S.tuch(team='haupt'), schwung=faellt(fig, .04))
    fig.teil('gurt', fig.guertel(.600, .080, .018, ab=.036), S.leder('#3d281a'))
    fellstiefel(fig, S.leder('#33221a', boden=.14), S.fell('#4c3c2c', '#8a7252', '#1a120c'), n=110, dicke=.015)
    fig.teile = [T for T in fig.teile if not T.name.startswith('sohle')]
    haut_weg(fig, fuesse(fig) | (fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R') > .6))
    return fig


def kahler():
    """Vorn rechts: kahl, gebrochene Nase, kurzer geflochtener Kinnbart, Rußstreifen quer übers Gesicht, Schulterleder."""
    zuege = Gesicht().kantig(.8).braue(1.2, .5).nase(.05, .7, .05).wangen(.2, .4).mund(0, 0, .6)
    haut_ = S.haut('#b1846a', '#9a5641', '#54342a', .55, .8, falten=.35)
    fig = grundkerl(haut_, zuege, 1.78, 1.06)
    f = fig.h / 1.8
    m, h = kopfmass(fig)

    def russ(b, x, y, z):
        vorn_ = b.stufe(y, m[1] - .1 * h[1], m[1] - .5 * h[1])
        augen = b.math('MULTIPLY', band(b, z, m[2] + .02 * h[2], .17 * h[2], .006, .010), vorn_)
        finger = 0.
        for i in range(4):
            finger = b.math('MAXIMUM', finger, band(b, b.math('ADD', z, b.math('MULTIPLY', x, .55)), 1.30 * f - .050 * f * i, .011 * f))
        return b.math('MAXIMUM', augen, b.math('MULTIPLY', finger, b.math('MULTIPLY', b.stufe(y, -.04 * f, -.09 * f), b.stufe(b.math('ABSOLUTE', b.math('ADD', x, .02)), .15 * f, .11 * f))))
    fig.t_haut.stoff = bemalt(haut_, russ)
    fig.teil('augen', fig.augen, S.auge('#5c6a58', '#c4b8a2'))
    bart = S.haar('#2e241c', '#6a5440')
    brauen(fig, bart, .10, .05, .0050, 50)
    x, y, z = kopfraum(fig)
    kinn = (np.abs(x) < .55) & (z < -.78) & (z > -1.2) & (y < -.2) & (fig.g('kopf', 'kiefer') > .5)
    fell(fig, bart, fig.koerper, .045, .0060, 120, (0, -.4, -1), kinn, 3, .15, .5, 'kinnbart')
    P = [m + v3(0, -.88, -1.08) * h, m + v3(0, -1.00, -1.45) * h, m + v3(0, -.98, -2.0) * h]
    fig.teil('bartzopf', kopfgewicht(fig, zopf(P, .024 * f, 4, 34, .6), 1.4, .3), bart)
    schulterplatte(fig, S.leder('#4a3020'), .118, 3, 'R', S.eisen(rost=.7))
    riemen(fig, 'schultergurt', [(-.10, .10, 1.47), (-.11, -.08, 1.45), (0, -.17, 1.28), (.13, -.12, 1.12), (.16, .02, 1.06)], S.leder('#3d281a'), .046, .016)
    a, b_ = fig.G['oarm.L']
    fig.starr('armreif', ring(.078, .010, 24, 7, 1.9).verschoben(0, 0, .15).skaliert(f).matrix(ausrichten((0, 0, 1), b_ - a), a), 'oarm.L', S.bronze())
    return fig


def zottiger():
    """Hinten links: lange dunkle Mähne, Vollbart, Fell quer über Rücken und Schultern."""
    zuege = Gesicht().kantig(.5).braue(1.0, .7).nase(.20, .3, .14).wangen(.5, .6)
    fig = grundkerl(S.haut('#a87b60', '#904f3b', '#4a2f24', .55, .8, falten=.3), zuege, 1.84, 1.)
    fig.teil('augen', fig.augen, S.auge('#6e8a90', '#c4b8a2'))
    haar = S.haar('#3b2417', '#8a5432')
    maehne(fig, haar, .28, 120, .0140, wild=.8, voll=.12, saat=9)
    vollbart(fig, haar, .15, 110, .0110, spitz=.2, saat=3)
    brauen(fig, haar, .10, .06, .0050, 50)
    pelz = S.fell('#5e4d3a', '#a08a68', '#1e160f')
    kragen = schulterkragen(fig, pelz, .845, .70, .05, .036, 7, 0, .02, .8, 'schulterfell', .012, 56, 8, 3, 84).netz
    fell(fig, pelz, kragen, .090, .0135, 180, lambda p: norm(p * (1, 1, 0)) * .6 + (0, 0, -1), np.arange(len(kragen.v)) < len(kragen.v) // 2, 4, .4, .5, 'fellzotteln')
    wadenwickel(fig, S.tuch('#6a5a45', '#352a1e'), .30, .98, 4, .016, knochen='uarm')
    return fig


def bau():
    a, b = kahler(), zottiger()
    lage = lambda h: (rot('z', h['gier']) @ rot('x', h['nick']) @ rot('y', h['roll']), h['ort'])
    bock = Geraet([(n, st, lage) for n, st in rammbock()], 1.86)
    fig = Mannschaft((bock, 1, 0, (0, 0, 0)), (a, 1, 0, KAHL), (b, 1, 0, MAEHNE))

    def stamm_(y=0., z=TRAGHOEHE, nick=0., gier=0., roll=0., x=0.):
        return {'ort': v3(x, y, z), 'nick': nick, 'gier': gier, 'roll': roll}

    def tragend(kerl, h, wer, pos, bock_):
        """Beide Hände an die Tragbügel, wo der Stamm gerade ist."""
        M, t = lage(bock_)
        for q, x, y in GRIFFE[wer]:
            aussen = (q == 'R') == (wer == 'kahl')
            setze(kerl, h, q, M @ v3(x, y, 0) + t - pos, M @ v3(0, -1, 0), (.5, .8, -.6) if aussen else (.9, .3, -.9))
            h.faust(q)
        return h
    steht_a = Haltung().rumpf(12, dreh=20).kopf(-10, dreh=-14).bein('L', vor=16, knie=22, seit=8, ein=-6).bein('R', vor=-14, knie=20, seit=15, ein=-20)
    steht_b = Haltung().rumpf(14, dreh=-20).kopf(-10, dreh=16).bein('R', vor=18, knie=24, seit=8, ein=-6).bein('L', vor=-12, knie=20, seit=15, ein=-20)
    alle = lambda h, b_: [b_, tragend(a, h[0], 'kahl', KAHL, b_), tragend(b, h[1], 'maehne', MAEHNE, b_)]

    def ruhe(t):
        s = np.sin(TAU * t)
        return alle((A.stehen(steht_a, 2.)(t), A.stehen(steht_b, 2.)(t + .3)), stamm_(0, TRAGHOEHE - .012 + .012 * s, 1.0 * s))

    def gang(schritt, heben, vorlage, wippen, **k):
        ga, gb = A.gehen(steht_a, schritt, heben, vorlage=vorlage, dreh=4, wiegen=4, **k), A.gehen(steht_b, schritt * 1.05, heben, vorlage=vorlage * 1.1, dreh=4, wiegen=4, **k)
        return lambda t: alle((ga(t), gb(t + .42)), stamm_(0, TRAGHOEHE - .03 + wippen * np.sin(2 * TAU * t), 1.6 * np.sin(2 * TAU * t + .8), 1.2 * np.sin(TAU * t), 3 * np.sin(TAU * t)))

    def lehnt(basis, seite, vor, y, tief):
        """Beide Beine fest, der Leib wirft sich mit dem Stamm nach hinten oder vorn."""
        k = Haltung(basis).dreh('bauch', 'x', vor * .5).dreh('brust', 'x', vor * .5).dreh('kopf', 'x', -vor * .7)
        vorn_, hint = ('L', 'R') if seite == 'kahl' else ('R', 'L')
        return k.bein(vorn_, vor=16 + tief * 26 + max(0, -y) * 30, knie=22 + tief * 34, seit=9).bein(hint, vor=-14 - max(0, -y) * 34, knie=20 + tief * 12 + max(0, y) * 40, seit=15, ein=-20).wurzel(0, y, 0)

    def stoss(weg_):
        """weg_: Vorschub des Stamms (m, hinten positiv)."""
        y = weg_ * .55
        tief = abs(weg_) * .9
        return alle((lehnt(steht_a, 'kahl', -weg_ * 26, y, tief), lehnt(steht_b, 'maehne', -weg_ * 26, y, tief)), stamm_(weg_, TRAGHOEHE - .05 * abs(weg_), 2.5 * weg_))
    weich_ = lambda x: x * x * (3 - 2 * x)
    holt = lambda t: stoss(.48 * weich_(t))
    schlag = lambda t: stoss(np.interp(t, [0, .10, .36, .46, .60, 1.], [.48, .42, -.62, -.60, -.46, 0]))

    # Tod: der Stamm schlägt vorn auf und rollt, der Kahle geht nach vorn zu Boden, der andere kippt nach außen weg
    liegt_a, liegt_b = liegt(a, steht_a, 'vorn', None, None, 60), liegt(b, steht_b, 'hinten')

    def tod(t):
        ab = np.clip(t / .62, 0, 1) ** 2
        z = TRAGHOEHE * (1 - ab) + (R_ + .01) * ab
        ha, hb = liegt_a(min(1, t * 1.05)), liegt_b(t)
        ha.ort = ha.ort + v3(-.10, .06, 0) * t
        hb.ort = hb.ort + v3(.22, .10, 0) * t
        ha.dreh('huefte', 'z', 24 * t)
        hb.dreh('huefte', 'z', -28 * t)
        return [stamm_(-.10 * t, z, 12 * np.sin(np.pi * min(1, t / .62)) * .8, 7 * t, -34 * t, .02), ha, hb]
    anims = {'idle': (4, ruhe), 'walk': (8, gang(34, 50, 10, .016)), 'run': (8, gang(44, 84, 20, .026, beuge=16, wind=.12)), 'windup': (4, holt), 'strike': (6, schlag), 'die': (6, tod)}
    return Einheit(fig, 2.1, anims, schritt=.72)
