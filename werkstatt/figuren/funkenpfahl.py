"""Blitzpfahl der Zwerge: liegt unter einer runden Eisenluke im Steinring vergraben. Naht der Feind, klappen die Flügel auf und ein kupferumwickelter Pfahl
mit Runensteinen und eiserner Dornenkrone fährt aus, zwischen dessen Zinken es knistert."""
from figuren.teile_geraet import *
from figuren.teile_e import kupfer, schein

LUKE = .13                                                       # Höhe der geschlossenen Luke
R_LUKE = .47
HOEHE = 2.16                                                     # Spitze des ausgefahrenen Pfahls
KERN = 1.76                                                      # Höhe der Kupferkugel


def grueneskupfer(): return S.eisen('#93593a', '#3c4a3e', rost=.10, rauh=.40)


def runen(r, z, n, h=.10, saat=0):
    """Eingeschlagene Zwergenrunen rund um einen Stein (kurze Balken)."""
    rg = np.random.default_rng(saat)
    T = []
    for i in range(n):
        zeichen = [kasten(.014, .014, h, .003)] + [kasten(.012, .014, h * rg.uniform(.35, .6), .003).gedreht('y', rg.choice([-48, 48])).verschoben(rg.uniform(-.018, .018), 0, rg.uniform(-.3, .3) * h) for _ in range(2)]
        T.append(summe(zeichen).verschoben(0, -r, z).gedreht('z', (i + .5) * 360 / n))
    return summe(T)


# ---------------------------------------------------------------- Boden
def fluegel(g, beule=0.):
    """Halbe Luke (g = ±1), flach gewölbt, Scharnier außen bei x = g·R. → (Blech in Teamfarbe, Eisenrahmen)"""
    a = np.linspace(-90, 90, 19)
    P = np.array([[(max(.012, q * R_LUKE * np.cos(np.radians(w))), q * R_LUKE * np.sin(np.radians(w)), LUKE + .045 * (1 - q * q)) for q in np.linspace(.0, .96, 8)] for w in a])
    blech = gitter(P).verdickt(.02)
    if beule:
        blech.v[:, 2] += beule * fraktal(blech.v, 6, 3, 4) * .06
    rand = rohr([(R_LUKE * .97 * np.cos(np.radians(w)), R_LUKE * .97 * np.sin(np.radians(w)), LUKE + .010) for w in a], .022, 7) + rohr([(.018, y, LUKE + .05 * (1 - (y / R_LUKE) ** 2) + .004) for y in np.linspace(-R_LUKE * .95, R_LUKE * .95, 9)], .018, 6)
    baender = summe([rohr([(x, y0 * (1 - .35 * x / R_LUKE), LUKE + .045 * (1 - (np.hypot(x, y0) / R_LUKE) ** 2) + .012) for x in np.linspace(.03, R_LUKE * .90, 7)], .016, 6, None, 2., auf=(0, 0, 1)) for y0 in (-.20, .20)])
    nieten_ = niete([(x, s * .20 * (1 - .35 * x / R_LUKE), LUKE + .045 * (1 - (np.hypot(x, .2) / R_LUKE) ** 2) + .026) for x in (.08, .20, .32) for s in (1, -1)], .014)
    griff = ring(.045, .011, 14, 6).verschoben(.085, 0, LUKE + .062)
    eis = rand + baender + nieten_ + griff
    return (blech, eis) if g > 0 else (blech.gedreht('z', 180), eis.gedreht('z', 180))


