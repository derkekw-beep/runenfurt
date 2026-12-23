"""Schwertmeister: hagerer Fechter unter breitkrempigem Hut, Schuppenpanzer über dem Waffenrock, der Umhang weht ihm von der linken Schulter; führt das Langschwert beidhändig im Stich."""
from figuren.teile_i import *
from figuren.teile_a import kuerass, halsberge, stulpen


def langschwert():
    """Gepflegtes Langschwert: schmale Klinge mit Hohlkehle, gerade Parierstange mit Ring, Scheibenknauf."""
    eisen, zier = S.eisen('#c2c6ca', '#74787e', rost=.10, rauh=.28), S.eisen('#4a4642', '#1d1b19', rost=.3)
    kl = klinge(1.06, .066, .016, .16, 20, verjuengung=.55, hohl=.5).verschoben(0, 0, .125)
    parier = rohr([(-.145, 0, .118), (-.07, 0, .108), (0, 0, .104), (.07, 0, .108), (.145, 0, .118)], [.013, .009, .014, .009, .013], 8, 18) + ring(.034, .0065, 18, 6).gedreht('x', 90).verschoben(0, -.020, .108)
    griff = rohr([(0, 0, -.20), (0, 0, -.06), (0, 0, .10)], [.012, .0165, .0145], 10, 12) + R.wickel(-.185, .085, .0150, 17)
    knauf = drehteil([(0, -.014), (.030, -.014), (.036, 0), (.030, .014), (0, .014)], 18).gedreht('x', 90).verschoben(0, 0, -.232)
    return [('klinge', kl, eisen), ('parier', parier + knauf, zier), ('griff', griff, S.leder('#2a1a11'))]


def schlapphut(fig, st, band_):
    """Breitkrempiger Filzhut, vom Regen verzogen, die linke Krempe hochgeschlagen, daran eine zerzauste Rabenfeder."""
    m, h = kopfmass(fig)
    n = drehteil([(2.25, .30), (2.22, .335), (1.75, .36), (1.22, .38), (1.09, .46), (1.05, .80), (.98, 1.20), (.82, 1.40), (.45, 1.44), (.02, 1.37)], 56, deckel=False).verdickt(.05)
    v = n.v.copy()
    r, a = np.hypot(v[:, 0], v[:, 1]), np.arctan2(v[:, 0], -v[:, 1])                     # a: 0 vorn, 90 links
    k = glattstufe(1.15, 2.2, r)
    links = np.exp(-((np.angle(np.exp(1j * (a - np.radians(104))))) / .62) ** 2)
    v[:, 2] += k * (.10 * np.sin(2 * a + .4) + .06 * np.sin(3 * a + 2) - .16 * np.cos(a) - .10) + links * k ** 1.3 * 1.05
    v[:, :2] *= (1 - links * k * .36)[:, None]
    n.v = v + n.normalen() * (.05 * fraktal(v, 2.2, 3, 4))[:, None]
    k_ = h * (1.10, 1.06, .92)
    sitz = lambda z: z.skaliert(*k_).gedreht('x', -7).verschoben(*(m + (0, .012, .040 * fig.h / 1.8)))
    fig.starr('hut', sitz(n), 'kopf', st, fein=0)
    fig.starr('hutband', sitz(drehteil([(1.10, .46), (1.115, .50), (1.10, .72), (1.06, .74)], 40, deckel=False).verdickt(-.05)), 'kopf', band_)
    fahne = umriss([(-.05, .0), (.09, .15), (.15, .45), (.13, .85), (.06, 1.20), (-.02, 1.35), (-.09, 1.15), (-.11, .80), (-.10, .40)], .012, .004, lambda x, z: .45 * z * z * .55 + 1.2 * x * x)
    kiel = rohr([(0, 0, -.12), (0, .02, .4), (0, .24, 1.0), (0, .42, 1.32)], [.016, .013, .010, .004], 5, 12)
    f_ = (fahne + kiel).gedreht('z', 78).matrix(ausrichten((0, 0, 1), (.30, .78, .52)), (1.02, -.28, .58))
    fig.starr('feder', sitz(f_), 'kopf', S.tuch('#1d1b20', '#0c0b0e'))


