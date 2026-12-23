"""Blitzkobold: runzliger, krummer Grubenkobold mit Knollennase und hängenden Ohren. Trägt ein Gestell mit zwei Kupferspulen auf dem Rücken,
aus denen ein Kabel zur zweizinkigen Blitzgabel läuft. Zittert unablässig, trippelt, sticht mit beiden Händen."""
from kit import *
from figuren.teile_e import *


def koboldgesicht():
    """Knollennase, schwere Tränensäcke, breiter eingefallener Mund, fliehendes Kinn, lange hängende Ohren."""
    g = Gesicht().alt(1.2).nase(.55, 1.5, .25, .10).braue(1.0, -.3).kinn(.35, .35, -.1).ohren(1.7, .02, .45)
    g.zug((0, -1.16, -.46), (.30, .34, .24), (0, -.22, -.06))
    g.zug((.34, -.86, -.22), (.20, .28, .10), (0, -.10, -.05))
    return g.zug((.40, -.72, -.80), (.24, .40, .18), (.12, -.04, -.10))


def bau():
    fig = Mensch('mann', hoehe=1.20, haut=S.haut('#80705c', '#7a4c3c', '#3a2c22', .7, .75, falten=1.35), formen=koboldgesicht(), masse={'kopf': (1.58, 1.62, 1.55), 'hals': (.55, 1.0), 'hand': (1.70, 1.60), 'oarm': (1.05, .90), 'uarm': (1.15, 1.05), 'oschenkel': (.66, 1.0), 'uschenkel': (.64, 1.05), 'fuss': (1.55, 1.45), 'brust': (.86, 1.0, 1.1), 'bauch': (.86, 1.08, 1.22), 'schluessel': (.90, 1.0)})
    f = fig.h / 1.8
    fig.teil('augen', fig.augen, S.auge('#a8b8e8', '#b0a48c', 1.1))
    leder = S.leder('#4d3826', '#20150d')
    dunkel = S.leder('#33251b')
    cu = kupfer()
    eisen = S.eisen(rost=1., farbe='#7c7873', dunkel='#3c3835')
    # Kittel in Teamfarbe, Schurz und Gurte aus Leder, geflickte Hose
    tuch = S.tuch(team='haupt', dreck=.8)
    hose(fig, S.tuch('#4a4236', '#221d16', boden=.2), .022, 1.55)
    hemd(fig, tuch, .024, .80, .50, .01)
    fig.teil('kittel', fig.rock(.60, .30, weite=.17, falten=7, tiefe=.026, ab=.030, zipfel=.10, nu=72, nv=14), tuch, schwung=wehen(.03))
    v = fig.koerper.v
    latz = (fig.g('brust', 'bauch', 'huefte') > .5) & (np.abs(v[:, 0]) < .105 * f) & (v[:, 1] < 0) & (v[:, 2] > fig.z(.56)) & (v[:, 2] < fig.z(.76))
    fig.teil('latz', fig.huelle(latz, .044, .012, 6), leder)
    fig.teil('schurz', fig.rock(.60, .24, weite=.17, falten=3, tiefe=.012, ab=.044, bogen=(-38, 38), nu=26, nv=14, zipfel=.03), leder, schwung=wehen(.02))
    fig.teil('gurt', fig.guertel(.598, .070, .018, ab=.046), dunkel)
    # Kopf: weiße Büschel, die der Strom in alle Richtungen treibt
    haar = S.haar('#a9a498', '#dcd8cc')
    schopf(fig, haar, lambda q: (q[:, 2] > -.50) & (q[:, 2] < .38) & (q[:, 1] > .05), .15, .0042, 620, (0, .8, .25), .25, .18, .55, 1, 'haarkranz', 30)
    schopf(fig, haar, BRAUEN, .075, .0045, 130, (0, -.3, 1), .05, .4, .5, 2, 'brauen', 12)
    schopf(fig, haar, lambda q: (np.abs(q[:, 0]) < .55) & (q[:, 2] < -.88) & (q[:, 1] < -.35), .12, .0042, 200, (0, -.3, -1), .4, .22, .4, 4, 'kinnhaar', 9)
    # Rückengestell: Rahmen, zwei Spulen mit Kugeln, Sammelkasten; alles starr an der Brust
    b0 = fig.G['brust'][0] + (0, .235 * f, -.06 * f)
    teile = []
    spitzen = []
    rahmen = kasten(.44, .055, .06, .012).verschoben(0, .02, -.04) + kasten(.40, .045, .05, .01).verschoben(0, .0, .30) + kasten(.055, .05, .50, .01).verschoben(.15, -.02, .12) + kasten(.055, .05, .50, .01).verschoben(-.15, -.02, .12)
    teile.append(('rahmen', rahmen, S.holz('#4e3b29')))
    teile.append(('kasten', kasten(.30, .17, .15, .02).verschoben(0, .085, .02), eisen))
    kabel = LEER
    for g in (1, -1):
        s = rot('y', g * 15)
        fuss = v3(g * .125, .10, .09)
        hoch = .60 if g > 0 else .52
        kern = drehteil([(.030, 0), (.030, hoch - .05), (.020, hoch), (.012, hoch + .05)], 12)
        spule = sum((ring(.052, .0145, 20, 7).verschoben(0, 0, .055 + .0275 * i) for i in range(int((hoch - .12) / .0275))), LEER)
        scheiben = sum((drehteil([(.030, z), (.078, z + .003), (.078, z + .018), (.030, z + .022)], 20) for z in (.018, hoch - .055)), LEER)
        kugel_ = kugel(.052, 16, 12, (0, 0, hoch + .075))
        teile += [('kern', kern.matrix(s, fuss), dunkel), ('spule', (spule + kugel_).matrix(s, fuss), cu), ('scheiben', scheiben.matrix(s, fuss), S.glatt('#a89f8c', .4))]
        spitzen.append(b0 + (fuss + s @ v3(0, 0, hoch + .10)) * f * 1.18)
        kabel = kabel + rohr([fuss + (0, .03, .02), fuss + (g * .09, .06, -.02), v3(g * .14, .16, -.03), v3(g * .10, .17, .03)], .012, 7, 14)
    teile.append(('kabel', kabel, dunkel))
    trage(fig, 'brust', teile, b0, 1.18 * f)
    # Tragriemen über die Schultern
    hals = fig.G['hals'][0]
    for g in (1, -1):
        fig.starr('riemen', rohr([hals + v3(g * x, y, z) * f for x, y, z in ((.13, .22, -.04), (.135, .08, .045), (.135, -.08, .015), (.135, -.175, -.13), (.13, -.185, -.30), (.17, -.05, -.40), (.15, .20, -.36))], .026 * f, 8, 40, .4), 'brust', dunkel)
    handschuh(fig, dunkel, .42, .014)
    # Blitzgabel: kurzer Schaft, Isolator, zwei gebogene Zinken; das Kabel hängt vom Schaft zurück zum Kasten
    z1 = .62
    zinken = LEER
    for g in (1, -1): zinken = zinken + rohr([(0, 0, z1 - .02), (g * .115, 0, z1 + .06), (g * .150, 0, z1 + .24), (g * .095, 0, z1 + .50)], [.024, .023, .019, .003], 9, 18)
    gabel = [('schaft', R.stiel(-.46, z1, .021), S.holz('#5a4430')), ('zinken', zinken + zylinder((0, 0, z1 - .16), (0, 0, z1 + .01), .030, .026, 12, .005), cu), ('wicklung', R.wickel(z1 - .15, z1 - .03, .032, 8), cu), ('isolator', sum((drehteil([(.026, 0), (.055, .010), (.055, .020), (.026, .034)], 18).verschoben(0, 0, z1 - .24 + .045 * i) for i in range(2)), LEER), S.glatt('#a89f8c', .4)), ('heft', R.wickel(-.10, .10, .024, 10) + R.wickel(.20, .36, .024, 8), dunkel)]
    k = 1.16 * f * 1.25
    vorher = len(fig.teile)
    gib(fig, 'R', gabel, k)
    fallenlassen(fig, fig.teile[vorher:], 'R', (-.8, -.6), (-.05, 0))
    null = Haltung()
    null.boden = False
    c, M = fig.griff('R', null)

    def an_gabel(x, y, z):
        """Ort an der Gabel in der Ruhelage der Hand."""
        return (c + M @ (v3(x, y, z) * k) - fig.ts['hand.R']) @ fig.R['hand.R']

    ende, kasten_ = an_gabel(0, 0, -.45), b0 + v3(.16, .10, .02) * f
    kabellauf(fig, ende, kasten_, .013 * f, dunkel)
    zl, zr, zm = an_gabel(.097, 0, z1 + .49), an_gabel(-.097, 0, z1 + .49), an_gabel(0, 0, z1 + .06)
    blitze(fig, [('brust', spitzen[0], 'brust', spitzen[1], .0045, .035, .85), ('brust', spitzen[0], None, spitzen[0] + v3(.12, .06, .12) * f, .0035, .03, .5), ('brust', spitzen[1], None, spitzen[1] + v3(-.12, .05, .12) * f, .0035, .03, .5), ('hand.R', zl, 'hand.R', zr, .0042, .022, .9), ('hand.R', zm, 'hand.R', zl, .0035, .022, .5)], saat=8)
    blitze(fig, [('hand.R', z, None, z + (an_gabel(0, 0, z1 + .90) - an_gabel(0, 0, z1 + .49)), .0055, .035, 1.) for z in (zl, zr)], name='entladung', schluessel='strahl', grund=0., saat=30)

    ruhe = Haltung().rumpf(32, dreh=4).kopf(-30).bein('L', vor=36, knie=52, seit=14, ein=-18).bein('R', vor=20, knie=50, seit=14, ein=-18)
    ruhe.greif('R', (.02, -.46, -.42), (-.42, -.22, .95), pol=(1, .7, -.1)).mitgreifen('L', .30, pol=(1, .4, -.3)).faust('R').faust('L')
    stoesse = np.random.default_rng(9).uniform(-1, 1, (8, 4))

    def beben(h, t, k):
        """Das Zittern: Kopf, Rumpf und Gabel rucken gegeneinander."""
        a, b, c, d = stoesse[int(t * 8 + .01) % 8] * k
        h.dreh('kopf', 'z', a * 5).dreh('kopf', 'y', b * 5).dreh('brust', 'y', c * 2.5).dreh('oarm.L', 'x', d * 2)
        h.ik['R']['ort'] = h.ik['R']['ort'] + np.array([c, d, a]) * .016
        return h

    def stehen(t): return beben(A.stehen(ruhe, 2.)(t), t, 1.)

    def trippeln(t):
        """Kurze, hastige Schritte mit schaukelndem Gestell."""
        return beben(A.gehen(ruhe, 27, 46, vorlage=6, dreh=8, wiegen=9, seit=12, beuge=34, rahmen=.03, wind=.05)(t), t, .7)

    zurueck = Haltung(ruhe).rumpf(16, dreh=-34).kopf(-18, dreh=30).bein('L', vor=34, knie=40, seit=14, ein=-18).bein('R', vor=0, knie=58, seit=14, ein=-26)
    zurueck.greif('R', (.42, .16, -.30), (-.32, -.90, .42), pol=(.7, 1, .2)).mitgreifen('L', .32, pol=(1, .1, -.5))
    zurueck.extra.update(blitz=1.8)
    stich = Haltung(ruhe).rumpf(38, dreh=26).kopf(-32, dreh=-18).bein('L', vor=62, knie=60, seit=12, ein=-14).bein('R', vor=-22, knie=30, seit=14, ein=-22)
    stich.greif('R', (-.12, -.66, .02), (-.10, -.80, .60), pol=(1, .5, .0)).mitgreifen('L', .32, pol=(1, .1, -.5))
    stich.extra.update(blitz=2., strahl=1.4)
    ausholen, stechen = A.folge((0, ruhe), (1, zurueck)), A.folge((0, zurueck), (.34, stich), (.62, stich), (1, misch(stich, ruhe, .75)))
    nur_sichtbar(fig, 'oarm.L', 'oarm.R', 'uschenkel.L', 'uschenkel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R', ab_elle=0)
    bodenhaftung(fig)
    return Einheit(fig, 1.40, satz(stehen(0), trippeln, (lambda t: beben(ausholen(t), t, .6 + 1.2 * t), stechen), A.fallen(ruhe, 'vorn'), (4, 8, 4, 5, 6)) | {'idle': (4, stehen)}, schritt=.55)


