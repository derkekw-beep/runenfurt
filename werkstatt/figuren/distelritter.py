"""Todesritter: Untoter in verrosteter Prunkrüstung auf halb verwestem Pferd. Dornenkamm, Stachelschild, Streitflegel, zerfetzter Mantel in Teamfarbe."""
from kit import *
from figuren.teile_b import *

KNOCHEN_ALT = dict(farbe='#b5a483', alt='#6a5638')


def pferdeschaedel(w):
    """Blanker Pferdeschädel mit losem Unterkiefer, Zahnreihen und kaltem Licht in den Höhlen."""
    M, o = w.kopf_M, w.kopf_ort
    kn = S.knochen(**KNOCHEN_ALT)
    q = Muskeln(M, o)
    q.kugel('kopf', (0, .07, -.02), (.064, .10, .078), .02)
    q.zug('kopf', [(0, .08, .038), (0, .28, .028), (0, .49, .000)], [.050, .042, .022], .02)
    q.kugel('kopf', (0, .28, -.018), (.054, .16, .046), .02)
    q.zug('kopf', [(0, .40, -.020), (0, .56, -.040)], [.030, .032], .02)
    q.kugel('kopf', (.058, .165, .020), (.034, .056, .044), .015, paar=True)
    q.zug('kopf', [(.070, .10, -.012), (.072, .20, -.020), (.048, .34, -.020)], [.014, .016, .010], .012, paar=True)
    q.schnitt('kopf', (.084, .165, .020), (.036, .038, .031), .006, paar=True)
    q.schnitt('kopf', (.016, .485, .022), (.014, .075, .022), .006, paar=True)
    q.schnitt('kopf', (.060, .10, -.055), (.022, .045, .030), .01, paar=True)
    w.starr('schaedel', q.netz(.0105, 1), 'kopf', kn)
    k = Muskeln(M, o)
    k.kugel('kiefer', (.046, .13, -.095), (.013, .060, .080), .02, paar=True)
    k.zug('kiefer', [(.042, .17, -.150), (.034, .34, -.115), (.015, .52, -.092)], [.021, .018, .018], .015, paar=True)
    k.zug('kiefer', [(-.018, .53, -.090), (.018, .53, -.090)], [.018, .018], .01)
    w.starr('unterkiefer', k.netz(.011, 1), 'kiefer', kn)
    zahn = S.knochen('#c9b88e', '#7a5f34')
    for kk, z, r in (('kopf', -.062, 1), ('kiefer', -.092, -1)):
        backen = sum((kasten(.018, .026, .030, .005).verschoben(g * .034, .24 + .031 * i, z + .004 * r) for g in (1, -1) for i in range(6)), LEER)
        vorn = sum((kasten(.013, .012, .034, .004).gedreht('x', -r * 28).gedreht('z', -x * 16).verschoben(x * .013, (.582 if r > 0 else .550) - .004 * x * x, z + (.002 if r > 0 else .008)) for x in (-2, -1, 0, 1, 2)), LEER)
        w.starr('zaehne_' + kk, (backen + vorn).matrix(M, o), kk, zahn)
    w.starr('rossaugen', sum((kugel(.019, 10, 8, o + M @ v3(g * .060, .165, .020)) for g in (1, -1)), LEER), 'kopf', S.glut('#7fd0c0', '#e0fff4', 4.))