def bau():
    zuege = hagergesicht().nase(.10, 0, .10).kinn(.20, .15, .15).alt(.25)
    fig = Mensch('mann', hoehe=1.84, haut=S.haut('#b28c72', '#96604d', '#553a2d', .45, .55, falten=.5), formen=zuege, masse={
        'kopf': 1.08, 'hals': (.92, 1.12), 'schluessel': (1.12, 1.10), 'oarm': (1., 1.12), 'uarm': (1., 1.14), 'hand': 1.28,
        'brust': (1., 1.08, 1.08), 'bauch': (1., .98, 1.0), 'oschenkel': (.98, 1.06), 'uschenkel': (.98, 1.08), 'fuss': 1.16})
    f = fig.h / 1.8
    team, leder, eisen = S.tuch(team='haupt'), S.leder('#33241a', '#150d08', '#77583a'), S.eisen('#8d9196', '#45484c', rost=.3)
    fig.teil('augen', fig.augen, S.auge('#7f929c', '#cbbfa9'))
    # Langes, grau gesträhntes Haar, Knebelbart
    haar = S.haar('#3b332c', '#8f8678')
    maehne(fig, haar, .20, 240, .0062, 74, .55, .25, .05, 7)
    haare(fig, haar, .075, .0040, 170, 'unten', 'schnauz', krause=.15)
    x, y, z = kopfraum(fig)
    kinn = (np.abs(x) < .34) & (z < -.84) & (z > -1.2) & (y < -.45) & (fig.g('kopf', 'kiefer') > .5)
    fell(fig, haar, fig.koerper, .085, .0052, 150, (0, -.35, -1), kinn, 3, .12, .5, 'knebelbart')
    brauen(fig, haar, .12, .10, .0042, 120)
    schlapphut(fig, S.tuch('#2a2521', '#12100e', dreck=.5), team)
    # Kleidung: dunkler Waffenrock mit Schlitzen, Schuppen- und Lederwerk, Halsberge
    rock = S.tuch('#4a443c', '#201c18', boden=.22)
    hose(fig, S.tuch('#2f2a26', '#151210', boden=.2), .013, 1.9)
    hemd(fig, S.tuch('#5c5446', '#2a251e'), .012, 1.75, .55, .012)
    for a, b in ((-84, -7), (7, 84), (96, 264)):
        fig.teil(f'rock{a}', fig.rock(.60, .225, weite=.15, falten=8, tiefe=.024, ab=.026, bogen=(a, b), nu=26 if a < 90 else 44, nv=18, zipfel=.015), team if a == 7 else rock, schwung=faellt(fig, .05))
    kuerass(fig, leder, .030, .010, .10, 20, name='lederpanzer')
    rumpf_ = next(t for t in fig.teile if t.name == 'lederpanzer').netz
    niete = []
    for zz in np.linspace(.625, .775, 6):
        p, no = auf_rumpf(rumpf_, np.arange(-150, 180, 15) + 7.5 * (round(zz * 100) % 2), fig.z(zz))
        niete += [kugel(.0085 * f, 6, 4, q) for q in p]
    fig.teil('nieten', fig.mit_gewicht(summe(niete), 3, ['bauch', 'brust']), eisen)
    halsberge(fig, eisen, .092, .085, .145, .055)
    fig.teil('schaerpe', fig.guertel(.612, .085, .016, ab=.036), team)
    fig.teil('gurt', fig.guertel(.596, .042, .014, ab=.052), S.leder('#241811'))
    ende = zerfetzt(gitter(np.array([[(x_ + .012 * np.sin(t * 9), -.012 * np.sin(t * 6 + x_ * 30) - .02 * t, -.46 * t) for t in np.linspace(0, 1, 14)] for x_ in np.linspace(-.055, .055, 7)])).verdickt(.005), -.30, 2, .12)
    trage(fig, 'huefte', [('schaerpenende', ende, team, dict(schwung=wehen(.03)))], koerperpunkt(fig, 58, .612, .055), f, rot('z', 58))
    # Schwertarm frei, linker Arm in Eisen
    schulterplatte(fig, eisen, .108, 4, 'L')
    schienen(fig, eisen, ('uarm',), .020, .10, .92, 'L')
    schienen(fig, leder, ('uarm',), .016, .25, .95, 'R')
    handschuh(fig, S.leder('#2c1e15'), .12, .009)
    stulpen(fig, S.leder('#33241a'), .044, .082, .15)
    stiefel(fig, S.leder('#2b1d14', boden=.12), .82, .015, stulpe=.09)
    # Umhang: von der linken Schulter über den Rücken, im Wind
    u = fig.umhang(.825, .09, .40, .92, .20, 7, .038, .007, 5, .05, 54, 26)
    u.v[:, 0] += .055 * f
    u.v[:, 1] += .030 * f
    weht = wehen(.075, wellen=1.7)

    def flattern_(ruhe, v, h, phase):
        d = weht(ruhe, v, h, phase)
        t = np.clip((fig.z(.80) - ruhe[:, 2]) / fig.z(.70), 0, 1)
        d[:, 0] += .05 * f * t ** 1.5 * np.sin(TAU * phase - 2.4 * t + 1.)
        d[:, 2] += h.extra.get('wind', 0.) * .35 * t ** 2
        d[:, 2] += np.maximum(.015 - (v + d)[:, 2], 0)
        return d
    fig.teil('umhang', zerfetzt(u, fig.z(.30), 4, .10), team, schwung=flattern_)
    wulst = rohr([(-.16, .10, 1.44), (-.10, .135, 1.485), (.04, .12, 1.52), (.16, .06, 1.515), (.215, -.04, 1.475), (.16, -.12, 1.42), (.06, -.150, 1.385)], [.018, .030, .034, .036, .034, .028, .016], 10, 34).genarbt(.007, 16, 3)
    fig.starr('umhangwulst', wulst.skaliert(f).verschoben(.02 * f, .01 * f, 0), 'brust', team)
    trage(fig, 'brust', [('spange', kugel((.034, .016, .034), 14, 8) + ring(.036, .007, 18, 6).gedreht('x', 90), S.bronze())], v3(.055, -.165, 1.38) * f, f)
    haut_weg(fig, ~(fig.g('kopf', 'kiefer', 'hals') > .02))
    gib_fest(fig, 'R', langschwert(), 1.22)

    # Ruhe: gelassen aufrecht, die Spitze gesenkt, linke Hand am Gurt
    ruhe = Haltung().rumpf(3, dreh=-20).kopf(4, dreh=20).bein('L', vor=16, knie=10, seit=8, ein=-6).bein('R', vor=-14, knie=12, seit=9, ein=-34)
    ruhe.greif('R', (.38, -.42, -.60), (.18, -.66, -.62), pol=(1, .6, -.2)).arm('L', vor=2, seit=34, beuge=82, ein=34).faust('R').faust('L', .7, .5)
    ruhe.extra['wind'] = .20
    lauf = Haltung(ruhe).rumpf(6, dreh=-12).kopf(0, dreh=12).greif('R', (.44, .10, -.66), (.30, .80, -.34), pol=(1, .6, .1)).arm('L', vor=10, seit=16, beuge=36)
    gang = A.gehen(lauf, 36, 42, arme=20, vorlage=8, dreh=8, wiegen=1.5, beuge=12, rahmen=.05, wind=.30)
    # Ochs: Klinge waagerecht neben der Schläfe, dann der lange Ausfall
    ochs = Haltung(ruhe).dreh('huefte', 'z', -18).rumpf(-2, dreh=-30).kopf(4, dreh=44).bein('L', vor=30, knie=34, seit=9, ein=6).bein('R', vor=-16, knie=46, seit=13, ein=-30)
    ochs.greif('R', (.12, -.12, .36), (-.06, -1, -.02), pol=(1, .5, .5)).mitgreifen('L', -.20, (1, -.1, -.6)).faust('L')
    ochs.extra['wind'] = .12
    stoss = Haltung(ruhe).dreh('huefte', 'z', 0).rumpf(34, dreh=26).kopf(-26, dreh=-20)
    aufsetzen(fig, stoss.bein('L', vor=62, knie=64, seit=8), 'R', -46, 10, -18)
    stoss.greif('R', (-.12, -.82, .44), (-.13, -.86, .56), pol=(1, .3, -.2)).mitgreifen('L', -.20, (1, .3, -.6)).faust('L')
    stoss.extra['wind'] = .46
    dreh_ = Haltung(stoss).rumpf(24, dreh=34).greif('R', (-.42, -.74, .20), (-.78, -.55, .26), pol=(1, .3, -.2)).mitgreifen('L', -.20, (1, .3, -.6))
    stich = A.folge((0, ruhe), (1, ochs)), A.folge((0, ochs), (.30, stoss), (.50, stoss), (.70, dreh_), (1, misch(dreh_, ruhe, .75)))
    tod = liegt(fig, ruhe, 'seite', ((.80, -.45, -.10), (.2, -1, 0)))
    return Einheit(fig, 2.6, satz(ruhe, gang, stich, tod, (4, 8, 4, 6, 6)), schritt=.60)
