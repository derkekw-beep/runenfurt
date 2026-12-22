"""Kraftbrunnen: ein alter Pilger beugt sich nachts über den Brunnenrand; das Licht aus der Tiefe scheint ihm ins Gesicht und kriecht ihm die Hand hinauf."""
from karten import *
from figuren import kraftquell as K
from figuren.teile_lager import an
M = 1.36      # Meter je Feld: der Brunnen im Maß der Figuren


def pilger():
    """Hagerer Alter mit Kapuze, Bart und geflickter Kutte, Schultertuch in Teamfarbe."""
    f = Mensch('mann', hoehe=1.80, haut=S.haut('#a5806a', '#8a5444', '#4e3426', .55, .6, falten=.9),
            masse={'kopf': 1.16, 'hand': 1.35, 'oarm': (1., 1.05), 'uarm': (1., 1.05)}, formen=hagergesicht())
    f.teil('augen', f.augen, S.auge('#4a5a6a'))
    kutte = S.tuch('#574a3a', '#2b231a', dreck=.8)
    hemd(f, kutte, .020, 1.2, .45, .03)
    f.teil('rock', f.rock(.62, .06, weite=.14, falten=10, tiefe=.03, ab=.03), kutte)
    for q in 'LR':      # weite Ärmel
        a, b = f.G['uarm.' + q]
        n = drehteil([(.058, -.06), (.066, .06), (.088, .15), (.108, .20)], 24, deckel=False).verdickt(.007).genarbt(.008, 13, 3)
        f.starr('aermel' + q, n.matrix(ausrichten((0, 0, 1), b - a), a), 'uarm.' + q, kutte)
    haare(f, S.haar('#5e574c', '#a59d8c'), .20, .0055, 2600, 'unten', 'bart', 3, .34)
    haare(f, S.haar('#5e574c', '#a59d8c'), .07, .005, 420, 'unten', 'schnauz', 4, .4)
    haare(f, S.haar('#5e574c', '#a59d8c'), .035, .004, 260, 'unten', 'braue', 5, .5)
    f.teil('schultertuch', f.umhang(.835, .52, .42, .52, .10, 6, .028, zipfel=.12), S.tuch(team='haupt'))
    R.kapuze(f, S.tuch(team='haupt'), 1.20, .42, .12)
    f.teil('strick', f.guertel(.60, .030, .014, ab=.050), S.leder('#6a5638'))
    return f


def szene():
    p = pilger()
    h = Haltung().rumpf(46, dreh=-10).kopf(-54, dreh=22, neig=-6).bein('L', vor=14, knie=12, seit=6).bein('R', vor=-10, knie=10, seit=6)
    h.greif('R', (.02, -.92, -.10), (-.9, -.3, .2), pol=(1, .2, -.5)).greif('L', (.34, -.62, -.46), (-1, 0, .1), pol=(1, .3, -.3)).faust('R', .12,
            .05).faust('L', .25, .1)
    licht = K.strudel()
    wasser = [(Netz(v + (0, 0, .17), t.netz.f), t.stoff) for t, v in zip(licht.teile, licht.punkte(.35))]
    spiegel = [(drehteil([(0, .575), (.56, .575)], 40), S.glatt('#0b0d1c', .10))]
    brunnen = K.becken() + spiegel + wasser + K.opfergaben()
    steine_ = []
    for x, y, w, hoch, kipp, zeichen, nr in ((-1.12, 1.75, -12, 2.15, -5, (0, 3, 2), 4), (1.18, 1.95, 14, 2.4, 6, (4, 1, 0), 3),
            (-2.1, 3.0, 16, 2.2, 5, (2, 1), 6)):
        k, r = K.runenstein(hoch, .62, nr, zeichen)
        steine_ += [(n.gedreht('y', kipp).gedreht('z', w).verschoben(x, y, 0), s) for n, s in ((k, K.ALTSTEIN()), (r, K.LICHT(2.)))]
    return dict(gruppe=[(p, h, (.08, 1.24), 2, 1.22)], extra=an(brunnen, k=M) + steine_, stimmung='nacht', el=17, hoehe=2.42, mitte=1.22,
            fuell=.55, glanz=.9, saat=4)