def maehre():
    """Verhungertes Totenross: Rippen liegen frei, ein Vorderbein ist nur noch Knochen, Fetzen der alten Schabracke."""
    fell = S.haut('#5a5044', '#46352b', '#1d1712', .8, .85, falten=.9, adern=.5)
    straehne = S.haar('#6a6152', '#a39a86')
    w = pferd(fell, 1., kopf=False, maehne=straehne, behang=False, schweif=False)
    kn = S.knochen(**KNOCHEN_ALT)
    # Rippen auf der noch heilen Oberfläche anlegen, dann den Leib darunter öffnen
    bogen = rippen(w, [-.40 + .088 * i for i in range(9)], 1.12, .10, .017)
    n = oeffnen(w, [((.26, -.06, 1.12), (.15, .37, .21)), ((-.26, .02, 1.10), (.15, .34, .22)), ((.20, .52, 1.26), (.08, .11, .09)), ((-.17, -.62, 1.36), (.09, .10, .13))],
                .0235, S.haut('#4a1f18', '#2c120e', '#120706', .7, .9, falten=1.2, glanz=.25))
    bein = (n.w[:, w.ix['vl2.L']] > .55) | (n.w[:, w.ix['hl3.R']] > .6)
    haut_ = next(t for t in w.teile if t.name == 'haut')
    haut_.netz = n.teil(~w.offen & ~bein)
    w.teil('beinknochen', n.teil(rand_dazu(n, bein)).aufgeblasen(-.006), kn)
    w.teil('rippen', bogen, kn)
    # Rückgrat
    for i in range(15):
        y = -.34 + .078 * i
        P = w.auflegen(np.array([[0, y, 1.2]]), np.array([[0, 0, 1.]]), .0)[0]
        t = glattstufe(-.10, .20, y)
        w.starr(f'dorn{i}', kasten(.022, .040, .075, .008).gedreht('x', -14).verschoben(*(P + (0, 0, .012))), {'brust': 1 - t, 'huefte': t}, kn)
    pferdeschaedel(w)
    # Mähne und Schweif: dünn, verfilzt
    G = w.G
    K = [G['hals1'][0] + (0, .12, .24), G['hals1'][1] + (0, .05, .20), G['hals2'][1] + (0, .05, .05)]
    n = schnur(K, None, .42, lambda v: np.stack([np.sign(np.sin(v[:, 1] * 90)) * .8, 0 * v[:, 0] + .25, 0 * v[:, 0] + .2], 1), .008, 130, 4, .012, .16, 1.1, 6)
    n = w.vom_leib(n, 6)
    w.teil('maehne', n, straehne, schwung=wehen(.03), kante=0)
    n = schnur((0, .80, 1.31), (0, .85, 1.18), .80, (0, .5, -.3), .009, 75, 5, .02, .09, .95, 7)
    t = glattstufe(1.15, .75, n.v[:, 2])
    n.w = w.w_starr(len(n.v), 'schweif1')
    n.w[:, w.ix['schweif1']], n.w[:, w.ix['schweif2']] = 1 - t, t
    w.teil('schweif', n, straehne, schwung=wehen(.06, richtung=(.3, 1, 0)), kante=0)
    # Schabracke und Sattel
    tuch = w.decke([(-.02, 0, 0), (.30, 0, 0), (.52, 10, 0), (.56, 34, 4)], lambda u: .86 - .10 * np.sin(u * 5), 1.16, .030, 30, 18, .024, 4, .30, saat=6)
    w.teil('schabracke', tuch, S.tuch(team='dunkel'), schwung=w.faltenwurf(tuch))
    sattel(w, S.leder('#2c1f16', '#120c08', '#5a4632'), S.eisen(rost=1., farbe='#7d766c'))
    zaumzeug(w, S.leder('#1d140e'), S.eisen(rost=1.))
    # Brustriemen mit rostiger Kettenschürze
    def vor_der_brust(grad, z, ab):
        g = np.radians(np.asarray(grad, float))
        von = np.stack([0 * g, 0 * g - .36, z + .16 * (g / np.pi * 2) ** 2], -1)
        return w.auflegen(von, np.stack([np.sin(g), -np.cos(g), 0 * g], -1), ab, ohne=('kopf', 'kiefer'))
    bahn = np.linspace(-100, 100, 25)
    gurt = gitter(np.stack([vor_der_brust(bahn, z, .020) for z in (1.01, 1.06)], 1))
    if (gurt.normalen() * (gurt.v - (0, -.36, 1.05))).sum() < 0:
        gurt.f = [t[::-1] for t in gurt.f]
    w.starr('brustriemen', gurt.verdickt(.010), 'brust', S.leder('#1d140e'))
    kette = LEER
    for i, p in enumerate(vor_der_brust(np.linspace(-46, 46, 9), 1.02, .034)):
        kette = kette + sum((ring(.021, .0065, 7, 4).gedreht('x', 90).gedreht('z', 90 * (k % 2)).verschoben(p[0], p[1], p[2] - .034 * k) for k in range(4 + (i % 3))), LEER)
    w.starr('kettenschurz', kette, 'brust', S.eisen(rost=1.))
    return w


