"""Stollenmeister: alter Zwerg in genieteter Grubenrüstung, auf dem Rücken ein Dampfkessel mit Feuerloch und Rauchrohr, vor sich mit beiden Fäusten der mannslange Schneckenbohrer. Stampft vorwärts und bohrt sich ohne abzusetzen durch."""
from figuren.teile_i import *
from figuren.teile_a import kuerass, reifen, halsberge, stulpen, buckel


def schnecke(laenge=.62, r=.150, gaenge=3.6):
    """Bohrkopf, Spitze nach +z: Kegelkern mit umlaufender, schartiger Wendel und Meißelspitze."""
    s = np.linspace(0, 1, 110)
    kern = lambda t: r * (.62 * (1 - t) + .09)
    aussen = lambda t: r * (1 - t) ** .80 + .022
    w = s * gaenge * TAU
    rg = np.random.default_rng(4)
    scharte = 1 - .07 * (rg.uniform(0, 1, len(s)) > .82)
    band_ = lambda rad, dz: np.stack([np.cos(w) * rad, np.sin(w) * rad, s * laenge + dz], 1)
    dick = .020 * (1 - .5 * s)
    wendel = gitter(np.stack([band_(kern(s) * .8, -dick), band_(aussen(s) * scharte, -.10 * dick), band_(aussen(s) * scharte, .10 * dick), band_(kern(s) * .8, dick)], 1), zu_v=True)
    leib = drehteil([(kern(0), -.02)] + [(kern(t), t * laenge) for t in np.linspace(0, 1, 9)] + [(.004, laenge * 1.16)], 18)
    zaehne = summe(kasten(.040, .018, .050, .004).verschoben(aussen(0) * .98, 0, .0).gedreht('z', a) for a in range(0, 360, 60)).verschoben(0, 0, .012)
    return leib + wendel + zaehne


def bohrer(fig):
    """Die ganze Maschine folgt der rechten Faust; der Kopf dreht sich mit extra['dreh'] (Umdrehungen), der Schlauch reicht vom Kessel zum Zylinder."""
    f = fig.h / 1.8
    k = 1.30 * f
    eisen, blank, messing = S.schwarzstahl(rost=.7), S.eisen('#6c6963', '#2c2926', rost=.75, rauh=.45), S.bronze()
    z0 = .54
    huelse = drehteil([(.0, -.10), (.060, -.10), (.075, -.06), (.075, .06), (.098, .10), (.110, .16), (.110, .40), (.120, .44), (.120, .50), (.070, .53), (0, .53)], 24)
    griff_h = rohr([(0, .065, -.24), (0, .0, -.27), (0, -.085, -.22), (0, -.095, -.10)], .017, 8, 16) + rohr([(0, .062, -.24), (0, .062, -.06)], .017, 8, 8)
    griff_v = rohr([(-.10, .0, .27), (-.20, -.02, .27), (-.24, -.04, .27), (-.28, -.05, .27)], [.020, .017, .021, .024], 9, 14)
    baender = summe(ring(.113, .011, 28, 7, 1.7).verschoben(0, 0, q) for q in (.19, .30, .41)) + summe(kugel(.011, 6, 4, (np.cos(a) * .124, np.sin(a) * .124, .47)) for a in np.radians(np.arange(0, 360, 36)))
    kolben_ = summe(zylinder((g * .070, -.105, .12), (g * .070, -.105, .40), .026, None, 12, .004) + zylinder((g * .070, -.105, .40), (g * .070, -.105, .50), .013, None, 8) for g in (1, -1))
    ventil = zylinder((0, .10, .14), (0, .16, .14), .022, None, 10) + ring(.040, .008, 16, 6).gedreht('x', 90).verschoben(0, .165, .14)
    fest = [('bohrgehaeuse', huelse + griff_h, eisen), ('bohrgriff', griff_v, S.leder('#3a281a')), ('bohrbaender', baender + kolben_ + ventil, messing)]

    def lage(h):
        c, F = waffenlage(fig, 'R', h, achse=0)
        return c, F
    for name, netz, st in fest:
        lokal = (netz.v + (0, .02, .17)) * k                                  # Faust sitzt am hinteren Bügel

        def form(h, phase, lokal=lokal):
            c, F = lage(h)
            return c + lokal @ F.T
        beweglich(fig, name, netz, form, st)
    kopf_ = schnecke()

    def dreht(h, phase):
        c, F = lage(h)
        v = kopf_.v @ rot('z', 360 * h.extra.get('dreh', 0.)).T
        return c + ((v + (0, .02, .17 + z0)) * k) @ F.T
    beweglich(fig, 'bohrkopf', kopf_, dreht, blank)
    schlauch = lambda P: rohr(P, .026 * f, 9, 30)

    def leitung(h, phase):
        c, F = lage(h)
        a = fig.punkt('brust', v3(-.20, .30, .98) * f)
        b = c + ((np.array([0, .18, .31])) * k) @ F.T
        r = fig.R['brust']
        return kurve([a, a + r @ v3(-.16, .02, -.10) * f, (a + b) / 2 + r @ v3(-.20, .06, -.16) * f, b + (F @ v3(0, .12, -.10)) * f, b], 30)
    erst = schlauch(kurve([(0, 0, 0), (.1, 0, 0), (.2, .1, 0), (.3, .1, .1), (.3, .2, .2)], 30))
    beweglich(fig, 'dampfschlauch', erst, lambda h, p: rohr(leitung(h, p), .026 * f, 9).v, S.leder('#2f2118', '#120b07'))