def kabellauf(fig, ende, start, r, stoff, nu=7, nv=20):
    """Durchhängendes Kabel vom Kasten am Rücken zum Schaftende in der Hand; folgt beiden Enden."""
    W = np.linspace(0, TAU, nu, endpoint=False)
    T = np.linspace(0, 1, nv)
    netz = gitter(np.array([[(np.cos(a) * r, np.sin(a) * r, t * .5) for t in T] for a in W]), True)

    def schwung(ruhe, v, h, phase):
        A_, B_ = fig.punkt('brust', start), fig.punkt('hand.R', ende)
        P = kurve([A_, A_ + (B_ - A_) * .35 + v3(.10 * fig.h, 0, -.10 * fig.h), A_ + (B_ - A_) * .75 + v3(.04 * fig.h, 0, -.10 * fig.h), B_], nv)
        P[:, 2] = np.maximum(P[:, 2], .02)
        z = norm(np.gradient(P, axis=0))
        e1 = norm(np.cross(z, v3(.3, .2, .9)))
        e2 = np.cross(z, e1)
        return (P[None] + (np.cos(W)[:, None, None] * e1 + np.sin(W)[:, None, None] * e2) * r).reshape(-1, 3) - v
    return fig.starr('kabel', netz, 'brust', stoff, schwung=schwung)
