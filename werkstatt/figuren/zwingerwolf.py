"""Werwolf: aufrecht geduckt, Wolfskopf mit Mähne, überlange Arme mit Krallen, zerrissene Kleider in Teamfarbe, gesprengtes Halseisen."""
from kit import *
from figuren.teile_b import *


def zerrissen(fig, name, maske, stoff, ab, saat, grenze, weit=7.):
    """Kleiderrest: Hülle aus dem Körper, deren Rand und Fläche ein Rauschen zerfrisst."""
    v = fig.koerper.v
    loch = fraktal(v, weit, 3, saat)
    return fig.teil(name, fig.huelle(maske & (loch > grenze), ab, .007, 3), stoff)


def bau():
    fell = S.fell('#3b332b', '#75685a', '#16110d', 1.5)
    fig = Mensch('mann', hoehe=1.86, haut=fell, masse={'kopf': 1., 'hals': (.75, 1.5), 'hand': (1.62, 1.5), 'oarm': (1.14, 1.32), 'uarm': (1.26, 1.30), 'brust': (1.04, 1.42, 1.34), 'schluessel': (1.32, 1.30),
                 'bauch': (1.02, .98, 1.0), 'huefte': (1., 1.0), 'oschenkel': (.86, 1.28), 'uschenkel': (.92, 1.05), 'fuss': (1.75, 1.10, 1.15), 'zeh': (1.45, 1.55, 1.2)})
    kopflos(fig, fell)
    # Kopf: Kiefergelenk des Wolfs auf dem des Menschen
    M = np.stack([v3(1, 0, 0), norm(v3(0, -1, -.16)), norm(np.cross(v3(1, 0, 0), norm(v3(0, -1, -.16))) * (-1))], 1)
    if M[2, 2] < 0:
        M[:, 2] *= -1
    mass = 1.12
    ort = fig.G['kiefer'][0] + v3(0, .015, .035) - mass * M @ v3(0, .09, -.045)
    schaedel = wolfskopf(fig, M, ort, mass, fell, auge=('#d09a20', '#6a4a20', 2.))
    schaedel.w = fig.w_starr(len(schaedel.v), 'kopf')
    wulst = halswulst(fig, ort + M @ v3(0, .06, -.02), .150, .115, fell)
    krallen(fig, S.fels('#1a1613', '#0a0807', skala=4.), .10, .055, .013)
    # Fell: Mähne vom Scheitel bis zwischen die Schultern, Arme, Rücken, Läufe
    dunkel, hell = S.haar('#1c1714', '#574c40'), S.haar('#453b31', '#8f8069')
    k, h = fig.koerper, fig.h
    hinten = lambda v: 1. * (v[:, 1] > -.03)
    leib = lambda *a: fig.g(*a)
    fig.teil('maehne', zotteln(wulst, .25, .016, 360, (0, 1, -.55), None, 1, .25, .85, 4), hell, kante=0)
    ohne_gesicht = lambda v: 1. * (((v - ort) @ M)[:, 1] < .15 * mass)
    fig.teil('backenfell', zotteln(schaedel, .13, .012, 200, (0, 1, -.35), ohne_gesicht, 2, .25, .45, 3), hell, kante=0)
    schultern = leib('brust', 'schluessel.L', 'schluessel.R', 'hals') * (.25 + 1.5 * (k.v[:, 2] > .80 * h)) * (.15 + hinten(k.v))
    fig.teil('schulterfell', zotteln(k, lambda v: .10 + .14 * glattstufe(.76 * h, .86 * h, v[:, 2]), .014, 800, (0, .55, -1), lambda v: schultern, 3, .25, .38, 3), dunkel, kante=0)
    arme = leib('uarm.L', 'uarm.R') * 1.3 + leib('oarm.L', 'oarm.R') * .8 + leib('hand.L', 'hand.R') * .35
    zur_hand = lambda v: np.stack([np.sign(v[:, 0]) * .45, 0 * v[:, 0] + .45, 0 * v[:, 0] - .9], 1)
    fig.teil('armfell', zotteln(k, .105, .011, 720, zur_hand, lambda v: arme * (.3 + hinten(v)), 4, .25, .28, 3), dunkel, kante=0)
    laeufe = leib('uschenkel.L', 'uschenkel.R') * 1.2 + leib('fuss.L', 'fuss.R') * .7 + leib('huefte', 'bauch') * .35 * hinten(k.v)
    fig.teil('beinfell', zotteln(k, lambda v: np.minimum(.085, .9 * v[:, 2]), .011, 560, (0, .6, -1), lambda v: laeufe, 5, .25, .28, 3), dunkel, kante=0)
    # Rute
    G = fig.G['huefte'][0]
    rute = rohr([G + v3(0, .10, .02), G + v3(0, .24, -.06), G + v3(0, .34, -.26), G + v3(0, .36, -.46)], [.040, .044, .032, .006], 10, 14)
    rute.w = fig.w_starr(len(rute.v), 'huefte')
    fig.teil('rute', rute, fell, schwung=wehen(.05, richtung=(.6, .6, 0)))
    fig.teil('rutenfell', zotteln(rute, .17, .014, 420, (0, .30, -1), None, 6, .2, .32, 3), hell, kante=0, schwung=wehen(.05, richtung=(.6, .6, 0)))
    # Kleiderreste, Strick, Halseisen mit gerissener Kette
    tuch = S.tuch(team='haupt')
    v = k.v
    hose_ = (fig.g('huefte') > .5) & (v[:, 2] < fig.z(.61))
    for q, bis in (('L', 1.24), ('R', .88)):
        l = fig.laengs('oschenkel.' + q)
        l = np.where(fig.g('uschenkel.' + q) > .5, 1 + fig.laengs('uschenkel.' + q), l) + .42 * fraktal(v, 15., 3, 3)
        hose_ |= ((fig.g('oschenkel.' + q) > .3) | (fig.g('uschenkel.' + q) > .4)) & (l < bis)
    beinkleid = zerrissen(fig, 'hose', hose_, tuch, .024, 11, -.38)   # weiter Stoff mit Querfalten
    beinkleid.netz.v += beinkleid.netz.normalen() * (.016 * fraktal(beinkleid.netz.v * (1, 1, 2.4), 8., 3, 9))[:, None]
    for i, (x, y, w_) in enumerate(((.17, -.02, 78), (-.17, .02, -84), (.09, .13, 160), (-.10, .13, 200))):
        R.fetzen(fig, 'huefte', tuch, (x, y, .575 * fig.h), .17, .34, 4, 20 + i, w_)
    for g, k_, oben in ((1, 'oschenkel.L', .06), (-1, 'oschenkel.R', .24)):   # ausgefranste Hosenbeine
        a, b = fig.G[k_]
        p = b + (a - b) * oben
        for i, w_ in enumerate((0, 85, 190)):
            aus = v3(np.sin(np.radians(w_)) * g, -np.cos(np.radians(w_)), 0) * .094
            R.fetzen(fig, k_, tuch, tuple(p + aus), .11, .17, 3, 30 + i, g * w_)
    hemd_ = (fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R', 'oarm.L') > .5) & (v[:, 2] > fig.z(.60)) & (v[:, 2] < fig.G['hals'][0][2] - .01 * h) & ((fig.g('oarm.L') < .5) | (fig.laengs('oarm.L') < .55 + .2 * fraktal(v, 14., 3, 8)))
    zerrissen(fig, 'hemd', hemd_ & ((v[:, 0] > -.05 + .10 * fraktal(v, 9., 3, 6)) | (v[:, 2] < fig.z(.70))), tuch, .024, 17, -.20, 6.)
    fig.teil('strick', strick(beinkleid.netz, .580 * h), S.leder('#5a4630'))
    eisen = S.eisen(rost=1.)
    hm = fig.G['hals'][0] + v3(0, .0, .030)
    ringe = ring(.146, .017, 30, 8, 2.2).gedreht('x', 18).verschoben(*hm) + kasten(.05, .04, .07, .01).verschoben(*(hm + (0, -.155, -.050)))
    kette = sum((ring(.026, .0075, 10, 5).skaliert(.75, 1.25, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(*(hm + (0, -.180 - .004 * i, -.095 - .046 * i))) for i in range(6)), LEER)
    fig.starr('halseisen', ringe + kette, {'hals': .5, 'brust': .5}, eisen)
    for q, g in (('L', 1), ('R', -1)):
        a, b = fig.G['uarm.' + q]
        p = a + (b - a) * .84
        schelle = ring(.062, .015, 22, 8, 2.4).matrix(ausrichten((0, 0, 1), b - a), p)
        glieder = sum((ring(.022, .0065, 9, 5).skaliert(.75, 1.25, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(*(p + (g * .055, .035, -.05 - .038 * i))) for i in range(4 if g > 0 else 2)), LEER)
        fig.starr('schelle' + q, schelle + glieder, 'uarm.' + q, eisen)
    fig.h = 1.60   # geduckt: so hoch steht er im Spiel
    # Haltungen
    ruhe = Haltung().rumpf(40, dreh=8).kopf(-40, dreh=-6).bein('L', vor=46, knie=66, seit=14, ein=-8).bein('R', vor=20, knie=62, seit=14, ein=-10)
    ruhe.arm('L', vor=28, seit=30, beuge=46, ein=10, hand=(18, 0, 0)).arm('R', vor=14, seit=30, beuge=50, ein=10, hand=(18, 0, 0)).faust('L', .30, .2).faust('R', .30, .2).dreh('kiefer', 'x', 10)
    ruhe.dreh('huefte', 'x', 6)

    def lauert(t):
        s = np.sin(TAU * t)
        k = A.stehen(ruhe, 3.)(t).dreh('kiefer', 'x', 6 * s).dreh('kopf', 'z', 8 * np.sin(TAU * t + 1.))
        return k.dreh('uarm.L', 'x', -5 * s).dreh('uarm.R', 'x', 5 * s)

    heult = Haltung(ruhe).rumpf(2, dreh=-34).kopf(-12, dreh=26).setz('kiefer').dreh('kiefer', 'x', 34).bein('L', vor=34, knie=44, seit=14).bein('R', vor=-8, knie=48, seit=16)
    heult.arm('R', vor=60, seit=100, beuge=70, hand=(-20, 0, 0)).arm('L', vor=50, seit=44, beuge=60, hand=(10, 0, 0)).faust('R', .22, .1)
    prankt = Haltung(ruhe).rumpf(56, dreh=36).kopf(-50, dreh=-26).setz('kiefer').dreh('kiefer', 'x', 28).bein('L', vor=74, knie=70, seit=12).bein('R', vor=-24, knie=30, seit=12).wurzel(0, -.42, 0)
    prankt.greif('R', (-.12, -.96, -.02), (-.75, -.35, .5), 'welt', (1, .1, .5)).arm('L', vor=10, seit=66, beuge=74, hand=(-20, 0, 0)).faust('R', .35, .2).faust('L', .2, .1)
    zweite = Haltung(prankt).frei('R').rumpf(58, dreh=-30).kopf(-52, dreh=22).setz('kiefer').dreh('kiefer', 'x', 8)
    zweite.arm('R', vor=20, seit=26, ein=36, beuge=60, hand=(30, 0, 0)).greif('L', (-.12, -.96, -.10), (-.75, -.35, .5), 'welt', (1, .1, .5)).faust('L', .35, .2)
    gang_ = A.gehen(ruhe, 46, 74, arme=30, vorlage=8, dreh=12, wiegen=5, seit=9, beuge=40, wind=.07)

    def hetze(t):
        """Ansturm auf allen vieren: Hinterläufe stoßen gemeinsam ab, die Pranken greifen weit voraus."""
        f = TAU * t
        k = Haltung(ruhe).setz('huefte').dreh('huefte', 'x', 58 + 15 * np.sin(f)).rumpf(16 - 24 * np.sin(f + .35)).kopf(-62 - 6 * np.sin(f), dreh=0).setz('kiefer').dreh('kiefer', 'x', 20)
        for q, p in (('L', 0.), ('R', .09)):
            a, b, _ = beinlauf(t - p - .02, .32, 62, 44)
            k.bein(q, vor=66 + a, seit=9, knie=26 + 74 * b + max(0, a) * .55)
            a, b, _ = beinlauf(t - p - .50, .30, 62, 40)
            w = np.radians(a)
            l = 1.02 - .42 * b
            k.greif(q, (.10, -np.sin(w) * l, -np.cos(w) * l), (.1, -1, .25 + .5 * b), 'welt', (.4, 1, .2)).faust(q, .15, .1)
        return k

    def boden_alle_viere(fn, hub, n=20):
        """Leibhöhe aus Zehen und Pranken, über den Kreis geglättet."""
        H = []
        for i in range(n):
            k = zehenstand(fn)(i / n)
            k.boden = False
            fig.stell(k)
            tief = [fig.ende(b + q)[2] - fig.G[b + q][1][2] for b in ('zeh.', 'fuss.') for q in 'LR'] + [fig.ende('fingA.' + q)[2] - .02 for q in 'LR']
            H.append(-min(tief))
        F = np.fft.rfft(H)
        F[3:] = 0
        H = np.fft.irfft(F, n)

        def g(t):
            k = fn(t)
            k.boden = False
            z = np.interp((t % 1) * n, np.arange(n + 1), np.r_[H, H[:1]]) + hub * max(0, np.sin(TAU * (t - .80)))
            k.ort = np.array([0, 0, z * 1.8 / fig.h])
            k.extra['wind'] = .16
            return k
        return g
    F = A.folge
    knickt = Haltung(ruhe).rumpf(56, neig=-10, dreh=10).kopf(-20, dreh=20).bein('L', vor=60, knie=108, seit=16).bein('R', vor=34, knie=100, seit=16)
    liegt = Haltung(ruhe).setz('huefte').dreh('huefte', 'x', 14).dreh('huefte', 'y', 82).rumpf(30, dreh=16).kopf(-6, neig=-14, dreh=10).setz('kiefer').dreh('kiefer', 'x', 24)
    liegt.bein('L', vor=38, knie=52, seit=2).bein('R', vor=62, knie=74, seit=-6).arm('L', vor=88, seit=10, beuge=34).arm('R', vor=66, seit=-34, beuge=30).faust('L', .4, .3).faust('R', .4, .3)
    tod = umfallen(fig, (0, ruhe), (.36, knickt), (.85, liegt), (1, liegt))
    anims = satz(ruhe, zehenstand(gang_), (zehenstand(F((0, ruhe), (1, heult))), zehenstand(F((0, heult), (.32, prankt), (.42, prankt), (.70, zweite), (1, misch(zweite, ruhe, .8))))), tod, lauf=zehenstand(boden_alle_viere(hetze, .10)))
    anims['idle'] = (4, zehenstand(lauert))
    return Einheit(fig, 2.0, anims, schritt=.95)

