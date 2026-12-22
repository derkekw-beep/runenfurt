"""Frostmagier: gebeugter Alter unter schwerem Bärenpelz, Bart und Brauen voller Reif, Knotenstab mit einem Brocken Gletschereis.
Geht am Stab, hebt ihn mit beiden Händen und rammt ihn in den Boden."""
from kit import *
from figuren.teile_e import *


def bau():
    zuege = ernst(Gesicht().alt(.8).nase(.35, .35, .30).wangen(.3, .5), .8, .25)
    fig = Mensch('mann', hoehe=1.70, haut=S.haut('#a8968a', '#8a6660', '#4c403c', .5, .5, falten=.9), formen=zuege, masse={'kopf': 1.26, 'hals': (.8, 1.), 'hand': (1.45, 1.4), 'oarm': (.98, 1.1), 'uarm': (.98, 1.15), 'brust': (.98, 1.12, 1.15), 'bauch': (.95, 1.1, 1.15), 'schluessel': (1.08, 1.1), 'oschenkel': (.85, 1.1), 'uschenkel': (.85, 1.15), 'fuss': 1.25})
    f = fig.h / 1.8
    bemalen(fig, [((.46, -.90, .07), (.27, .5, .16), '#3a3436', .75), ((0, -1.25, -.22), (.16, .3, .14), '#8a4a48', .5)])
    fig.teil('augen', fig.augen, S.auge('#8fd0ea', '#a8acaa', 1.8))
    fell = S.fell('#5b4c3e', '#a3917a', '#231a13')
    reif = S.haar('#b9c0c2', '#e8ecec')
    filz = S.tuch('#463d33', '#1f1a15', boden=.25)
    hemd(fig, filz, .026, 1.7, .47, .02)
    hose(fig, S.leder('#3c3026'), .018, 1.9)
    stiefel(fig, S.leder('#4a3a2b', boden=.12), .75, .030)
    # langer Mantelrock aus Filz, darüber breite Bahnen in Teamfarbe, Fellsaum
    rock = fig.rock(.62, .10, weite=.17, falten=7, tiefe=.022, ab=.036, nu=84, nv=20, schlitz=0)
    fig.teil('rock', rock, filz, schwung=wehen(.02))
    pelz(fig, rock, fell, .10, .0070, 620, (0, 0, -1), .55, .4, 2, 'saumfell', lambda v: v[:, 2] < fig.z(.155))
    tuch = S.tuch(team='haupt')
    fig.teil('bahn_v', fig.rock(.60, .16, weite=.18, falten=5, tiefe=.018, ab=.058, bogen=(-46, 46), zipfel=.05, nu=36, nv=18, saat=3), tuch, schwung=wehen(.03))
    fig.teil('bahn_h', fig.rock(.60, .16, weite=.18, falten=6, tiefe=.018, ab=.058, bogen=(118, 242), zipfel=.05, nu=44, nv=18, saat=6), tuch, schwung=wehen(.03))
    leder = S.leder('#4a3322')
    fig.teil('gurt', fig.guertel(.608, .070, .016, ab=.064), leder)
    trage(fig, 'huefte', [('scheibe', drehteil([(0, 0), (.050, .0), (.056, .008), (.046, .016), (.020, .013), (0, .018)], 24, deckel=False).gedreht('x', 90), S.bronze())], (0, fig.G['bauch'][0][1] - .205 * f, fig.z(.606)), f)
    for i, (x, l) in enumerate(((.13, .13), (.165, .17), (-.14, .15))):      # Knochen und Beutel am Gürtel
        trage(fig, 'huefte', [('anhang', rohr([(0, 0, 0), (.004, -.006, -l * .5), (0, 0, -l)], [.010, .007, .011], 7, 10), S.knochen()) if i < 2 else ('beutel', kugel((.05, .042, .06), 14, 10, (0, 0, -.06)).genarbt(.006, 20), leder)], (x * f, -.135 * f, fig.z(.585)), f)
    # Pelzüberwurf: vom Hals bis über die Ellbogen, schwer und zottig
    ring_, hoehen = np.radians(np.linspace(0, 360, 64, endpoint=False)), np.linspace(0, 1, 13)
    hals = fig.G['hals'][0]
    P = np.zeros((64, 13, 3))
    rg = np.random.default_rng(5)
    zack = rg.uniform(-.02, .05, 64)
    for j, t in enumerate(hoehen):
        breit = .115 + .250 * glattstufe(0, .42, t) + .070 * t
        tief = .125 + .105 * glattstufe(0, .45, t) + .085 * t
        welle = .014 * np.sin(ring_ * 9 + 1) * t
        P[:, j] = np.stack([np.sin(ring_) * (breit + welle) * f, hals[1] + .010 * f - np.cos(ring_) * (tief + welle) * f, hals[2] + (.055 - .02 * np.cos(ring_) - .400 * t ** 1.25 - zack * t - .05 * t * (np.cos(ring_) < -.3)) * f], 1)
    mantel = gitter(P, True)
    mantel.f = [q[::-1] for q in mantel.f]
    mantel = mantel.genarbt(.010 * f, 7, 4)
    mantel.w = np.zeros((len(mantel.v), len(NAMEN)), np.float32)
    arm = glattstufe(.12 * f, .25 * f, np.abs(mantel.v[:, 0])) * .80 * glattstufe(0, .5, np.tile(hoehen, 64))
    links = mantel.v[:, 0] > 0
    mantel.w[:, IX['brust']] = 1 - arm
    mantel.w[links, IX['oarm.L']] = arm[links]
    mantel.w[~links, IX['oarm.R']] = arm[~links]
    mantel = mantel.verdickt(.014 * f)
    fig.teil('mantel', mantel, fell)
    pelz(fig, mantel, fell, .155, .0078, 2500, (0, 0, -1), .55, .35, 7)
    pelz(fig, mantel, reif, .11, .0060, 260, (0, 0, -1), .75, .4, 8, 'reifhaar', lambda v: (v[:, 2] > hals[2] - .10 * f) * 1.)
    rand = [P[i, 12] + (0, 0, .02) for i in range(1, 64, 5)]
    eis = zapfen(rand, .13 * f, .013 * f, 4)
    eis.w = np.repeat(mantel.w[[i * 13 + 12 for i in range(1, 64, 5)]], len(eis.v) // len(rand), 0)      # jeder Zapfen folgt seiner Stelle am Saum
    fig.teil('zapfen', eis, gletschereis())
    # Kapuze aus demselben Fell mit zottigem Rand, Bart und Brauen voller Reif
    kapuze(fig, fell, 1.30, .22, .15)
    k = next(t for t in fig.teile if t.name == 'kapuze').netz
    m, h = kopfmass(fig)
    pelz(fig, k, fell, .10, .0072, 1100, (0, .5, -.5), .50, .35, 11, 'kapuzenfell', innen=True)
    # dicker Pelzwulst am Kapuzenrand, vom Atem bereift: rahmt das Gesicht, ohne es zu verdecken
    kv = k.v[:len(k.v) // 2].reshape(34, 16, 3)
    bogen = np.vstack([kv[1, 2:-1], (kv[1, -1:] + kv[-2, -1:]) / 2, kv[-2, 2:-1][::-1]]) + (0, -.012 * f, 0)
    wulst = rohr(kurve(bogen, 40), .026 * f, 9, deckel=False)
    wulst.w = np.zeros((len(wulst.v), len(NAMEN)), np.float32)
    u = glattstufe(m[2] - .7 * h[2], m[2] - 2.1 * h[2], wulst.v[:, 2])
    wulst.w[:, IX['kopf']], wulst.w[:, IX['brust']] = 1 - u, u
    fig.teil('wulst', wulst, fell)
    doppelt = wulst + wulst          # pelz() nimmt die erste Hälfte als Außenseite
    pelz(fig, doppelt, fell, .075, .0062, 520, (0, -.2, 0), 1.3, .5, 12, 'randfell', schwer=.1)
    pelz(fig, doppelt, reif, .080, .0055, 420, (0, -.2, 0), 1.3, .5, 13, 'randreif', schwer=.1)
    schopf(fig, reif, BART, .46, .0062, 900, (0, -.25, -1), .9, .16, .75, 1, 'bart', 46, haengt=True)
    schopf(fig, reif, SCHNAUZ, .17, .0045, 260, (0, -.35, -1), .9, .2, .9, 2, 'schnauz', 14)
    schopf(fig, reif, BRAUEN, .062, .0046, 130, (0, -.9, .1), .4, .3, .7, 3, 'brauen', 14)
    fig.starr('barteis', zapfen([m + h * (x, -1.18, z) for x, z in ((-.30, -1.50), (-.08, -1.75), (.14, -1.62), (.34, -1.45))], .11 * f, .011 * f, 9), {'kopf': .6, 'brust': .4}, gletschereis())
    # Stab: knorriges Treibholz, darin ein Brocken Gletschereis festgewachsen
    holz = S.holz('#7a6a58', '#2e241c', alt=.8)
    z1 = .92
    schaft = R.stiel(-.86, z1, .021, knorrig=.016, saat=6)
    gabel = sum((rohr([(0, 0, z1 - .10), (.07 * c, .07 * s, z1 + .02), (.105 * c, .105 * s, z1 + .14), (.060 * c, .060 * s, z1 + .25)], [.024, .020, .014, .004], 8, 14) for c, s in ((np.cos(a), np.sin(a)) for a in (.4, 2.4, 4.5))), LEER).genarbt(.004, 24)
    eis = kristallbusch(9, .36, .056, 46, 5).verschoben(0, 0, z1 - .02) + kristallbusch(5, .15, .032, 70, 9).gedreht('x', 180).verschoben(0, 0, z1 + .04)
    schnur = R.wickel(z1 - .16, z1 - .06, .025, 7) + R.wickel(-.06, .07, .023, 8)
    vorher = len(fig.teile)
    gib(fig, 'R', [('stab', schaft + gabel, holz), ('eis', eis, gletschereis(schnee=.35), dict(glatt=False)), ('stabzapfen', zapfen([(.05, 0, z1 - .02), (-.045, .02, z1 - .03), (.01, -.05, z1 - .01), (.0, .05, z1 - .02)], .16, .013, 3), gletschereis()), ('schnur', schnur, leder), ('kern', stein((.030, .030, .075), 2, .3, 10).verschoben(0, 0, z1 + .11), S.glut('#5fb8e0', '#dff6ff', 3.5))], 1.10)
    fallenlassen(fig, fig.teile[vorher:], 'R', (.75, -.65), (-.10, 0))

    ruhe = Haltung().rumpf(22, dreh=6).kopf(-20, dreh=-4).bein('L', vor=16, knie=22, seit=9, ein=-14).bein('R', vor=-2, knie=20, seit=9, ein=-14)
    ruhe.greif('R', (.36, -.62, -.10), (.10, -.04, 1), pol=(.45, .4, -1)).greif('L', (.34, -.62, -.42), (.5, -.35, .8), pol=(.6, .4, -1)).faust('R').faust('L', .35, .3)

    def wandern(t):
        """Am Stab: er setzt mit dem linken Fuß auf und bleibt stehen, während der Körper vorbeizieht."""
        h = A.gehen(ruhe, 19, 22, vorlage=5, dreh=5, wiegen=5, beuge=16, wind=.03)(t)
        s = np.sin(TAU * t)
        h.greif('R', (.36, -.58 - .24 * s, -.08 + .10 * max(0, np.cos(TAU * t - .4))), (.10, -.05 + .20 * s, 1), pol=(.9, .3, -.7))
        return h

    hoch = Haltung(ruhe).rumpf(-8, dreh=-4).kopf(-4).bein('L', vor=10, knie=8, seit=9).bein('R', vor=-10, knie=8, seit=9)
    hoch.greif('R', (-.14, -.52, .72), (.0, .10, 1), pol=(1, .2, -.3)).mitgreifen('L', -.30, pol=(1, .2, -.4)).faust('L')
    ramm = Haltung(ruhe).rumpf(34, dreh=0).kopf(-26).bein('L', vor=40, knie=52, seit=10).bein('R', vor=-14, knie=44, seit=10)
    ramm.greif('R', (.26, -.80, -.10), (-.24, -.92, .30), pol=(1, .1, -.2)).mitgreifen('L', -.30, pol=(1, .1, -.4)).faust('L')
    nur_sichtbar(fig, ab_elle=.6)
    bodenhaftung(fig, schlaff=('rock', 'bahn', 'saumfell'), dick=.42)
    return Einheit(fig, 2.2, satz(ruhe, wandern, (A.folge((0, ruhe), (1, hoch)), A.folge((0, hoch), (.36, ramm), (.66, ramm), (1, misch(ramm, ruhe, .7)))), A.fallen(ruhe, 'knie')), schritt=.40)