def dornenhelm(fig, st, zier):
    """Offene Schaller mit Wangenklappen, darüber ein Kamm aus eisernen Dornen; darin der Schädel."""
    d = np.load(HIER + '/basis/schaedel.npz')
    sch = Netz(d['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in d['f']])
    m, h = kopfmass(fig)
    k = h[2] * 2 / .262
    sch = sch.teil((sch.v[:, 1] < .010) & (sch.v[:, 2] < .070))   # Hinterkopf und Scheitel stecken im Helm
    ort = m + (0, -.050, -.078)
    trage(fig, 'kopf', [('totenkopf', sch, S.knochen(**KNOCHEN_ALT))], ort, k)
    fig.starr('augenlicht', sum((kugel(.0095, 8, 6, ort + k * v3(g * .031, -.026, .044)) for g in (1, -1)), LEER), 'kopf', S.glut('#7fd0c0', '#e0fff4', 5.))

    def nacken(v):
        r = v.copy()
        t = np.clip(v[:, 1], 0, 1)
        r[:, 1] += t * .5 * glattstufe(.3, -.7, v[:, 2])
        return r
    a = np.radians(np.linspace(-180, 180, 40, endpoint=False))
    frei = lambda b: glattstufe(np.radians(118), np.radians(132), abs(b))   # Gesichtsöffnung
    T = [(1.02, -.72), (1.06, -.40), (1.05, .05), (.96, .45), (.74, .80), (.40, 1.04), (.02, 1.12)]
    P = np.array([[(r * np.sin(b), r * np.cos(b) * 1.04, z + max(0, .16 + .06 * z - z) * frei(b)) for r, z in T] for b in a])
    schale = gitter(P, True)
    if (schale.normalen() * schale.v).sum() < 0:
        schale.f = [f[::-1] for f in schale.f]
    stirn = sum((umriss([(-.40, .02), (.40, .02), (.28, .40), (0, .56), (-.28, .40)], .06, .02).gedreht('x', -13).verschoben(0, -1.11, .12),), LEER)
    dornen = LEER
    for i, w_ in enumerate(np.linspace(-62, 96, 9)):
        b = np.radians(w_)
        p = v3(0, .98 * np.sin(b), 1.0 * np.cos(b) + .06)
        r = norm(v3(0, np.sin(b), np.cos(b) + .25))
        l = .62 + .45 * np.sin(np.pi * (i + .6) / 9.5)
        dornen = dornen + rohr([p - r * .1, p + r * l * .5 + (0, .06, 0), p + r * l + (0, .22, .02)], [.10, .065, .006], 7, 7)
    wangen = sum((umriss([(-.26, -.95), (.20, -1.02), (.34, -.10), (-.34, -.02)], .06, .03).gedreht('z', g * 66).verschoben(g * .86, -.52, .02) for g in (1, -1)), LEER)
    R._helm(fig, [('helm', schale.verdickt(.06).verformt(nacken), st), ('stirn', stirn, st), ('wangen', wangen, st), ('dornen', dornen, S.eisen(rost=1., farbe='#6a625a')), ('reif', ring(1.05, .045, 36, 6, 1.5).verschoben(0, 0, .08), zier)], 1.20)


def flegel():
    """Stiel in der Hand; Kette und Stachelkugel hängen getrennt daran."""
    st = S.eisen(rost=.9, farbe='#7c766e')
    stiel_ = [('stiel', R.stiel(-.20, .44, .019), S.holz('#3e2c1e')), ('wickel', R.wickel(-.13, .10, .019, 10), S.leder('#33221a')), ('huelse', zylinder((0, 0, .36), (0, 0, .46), .024, .026, 10, .004) + ring(.022, .007, 12, 6).gedreht('x', 90).verschoben(0, 0, .475), st)]
    kette = sum((ring(.024, .0065, 10, 5, 1.).skaliert(.75, 1.2, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(0, 0, -.025 - .044 * i) for i in range(8)), LEER)
    k = kugel(.092, 16, 12, (0, 0, -.46)).genarbt(.004, 20)
    for d in R._verteilt(17):
        k = k + zylinder(d * .07 + (0, 0, -.46), d * .175 + (0, 0, -.46), .022, .001, 7)
    return stiel_, [('kette', kette, st), ('kugel', k, st)]


def stachelschild():
    teile = R.rundschild(.37, .085, True, S.eisen(rost=.9, farbe='#7c766e'))
    e = S.eisen(rost=.8)
    d = zylinder((0, -.05, 0), (0, -.32, 0), .042, .001, 10)
    for i in range(10):
        a = TAU * i / 10
        p = v3(np.cos(a) * .30, .012, np.sin(a) * .30)
        d = d + zylinder(p, p + v3(np.cos(a) * .10, -.16, np.sin(a) * .10), .024, .001, 8)
    return teile + [('stacheln', d, e)]


def bau():
    w = maehre()
    fig = Mensch('mann', hoehe=1.88, haut=S.haut('#5a5248', '#453a32', '#1e1814', .8, .8, falten=1.1), masse={'kopf': 1.08, 'hand': (1.28, 1.1), 'oarm': (1., 1.02), 'uarm': (1., .95), 'brust': (1.02, 1.12, 1.05), 'bauch': (1., .85), 'schluessel': (1.14, 1.1), 'oschenkel': (.94, .95), 'uschenkel': (.94, .9), 'fuss': 1.1})
    st, ket, zier = S.eisen(rost=1., farbe='#77706a', dunkel='#3d3833', rauh=.5), S.kette('#55504a'), S.gold(farbe='#7d6232', dunkel='#3a2a14')
    hemd(fig, ket, .014, 1.9, .44, .03)
    hose(fig, ket, .012, 1.15)
    brustplatte(fig, st, .030)
    grat = [fig.koerper.v[np.argmin(np.abs(fig.koerper.v[:, 2] - z * fig.h) + np.abs(fig.koerper.v[:, 0]) + (fig.koerper.v[:, 1] > 0) * 9)] + (0, -.040, 0) for z in (.80, .75, .69, .63, .60)]
    fig.starr('grat', rohr(grat, .012, 6, 16), 'brust', zier)
    schienen(fig, st, ('oschenkel', 'uschenkel', 'uarm'), .028, .10, .90)
    stiefel(fig, st, .25, .016, .05)
    handschuh(fig, S.eisen(rost=1.), .15, .010)
    schulterplatte(fig, st, .128, 4, stachel=3, rand=S.eisen(rost=.9))
    for q in 'LR':
        for k, r in (('uschenkel', .080), ('uarm', .066)):
            p = fig.G[f'{k}.{q}'][0]
            dorn = kugel((r, r, r * 1.1), 14, 10, p) + zylinder(p + v3(0, -r * .7 if k == 'uschenkel' else r * .7, 0), p + v3(0, -r * 2.1 if k == 'uschenkel' else r * 2.1, .02), .022, .001, 8)
            fig.starr(f'kachel_{k}{q}', dorn, {f'{k}.{q}': .5, f"{'oschenkel' if k == 'uschenkel' else 'oarm'}.{q}": .5}, st)
    fig.teil('schoss', fig.rock(.60, .44, weite=.10, falten=9, ab=.040, nu=60, nv=9, beine=1., zipfel=.10), S.tuch('#3a332d', '#1a1512'))
    fig.teil('gurt', fig.guertel(.60, .055, ab=.050), S.leder('#241811'))
    mantel = fig.umhang(.83, .30, .46, 1.15, .62, 7, .05, zipfel=.16, saat=4)
    t = np.clip((.83 * fig.h - mantel.v[:, 2]) / (.5 * fig.h), 0, 1)
    mantel.v[:, 1] += .07 * np.sin(np.pi * np.clip(t, 0, 1))
    mantel.w = fig.w_starr(len(mantel.v), 'brust')
    mantel.w[:, IX['brust']], mantel.w[:, IX['huefte']] = 1 - .7 * t, .7 * t
    fig.teil('mantel', mantel, S.tuch(team='haupt'), schwung=wehen(.05, unten=0))
    dornenhelm(fig, st, zier)
    nur_sichtbar(fig, 'hals', grenze=.5)
    griff, kugel_ = flegel()
    gib(fig, 'R', griff, 1.1)
    # Haltungen
    sitz = reitsitz(52, 36, 60, 22).rumpf(14, dreh=6).kopf(-8, dreh=-4).greif('L', (.10, -.52, -.40), (-.35, -.2, .9), pol=(1., .3, -.6)).faust('L').faust('R')
    traege = Haltung(sitz).greif('R', (.36, -.40, -.52), (.45, -.75, .45), pol=(1, .5, -.5))
    schwung(traege, 'f', (0, 0, -1))
    fig.stell(traege)
    c = fig.griff('L')[0]
    for n, z, s_, *o in stachelschild():
        fig.an_pose(n, z.gedreht('x', -8).gedreht('z', 40).verschoben(*(c + (.10, -.075, .08))), 'uarm.L', s_, traege, **(o[0] if o else {}))
    g = Gespann(w, fig, (0, -.02, 1.45 - .87 * 1.88 / 1.8), 'brust', [Haengt('f', kugel_, 'R', (0, 0, .52))], hoehe=2.40)
    ruhe = Haltung().dreh('hals1', 'x', 24).dreh('hals2', 'x', 10).dreh('kopf', 'x', 2).dreh('kiefer', 'x', 8)

    def pferd_ruhe(t):
        s = np.sin(TAU * t)
        return Haltung(ruhe).dreh('hals1', 'x', 4 * s).dreh('kopf', 'z', 7 * np.sin(TAU * t + .8)).dreh('kiefer', 'x', 5 + 5 * s)

    def pendeln(h, weit):
        def fn(t):
            k = A.stehen(h, 1.2)(t)
            return schwung(k, 'f', (weit * np.sin(TAU * t), weit * .8 * np.cos(TAU * t), -1))
        return fn

    hoch = Haltung(sitz).rumpf(-8, dreh=-26).kopf(6, dreh=20).greif('R', (.42, .02, .70), (.35, .55, .75), pol=(1, .5, .2))
    schwung(hoch, 'f', (.45, .85, -.15))
    mitte = Haltung(sitz).rumpf(10, dreh=0).greif('R', (.22, -.70, .42), (-.05, -.75, .65), pol=(1, .3, -.2))
    schwung(mitte, 'f', (.15, .25, .95))
    tief = Haltung(sitz).rumpf(30, neig=-10, dreh=16).kopf(-18, dreh=-10).greif('R', (.34, -.80, -.30), (.10, -.95, -.25), pol=(1, .3, -.3))
    schwung(tief, 'f', (.05, -.85, -.55))
    aus = Haltung(tief).greif('R', (.46, -.40, -.62), (.40, -.60, -.55), pol=(1, .3, -.3))
    schwung(aus, 'f', (.20, .55, -.80))
    baeumt = Haltung(ruhe).setz('hals1').setz('hals2').dreh('hals1', 'x', 2).dreh('hals2', 'x', -6).dreh('kopf', 'x', -12).dreh('kiefer', 'x', 26).dreh('huefte', 'x', -9)
    for q, a in (('L', 1.), ('R', .35)):
        baeumt.dreh('vl1.' + q, 'x', -36 * a).dreh('vl2.' + q, 'x', 72 * a).dreh('vl3.' + q, 'x', 30 * a).dreh('hl1.' + q, 'x', 6).dreh('hl2.' + q, 'x', 6)
    stampft = Haltung(ruhe).dreh('hals1', 'x', 8).dreh('kopf', 'x', -8).dreh('kiefer', 'x', 14).dreh('huefte', 'x', 4).wurzel(0, -.24, 0)
    for q, a in (('L', 1.), ('R', -.4)):
        stampft.dreh('vl1.' + q, 'x', -26 * a).dreh('vl3.' + q, 'x', 20 * a).dreh('hl1.' + q, 'x', 18 * a).dreh('hl4.' + q, 'x', 12)
    gestreckt = Haltung(ruhe).dreh('hals1', 'x', 10).dreh('hals2', 'x', 4).dreh('kopf', 'x', -34).dreh('kiefer', 'x', 16)

    def wirbel(t):
        """Im Ansturm kreist die Kugel über dem Kopf."""
        k = Haltung(sitz).rumpf(20, dreh=-6).kopf(-18, dreh=4).greif('R', (.30, -.28, .72), (.10, -.15, 1), pol=(1, .5, .1))
        k.dreh('huefte', 'x', -5 * np.sin(TAU * t)).wurzel(0, 0, .04 * np.sin(TAU * t))
        k.extra['wind'] = .22
        return schwung(k, 'f', (np.cos(TAU * t), np.sin(TAU * t), .12))

    def reiter_gang(t):
        k = pendeln(traege, .28)(t)
        k.dreh('huefte', 'y', 3 * np.sin(TAU * t)).dreh('brust', 'x', 2 * np.sin(2 * TAU * t))
        k.extra['wind'] = .05
        return k
    F = A.folge
    ende = liegend((58, 40), (.5, -1, 0))
    schwung(ende, 'f', (.8, -.5, .0))
    fallrosse = Haltung(ruhe).setz('hals1').dreh('hals1', 'x', 4)
    anims = {'idle': (4, mit_reiter(pferd_ruhe, pendeln(traege, .10))),
             'walk': (8, mit_reiter(gang(w, ruhe, 'schritt', (21, 20), (20, 21), (52, 46), 6, 0., ruecken=1.5), reiter_gang)),
             'windup': (4, mit_reiter(F((0, ruhe), (1, baeumt)), F((0, traege), (1, hoch)))),
             'strike': (6, mit_reiter(F((0, baeumt), (.4, stampft), (.65, stampft), (1, ruhe)), F((0, hoch), (.2, mitte), (.40, tief), (.62, aus), (1, misch(aus, traege, .8))))),
             'run': (8, mit_reiter(gang(w, gestreckt, 'galopp', (50, 42), (44, 44), (92, 80), 7, ruecken=12, hub=.16, wind=.22), wirbel)),
             'die': (6, mit_reiter(sturz(w, fallrosse, -1), abwurf(traege, (-1.2, .15), 150, ende=ende)))}
    return Einheit(g, 2.7, anims, schritt=.80)
