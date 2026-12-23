"""Sturmmagier: hagerer, langer Mann, dem jede Entladung das Haar zu Berge stehen lässt. Langer Wettermantel mit Schößen, Kupferringe um die Unterarme,
mannshoher Blitzableiter aus Kupfer. Läuft weit vorgebeugt, reckt den Stab in den Himmel und reißt den Blitz auf den Gegner herab."""
from kit import *
from figuren.teile_e import *


def blitzstab(cu, holz, porzellan):
    """Dreizinkiger Blitzableiter: Schaft, Isolatoren, Kupferwicklung, gebogene Fangspitzen um eine Fangstange. Griff im Ursprung."""
    z1 = .88
    schaft = R.stiel(-.80, z1, .017)
    huelse = zylinder((0, 0, z1 - .30), (0, 0, z1 + .02), .023, .021, 12, .004) + zylinder((0, 0, -.82), (0, 0, -.70), .010, .022, 10)
    wicklung = R.wickel(z1 - .27, z1 - .07, .026, 15)
    glocken = sum((drehteil([(.020, 0), (.056, .012), (.060, .022), (.036, .034), (.022, .046)], 20, deckel=False).verschoben(0, 0, z) for z in (z1 - .02, z1 + .035, z1 + .09)), LEER)
    fang = zylinder((0, 0, z1), (0, 0, z1 + .20), .013, .012, 8) + drehteil([(.014, .18), (.016, .22), (.004, .52), (.0005, .56)], 8).verschoben(0, 0, z1)
    for a in (0, 120, 240):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        fang = fang + rohr([(0, 0, z1 + .13), (.10 * c, .10 * s, z1 + .16), (.150 * c, .150 * s, z1 + .27), (.115 * c, .115 * s, z1 + .43)], [.014, .013, .011, .002], 8, 16)
    return [('schaft', schaft, holz), ('fang', huelse + fang, cu), ('wicklung', wicklung, cu), ('glocken', glocken, porzellan)], z1


