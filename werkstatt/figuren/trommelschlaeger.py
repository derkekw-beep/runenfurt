"""Kriegstrommler: dickbäuchiger Alter mit Widderhörnern auf der Lederkappe, vor dem Leib die Kesselpauke. Schlägt im Laufen den Takt mit Schlegeln aus Schenkelknochen."""
from figuren.teile_i import *

RT, TT = .37, .40                                     # Halbmesser und Tiefe der Pauke
MITTE, NEIG = v3(0, -.60, 1.02), 17                   # Fellmitte vor dem Leib, Neigung zum Trommler hin


def trommelhaut(r):
    """Rohhaut: am Rand dunkel und speckig, in der Mitte blank geschlagen, darum mit Ruß ein Kranz aus Reißzähnen."""
    b = S.Bau('trommelhaut')
    x, y, z = b.n('ShaderNodeSeparateXYZ', {0: b.ort()}).outputs
    y = b.math('ADD', y, -MITTE[1])
    weit = b.math('DIVIDE', b.math('SQRT', b.math('ADD', b.math('MULTIPLY', x, x), b.math('MULTIPLY', y, y))), r)
    fleck, fein = b.rausch(5, 5, .6, .6), b.rausch(48, 4, .6)
    c = b.misch(b.stufe(fleck, .32, .70), '#cdb384', '#8f6e46')
    c = b.misch(b.stufe(b.math('ADD', weit, b.math('MULTIPLY', b.math('SUBTRACT', fleck, .5), .5)), .74, 1.05), c, '#3c2716')
    zittert = b.math('ADD', weit, b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(14, 3), .5), .10))
    zahn = b.math('MULTIPLY', b.math('PINGPONG', b.math('ADD', b.math('ARCTAN2', y, x), 7.), np.pi / 11), 11 / np.pi)      # 0..1..0, elfmal herum
    innen = b.math('ADD', .44, b.math('MULTIPLY', zahn, .27))
    zeichen = b.math('MULTIPLY', b.stufe(b.math('SUBTRACT', zittert, innen), -.01, .02), b.stufe(zittert, .765, .735))
    c = b.misch(b.math('MULTIPLY', b.math('MULTIPLY', zeichen, b.stufe(fein, .68, .45)), .85), c, '#1d1310')
    return b.fertig(c, .72, relief=fein, relief_staerke=.15, relief_weit=.004)


def pauke(fig):
    """Kesselpauke: bemalter Holzkessel, verschnürtes Fell, Eisenreifen, daran kleine Schädel und Knochen."""
    f = fig.h / 1.8
    M, ort = rot('x', NEIG), MITTE * f
    setz = lambda n: n.skaliert(f).matrix(M, ort)
    kessel = drehteil([(0, -TT), (RT * .42, -TT * .97), (RT * .74, -TT * .74), (RT * .94, -TT * .40), (RT, -.05), (RT * .99, 0)], 40, deckel=False)
    haut_ = drehteil([(RT * 1.055, -.075), (RT * 1.05, -.020), (RT * 1.01, .006)] + [(RT * q, .008 - .004 * (1 - q)) for q in np.linspace(.94, 0, 12)], 48, deckel=False)
    kragen = summe([ring(RT * 1.055, .015, 48, 8, 1.6).verschoben(0, 0, -.055), ring(RT * .80, .014, 40, 8, 1.6).verschoben(0, 0, -TT * .68)])
    w = np.radians(np.arange(0, 360, 22.5))
    an = lambda a, r, z: (np.cos(a) * r, np.sin(a) * r, z)
    zug = lambda a, b, c: rohr([an(a, RT * 1.07, -.06), an(b, RT * 1.03, -TT * .36), an(c, RT * .82, -TT * .68)], .0085, 5, 8)
    schnur = summe(zug(a, a + .10, a + .20) + zug(a + .39, a + .29, a + .20) for a in w)
    kopf_ = kleiner_schaedel(.62)
    schaedel = summe(kopf_.gedreht('z', g).verschoben(np.sin(np.radians(g)) * RT * 1.10, -np.cos(np.radians(g)) * RT * 1.12, -.150 - .02 * (g == 0)) for g in (-46, 0, 46))
    halt = {'bauch': .55, 'huefte': .45}
    faellt_weg = loest_sich(ort, rot('z', 32) @ rot('x', 97), (.62 * f, -.62 * f, RT * .98 * f), .05)
    teile = [('kessel', kessel, S.teammetall()), ('trommelhaut', haut_, trommelhaut(RT * f)), ('trommelreifen', kragen, S.eisen(rost=.9)),
             ('schnuerung', schnur, S.leder('#5a4028', '#24160c')), ('schaedel', schaedel, S.knochen())]
    for name, netz, stoff in teile:
        fig.starr(name, setz(netz), halt, stoff, schwung=faellt_weg)
    # Trageriemen: von den Reifen über die Schultern gekreuzt
    for g in (1, -1):
        a = M @ v3(g * RT * .80, RT * .72, -.05) * f + ort
        riemen(fig, f'trageriemen{g}', [a / f, (g * .175, -.10, 1.34), (g * .16, .02, 1.50), (g * .02, .15, 1.34), (-g * .17, .10, 1.08)], S.leder('#4a3020'), .060, .046)


