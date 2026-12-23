"""Leibwache: hünenhafte Trabantin im Halbharnisch, geschlitzte Puffärmel und Pluderhosen in Teamfarbe,
Sturmhaube mit Kamm, schwere Hellebarde."""
from kit import *
from figuren.teile_a import *


def pluder(fig, name, a, b, gewicht, r, oben, unten, streifen, aussen, innen, bausch=.35, saat=0):
    """Geschlitzter Bausch um ein Glied von a nach b: breite Tuchbahnen, dazwischen quillt das dunkle Futter hervor."""
    f, n = fig.h / 1.8, streifen * 6
    t, w = np.linspace(0, 1, 15), np.linspace(0, TAU, n, endpoint=False)
    bauch = np.sin(np.pi * np.clip(t, 0, 1) ** .85) ** .7
    radius = (oben + (unten - oben) * t) * (1 - bauch) + r * bauch
    welle = np.cos(w * streifen)                                   # +1 Bahnmitte, -1 Schlitz
    R_ = radius[None] * (1 + bausch * .22 * np.sign(welle)[:, None] * np.abs(welle)[:, None] ** .6 * bauch[None])
    P = np.stack([np.cos(w)[:, None] * R_, np.sin(w)[:, None] * R_, np.broadcast_to(t * np.linalg.norm(b - a) / f, R_.shape)], -1)
    N = gitter(P, True)
    N = N.aufgeblasen(.007 * fraktal(N.v, 14, 3, saat)).skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a)
    bahn = np.repeat(welle > -.72, len(t))
    aussen_, innen_ = [x for x in N.f if all(bahn[i] for i in x)], [x for x in N.f if not all(bahn[i] for i in x)]
    fig.starr(name + '_bahn', Netz(N.v, aussen_), gewicht, aussen)
    fig.starr(name + '_futter', Netz(N.v, innen_), gewicht, innen)


def bogenblech(winkel, stufen):
    """Gebogenes Blech am Einheitskopf. winkel: (von, bis) in Grad, 0 = vorn; stufen: (Halbmesser, Ausladung, Höhe) von oben nach unten."""
    w = np.radians(np.linspace(*winkel, 26))
    reihen = [np.stack([np.sin(w) * r, -np.cos(w) * (r + aus), np.broadcast_to(z, 26)], 1) for r, aus, z in stufen]
    return gitter(np.stack(reihen, 1))


def sturmhaube():
    """Offene Sturmhaube im Einheitskopf: hoher Kamm, Augenschirm, Nackenschirm, Wangenklappen."""
    eis, zier = S.eisen(farbe='#a3a7ab', dunkel='#54575b', rost=.4), S.bronze(farbe='#7d5b34', dunkel='#38261a')
    profil = [(1.06, -.30), (1.08, -.05), (1.03, .25), (.92, .58), (.72, .84), (.42, 1.02), (.0, 1.10)]
    schale = drehteil(profil, 40, deckel=False).verdickt(.06)
    q = np.linspace(-.15, np.pi * .92, 30)
    fuss = np.stack([0 * q, -1.06 * np.cos(q), .02 + 1.10 * np.sin(q)], 1)
    hoch = .38 * np.sin(np.pi * np.linspace(.06, .98, 30))[:, None] ** .6
    grat = gitter(np.stack([fuss + (.07 * (1 - k), 0, 0) + norm(fuss) * k * hoch for k in (0, .5, 1)], 1))
    grat = grat + grat.gespiegelt()
    schirm = bogenblech((-62, 62), ((1.05, 0, .06), (1.12, .16, -.02), (1.14, .36, -.12))).verdickt(.05)
    nacken = bogenblech((105, 255), ((1.06, 0, -.25), (1.08, .02, -.60), (1.20, .16, -.86), (1.36, .34, -.98))).verdickt(.05)
    klappen = []
    for g in (1, -1):
        unten = np.linspace(-1.02, -.78, 26)
        k = bogenblech((g * 52, g * 104), ((1.07, 0, -.20), (1.08, 0, (unten - .20) / 2), (.98, 0, unten)))
        klappen.append(k.verdickt(.05))
    rand = ring(1.07, .040, 40, 7, 1.5).verschoben(0, 0, -.10)
    niete = nieten([(1.09 * np.sin(a), -1.09 * np.cos(a), .06) for a in np.radians(range(0, 360, 24))], .045)
    return [('haube', schale + schirm + nacken + summe(klappen), eis), ('kamm', grat, eis), ('rand', rand + niete, zier)]