def bau():
    zuege = ernst(Gesicht().wangen(1.15, .9).nase(.35, -.15, .30).kinn(.4, -.1, .5), 1.4, .45)
    fig = Mensch('mann', hoehe=1.88, haut=S.haut('#a98a78', '#85584c', '#4f3a34', .4, .5, falten=.55), formen=zuege, masse={'kopf': (1.18, 1.10), 'hals': (1.1, .9), 'hand': 1.38, 'oarm': (1.05, .98), 'uarm': (1.06, 1.), 'brust': (1., .98), 'bauch': (1., .92), 'schluessel': (1.02, 1.), 'oschenkel': (.98, .95), 'uschenkel': (.98, 1.), 'fuss': 1.18})
    f = fig.h / 1.8
    bemalen(fig, [((.46, -.90, .07), (.27, .5, .17), '#2c1c1a', .8), ((.68, -.6, -.42), (.22, .5, .34), '#4a302a', .5)])
    fig.teil('augen', fig.augen, S.auge('#8fa8f0', '#a8a4a0', 1.5))
    cu = kupfer()
    leder = S.leder('#3a2c24', '#17100c')
    # Wams und Hose dunkel, hohe Stiefel, darüber der Mantel in Teamfarbe mit langen, hinten geteilten Schößen
    hemd(fig, S.tuch('#3b3a40', '#1b1a1e'), .014, 1.5, .47, .02)
    hose(fig, S.leder('#2f2824'), .012, 1.6)
    stiefel(fig, S.leder('#3b2a1e', boden=.10), .85, .016, stulpe=.07)
    mantel = S.tuch(team='haupt')
    v = fig.koerper.v
    rumpf = (fig.g('brust', 'bauch', 'huefte', 'schluessel.L', 'schluessel.R', 'oschenkel.L', 'oschenkel.R') > .5) & (v[:, 2] > fig.z(.56)) & (v[:, 2] < fig.G['hals'][0][2] + .01 * f)
    rumpf &= ~((np.abs(v[:, 0]) < (.030 + .10 * glattstufe(.70, .84, v[:, 2] / fig.h)) * f) & (v[:, 1] < 0))
    for q in 'LR': rumpf |= (fig.g('oarm.' + q) > .4) & (fig.laengs('oarm.' + q) < 1.05) | (fig.g('uarm.' + q) > .4) & (fig.laengs('uarm.' + q) < .22)
    fig.teil('mantel', fig.huelle(rumpf, .030, .010, 7), mantel, fein=1)
    for name, bogen, saat in (('schoss_l', (16, 176), 2), ('schoss_r', (184, 344), 5)):
        fig.teil(name, fig.rock(.60, .13, weite=.20, falten=6, tiefe=.030, ab=.036, bogen=bogen, zipfel=.09, nu=60, nv=22, saat=saat, beine=.9), mantel, schwung=wehen(.055))
    # Lederkoller über Schultern und Brust
    koller = (fig.g('brust', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'hals') > .5) & (v[:, 2] < fig.G['hals'][0][2] + .02 * f) & (v[:, 2] > fig.G['oarm.L'][0][2] - .085 * f)
    for q in 'LR': koller &= ~((fig.g('oarm.' + q) > .5) & (fig.laengs('oarm.' + q) > .26))
    fig.teil('koller', fig.huelle(koller, .046, .012, 8), leder, fein=1)
    fig.teil('gurt', fig.guertel(.600, .060, .014, ab=.050), leder)
    trage(fig, 'huefte', [('schnalle', kasten(.075, .016, .070, .006), cu)], (0, fig.G['bauch'][0][1] - .165 * f, fig.z(.600)), f)
    # aufgestellter Kragen
    hals = fig.G['hals'][0]
    P = np.zeros((40, 7, 3))
    for i, a in enumerate(np.radians(np.linspace(38, 322, 40))):
        for j, t in enumerate(np.linspace(0, 1, 7)):
            hoch = .115 + .055 * max(0, -np.cos(a))
            r = .092 + .050 * t ** 1.5
            P[i, j] = hals + v3(np.sin(a) * r, .008 - np.cos(a) * r * 1.05, -.030 + hoch * t) * f
    kragen = gitter(P)
    kragen.f = [q[::-1] for q in kragen.f]
    fig.starr('kragen', kragen.verdickt(-.010 * f), 'brust', leder)
    # Brustgurt
    riemen = [hals + v3(x, y, z) * f for x, y, z in ((-.115, -.125, -.06), (.0, -.172, -.21), (.125, -.130, -.36), (.165, .02, -.40), (.09, .145, -.33), (-.05, .150, -.16), (-.13, .06, .0), (-.115, -.125, -.06))]
    fig.starr('riemen', rohr(riemen, .022 * f, 8, 60, .35, False), 'brust', leder)
    # Kupferringe um die Unterarme
    for q in 'LR':
        a, b = fig.G['uarm.' + q]
        ax = richt(a, b)
        ringe = LEER
        for i, t in enumerate(np.linspace(.30, .90, 11)): ringe = ringe + ring((.0520 - .014 * t) * f, .0075 * f, 20, 6).matrix(ausrichten((0, 0, 1), ax + (.05 * (-1) ** i, 0, .04)), a + (b - a) * t)
        fig.starr('ringe' + q, ringe, 'uarm.' + q, cu)
    handschuh(fig, leder, .10, .008)
    # Haar: langes Grau, vom Strom nach oben und hinten gerissen, hohe Stirn; Kinnbart, gesträubte Brauen
    haar = S.haar('#8d8a88', '#cfccc8')
    schopf(fig, haar, lambda q: (q[:, 2] > .42) & (q[:, 1] > -.42) & (q[:, 2] - .5 * q[:, 1] > .30), .30, .0052, 950, (0, .42, 1), -.10, .22, .30, 3, 'schopf', 44)
    schopf(fig, haar, lambda q: (q[:, 2] > -.35) & (q[:, 2] < .55) & (q[:, 1] > .10), .25, .0052, 750, (0, 1, .75), -.05, .24, .45, 4, 'nackenhaar', 38)
    schopf(fig, haar, BRAUEN, .034, .0042, 150, (0, -.6, .15), .2, .3, .9, 5, 'brauen', 12)
    schopf(fig, haar, lambda q: (np.abs(q[:, 0]) < .22) & (q[:, 2] < -.76) & (q[:, 1] < -.55), .13, .0042, 170, (0, -.25, -1), .4, .15, .2, 6, 'kinnbart', 6)
    # Stab
    stab, z1 = blitzstab(cu, S.holz('#4a3a2c', '#1c140e'), S.glatt('#b9b1a0', .35))
    k = 1.12
    vorher = len(fig.teile)
    gib(fig, 'R', stab, k)
    fallenlassen(fig, fig.teile[vorher:], 'R', (.35, .95), (-.12, 0))
    null = Haltung()
    null.boden = False
    c, M = fig.griff('R', null)

    def am_stab(x, y, z):
        """Ort am Stab (Stabmaße) in der Ruhelage der Hand."""
        return (c + M @ (v3(x, y, z) * k) - fig.ts['hand.R']) @ fig.R['hand.R']

    spitze = am_stab(0, 0, z1 + .54)
    zinken = [am_stab(.115 * np.cos(a), .115 * np.sin(a), z1 + .43) for a in np.radians((0, 120, 240))]
    fuss = am_stab(0, 0, z1 + .15)
    hand = {q: fig.G['hand.' + q][1] for q in 'LR'}
    strecken = [('hand.R', z, 'hand.R', spitze, .0050, .03, .65) for z in zinken] + [('hand.R', fuss, 'hand.R', zinken[0], .0045, .04, .5)]
    strecken += [('hand.R', spitze, None, spitze + (spitze - fuss) * .55 + v3(.06, 0, 0) * s, .0050, .05, .6) for s in (1, -1)]
    links = fig.Q0['hand.L'].T
    strecken += [('hand.L', hand['L'], None, hand['L'] + links @ v3(*p) * f, .0045, .035, .7) for p in ((-.06, -.12, -.20), (.08, .05, -.22), (-.10, .10, -.10))]
    strecken += [('uarm.L', fig.G['uarm.L'][0] * .4 + fig.G['uarm.L'][1] * .6 + v3(.05, 0, 0) * f, 'hand.L', hand['L'], .0040, .035, .5)]
    blitze(fig, strecken, saat=3)
    # der eingefangene Blitz fährt beim Ausholen aus der Höhe in die Fangspitze (extra 'fang')
    blitze(fig, [('hand.R', spitze, 'welt', (.10, .05, .85), .0085, .045, 9.)], name='fangblitz', schluessel='fang', grund=0., saat=21)

    ruhe = Haltung().rumpf(9, dreh=16).kopf(-6, dreh=-12).bein('L', vor=20, knie=18, seit=7, ein=-10).bein('R', vor=-12, knie=14, seit=8, ein=-22)
    ruhe.greif('R', (.30, -.56, -.30), (.16, -.34, 1), pol=(.9, .5, -.5)).greif('L', (.26, -.50, -.36), (.75, -.35, .5), pol=(.9, .6, -.5)).faust('R').faust('L', .22, .15)

    def rennen(t):
        """Weit vorgebeugt, Stab wie einen Speer waagrecht an der Hüfte."""
        lauf = Haltung(ruhe).rumpf(16, dreh=10).kopf(-10, dreh=-8).greif('R', (.26, -.18, -.52), (.08, -.80, .66), pol=(.8, 1, .0)).greif('L', (.24, -.42, -.30), (.5, -.4, .7), pol=(.8, 1, -.3))
        h = A.gehen(lauf, 40, 72, vorlage=16, dreh=12, wiegen=3, rahmen=.10, wind=.16)(t)
        h.ik['L']['ort'] = h.ik['L']['ort'] + np.array([0, .16 * np.sin(TAU * t), .05 * np.sin(TAU * t)])
        return h

    fang = Haltung(ruhe).rumpf(-14, dreh=-10).kopf(-20, dreh=0).bein('L', vor=10, knie=4, seit=9).bein('R', vor=-12, knie=6, seit=9, ein=-20)
    fang.greif('R', (.10, -.10, .97), (.02, -.04, 1), pol=(1, .2, -.2)).greif('L', (.52, -.35, -.52), (.6, -.6, .3), pol=(.7, 1, -.2)).faust('L', .05, .05)
    fang.extra.update(blitz=1.6, fang=1.)
    herab = Haltung(ruhe).rumpf(20, dreh=26).kopf(-12, dreh=-20).bein('L', vor=42, knie=44, seit=8).bein('R', vor=-34, knie=14, seit=8, ein=-20)
    herab.greif('R', (-.02, -.94, .06), (-.04, -1, .10), pol=(.9, .2, -.5)).greif('L', (.62, .28, -.10), (.5, .3, .6), pol=(.5, 1, -.3)).faust('L', .2, .1)
    herab.extra.update(blitz=2.2, wind=-.06)
    mitte = misch(fang, herab, .5).greif('R', (.10, -.62, .72), (.02, -.55, .85), pol=(1, .2, -.3))
    mitte.extra.update(fang=.0, blitz=1.8)
    nur_sichtbar(fig)
    ueber_den_schenkeln(fig, schoss=.018)
    bodenhaftung(fig)
    return Einheit(fig, 2.2, satz(ruhe, rennen, (A.folge((0, ruhe), (1, fang)), A.folge((0, fang), (.18, mitte), (.40, herab), (.60, herab), (1, misch(herab, ruhe, .75)))), A.fallen(ruhe, 'hinten')), schritt=.80)

