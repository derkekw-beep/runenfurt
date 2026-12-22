"""Vampirin: bleiche Adelige in schwarzem Samt, hochgeschlossen, mit steil aufragendem Kragen und bodenlangem Mantel. Ficht mit einem schweren Rapier;
drei Fledermäuse umkreisen sie."""
from kit import *
from figuren.teile_e import *


def rapier(eis, griff_):
    """Langer Stoßdegen mit Glocke und geschwungenen Bügeln."""
    klinge_ = klinge(1.02, .052, .024, .10, 16, verjuengung=.55).verschoben(0, 0, .06)
    glocke = drehteil([(.018, .070), (.050, .062), (.066, .044), (.070, .030)], 24, deckel=False).verdickt(.004)
    buegel = LEER
    for a in (0, 90):
        buegel = buegel + rohr([(.066, 0, .032), (.074, 0, -.010), (.050, 0, -.060), (.012, 0, -.098)], [.0055, .0060, .0055, .0050], 6, 14).gedreht('z', a)
    parier = rohr([(-.125, 0, .050), (-.06, 0, .040), (0, 0, .040), (.06, 0, .040), (.125, 0, .030)], [.010, .007, .008, .007, .010], 8, 16)
    knauf = kugel((.020, .020, .024), 12, 8, (0, 0, -.115))
    heft = zylinder((0, 0, -.10), (0, 0, .045), .0125, .0135, 10) + R.wickel(-.09, .03, .0135, 10)
    return [('klinge', klinge_, eis), ('glocke', glocke + buegel + parier + knauf, griff_), ('heft', heft, S.leder('#1d1412'))]