def hellebarde():
    """Schwere Hellebarde: Beilblatt, Haken, lange Vierkantspitze, Schaftfedern."""
    eis, hz = S.eisen(farbe='#9a9ea2', dunkel='#46494d', rost=.5), S.holz('#5d4228', '#26170c')
    blatt = [(.0, -.09), (.06, -.10), (.13, -.21), (.200, -.235), (.225, -.12), (.232, 0), (.218, .11), (.165, .205), (.10, .10),
             (.06, .085), (0, .085)]
    n = umriss(blatt, .030, .008)
    n.v[:, 1] *= np.clip(1.08 - n.v[:, 0] / .24, .10, 1)
    haken = umriss([(0, .055), (-.075, .035), (-.150, -.045), (-.185, -.115), (-.125, -.055), (-.070, -.030), (0, -.055)], .020, .006)
    dorn = drehteil([(.024, 0), (.020, .05), (.017, .10), (.001, .44)], 4, deckel=False)
    tuelle = zylinder((0, 0, -.13), (0, 0, .12), .027, .025, 12, .005)
    federn = summe(kasten(.008, .034, .42, .003).verschoben(g * .021, 0, -.30) for g in (1, -1))
    z = 1.02
    return [('blatt', (n + haken).verschoben(0, 0, z), eis),
            ('dorn', dorn.gedreht('z', 45).verschoben(0, 0, z + .11), eis, dict(glatt=False)),
            ('tuelle', (tuelle + federn).verschoben(0, 0, z), S.schwarzstahl(rost=.5)),
            ('schaft', R.stiel(-1.02, z + .05, .020, 0, 9), hz), ('schuh', zylinder((0, 0, -1.10), (0, 0, -1.00), .006, .022, 10), eis),
            ('quaste', R.wickel(z - .62, z - .54, .024, 7), S.tuch(team='haupt'))]