def kessel(fig):
    """Dampfkessel in Rohrschellen auf dem Rückenpanzer: Feuerloch mit Rost, Überdruckrad, Rauchrohr über der linken Schulter."""
    f = fig.h / 1.8
    y = fig.koerper.v[fig.g('brust') > .6, 1].max() / f + .235
    eisen, messing, dunkel = S.eisen('#5c5650', '#2b2723', rost=.95), S.bronze(), S.schwarzstahl(rost=.8)
    leib = drehteil([(0, .76), (.10, .77), (.175, .81), (.205, .88), (.205, 1.40), (.180, 1.48), (.10, 1.535), (0, 1.55)], 30).genarbt(.006, 7, 2)
    bander = summe(ring(.208, .016, 36, 7, 1.9).verschoben(0, 0, q) for q in (.90, 1.13, 1.38))
    niete_ = summe(kugel(.012, 6, 4, (np.cos(a) * .216, np.sin(a) * .216, q)) for q in (.955, 1.325) for a in np.radians(np.arange(0, 360, 24)))
    tuer = kasten(.19, .035, .17, .012).verschoben(0, .200, .995) + summe(kasten(.020, .030, .125, .004).verschoben(.040 * i, .222, .995) for i in (-1.5, -.5, .5, 1.5))
    rohr_ = rohr([(.09, .02, 1.46), (.12, .02, 1.66), (.17, .03, 1.86), (.20, .05, 2.06)], [.062, .058, .056, .058], 14, 20) + ring(.062, .013, 20, 6, 1.6).verschoben(.128, .02, 1.70)
    hut = drehteil([(.095, 0), (.10, .010), (.050, .060), (0, .075)], 16, deckel=False).verdickt(.006).verschoben(0, 0, 2.115)
    hut = hut + summe(zylinder((np.cos(a) * .052, np.sin(a) * .052, 2.03), (np.cos(a) * .070, np.sin(a) * .070, 2.12), .007, None, 6) for a in (0, 2.1, 4.2))
    hut = hut.verschoben(.205, .055, 0)
    ventil = zylinder((0, 0, -.11), (0, 0, -.01), .024, None, 10) + ring(.062, .011, 20, 6) + kasten(.115, .014, .012, .003) + kasten(.014, .115, .012, .003)
    ventil = ventil.verschoben(-.07, .02, 1.61)
    stutzen = rohr([(-.19, 0, .98), (-.26, .0, .98), (-.27, -.02, .98)], .034, 9, 8)
    glut_ = kasten(.150, .02, .12, .004).verschoben(0, .207, .995)
    stuetze = kasten(.30, .10, .55, .02).verschoben(0, -.20, 1.12)
    for name, n, st in (('kessel', leib + tuer, eisen), ('kesselbaender', bander + niete_, dunkel), ('rauchrohr', rohr_ + hut, dunkel), ('ventil', ventil + stutzen, messing),
                        ('feuerloch', glut_, S.glut('#c8501c', '#ffb050', 2.6)), ('kesselstuetze', stuetze, dunkel)):
        fig.starr(name, n.verschoben(0, y, 0).skaliert(f), {'brust': .85, 'bauch': .15}, st)


