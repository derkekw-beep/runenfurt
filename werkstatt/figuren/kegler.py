"""Felsentroll: krummer, bemooster Rücken mit Steinplatten und einem toten Bäumchen, lange Arme, lange Nase. Schiebt eine Felskugel vor sich her und kegelt sie los."""
from kit import *
from figuren.teile_g import *
RADIUS = .31


def trollgesicht():
    return Gesicht().nase(1.5, 1.2, 1.1).braue(1.7, .5).unterkiefer(1.2).stirn(1.3).ohren(.75, -.05, .55).wangen(.7, .7).mund(.5, 1., .7)


def felskugel(r):
    """Grob behauene Kugel; sieht nach einer halben Umdrehung wieder gleich aus (der Gang läuft im Kreis)."""
    k = kugel(1., 34, 22)
    um = np.array([1, -1, -1.])
    rg = np.random.default_rng(8)
    for d in norm(rg.normal(size=(16, 3))):
        for q in (d, d * um):
            t = k.v @ q
            k.v = k.v - np.maximum(t - .90, 0)[:, None] * q
    d = fraktal(k.v, 3., 4, 5) + fraktal(k.v * um, 3., 4, 5)
    k.v = k.v * (r * (1 + .035 * d))[:, None]
    return k


def bau():
    fig = Mensch('mann', hoehe=1.8, haut=S.haut('#6f6c52', '#5d5438', '#2b2d20', .85, 1., falten=1.3, poren=.6), formen=formen(trollgesicht(), ((0, .10, .66), (.16, .12, .14), (0, .06, .01)), ((0, -.09, .47), (.10, .08, .07), (0, -.03, -.01))),
                 masse={'huefte': (.95, 1.15, 1.25), 'bauch': (1.3, 1.2, 1.35), 'brust': (1.32, 1.38, 1.5), 'hals': (1.1, 1.5), 'kopf': (1.12, 1.15, 1.2), 'schluessel': (1.3, 1.5), 'oarm': (1.32, 1.35), 'uarm': (1.45, 1.55), 'hand': 1.95,
                        'oschenkel': (.60, 1.3), 'uschenkel': (.60, 1.45), 'fuss': (1.6, 1.7)})
    f, v = fig.h / 1.8, fig.koerper.v / fig.h
    fig.teil('augen', fig.augen, S.auge('#c08a2a', '#8f8a60', .7))
    fels, moos = S.fels('#6f6b60', '#34322b', .72, 2.2, .6, '#4d5828'), S.haar('#4a5426', '#7d8443')
    m, h = kopfmass(fig)
    trage(fig, 'kopf', [('hauer', summe(rohr([(g * .30, -1.00, -.86), (g * .36, -1.14, -.74), (g * .37, -1.12, -.44)], [.075, .06, .006], 7, 9) for g in (1, -1)), S.knochen('#a89468'))], m, h)
    haare(fig, moos, .15, .007, 260, 'hinten', 'kranz', krause=.5)
    haare(fig, moos, .12, .007, 160, 'unten', 'bart', krause=.5)
    # Lendentuch in Teamfarbe, mit Strick gebunden
    tuch = S.tuch(team='haupt')
    fig.teil('tuch', fig.rock(.44, .15, weite=.10, falten=7, tiefe=.026, zipfel=.20, ab=.060, nu=64, nv=14, beine=.95), tuch, schwung=wehe(.03))
    fig.teil('wickel', fig.huelle((fig.g('huefte', 'bauch') > .35) & (v[:, 2] > .36) & (v[:, 2] < .53), .040, .014, 10), S.tuch('#4a4030', '#241d14'), fein=1)
    fig.teil('strick', fig.guertel(.44, .05, .022, ab=.056), S.tuch('#7d6a48', '#3c301d'))
    fig.teil('schulterband', fig.huelle((fig.g('bauch', 'brust', 'schluessel.L', 'schluessel.R') > .5) & (np.abs(v[:, 2] - .63 - .8 * v[:, 0]) < .07) & (v[:, 2] < .84) & (v[:, 2] > .46), .024, .012, 10), tuch, fein=1)
    # Rücken: Steinplatten, Moos, totes Bäumchen
    hinten = fig.koerper.normalen()[:, 1] > .25
    ruecken = (fig.g('bauch', 'brust', 'schluessel.L', 'schluessel.R') > .5) & hinten & (v[:, 2] > .50)
    rg = np.random.default_rng(3)
    platten = []
    for i, (p, a, w) in enumerate(besatz(fig, ruecken, 13, .115 * f, 4) + besatz(fig, (fig.g('oarm.L', 'oarm.R') > .6) & hinten, 4, .13 * f, 2)):
        s = rg.uniform(.13, .22) * f
        n = richte(block(s, s * rg.uniform(.7, 1.1), s * .62, i, .07, .22, 6), p + a * s * .06, norm(a + v3(0, .2, .5)), rg.uniform(0, 90))
        platten.append(aufsetzen(n, w))
    fig.teil('platten', sum(platten[1:], platten[0]), fels)
    fig.teil('moos', pelz(fig.koerper, .075 * f, .0065 * f, 1500, (0, .25, -.9), .5, lambda q: (ruecken | ((fig.g('oarm.L', 'oarm.R') > .5) & hinten)) * (.15 + np.clip(fraktal(q, 6., 3, 2) + .25, 0, 1)), 5, .6), moos, kante=0)
    fig.teil('flechten', pelz(fig.koerper, .17 * f, .006 * f, 260, (0, 0, -1), .2, lambda q: (fig.g('uarm.L', 'uarm.R') > .6) & (q[:, 2] < .75 * fig.h), 6, .35), S.haar('#5c6138', '#8b8d5c'), kante=0)
    i = np.argmin(np.linalg.norm(v - np.array([.06, .16, .76]), axis=1))
    baum = ast(fig.koerper.v[i] - v3(0, .03, 0), (.10, .75, .75), .20 * f, .030 * f, 3, np.random.default_rng(12))
    fig.teil('baum', aufsetzen(baum, fig.koerper.w[i]), S.holz('#54473a', '#1e1712'))
    # Schwanz mit Quaste
    kreuz = np.array([0, fig.koerper.v[(np.abs(v[:, 2] - .43) < .02) & (fig.g('huefte') > .5), 1].max(), .43 * fig.h])
    schwanz = rohr([(0, -.05, 0), (.02, .12, -.04), (.07, .22, -.20), (.10, .24, -.38), (.06, .30, -.50)], [.050, .036, .026, .020, .014], 9, 22)
    quaste = R.straehnen(np.tile([.06, .30, -.50], (60, 1)) + rg.normal(size=(60, 3)) * .012, np.tile([0, .3, -1.], (60, 1)), .17, .008, 5, 3, .5, .5)
    schwung = lambda h, p: (rot('z', 14 * np.sin(TAU * p)) @ rot('x', h.extra.get('schwanz', 0)), (0, 0, 0))
    for name, n, st in (('schwanz', schwanz, fig.t_haut.stoff), ('quaste', quaste, moos)):
        gelenk(fig, name, n.skaliert(f).verschoben(*kreuz), st, 'huefte', kreuz, schwung)
    # Felskugel: extra ky/kz = Ort, rolle = Drehung in Grad, kugel = 0 ist weg
    ding(fig, 'kugel', felskugel(RADIUS), fels, lambda h, p: (rot('x', h.extra.get('rolle', 0)) * (1. if h.extra.get('kugel', 1) > .5 else 1e-4), kugelort(h)))

    def kugelort(h):
        return v3(*(h.extra.get(k, 0) for k in ('kx', 'ky', 'kz')))

    def an_kugel(h, breit=.17, vor=.05, hoch=.235):
        """Beide Hände auf die Kugel."""
        fig.stell(h)
        c = kugelort(h)
        for q, g in (('R', -1), ('L', 1)):
            fass_an(fig, h, q, c + v3(g * breit, vor, hoch), v3(-g, 0, .15), pol=(1., .3, .1))
        return h

    def seitlich(h):
        """Kugel mit beiden Händen neben der rechten Hüfte zurückgenommen."""
        fig.stell(h)
        c = kugelort(h)
        fass_an(fig, h, 'R', c + v3(-.10, .20, -.17), v3(0, -.4, 1), pol=(1, .6, 0))
        return fass_an(fig, h, 'L', c + v3(.14, -.16, .16), v3(0, .5, 1), pol=(1, -.2, -.6))

    ruhe = Haltung().rumpf(50).kopf(-46).bein('L', vor=44, knie=56, seit=13).bein('R', vor=18, knie=50, seit=14).faust('L', .25, .1).faust('R', .25, .1)
    ruhe.extra.update(kx=0, ky=-.80, kz=RADIUS, rolle=0, kugel=1, schwanz=0)
    hoch = Haltung(ruhe).rumpf(2, dreh=-34).kopf(-10, dreh=26).bein('L', vor=34, knie=30, seit=14).bein('R', vor=-12, knie=34, seit=15)
    hoch.extra.update(kx=-.34, ky=.10, kz=.98, rolle=-60, schwanz=18)
    wurf = Haltung(ruhe).rumpf(66, dreh=14).kopf(-56, dreh=-8).bein('L', vor=66, knie=74, seit=13).bein('R', vor=-22, knie=40, seit=15)
    wurf.extra.update(ky=-1.02, kz=RADIUS, rolle=80, schwanz=48)
    lehnt, holt, wirft = an_kugel(ruhe), seitlich(hoch), an_kugel(wurf, .20, .22, .10)
    aus = Haltung(wirft)
    aus.extra.update(ky=-1.75, rolle=230)
    leer_ = Haltung(aus)
    leer_.extra['kugel'] = 0
    zurueck = misch(leer_, lehnt, .6)
    zurueck.extra.update(kugel=0)

    def schieben(t):
        k = A.gehen(ruhe, 24, 34, vorlage=0, dreh=5, wiegen=5, seit=13, beuge=34, wind=.02)(t)
        k.extra.update(rolle=180 * t, ky=-.80 + .02 * np.sin(2 * TAU * t))
        return an_kugel(k)
    stehen = A.stehen(ruhe, 2.5)
    kippen = A.fallen(ruhe, 'seite')

    def liegt(t):
        k = kippen(t)
        for q in 'LR':
            k.arm(q, vor=30 + 45 * t, seit=20 - 16 * t, beuge=35 + 20 * t)
        return k
    fall = aufliegen(fig, liegt)

    def tod(t):
        k = fall(t)
        k.extra.update(kx=.25 * t, ky=-.80 - .25 * t, kz=RADIUS, rolle=70 * t)
        return k
    fig.h = 1.55   # er geht krumm: gemessen wird die gebückte Gestalt
    schlag = A.folge((0, lehnt), (1, holt)), A.folge((0, holt), (.30, wirft), (.42, aus), (.43, leer_), (.62, leer_), (1, zurueck))
    return Einheit(fig, 3.0, satz(ruhe, schieben, schlag, tod, (4, 8, 4, 6, 6)) | {'idle': (4, lambda t: an_kugel(stehen(t)))}, schritt=np.pi * RADIUS / fig.h)
