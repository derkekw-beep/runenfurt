"""Hügelriese: schwerer Leib, verfilzter Bart, Fellschurz und ein geraubtes Banner als Schärpe; an den Handgelenken gesprengte Ketten. Schlägt mit beiden Fäusten auf den Boden."""
from kit import *
from figuren.teile_g import *


def riesengesicht():
    return Gesicht().unterkiefer(.7).nase(.35, 1.5, 0, .1).braue(1.5, .7).wangen(.3, .8).kinn(.2, .7).stirn(.8).mund(.1, .3, .9)


def stampfen(h):
    """Wiegender, schwerer Gang mit hängenden Armen."""
    g = A.gehen(h, 24, 34, rahmen=.26, vorlage=9, dreh=11, wiegen=8, seit=9, beuge=14, wind=.03)

    def fn(t):
        k = g(t + .03 * np.sin(2 * TAU * t))
        k.extra['zug'] = v3(0, .22 * np.sin(TAU * t), 0)
        return k
    return fn


def bodenschlag(fig, h):
    """Beide Fäuste über den Kopf, dann vor sich in den Boden."""
    a = Haltung(h).rumpf(-22).kopf(6).bein('L', vor=22, knie=20, seit=12).bein('R', vor=-18, knie=24, seit=12)
    a.greif('R', (.02, -.02, .95), (-.5, .3, .8), pol=(1, -.3, .2)).greif('L', (.02, -.02, .95), (-.5, .3, .8), pol=(1, -.3, .2))
    m = Haltung(h).rumpf(16).kopf(-6).bein('L', vor=30, knie=26, seit=12).bein('R', vor=-20, knie=22, seit=12)
    beide(fig, m, (.12, -.72, 1.55), (-.4, -.5, .8), (1, 0, 0))
    b = Haltung(h).rumpf(60).kopf(-46).bein('L', vor=62, knie=74, seit=15).bein('R', vor=-12, knie=50, seit=15)
    beide(fig, b, (.12, -.92, .13), (-.5, -.8, 0), (1, .2, .3))
    a.extra['zug'], m.extra['zug'], b.extra['zug'] = v3(0, .7, 0), v3(0, .9, .6), v3(0, -.4, 0)
    return A.folge((0, h), (1, a)), A.folge((0, a), (.2, m), (.4, b), (.62, b), (1, misch(b, h, .7)))


def bau():
    haut_ = S.haut('#80634a', '#6b3c2a', '#2b2018', .95, 1., poren=.55, falten=1.4)
    fig = Mensch('mann', hoehe=1.8, haut=haut_, formen=formen(riesengesicht(), ((0, -.10, .58), (.13, .10, .09), (0, -.035, -.012)), ((.05, .06, .78), (.07, .08, .05), (0, .02, .012))),
                 masse={'huefte': (1., 1.32, 1.4), 'bauch': (1.05, 1.5, 1.75), 'brust': (1.12, 1.5, 1.55), 'hals': (.50, 1.75), 'kopf': (.90, .92, .95), 'schluessel': (1.42, 1.7), 'oarm': (1.22, 1.9), 'uarm': (1.24, 2.1), 'hand': 1.95,
                        'oschenkel': (.70, 1.55), 'uschenkel': (.72, 1.7), 'fuss': (1.45, 1.75)})
    finger_eng(fig)
    fig.teil('augen', fig.augen, S.auge('#5a4426', '#b0a080'))
    f = fig.h / 1.8
    # Fellschurz, Gurt, Bannerbahn
    schurz = fig.rock(.555, .30, weite=.05, falten=5, zipfel=.10, ab=.03, nu=60, nv=12)
    fell = S.fell('#4c3d2e', '#8c7657', '#17100a')
    fig.teil('schurz', schurz, fell, schwung=wehe(.02))
    fig.teil('zotteln', pelz(schurz, .12 * f, .0085 * f, 1200, (0, 0, -1), .25), fell, schwung=wehe(.02), kante=0)
    fig.teil('gurt', fig.guertel(.555, .085, .02, ab=.045), S.leder('#33221a'))
    fig.starr('schnalle', ring(.055, .014, 20, 8).gedreht('x', 78).verschoben(0, -.335 * f, .552 * fig.h), 'huefte', S.eisen(rost=.9))
    tuch = S.tuch(team='haupt')
    for name, bogen in (('bahn_v', (-34, 30)), ('bahn_h', (146, 216))):
        fig.teil(name, fig.rock(.56, .20, weite=.10, falten=8, tiefe=.024, zipfel=.16, bogen=bogen, nu=24, nv=16, ab=.055), tuch, schwung=wehe(.04))
    v = fig.koerper.v / fig.h
    rumpf = fig.g('huefte', 'bauch', 'brust', 'schluessel.L', 'schluessel.R', 'oarm.L') > .5
    quer = v[:, 2] - .655 - .95 * v[:, 0]
    fig.teil('schaerpe', drapiert(fig, rumpf & (np.abs(quer) < .085 + .25 * np.maximum(v[:, 0], 0)) & (v[:, 2] > .52) & (v[:, 2] < .845), .034, .012, 16, .016, 6.), tuch, fein=1)
    # Bart und Haar
    grau = S.haar('#4a3a2c', '#85705a')
    haarboden(fig, S.haar('#241a12', '#463624'))
    haare(fig, grau, .22, .0055, 540, 'unten', 'bart', krause=.22)
    haare(fig, grau, .08, .005, 110, 'unten', 'schnauz', krause=.2)
    haare(fig, grau, .27, .0055, 620, 'hinten', 'kopf', krause=.25, schwer=1.1)
    haare(fig, grau, .035, .005, 60, 'unten', 'braue', krause=.3)
    # gesprengte Fesseln
    rost = S.eisen(rost=1.1, dunkel='#3a3430')
    for q, g in (('L', 1), ('R', -1)):
        t = fig.laengs('uarm.' + q)
        fig.teil('schelle.' + q, fig.huelle((fig.g('uarm.' + q) > .5) & (t > .66) & (t < .92), .022, .018, 12), rost)
        a, b = fig.G['uarm.' + q]
        haengekette(fig, 'kette.' + q, 'uarm.' + q, a + (b - a) * .80 + v3(g * .085, .02, 0) * f, (.62 if q == 'R' else .42) * f, .036 * f, rost)
    ruhe = Haltung().rumpf(16, dreh=6).kopf(-14, dreh=-6).bein('L', vor=16, knie=20, seit=11).bein('R', vor=-6, knie=18, seit=12)
    geballt(geballt(ruhe, 'L'), 'R')
    beide(fig, ruhe, (.50, -.26, .70), (-.25, -.9, .25), (1, .8, -.2))
    ruhe.extra['zug'] = v3(0, 0, 0)
    return Einheit(fig, 3.0, satz(ruhe, stampfen(ruhe), bodenschlag(fig, ruhe), aufliegen(fig, A.fallen(ruhe, 'vorn'), fuesse=55), atmen=2.5), schritt=.42)