def schlegel():
    """Schenkelknochen, am dicken Ende mit Leder umwickelt."""
    P = [(0, 0, -.15), (0, 0, -.08), (.006, 0, .12), (.004, 0, .28), (0, 0, .36)]
    knochen_ = rohr(P, [.026, .017, .0155, .019, .024], 9, 20) + kugel((.027, .020, .020), 9, 7, (.014, 0, -.155)) + kugel((.024, .020, .020), 9, 7, (-.014, 0, -.150))
    kopf_ = kugel((.058, .058, .075), 14, 10, (0, 0, .40)).genarbt(.008, 18, 2)
    band_ = summe(ring(.050 - .008 * abs(i), .008, 14, 6).verschoben(0, 0, .40 + .032 * i) for i in (-1, 0, 1)) + R.wickel(-.05, .05, .0165, 6)
    return [('knochen', knochen_, S.knochen()), ('kopf', kopf_, S.leder('#6a4a30', '#2a180c')), ('band', band_, S.leder('#33221a'))]


def hornkappe(fig):
    """Speckige Lederkappe mit knöchernem Stirnreif und zwei schweren, gewundenen Widderhörnern."""
    m, h = kopfmass(fig)
    f = fig.h / 1.8
    kappe = drehteil([(1.05, .12), (1.07, .24), (1.01, .52), (.78, .84), (.40, 1.02), (0, 1.06)], 26, deckel=False).verdickt(.06)
    stirn = ring(1.09, .075, 30, 8, 1.5).verschoben(0, 0, .26) + summe(kugel((.10, .07, .12), 8, 6, (np.sin(a) * 1.13, -np.cos(a) * 1.13, .26)) for a in np.radians((-60, -36, -12, 12, 36, 60)))
    fig.starr('kappe', kappe.skaliert(*(h * 1.10)).verschoben(*m), 'kopf', S.leder('#4a3222', '#1d1109'))
    fig.starr('stirnreif', stirn.skaliert(*(h * 1.10)).verschoben(*m), 'kopf', S.knochen('#b09c78', '#6a5030'))
    hoerner = []
    for g in (1, -1):
        w = np.radians(np.linspace(150, -235, 16))
        t = np.linspace(0, 1, 16)
        r = .128 * (1 - .52 * t)
        P = np.stack([g * (h[0] * .80 / f + .035 + .165 * t ** 1.3), .015 - np.cos(w) * r * 1.05, .050 + np.sin(w) * r - .02 * t], 1) * f + m
        hoerner.append(horn(P, np.array([.054, .050, .042, .029, .006]) * f, 11, 46, .10, 13))
    fig.starr('widderhorn', summe(hoerner), 'kopf', S.knochen('#7d6a4c', '#33271a'))