def steinring(z):
    """Behauener Steinkranz mit Runen, darin ein Eisenreif; vier Erdungsspieße mit Kupferband."""
    kaputt = z != 'heil'
    rg = np.random.default_rng(12)
    T, n = [], 12
    for i in range(n):
        if z == 'truemmer' and i in (1, 2, 6, 9):
            continue
        a0, a1 = (i + .03) * 30, (i + .97) * 30
        P = []
        for w in np.radians(np.linspace(a0, a1, 6)):
            P.append([(np.cos(w) * r, np.sin(w) * r, q) for r, q in ((.50, -.05), (.50, .115), (.53, .135), (.70, .125), (.745, .09), (.76, -.05))])
        k = gitter(np.array(P), False, True)
        e0, e1 = [tuple(j * 6 + i_ for i_ in range(6)) for j in (0, 5)]
        k.f += [e0, e1[::-1]]
        k.v += rg.normal(size=k.v.shape) * .006
        if kaputt and i in (3, 8, 10):
            k = k.gedreht('x', rg.uniform(-14, 14), k.v.mean(0)).verschoben(rg.uniform(-.05, .05), rg.uniform(-.05, .05), .03)
        T.append(k)
    t = [(summe(T), S.fels('#69655d', '#2d2a26', .30, 2.))]
    t.append((runen(.625, .0, 12, .10, 5).skaliert(1, 1, 1).verformt(lambda v: np.stack([v[:, 0] * (1 + v[:, 2] * 1.1), v[:, 1] * (1 + v[:, 2] * 1.1), .134 - .02 * np.abs(v[:, 2])], 1)), S.glut('#4a78c8', '#9cc4ff', 1.1, 10.)))
    t.append((drehteil([(.475, .02), (.475, LUKE + .008), (.515, LUKE + .008), (.515, .02)], 40, deckel=False), S.eisen(rost=.95)))
    baender, spiesse, pfl = [], [], []
    for i, w in enumerate((38, 142, 218, 322)):
        c, s = np.cos(np.radians(w)), np.sin(np.radians(w))
        if z == 'truemmer' and i in (1, 3):
            continue
        neig = 16 if kaputt and i == 3 else 3
        dreh = lambda n: n.gedreht('x', neig).gedreht('z', w).verschoben(c * .93, s * .93, 0)
        pfl.append(dreh(stamm((0, 0, -.1), (0, 0, .30), .055, 0, i, 9)))
        spiesse.append(dreh(drehteil([(.062, .22), (.066, .30), (.045, .34), (.020, .40), (.012, .50), (0, .56)], 12, deckel=False) + ring(.062, .012, 14, 6).verschoben(0, 0, .24)))
        baender.append(rohr([(c * r, s * r, q) for r, q in ((.93, .20), (.86, .10), (.78, .105), (.66, .145), (.54, .15))], .020, 6, 16, 2.2, auf=(0, 0, 1)))
    return t + [(summe(pfl), S.holz('#4a3726', '#1a110a')), (summe(spiesse + baender), grueneskupfer())]


def stellung(z):
    """Runensteinring mit Schacht und Teamzeichen."""
    T = [(dreck(1.12, 33, .06), ERDE())] + steinring(z)
    if z == 'truemmer':
        T += [brandfleck((0, 0), .52, 7)]
        dunkel, metall, stein_, tuch_ = pfahl_teile(True)
        liegt = lambda n: n.verschoben(0, 0, -.9).skaliert(.92).gedreht('x', 80).gedreht('z', 52).verschoben(-.02, .02, .24)
        T += [(liegt(n), s) for n, s in dunkel + metall + stein_]
        blech, eis = fluegel(1, 1.)
        weg_ = lambda n: n.gedreht('y', 28).gedreht('z', -70).verschoben(.20, -.72, .02)
        T += [(weg_(blech), S.teammetall()), (weg_(eis), S.eisen(rost=.95))]
        draht = rohr([(-.55, -.55, .10), (-.30, -.80, .22), (-.02, -.62, .10), (-.25, -.42, .20), (-.52, -.60, .08), (-.70, -.35, .06)], .022, 6, 50)
        T += [(draht, grueneskupfer()), (steine((.55, .45), .35, 9, (.05, .12), 3, .08), S.fels('#69655d', '#2d2a26', .30, 2.))]
        return T + lappen((-.42, .52, .16), .42, .42, 30, 5, .10)
    for g in (1, -1):
        blech, eis = fluegel(g, 1. if z == 'schaden' and g > 0 else 0.)
        T += [(blech, S.teammetall()), (eis, S.eisen('#6d6862', '#332f2b', rost=.9))]
    if z == 'schaden':
        T += [brandfleck((.50, -.62), .36, 2), (steine((.70, -.62), .28, 8, (.04, .10), 5, .06), S.fels('#69655d', '#2d2a26', .30, 2.))]
    return T


