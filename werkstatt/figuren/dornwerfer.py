"""Speergoblin: sehniger Werfer mit Borstenkamm, Knochenschmuck, erhobenem Wurfspeer und Speerköcher auf dem Rücken."""
from kit import *
from figuren.teile_f import *


def wurfspeer(laenge=1.05, griff=.52, saat=0, krumm=.004):
    """Grober Wurfspeer: Widerhakenspitze unten (-z), Fetzen in Teamfarbe am Ende."""
    z = laenge - griff
    spitze = umriss([(0, -.20), (.030, -.05), (.052, .03), (.016, -.005), (.012, .05), (-.012, .05), (-.016, -.005), (-.052, .03), (-.030, -.05)], .014, .006).verschoben(0, 0, -z)
    wimpel = gitter(np.array([[(.012 + .11 * u, .02 * np.sin(u * 5 + saat), griff - .06 - .075 * v - .05 * u) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 7)])).verdickt(.004)
    return [('spitze', spitze, S.eisen(rost=1., dunkel='#33302c')), ('schaft', R.stiel(-z, griff, .014, knorrig=krumm, saat=saat), S.holz('#6a4c30')),
            ('bund', R.wickel(-z - .02, -z + .05, .016, 6) + R.wickel(-.05, .06, .015, 7), S.leder('#33221a')), ('wimpel', wimpel, S.tuch(team='haupt'))]


def koecher(fig, n=4, k=1.):
    """Fellköcher quer auf dem Rücken, daraus ragen Speere."""
    c = fig.G['brust'][1] * (0, 1, 1)
    hinten = fig.koerper.v[fig.g('brust') > .5][:, 1].max()
    ort = np.array([-.01, hinten + .055 * k, c[2] - .02 * k])
    M = rot('y', -24) @ rot('x', 10)
    huelse = drehteil([(.030, -.30), (.055, -.27), (.066, .0), (.078, .16), (.070, .165)], 16)
    rand = ring(.076, .012, 18, 6).verschoben(0, 0, .15) + ring(.070, .010, 18, 6).verschoben(0, 0, -.02)
    tuch_ = drehteil([(.073, .015), (.079, .06), (.081, .11), (.078, .14)], 18, deckel=False).verdickt(-.006)
    R.trage(fig, 'brust', [('koecher', huelse, S.leder('#4a3422')), ('koecherrand', rand, S.leder('#2a1c12')), ('koechertuch', tuch_, S.tuch(team='haupt'))], ort, k, M)
    for i in range(n):
        a = i / n * TAU + .5
        for nm, z, st in wurfspeer(.95, .30, i, .002)[:3]:
            z = z.gedreht('x', 180).gedreht('x', -9 * np.sin(a)).gedreht('y', 9 * np.cos(a)).verschoben(.030 * np.cos(a), .030 * np.sin(a), .04 + .05 * (i % 2))
            R.trage(fig, 'brust', [(nm, z, st)], ort, k, M)


def speergoblin(hoehe=1.3, fein=1, saat=0, haut=None, im_korb=False):
    """Der Werfer selbst. im_korb: vereinfacht und ohne Beine, als Besatzung im Korb des Ogers. → (Figur, Ruhehaltung)"""
    k = hoehe / 1.3
    masse = {'oarm': (1.16, .86), 'uarm': (1.24, .92), 'oschenkel': (.82, .84), 'uschenkel': (.86, .90), 'brust': (.90, .90), 'bauch': (.95, .86, .92), 'hals': (.95, .9)}
    fig = goblin(hoehe, haut or wichthaut('#5e5832', '#867a4c', '#292916', '#7a4a30'), masse=masse, fein=fein, saat=saat, hauer=.10)
    fig.teil('gurt', fig.guertel(.555, .045, ab=.034), S.leder('#33221a'))
    halstuch(fig)
    lederriemen(fig, 'R', breite=.05)
    zahnkette(fig, 13, .085, saat)
    borstenkamm(fig, S.haar('#2a1c14', '#7a3a1e'), .16, .009 if im_korb else .007, 110 if im_korb else 460)
    if im_korb:
        fig.t_haut.netz = fig.koerper.teil(fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R') < .7)
    else:
        nasenknochen(fig)
        hose(fig, S.leder('#4a3626', boden=.12), .012, .75)
        for nm, bogen in (('schurz', (-50, 50)), ('schurz_h', (132, 228))):
            fig.teil(nm, fig.rock(.56, .31, weite=.05, falten=5, zipfel=.10, bogen=bogen, nu=30, ab=.030), S.tuch(team='haupt'), schwung=ueber_bein(fig, .03))
        for q in 'LR':
            binden(fig, 'uarm.' + q, S.tuch('#5a4c3c', '#2a221a'), .35, .92, 6, saat=saat)
            binden(fig, 'uschenkel.' + q, S.tuch('#5a4c3c', '#2a221a'), .45, .95, 6, saat=saat + 1)
        koecher(fig, k=k)
    gib(fig, 'R', fluechtig(wurfspeer(saat=saat), 'leer'), 1.12 * k)
    ruhe = Haltung().rumpf(20, dreh=-24).kopf(-14, dreh=22).bein('L', vor=30, knie=38, seit=10).bein('R', vor=-10, knie=34, seit=14, ein=-24)
    ruhe.greif('R', (.30, .02, .34), (.10, 1, -.30), pol=(1, .2, -.8)).greif('L', (.10, -.78, .10), (.4, -.1, 1), pol=(1, .2, -.8)).faust('R').faust('L', .35, .2)
    return fig, ruhe


def wurf(h):
    """Weit ausholen, zurücklehnen, dann der ganze Körper in den Wurf; ab der Mitte ist die Hand leer."""
    a = Haltung(h).greif('R', (.34, .62, .40), (-.05, 1, -.30), pol=(1, .4, -.4)).greif('L', (.02, -.92, .34), (.4, -.1, 1), pol=(1, .2, -.8)).rumpf(-16, dreh=-50).kopf(4, dreh=46).bein('R', vor=-6, knie=48, seit=14, ein=-30).bein('L', vor=46, knie=22, seit=8)
    m = Haltung(a).greif('R', (.12, -.40, .62), (-.05, .95, .05), pol=(1, .1, -.2)).rumpf(8, dreh=6).kopf(-4, dreh=0)
    b = Haltung(h).greif('R', (-.30, -.86, -.20), (-.2, .5, .8), pol=(1, .2, -.4)).greif('L', (.42, .30, -.30), (.3, -.3, 1), pol=(1, .8, -.2)).rumpf(40, dreh=34).kopf(-30, dreh=-26).bein('R', vor=-46, knie=22, seit=8).bein('L', vor=52, knie=52, seit=8)
    m.extra['leer'], b.extra['leer'] = 0, 1
    ende = misch(b, h, .7)
    ende.extra['leer'] = 1
    return A.folge((0, h), (1, a)), A.folge((0, a), (.2, m), (.42, b), (.6, b), (1, ende))


def bau():
    fig, ruhe = speergoblin()
    lauf = Haltung(ruhe).greif('R', (.34, -.02, .30), (.06, 1, -.55), pol=(1, .2, -.8)).frei('L').arm('L', vor=10, seit=20, beuge=60).rumpf(24, dreh=-10).kopf(-24, dreh=10)
    return Einheit(fig, 1.40, satz(ruhe, A.gehen(lauf, 46, 80, arme=44, vorlage=12, wiegen=4, beuge=22), wurf(ruhe), tod(fig, ruhe, leer='leer'), (4, 6, 4, 5, 6)), schritt=.80)
