"""Kriegspriesterin: ältere Ordensfrau, Harnisch über dem Habit, Schleier, matter Metallreif hinter dem Haupt;
Streitkolben rechts, Weihrauchfass an Ketten links."""
from kit import *
from figuren.teile_a import *


def strahlenreif():
    """Nimbus aus dunkler Bronze im Einheitskopf, steht hinter dem Haupt."""
    zier = S.bronze(farbe='#94703f', dunkel='#4a3218', rost=.25)
    reif = ring(1.62, .060, 48, 8, 1.4) + ring(1.30, .035, 44, 6)
    zacken = summe(zylinder((1.64 * np.cos(a), 1.64 * np.sin(a), 0), (r * np.cos(a), r * np.sin(a), 0), .060, .012, 6)
                   for a, r in ((np.radians(-60 + i * 25), 2.10 if i % 2 else 1.92) for i in range(13)))
    stege = summe(zylinder((1.30 * np.cos(a), 1.30 * np.sin(a), 0), (1.62 * np.cos(a), 1.62 * np.sin(a), 0), .035, .035,
                           6) for a in np.radians(np.arange(-60, 241, 25)))
    halter = zylinder((0, -1.62, 0), (0, -.75, -.45), .06, .06, 6)
    return [('nimbus', (reif + zacken + stege + halter).gedreht('x', 90), zier)]


def rauchfass():
    """Durchbrochenes Weihrauchfass an drei Ketten; Aufhängung im Ursprung (die ersten Punkte sind der Haltering)."""
    zier, L = S.bronze(farbe='#8a6636', dunkel='#3d2a18', rost=.3), .46
    halt = ring(.018, .005, 12, 6).gedreht('x', 90)
    ketten = []
    for a in np.radians((90, 210, 330)):
        e = v3(np.cos(a) * .058, np.sin(a) * .058, -L + .02)
        for i, t in enumerate(np.linspace(.03, .97, 15)):
            ketten.append(ring(.0125, .0036, 8, 5).skaliert(.7, 1, 1).gedreht('y', 90).gedreht('x', 90).gedreht('z',
                90 * (i % 2)).verschoben(e * t))
    schale = drehteil([(0, -.080), (.026, -.078), (.030, -.066), (.056, -.045), (.068, -.012), (.064, .004)], 20).verschoben(0, 0, -L)
    deckel = drehteil([(.066, .010), (.060, .034), (.040, .058), (.020, .072), (.018, .090), (.0, .104)], 20, deckel=False).verschoben(0, 0,
        -L)
    fuss = drehteil([(0, -.112), (.034, -.110), (.036, -.100), (.014, -.080), (0, -.078)], 16).verschoben(0, 0, -L)
    rand = ring(.069, .006, 24, 6).verschoben(0, 0, -L + .006)
    glut_ = summe(kasten(.012, .006, .024, .002).verschoben(0, -.062, -.020).gedreht('z', a).verschoben(0, 0, -L) for a in range(0, 360,
        36))
    return halt + summe(ketten) + schale + deckel + fuss + rand, glut_