def grubenhelm(fig, st, zier):
    """Schwerer Helm mit Nackenschirm und Wangenklappen, Nasensteg, aufgesetzter Kamm gegen Steinschlag."""
    m, h = kopfmass(fig)
    schale = drehteil([(1.14, -.16), (1.16, .02), (1.13, .34), (.98, .72), (.66, 1.02), (.26, 1.15), (0, 1.17)], 34, deckel=False).verdickt(.07)
    v = schale.v
    v[:, 1] += np.where(v[:, 1] > 0, .10 * glattstufe(.4, -.2, v[:, 2]), 0)
    reif = ring(1.17, .070, 40, 8, 1.7).verschoben(0, .02, -.08)
    steg = umriss([(-.10, -.62), (.10, -.62), (.075, -.30), (.13, .02), (-.13, .02), (-.075, -.30)], .07, .02).verschoben(0, -1.20, .0)
    grat = rohr([(0, -1.17, .05), (0, -1.02, .62), (0, -.55, 1.08), (0, 0, 1.22), (0, .60, 1.08), (0, 1.10, .60), (0, 1.26, .0)], .075, 8, 30, 1.0)
    wangen = summe(umriss([(-.40, -.92), (.05, -1.02), (.26, -.70), (.38, .0), (-.42, .0)], .07, .02).gedreht('z', g * 78).verschoben(g * 1.13, -.10, -.10) for g in (1, -1))
    nacken = drehteil([(1.52, -.62), (1.30, -.36), (1.17, -.10)], 24, bogen=170, deckel=False).verdickt(.06).gedreht('z', 5).verschoben(0, .05, 0)
    niete_ = summe(kugel(.048, 7, 5, (np.sin(a) * 1.22, -np.cos(a) * 1.22 + .02, -.08)) for a in np.radians(np.arange(18, 360, 36)))
    sitz = lambda n: n.skaliert(*(h * 1.08)).gedreht('x', 4).verschoben(*(m + v3(0, .008, .075) * fig.h / 1.8))
    fig.starr('helm', sitz(schale + wangen + nacken + steg), 'kopf', st)
    fig.starr('helmzier', sitz(reif + grat + niete_), 'kopf', zier)