def bau():
    zuege = Gesicht().wangen(.85, .95).braue(.2, .75).nase(.12, -.25, .15).kinn(.15, -.35, .15).mund(.05, -.3, 1.5)
    fig = Mensch('frau', hoehe=1.80, haut=S.haut('#c9bfb6', '#a08a90', '#6d6068', .22, .30, falten=.05, adern=.35), formen=zuege, masse={'kopf': (1.12, 1.10), 'hals': (1.10, .92), 'hand': (1.35, 1.12), 'oarm': (1., .95), 'uarm': (1., .95), 'brust': (1., .98), 'bauch': (1.03, .90), 'fuss': 1.05})
    f = fig.h / 1.8
    bemalen(fig, [((.36, -.90, -.12), (.32, .5, .22), '#3a2630', .85), ((.70, -.55, -.62), (.26, .5, .34), '#6a5560', .55), ((0, -1., -.74), (.24, .4, .065), '#3c0c10', .95), ((.24, -.95, -.80), (.06, .4, .07), '#2a0a10', .7)])
    fig.teil('augen', fig.augen, S.auge('#c02a18', '#c0b0a8', 1.8))
    samt = S.tuch('#1f1a20', '#0b090c', dreck=.3, faden=900.)
    wein = S.tuch('#3a1218', '#16060a', dreck=.4, faden=900.)
    silber = S.eisen(farbe='#a8a49c', dunkel='#5a554e', rost=.15, rauh=.32)
    # hochgeschlossenes Mieder mit langen Ärmeln, Silberknöpfe
    hemd(fig, samt, .013, 1.95, .50, .075)
    v = fig.koerper.v
    hals = fig.G['hals'][0]
    mieder = (fig.g('brust', 'bauch', 'huefte') > .55) & (v[:, 2] > fig.z(.575)) & (v[:, 2] < fig.z(.775))
    fig.teil('mieder', fig.huelle(mieder, .024, .010, 9), S.leder('#241a1c', '#0e0a0c', '#5a4a48'), fein=1)
    vorn = v[mieder & (np.abs(v[:, 0]) < .012 * f) & (v[:, 1] < 0)]
    knoepfe = LEER
    for z in np.linspace(.590, .765, 8):
        nah = vorn[np.argmin(np.abs(vorn[:, 2] - fig.z(z)))]
        knoepfe = knoepfe + kugel((.0095, .006, .0095), 8, 6, nah + (0, -.030 * f, 0))
    fig.starr('knoepfe', knoepfe, {'bauch': .5, 'brust': .5}, silber)
    fig.starr('brosche', kugel((.024, .010, .030), 14, 9, hals + v3(0, -.088, .012) * f) + ring(.029, .005, 24, 6).skaliert(.85, 1.08, 1).gedreht('x', 90).verschoben(*(hals + v3(0, -.086, .012) * f)), 'brust', silber)
    hose(fig, samt, .012, 1.9)
    stiefel(fig, S.leder('#1a1415'), .5, .012)
    # Reifrock: schwarz, darüber zwei Bahnen in Teamfarbe
    fig.teil('rock', fig.rock(.615, .008, weite=.215, falten=11, tiefe=.032, ab=.020, nv=24, nu=100, saat=3, beine=.95), samt, schwung=wehen(.03))
    tuch = S.tuch(team='haupt', faden=900., dreck=.4)
    fig.teil('bahn', fig.rock(.615, .03, weite=.215, falten=11, tiefe=.032, ab=.034, bogen=(-42, 42), nu=44, nv=24, saat=3, beine=.95), tuch, schwung=wehen(.035))
    fig.teil('gurt', fig.guertel(.612, .036, .010, ab=.040), silber)
    # Mantel: fällt von den Schultern, umschließt Rücken und Seiten, vorn offen
    n, m_ = 72, 26
    P = np.zeros((n, m_, 3))
    bogen = np.radians(np.linspace(42, 318, n))
    rg = np.random.default_rng(6)
    for j, t in enumerate(np.linspace(0, 1, m_)):
        breit = .150 + .150 * glattstufe(0, .16, t) + .215 * t ** 1.3
        tief = .118 + .080 * glattstufe(0, .14, t) + .330 * t ** 1.3
        falte = .040 * glattstufe(.08, .8, t) * (np.sin(bogen * 10 + 1.5 * np.sin(bogen * 2)) * .65 + .35 * np.sin(bogen * 17 + 1))
        P[:, j] = np.stack([np.sin(bogen) * (breit + falte) * f, hals[1] + .012 * f - np.cos(bogen) * (tief + falte) * f, np.full(n, hals[2] + .028 * f - (hals[2] + .020 * f) * t) + (.012 + .030 * rg.uniform(0, 1, n) * t ** 6) * f], 1)
    mantel = gitter(P)
    mantel.f = [q[::-1] for q in mantel.f]
    t = np.tile(np.linspace(0, 1, m_), n)
    mantel.w = np.zeros((len(mantel.v), len(NAMEN)), np.float32)
    bein_ = glattstufe(.35, 1., t) * .75
    tiefer = glattstufe(.15, .60, t)
    links = glattstufe(-.12 * f, .12 * f, mantel.v[:, 0])
    mantel.w[:, IX['brust']] = (1 - bein_) * (1 - tiefer)
    mantel.w[:, IX['huefte']] = (1 - bein_) * tiefer
    mantel.w[:, IX['oschenkel.L']] = bein_ * links
    mantel.w[:, IX['oschenkel.R']] = bein_ * (1 - links)
    fig.teil('mantel', mantel.verdickt(.010 * f), S.tuch(team='dunkel', faden=900., dreck=.4), schwung=wehen(.045))
    # Kragen: steift hinter dem Kopf auf, innen in Teamfarbe
    nu, nv = 44, 12
    K = np.zeros((nu, nv, 3))
    for i, a in enumerate(np.radians(np.linspace(58, 302, nu))):
        hinten = max(0, -np.cos(a))
        for j, s in enumerate(np.linspace(0, 1, nv)):
            r = .085 + .135 * s ** 1.4 + .030 * s * abs(np.sin(a))
            hoch = (.200 + .135 * hinten ** .6 + .05 * abs(np.sin(a * 2)) * s) * s
            K[i, j] = hals + v3(np.sin(a) * r * 1.12, .015 - np.cos(a) * r, -.030 + hoch) * f
    kragen = gitter(K)
    fig.starr('kragen_innen', kragen.verdickt(.007 * f), 'brust', tuch)
    kragen_a = kragen.aufgeblasen(-.010 * f)
    kragen_a.f = [q[::-1] for q in kragen_a.f]
    fig.starr('kragen_aussen', kragen_a.verdickt(.004 * f), 'brust', samt)
    fig.starr('kragendraht', rohr(np.vstack([K[0], K[1:-1, -1], K[-1][::-1]]), .0065 * f, 6), 'brust', silber)
    # Haar: streng zurückgenommen, hoher Knoten, eine lose Strähne; Spitzenreif
    haar = S.haar('#1a1112', '#4a2a26')
    m, h = kopfmass(fig)
    w = (fig.g('kopf') > .5)
    y, z = (v[:, 1] - m[1]) / h[1], (v[:, 2] - m[2]) / h[2]
    x = np.abs(v[:, 0]) / h[0]
    ansatz = w & ((z > .50 - .12 * x) | (y > .02) & (z > -.55)) & ~((x > .82) & (z < .02) & (y < .35))
    kappe = fig.huelle(ansatz, .014, .010, 3)
    fig.teil('haar', kappe, haar, fein=1)
    pelz(fig, kappe, haar, .080, .0030, 1300, (0, 1., .35), .03, .04, 3, 'haarlinien', anliegend=True)
    knoten = LEER
    for i in range(5):
        a = np.linspace(0, TAU * 1.5, 40)
        r = .040 - .004 * i
        knoten = knoten + rohr(np.stack([np.cos(a + i) * r, np.sin(a + i) * r, np.linspace(-.02, .04, 40) + .012 * np.sin(a * 2 + i)], 1), .016, 7)
    fig.starr('knoten', knoten.skaliert(1.15 * f).gedreht('x', -38).verschoben(*(m + h * (0, .82, .72))), 'kopf', haar)
    fig.starr('nadeln', sum((zylinder(m + h * (g * .75, 1.25, 1.35), m + h * (-g * .30, .55, .35), .0030, .0022, 6) + kugel(.0085, 8, 6, m + h * (g * .75, 1.25, 1.35)) for g in (1, -1)), LEER), 'kopf', silber)
    fig.starr('straehne', R.straehnen(np.tile(m + h * (.78, -.45, .32), (26, 1)) + rg.normal(size=(26, 3)) * .004, np.tile([.25, -.35, -.8], (26, 1)), .26 * f, .0038, 9, 3, .10, .9, 4), 'kopf', haar)
    # Klauen über den Fingern, Rapier
    handschuh(fig, S.leder('#171112', '#080606', '#4a3a38'), .55, .007)
    vorher = len(fig.teile)
    gib(fig, 'R', rapier(S.eisen(rost=.12, rauh=.28), silber), 1.18)
    fallenlassen(fig, fig.teile[vorher:], 'R', (-.6, -.8), (-.15, 0))
    fledermaeuse(fig, S.fell('#1b1518', '#3c3034', '#080608'), 'brust', 3, .62 * f, .30 * f, .34 * f, saat=2)

    ruhe = Haltung().rumpf(-5, dreh=18).kopf(2, dreh=-18).bein('L', vor=6, knie=6, seit=4, ein=-8).bein('R', vor=-8, knie=6, seit=6, ein=-26)
    ruhe.greif('R', (.34, -.34, -.66), (.30, -.62, -.72), pol=(.6, .6, -.6)).greif('L', (-.18, -.38, -.56), (-.8, -.2, .5), pol=(.6, .2, -.9)).faust('R').faust('L', .45, .4)

    def schreiten(t):
        """Aufrecht, gemessen, der Mantel bauscht sich hinter ihr."""
        return A.gehen(ruhe, 20, 18, vorlage=2, dreh=10, wiegen=4, rahmen=.04, beuge=5, wind=.12)(t)

    # hohe Hut am Ohr, dann tiefer Ausfallschritt mit gestrecktem Stoß
    hut = Haltung(ruhe).rumpf(-6, dreh=-44).kopf(4, dreh=42).bein('L', vor=16, knie=26, seit=6, ein=4).bein('R', vor=-16, knie=34, seit=9, ein=-50)
    hut.greif('R', (.30, .10, .30), (.42, -.90, .06), pol=(.8, .9, .5)).greif('L', (.18, -.72, .02), (-.3, -.2, 1), pol=(.8, .4, -.8)).faust('L', .15, .1)
    hut.extra.update(wind=-.03, schwarm=.75)
    stoss = Haltung(ruhe).rumpf(24, dreh=34).kopf(-16, dreh=-28).bein('L', vor=62, knie=62, seit=5).bein('R', vor=-46, knie=6, seit=8, ein=-40)
    stoss.greif('R', (-.16, -.98, .10), (.0, -1, .02), pol=(.9, .2, -.4)).greif('L', (.50, .62, .10), (.4, .5, .7), pol=(.6, .6, -.6)).faust('L', .1, .05)
    stoss.extra.update(wind=.16, stoss=.55, schwarm=.8)
    nur_sichtbar(fig)
    bodenhaftung(fig)
    return Einheit(fig, 2.25, satz(ruhe, schreiten, (A.folge((0, ruhe), (1, hut)), A.folge((0, hut), (.36, stoss), (.55, stoss), (1, misch(stoss, ruhe, .7)))), A.fallen(ruhe, 'hinten')), schritt=.45)