def bau():
    zuege = Gesicht().kantig(.35).wangen(.35, .4).nase(.05, .1, .1)
    fig = Mensch('frau', hoehe=2.0, haut=S.haut('#a87b60', '#8f5544', '#4f3426', .4, .55), formen=zuege, masse={
        'kopf': 1.02, 'hals': (.9, 1.15), 'schluessel': (1.18, 1.2), 'oarm': (1., 1.25), 'uarm': (1., 1.25), 'hand': 1.2, 
        'brust': (1., 1.15, 1.12),
        'bauch': (.95, 1.12, 1.12), 'oschenkel': (.94, 1.15), 'uschenkel': (.94, 1.18), 'fuss': 1.18})
    f = fig.h / 1.8
    eis, leder = S.eisen(farbe='#a3a7ab', dunkel='#54575b', rost=.4), S.leder('#33231a')
    team, futter = S.tuch(team='haupt'), S.tuch('#2a2422', '#110e0d')
    fig.teil('augen', fig.augen, S.auge('#3f3222', '#a39a88'))
    # Strumpfhose, Pluderhose, hohe Stiefel
    hose(fig, S.tuch('#3a3029', '#1a1512', boden=.25), .014, 1.9)
    stiefel(fig, S.leder('#2e1f16', boden=.14), .78, .016, stulpe=.07)
    for q in 'LR':
        a, b = fig.G['oschenkel.' + q]
        pluder(fig, 'hose' + q, a + (b - a) * .05, a + (b - a) * .80, {'oschenkel.' + q: .85, 'huefte': .15}, .178, .130, .092, 9, team,
               futter)
        a, b = fig.G['oarm.' + q]
        pluder(fig, 'aermel' + q, a + (b - a) * .02, a + (b - a) * .98, 'oarm.' + q, .112, .075, .058, 7, team, futter, saat=2)
    # Halbharnisch: Brust, Bauchreifen, Beintaschen, Achseln, Armröhren
    hemd(fig, S.kette('#6b6e72'), .014, .35, .50, .02)
    kuerass(fig, eis, .034, .024, -.10, 44)
    halsberge(fig, eis, .092, .085, .145, .05)
    reifen(fig, eis, .662, .555, 4, .045, ab=.044, beine=.2, nu=56, name='bauchreifen')
    for g in (1, -1):
        reifen(fig, eis, .565, .465, 3, .030, (min(g * 16, g * 74), max(g * 16, g * 74)), .098, .85, 18, f'beintasche{g}',
               S.bronze(farbe='#7d5b34', dunkel='#38261a'))
    fig.teil('gurt', fig.guertel(.664, .036, .012, ab=.040), leder)
    # Feldbinde: breite Schärpe von der rechten Schulter zur linken Hüfte, dort geknotet
    binde = [(-.13, -.02, 1.46), (-.09, -.15, 1.36), (.02, -.17, 1.22), (.12, -.13, 1.10), (.18, .0, 1.03), (.12, .13, 1.08),
             (.0, .16, 1.22), (-.10, .12, 1.38), (-.13, -.02, 1.46)]
    riemen(fig, 'feldbinde', binde, team, .125, .066, n=60)
    enden = fig.rock(.605, .36, weite=.10, falten=8, tiefe=.02, ab=.115, bogen=(66, 112), nu=20, nv=16, zipfel=.05)
    fig.teil('binde_enden', enden, team, schwung=wehen(.04))
    trage(fig, 'huefte', [('knoten', kugel((.045, .055, .045), 12, 8).genarbt(.012, 22), team)], (.235 * f, 0, fig.z(.603)), f)
    schulterplatte(fig, eis, .122, 3, hoch=.030)
    schienen(fig, eis, ('uarm',), .020, .10, .92)
    handschuh(fig, eis, .10, .010)
    stulpen(fig, eis, .045, .078, .15)
    # Sturmhaube, Zopf aus dem Nacken
    m, h = kopfmass(fig)
    trage(fig, 'kopf', sturmhaube(), m + (0, 0, .04) * h, h * 1.14)
    haar = S.haar('#2a1c14', '#5a4030')
    p = [m + v3(*q) * h for q in ((0, 1.00, -.55), (.02, 1.45, -1.0), (.05, 1.75, -1.9), (.10, 1.85, -3.0), (.08, 1.75, -4.0))]
    fig.teil('zopf', kopfgewicht(fig, zopf(p, .024 * f, 8, 80, .5), .8, .25), haar)
    gesicht = (fig.g('kopf', 'kiefer', 'hals') > .4) & (fig.koerper.v[:, 1] < m[1] - .25 * h[1])
    haut_weg(fig, ~gesicht)      # alles außer dem Gesicht steckt in Stoff und Eisen
    gib(fig, 'R', hellebarde(), 1.13)
    ruhe = Haltung().rumpf(1, dreh=6).kopf(4, dreh=-10).bein('L', vor=6, knie=6, seit=11, ein=-10).bein('R', vor=-6, knie=4, seit=9,
        ein=-20)
    ruhe.greif('R', (.52, -.34, -.42), (-.02, -.02, 1), pol=(.8, .6, -.6)).greif('L', (.42, .02, -.72), (-.5, -.75, .1),
        pol=(1, .5, 0)).faust('R').faust('L', .8, .8)
    marsch = Haltung(ruhe).greif('R', (.38, -.42, -.30), (.04, -.24, 1)).arm('L', vor=4, seit=18, beuge=26)
    gang = A.gehen(marsch, 27, 34, vorlage=5, dreh=9, wiegen=4, arme=24)
    schlag = A.rundhieb(ruhe, -.52, 58, 12, .02)
    tod = sterben(fig, ruhe, 'vorn', ((.65, -.65, -.10), (-.25, -1, 0)))
    return Einheit(fig, 2.7, satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6)), schritt=.56)