def bau():
    fig = zwerg(1.42, S.haut('#a5765e', '#97503c', '#452b20', .7, .85, falten=.75), dick=1.06)
    f = fig.h / 1.8
    platte, dunkel, team = S.eisen('#77736d', '#34302c', rost=.75), S.schwarzstahl(rost=.6), S.teammetall()
    leder = S.leder('#35241a', '#140c07', boden=.2)
    fig.teil('augen', fig.augen, S.auge('#7a8a92', '#d2c6b0'))
    # Eisgrauer Bart, vom Ruß gegilbt, zu einem dicken Zopf gebunden
    bart = S.haar('#7d766a', '#c8bda6')
    vollbart(fig, bart, .20, 300, .0085, 1.1, .45, .11)
    brauen(fig, bart, .12, .06, .0064, 150, .028)
    m, h = kopfmass(fig)
    P = [m + v3(0, -1.10, -1.30) * h, m + v3(0, -1.55, -1.75) * h, m + v3(0, -1.62, -2.30) * h, m + v3(0, -1.45, -2.95) * h]
    fig.teil('bartzopf', kopfgewicht(fig, zopf(P, .055 * f, 5, 60, .7), 1.5, .4), bart)
    fig.teil('bartring', kopfgewicht(fig, summe(ring(.048, .013, 18, 7, 2.4).skaliert(f).verschoben(*(P[1] * (1 - t) + P[2] * t)) for t in (.1, 1.25)), 1.5, .4), dunkel)
    grubenhelm(fig, platte, dunkel)
    # Gepolstertes Leder, darüber Kürass, Bauchreifen, Beinzeug; vorn und hinten eine Bahn in Teamfarbe
    hose(fig, leder, .026, 1.9)
    hemd(fig, leder, .015, 1.9, .46, .0)
    tuch = S.tuch(team='haupt', dreck=.6)
    for a, b in ((-30, 30), (150, 210)):
        fig.teil(f'bahn{a}', fig.rock(.60, .17, weite=.13, falten=3, tiefe=.018, ab=.075, bogen=(a, b), nu=20, nv=16, zipfel=.05), tuch, schwung=faellt(fig, .03, .05))
    kuerass(fig, platte, .046, .020, .20, 30)
    for a, b, n in ((-88, -26, 'tasche_r'), (26, 88, 'tasche_l'), (92, 150, 'tasche_hl'), (210, 268, 'tasche_hr')):
        reifen(fig, platte, .61, .40, 3, .07, (a, b), .066, .6, 16, n, dunkel)
    fig.teil('gurt', fig.guertel(.600, .10, .022, ab=.082), S.leder('#2a1a10'))
    trage(fig, 'huefte', [('schnalle', kasten(.125, .022, .105, .014) + kugel((.034, .020, .034), 12, 8, (0, -.014, 0)), dunkel)], vorn(fig, .600, .112), f)
    halsberge(fig, platte, .165, .07, .235, .06)
    schulterplatte(fig, team, .192, 4, 'LR', dunkel)
    for q in 'LR':
        a = fig.G['oarm.' + q][0]
        g = 1 if q == 'L' else -1
        kante = umriss([(-.12, 0), (.12, 0), (.095, .125), (0, .150), (-.095, .125)], .020, .006).gedreht('y', g * 14).verschoben(g * .035, -.0, .125)     # Brechrand gegen Steinschlag
        fig.starr('brechrand.' + q, kante.skaliert(f).gedreht('z', g * 78).verschoben(*(a + v3(-g * .055, 0, .02) * f)), {'oarm.' + q: .5, 'schluessel.' + q: .5}, platte)
    schienen(fig, platte, ('uarm', 'uschenkel'), .036, .08, .92)
    buckel(fig, platte, 'knie', .115, .085)
    buckel(fig, platte, 'ellbogen', .085, .07)
    handschuh(fig, leder, .15, .012)
    stulpen(fig, platte, .085, .125, .15)
    stiefel(fig, S.leder('#241810', boden=.25), .30, .024)
    for q in 'LR':
        a, b, c = fig.G['fuss.' + q][0], fig.G['zeh.' + q][0], fig.G['zeh.' + q][1]
        kappe = kugel((.092, .125, .080), 18, 12).teil(kugel((.092, .125, .080), 18, 12).v[:, 2] > -.02).verdickt(.012)
        fig.starr('eisenkappe.' + q, kappe.skaliert(f * 1.12).verschoben(*(b * (1, 1, 0) + (c - b) * .35 + v3(0, 0, .035) * f)), {'fuss.' + q: .4, 'zeh.' + q: .6}, dunkel)
    kessel(fig)
    haut_weg(fig, ~(fig.g('kopf', 'kiefer') > .02))
    bohrer(fig)

    def fuehrt(h, ort, richtung):
        """Beide Fäuste an die Maschine: rechts der Bügel hinten, links der Seitengriff. ort/richtung in Figurenkoordinaten."""
        fig.stell(h)
        d = norm(np.asarray(richtung, float))
        fass_an(fig, h, 'R', np.asarray(ort, float) * f, d, (1, .7, .1)).faust('R')
        fig.stell(h)
        c, F = waffenlage(fig, 'R', h, 0)
        aussen = -F[:, 0]                                                          # zur linken Seite der Maschine
        return fass_an(fig, h, 'L', c + (np.array([-.245, -.02, .44]) * 1.30 * f) @ F.T, aussen, (1, .2, -.5)).faust('L')
    stand = Haltung().rumpf(8, dreh=-14).kopf(-4, dreh=14).bein('L', vor=16, knie=20, seit=15, ein=-10).bein('R', vor=-10, knie=20, seit=15, ein=-24)
    ruhe = fuehrt(Haltung(stand), (-.30, -.18, .86), (.16, -.93, -.10))
    ruhe.extra['dreh'] = 0.
    atmet = A.stehen(ruhe, 1.4)
    schritt = A.gehen(ruhe, 38, 56, arme=0, vorlage=10, dreh=5, wiegen=8, beuge=20, rahmen=.03, wind=.05)

    def leerlauf(fn, u):
        def g(t):
            k = fn(t)
            k.extra['dreh'] = u * t
            return k
        return g
    weg = fuehrt(Haltung(stand).dreh('huefte', 'z', -10).rumpf(0, dreh=-26).kopf(0, dreh=34).bein('L', vor=24, knie=26, seit=15).bein('R', vor=-16, knie=38, seit=17, ein=-28), (-.36, .02, .84), (.10, -.95, .12))
    vor_ = fuehrt(Haltung(stand).dreh('huefte', 'z', 8).rumpf(24, dreh=2).kopf(-14, dreh=-6).bein('L', vor=48, knie=54, seit=15).bein('R', vor=-30, knie=26, seit=17, ein=-26), (-.24, -.40, .80), (.10, -.98, .02))
    tiefer = fuehrt(Haltung(vor_).rumpf(27, dreh=5).frei('L'), (-.23, -.46, .82), (.10, -.98, .06))
    laden, stoss = A.folge((0, ruhe), (1, weg)), A.folge((0, weg), (.30, vor_), (.55, tiefer), (.78, vor_), (1, misch(vor_, ruhe, .6)))

    def bohrt(t):
        k = stoss(t)
        k.extra['dreh'] = .5 + 2.35 * t                                            # Bild zu Bild gut eine Drittelumdrehung
        return k.dreh('brust', 'z', 1.6 * np.sin(t * 40))
    tod = liegt(fig, ruhe, 'knie', ((.30, -.60, -.10), (.5, -.9, 0)), ((.55, -.70, -.10), (.9, -.3, 0)), 60)
    return Einheit(fig, 2.6, satz(ruhe, leerlauf(schritt, 1 / 6), (leerlauf(laden, .5), bohrt), tod, (4, 8, 4, 6, 6)) | {'idle': (4, atmet)}, schritt=.40)