def bau():
    zuege = Gesicht().alt(.65).kinn(.15, .05, .1).nase(.15, 0, .15)
    fig = Mensch('frau', hoehe=1.74, haut=S.haut('#b79a82', '#9a6a54', '#624a3a', .5, .55, falten=.5), formen=zuege, masse={
        'kopf': 1.18, 'hals': (.8, 1.1), 'hand': 1.3, 'oarm': (.98, 1.15), 'uarm': (.98, 1.15), 'brust': (1., 1.08, 1.08),
        'schluessel': (1.08, 1.1), 'fuss': 1.15})
    f = fig.h / 1.8
    habit, leinen, team = S.tuch('#574d42', '#2b2520', boden=.35), S.tuch('#b3a68e', '#75684f', dreck=.7), S.tuch(team='haupt')
    eis, leder, zier = S.eisen(farbe='#9a9da1', dunkel='#505357', rost=.5), S.leder('#3a281b'), S.bronze(farbe='#8a6636', dunkel='#3d2a18')
    fig.teil('augen', fig.augen, S.auge('#56656a', '#a59c8c'))
    # Habit: Unterkleid, weiter Rock, Skapulier in Teamfarbe
    hemd(fig, habit, .016, 1.55, .50, .02)
    fig.teil('habit', fig.rock(.62, .025, weite=.17, falten=11, tiefe=.028, ab=.026, nu=96, nv=22, zipfel=.015), habit,
             schwung=faellt(fig, .03, .018))
    for a, b in ((-34, 34), (146, 214)):
        bahn = fig.rock(.625, .085, weite=.185, falten=11, tiefe=.024, ab=.046, bogen=(a, b), nu=28, nv=22, zipfel=.03)
        fig.teil(f'skapulier{a}', bahn, team, schwung=faellt(fig, .035, .034))
    stiefel(fig, S.leder('#2c1d13', boden=.12), .35)
    # Weite Ärmel über dem Unterarm
    for q in 'LR':
        a, b = fig.G['uarm.' + q]
        n = drehteil([(.060, -.05), (.064, .07), (.080, .15), (.098, .215)], 26, deckel=False).verdickt(.006).genarbt(.006, 14, 3)
        fig.starr('aermel' + q, n.skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a), 'uarm.' + q, habit)
    # Harnisch
    kuerass(fig, eis, .030, .010, .15, 40)
    halsberge(fig, eis, .088, .050, .135, .045)
    schulterplatte(fig, eis, .108, 3, hoch=.010)
    handschuh(fig, eis, .10, .010)
    fig.teil('gurt', fig.guertel(.612, .050, .014, ab=.044), leder)
    trage(fig, 'huefte', [('schnalle', kugel((.030, .014, .030), 12, 8), zier)], vorn(fig, .612, .062), f)
    flamme = [(0, -.70), (.30, -.56), (.44, -.28), (.40, .02), (.24, .30), (.20, .52), (.06, .36), (.02, 1.05), (-.18, .56), (-.34, .22), (-.46, -.08), (-.40, -.40), (-.24, -.62)]
    kreis = ring(.044, .007, 22, 7).gedreht('x', 90) + umriss([(x * .036, z * .036) for x, z in flamme], .012, .002)   # Orden der Flamme
    p, a = auf_rumpf(fig.teile[[t.name for t in fig.teile].index('kuerass')].netz, 0, fig.z(.765))
    trage(fig, 'brust', [('zeichen', kreis, zier)], p[0] + a[0] * .010 * f, f)
    # Gebinde, Schleier, Nimbus
    helm(fig, 'haube', leinen, zu=1.25)
    kapuze(fig, team, 1.20, .15, .05)
    mantel(fig, team, .80, .47, .34, .50, .05, .035, 0, (.55, .10), .03, 4, 'schleier', 40, 16, falten=5, zipfel=.05)
    m, h = kopfmass(fig)
    scheitel = drehteil([(1.03, .72), (.93, .90), (.76, 1.05), (.52, 1.18), (.27, 1.265), (0, 1.29)], 34, deckel=False).verdickt(.03)
    trage(fig, 'kopf', [('scheitel', scheitel, team)], m, h * 1.20 * (1, 1.08, 1))      # die Kapuze ist oben vorn offen
    trage(fig, 'kopf', strahlenreif(), m + (0, 1.38, .20) * h, h.mean() * 1.12)
    haut_weg(fig, fuesse(fig) | (fig.g('brust', 'bauch', 'huefte', 'oschenkel.L', 'oschenkel.R') > .6))
    gib(fig, 'R', R.streitkolben(.80, .070, blaetter=7, griff=.22, eis=S.eisen(farbe='#84888c', dunkel='#3c3e42', rost=.6)), 1.32)
    # Das Fass hängt in Ruhelage unter der linken Faust und bleibt in jeder Haltung lotrecht
    c, _ = fig.griff('L', Haltung())
    c0 = (c - fig.ts['hand.L']) @ fig.R['hand.L']
    fass_, glut_ = rauchfass()
    fass_, glut_ = fass_.skaliert(1.35), glut_.skaliert(1.35)
    halt = ring(.018, .005, 12, 6).gedreht('x', 90).skaliert(1.35)
    fig.starr('rauchfass', fass_.verschoben(c0), 'hand.L', zier, schwung=haengend(11, .02, 72))
    fig.starr('glut', (halt + glut_).verschoben(c0), 'hand.L', S.glut('#c4501a', '#ffb060', 2.5), schwung=haengend(11, .02, 72))
    ruhe = Haltung().rumpf(4, dreh=8).kopf(2, dreh=-6).bein('L', vor=10, knie=10, seit=5).bein('R', vor=-6, knie=8, seit=6)
    ruhe.greif('R', (.32, -.34, -.62), (.30, -.62, .62)).greif('L', (.22, -.66, -.10), (-.2, -.45, .9),
                                                               pol=(.8, .3, -.9)).faust('R').faust('L')
    gang = A.gehen(ruhe, 19, 22, vorlage=3, dreh=5, wiegen=2, rahmen=.04)
    schlag = A.hieb(ruhe, hoch=(.42, .12, .78), tief=(-.12, -.84, -.20), stiel_tief=(-.25, -.95, -.05), dreh=30, vor=16)
    tod = sterben(fig, ruhe, 'seite', ((.80, -.35, -.10), (.5, -1, 0)), ((.70, -.55, -.05), (0, -1, .1)))
    return Einheit(fig, 2.2, satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6)), schritt=.45)