def bau():
    zuege = Gesicht().alt(.9).nase(.25, .6, .1).braue(1.0, .3).wangen(.2, .5)
    fig = Mensch('mann', hoehe=1.80, haut=S.haut('#a87c62', '#97543f', '#4f3226', .6, .8, falten=.7), formen=zuege, masse={
        'kopf': 1.14, 'hals': (.66, 1.45), 'schluessel': (1.20, 1.25), 'oarm': (1.04, 1.40), 'uarm': (1.04, 1.36), 'hand': 1.36,
        'brust': (1., 1.24, 1.30), 'bauch': (1., 1.40, 1.55), 'huefte': (1., 1.26, 1.22), 'oschenkel': (.86, 1.20), 'uschenkel': (.86, 1.24), 'fuss': 1.26})
    finger_eng(fig, .3)
    f = fig.h / 1.8
    team, leder, pelz = S.tuch(team='haupt'), S.leder('#4a3222', '#1d1109'), S.fell('#4f4030', '#8c7656', '#1a120c')
    fig.teil('augen', fig.augen, S.auge('#6a5a3a', '#c4b49a'))
    hornkappe(fig)
    grau = S.haar('#6e675c', '#b5ab98')
    vollbart(fig, grau, .20, 330, spitz=.30)
    brauen(fig, grau, .10, .04, .0055, 110)
    # Weiter Rock in Teamfarbe, Lederweste, Fellkragen
    hose(fig, S.tuch('#4a3f31', '#231c14', boden=.3), .016, 1.7)
    fig.teil('rock', fig.rock(.60, .20, weite=.15, falten=12, tiefe=.026, ab=.026, zipfel=.06, nu=84, nv=18), team, schwung=faellt(fig, .04))
    v = fig.koerper.v
    weste = (fig.g(*RUMPF) > .55) & (v[:, 2] > fig.z(.57)) & (v[:, 2] < fig.G['hals'][0][2] - .03 * f) & ~((v[:, 1] < 0) & (np.abs(v[:, 0]) < .055 * f))
    fig.teil('weste', fig.huelle(weste, .022, .010, 8), leder, fein=1)
    kragen = schulterkragen(fig, pelz, .845, .745, .05, .036, 7, 0, .02, .8, 'fellkragen', .010, 52, 7, 3, 84).netz
    fell(fig, pelz, kragen, .085, .0075, 620, lambda p: norm(p * (1, 1, 0)) * .6 + (0, 0, -1), np.arange(len(kragen.v)) < len(kragen.v) // 2, 4, .4, .5, 'kragenzotteln')
    fig.teil('gurt', fig.guertel(.605, .085, .018, ab=.040), S.leder('#33221a'))
    pauke(fig)
    for q in 'LR':
        a, b = fig.G['uarm.' + q]
        reif = summe(ring(.058 - .009 * i, .007, 22, 6, 2.4).verschoben(0, 0, .08 + .07 * i) for i in range(2))
        fig.starr('reif' + q, reif.skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a), 'uarm.' + q, S.bronze())
    fellstiefel(fig, S.leder('#33221a', boden=.14), pelz, n=300)
    haut_weg(fig, fuesse(fig) | (fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'huefte') > .7))
    gib_fest(fig, 'R', schlegel(), 1.15)
    gib_fest(fig, 'L', schlegel(), 1.15)

    haut_ort, M = MITTE * f, rot('x', NEIG)

    def schlage(h, q, hoch, x=.13, y=.02):
        """Schlegel über dem Fell: hoch 0 = Kopf liegt auf, 1 = weit ausgeholt."""
        g = 1 if q == 'L' else -1
        fig.stell(h)
        ziel = fig.punkt('bauch', haut_ort + M @ v3(g * x, y, .075) * f)
        R_ = fig.R['bauch']
        d = norm(R_ @ v3(-g * .34, -.80, -.42))                                        # Schlegel flach nach vorn unten auf das Fell
        lang = .40 * 1.15 * f
        unten = ziel - d * lang
        oben = fig.punkt('brust', fig.G['oarm.' + q][0]) + v3(g * .16, -.12, .42) * f
        c = unten * (1 - hoch) + oben * hoch
        s = norm(d * (1 - hoch) + v3(-g * .10, .30, .95) * hoch * 1.2)
        return fass_an(fig, h, q, c, s, (1, .35, -.25)).faust(q)
    stand = Haltung().rumpf(-3).kopf(6).bein('L', vor=16, knie=16, seit=12, ein=-10).bein('R', vor=-8, knie=16, seit=13, ein=-22)
    ruhe = schlage(schlage(Haltung(stand), 'R', .22), 'L', .10)

    def murmeln(t):
        """Leiser Wirbel im Stand."""
        k = A.stehen(stand, 2., 1.5)(t)
        s = np.sin(TAU * t)
        return schlage(schlage(k, 'R', .14 + .14 * s), 'L', .14 - .14 * s)
    schritt = A.gehen(stand, 38, 58, vorlage=2, dreh=9, wiegen=7, beuge=16, wind=.09)

    def marsch(t):
        """Zu jedem Auftritt ein Schlag: links, rechts."""
        k = schritt(t)
        takt = lambda p: np.clip(.5 + .62 * np.cos(TAU * (t - p)), 0, 1) ** 1.4 * .72
        return schlage(schlage(k, 'R', takt(.75)), 'L', takt(.25))
    # Doppelschlag: beide Knochen hoch über den Kopf, der ganze Leib wirft sich hinein
    aus = Haltung(stand).rumpf(-20).kopf(12).bein('L', vor=24, knie=18, seit=13).bein('R', vor=-18, knie=30, seit=15, ein=-24)
    for q, g in (('R', -1), ('L', 1)):
        aus.greif(q, (.16, -.02, .92), (-.05, .55, .85), pol=(1, .4, .1)).faust(q)
    drauf = Haltung(stand).rumpf(26).kopf(-14).bein('L', vor=36, knie=48, seit=13).bein('R', vor=-20, knie=34, seit=15, ein=-24)
    drauf = schlage(schlage(drauf, 'R', 0., .10, -.06), 'L', 0., .10, -.06)
    prall = Haltung(stand).rumpf(12).kopf(-4).bein('L', vor=30, knie=36, seit=13).bein('R', vor=-16, knie=28, seit=15, ein=-24)
    prall = schlage(schlage(prall, 'R', .30, .14), 'L', .30, .14)
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.34, drauf), (.50, drauf), (.74, prall), (1, ruhe))
    tod = liegt(fig, ruhe, 'hinten', ((.95, .15, -.10), (.4, .9, 0)), ((.90, -.25, -.10), (.7, -.8, 0)))
    anims = satz(ruhe, marsch, schlag, tod, (4, 8, 4, 6, 6))
    anims['idle'] = (4, murmeln)
    return Einheit(fig, 2.4, anims, schritt=.70)