# ---------------------------------------------------------------- Pfahl
def pfahl_teile(alt=False):
    """Der Pfahl in ausgefahrener Lage. → (Eisen/Holz, Kupfer, Stein, Tuch) je [(Netz, Stoff)]"""
    kern = zylinder((0, 0, -.2), (0, 0, 1.52), .080, .060, 8)
    schellen = summe([drehteil([(r, z - b), (r + .022, z - b), (r + .022, z + b), (r, z + b)], 8, deckel=False) for r, z, b in ((.085, .30, .035), (.080, .98, .028), (.072, 1.30, .026))])
    fuss = drehteil([(.30, .05), (.30, .12), (.20, .17), (.12, .24), (.085, .26)], 8, deckel=False)
    krallen = summe([rohr([(.10, 0, 1.44), (.21, 0, 1.52), (.255, 0, 1.70), (.19, 0, 1.90), (.215, 0, 2.02)], [.034, .032, .027, .017, .002], 8, 22).gedreht('z', w) for w in range(0, 360, 60)])
    dornen = summe([zylinder((.24, 0, 1.66), (.36, 0, 1.72), .016, .001, 7).gedreht('z', w) for w in range(0, 360, 60)])
    spitze = drehteil([(.035, KERN + .10), (.045, KERN + .14), (.018, KERN + .18), (.012, HOEHE - .08), (0, HOEHE)], 10, deckel=False)
    streben = summe([rohr([(.30, 0, .10), (.22, 0, .30), (.10, 0, .42)], [.030, .026, .022], 8, 10).gedreht('z', w) for w in (45, 135, 225, 315)])
    def wendel(z0, z1, r0, r1, n, d):
        t = np.linspace(0, 1, n * 16)
        q = np.stack([np.cos(t * n * TAU) * (r0 + (r1 - r0) * t), np.sin(t * n * TAU) * (r0 + (r1 - r0) * t), z0 + (z1 - z0) * t], 1)
        return rohr(q, d, 6)
    spulen = wendel(.36, .92, .175, .150, 11, .027) + wendel(1.34, 1.47, .105, .090, 4, .019) + kugel(.105, 20, 14, (0, 0, KERN)) + ring(.108, .014, 24, 7).verschoben(0, 0, KERN)
    steige = rohr([(.17, .05, .90), (.19, .10, 1.05), (.17, .12, 1.22), (.11, .06, 1.36)], .018, 6, 14)
    scheiben = summe([drehteil([(.07, z - .05), (r, z - .028), (r * 1.02, z), (r, z + .022), (.07, z + .045)], 9, deckel=False).genarbt(.004, 12, i) for i, (z, r) in enumerate(((1.06, .205), (1.155, .185), (1.245, .160)))])
    st = [(kern, S.holz('#4a3726', '#170e08')), (schellen + fuss + krallen + dornen + spitze + streben, S.eisen('#5b5a5a', '#262525', rost=.6))]
    rg = np.random.default_rng(8)
    streifen = []
    for i, w in enumerate((20, 95, 170, 250, 315)):
        l = rg.uniform(.46, .66)
        P = np.array([[((x * .13) * (1 - .25 * t), -.20 - .10 * np.sin(np.pi * min(1, t * 1.1)) - .02 * np.sin(t * 9 + i), 1.42 - l * t - .04 * np.sin(x * 9 + i) * t) for t in np.linspace(0, 1, 10)] for x in np.linspace(-.5, .5, 6)])
        streifen.append(gitter(P).verdickt(.010).gedreht('z', w))
    platten = []
    for w in (0, 90, 180, 270):
        platten.append(umriss([(-.115, .0), (.115, .0), (.13, .24), (0, .33), (-.13, .24)], .022, .006, lambda x, z: 1.6 * x * x).gedreht('x', -20).verschoben(0, -.315, .14).gedreht('z', w))
    dick = lambda teile: [(n.skaliert(1.22, 1.22, 1), q) for n, q in teile]
    return [dick(q) for q in (st, [(spulen + steige, kupfer() if not alt else grueneskupfer())], [(scheiben, S.fels('#8c867a', '#46423b', 0., 3., .3))], [(summe(streifen), S.tuch(team='haupt')), (summe(platten), S.teammetall())])]


def entladungen(netze, dicke):
    """form(h) für nb Blitze: jedes Bild andere Bahnen, h['blitz'] ist die Stärke, h['saat'] das Bild."""
    nb, nv, nu = netze
    T, W = np.linspace(0, 1, nv), np.linspace(0, TAU, nu, endpoint=False)
    def form(h):
        rg = np.random.default_rng(int(h['saat']) * 7 + 3)
        r = np.zeros((nb, nu, nv, 3))
        for i in range(nb):
            w, stark = rg.uniform(0, TAU), h['blitz']
            aus = v3(np.cos(w), np.sin(w), 0)
            A = v3(0, 0, KERN) + aus * .12 + (0, 0, rg.uniform(-.06, .06))
            if i < nb // 2:                                       # zwischen Kugel und Zinken
                B = v3(0, 0, rg.uniform(1.62, 2.02)) + aus * .28
            elif stark > .6:                                      # weit hinaus und in den Boden
                B = aus * rg.uniform(.65, 1.05) + (0, 0, rg.choice([.14, .14, .14, 1.55]))
            else:                                                 # an der Spule herunter
                B = aus * .24 + (0, 0, rg.uniform(.45, .95))
            L = np.linalg.norm(B - A)
            z = sum(np.stack([np.interp(T, np.linspace(0, 1, m), x) for x in rg.normal(size=(3, m)) * g], 1) for m, g in ((6, .75), (10, .5), (nv, .25)))
            M = A + (B - A) * T[:, None] + z * (.045 + .07 * L) * np.minimum(1, np.sin(np.pi * T) * 2.4)[:, None]
            d = norm(B - A)
            e1 = norm(np.cross(d, (.31, .82, .48)))
            e2 = np.cross(d, e1)
            k = dicke * (.65 + .6 * stark) * (1 - .55 * T) * (rg.uniform() < .55 + .6 * stark) * (stark > .02)
            r[i] = M[None] + (np.cos(W)[:, None, None] * e1 + np.sin(W)[:, None, None] * e2) * k[None, :, None]
        return r.reshape(-1, 3)
    return form


def blitzpfahl():
    """Geraet mit h = {auf: 0 vergraben … 1 ausgefahren, blitz: Stärke 0..1, saat: Bildnummer}."""
    hub = lambda h: (np.eye(3), (0, 0, -(HOEHE + .05) * (1 - A.weg(np.clip((h['auf'] - .18) / .82, 0, 1)))))
    eisen_holz, metall, stein_, tuch_ = pfahl_teile()
    st = [(n, s, hub) for n, s in eisen_holz + metall + stein_ + tuch_]
    offen = lambda h: 112 * A.weg(min(1, h['auf'] / .45))
    for g in (1, -1):
        blech, eis = fluegel(g)
        klapp = lambda h, g=g: um((g * R_LUKE, 0, LUKE), 'y', g * offen(h), (0, 0, .015))
        st += [(blech, S.teammetall(), klapp), (eis, S.eisen('#6d6862', '#332f2b', rost=.9), klapp)]
    # Schwarzer Schacht: liegt knapp über der gewölbten geschlossenen Luke des Baukörpers und deckt sie ganz ab
    grube = drehteil([(R_LUKE * .98, LUKE + .050), (.36, LUKE + .064), (.26, LUKE + .084), (0, LUKE + .084)], 34, deckel=False)
    st.append((grube, S.glatt('#070605', .95), lambda h: None if h['auf'] > .12 else WEG))
    st.append((drehteil([(R_LUKE * .90, LUKE + .058), (R_LUKE * .98, LUKE + .062), (R_LUKE * 1.03, LUKE + .02)], 34, deckel=False), S.eisen(rost=.95), lambda h: None if h['auf'] > .12 else WEG))
    nb, nv, nu = 10, 17, 5
    netz = summe([gitter(np.array([[(np.cos(a) * .1 + i, np.sin(a) * .1, t) for t in np.linspace(0, 1, nv)] for a in np.linspace(0, TAU, nu, endpoint=False)]), True) for i in range(nb)])
    st.append((netz, S.glut('#e4ebff', '#ffffff', 7.), entladungen((nb, nv, nu), .011)))
    st.append((netz.kopie(), schein('#6d8cff', 1.8, .30), entladungen((nb, nv, nu), .060)))
    return Geraet(st)


def bau():
    anims = {'idle': (4, lambda t: {'auf': 1., 'blitz': .32, 'saat': round(t * 4)}), 'strike': (5, lambda t: {'auf': 1., 'blitz': np.interp(t, [0, .2, .6, 1], [1, 1, .7, .35]), 'saat': 11 + int(t * 5)}),
             'auf': (6, lambda t: {'auf': t, 'blitz': 0. if t < .8 else .3, 'saat': 21})}
    return Bauwerk(stellung, 2.3, Oben(blitzpfahl(), anims, (0, 0, 0), 1., 1), feuer=[(.4, -.5, .3), (-.3, .2, .4)])
