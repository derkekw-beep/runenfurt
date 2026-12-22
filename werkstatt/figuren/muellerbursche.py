"""Schläger: kahler Hüne mit eisernem Halsring, zerrissenem Kittel und einem nagelgespickten Baumstamm von Keule."""
from .teile_c import *


def nagelkeule():
    """Zugehauener Stamm, unten Griff, oben eisern umreift und mit langen Nägeln beschlagen; Griffpunkt im Ursprung."""
    rg = np.random.default_rng(8)
    dick = [.030, .029, .034, .060, .094, .108, .098]
    stamm = rohr([(0, 0, -.24), (0, 0, 0), (.012, 0, .26), (-.008, .012, .56), (.0, 0, .84)], dick, 16, 34).genarbt(.018, 7., 3)
    naegel, r = LEER, lambda z: np.interp(z, np.linspace(-.24, .84, 7), dick)
    for i in range(24):
        a, z = i * 2.4 + rg.uniform(-.2, .2), .50 + .32 * ((i * .618) % 1)
        e = norm(v3(np.cos(a), np.sin(a), rg.uniform(-.25, .25)))
        naegel = naegel + zylinder(e * r(z) * .8 + (0, 0, z), e * (r(z) + rg.uniform(.06, .11)) + (0, 0, z), .0105, .0015, 6)
    reifen = sum((ring(r(z) + .003, .013, 26, 7, 2.2).verschoben(0, 0, z) for z in (.40, .80)), LEER)
    return [('stamm', stamm, S.holz('#5e452e', '#22140b')), ('naegel', naegel, S.eisen(rost=.8)), ('reifen', reifen, S.eisen(rost=.9)), ('wickel', wickel(-.20, .14, .031, 16), S.leder('#3a2618'))]


def bau():
    gesicht = Gesicht().unterkiefer(.75).braue(1.2, .7).nase(-.10, .9, .1).stirn(.6).wangen(.2, .9).mund(.15, .3, 1.1).kantig(.5).zug((.10, -1.05, -.30), (.16, .3, .22), (.05, -.02, 0), spiegel=False).ohren(.10, -.05, .1)
    fig = Mensch('mann', hoehe=1.92, haut=S.haut('#a17d68', '#8a5648', '#4c3227', fleck=.8, falten=.38, dreck=.9), formen=gesicht,
                 masse={'kopf': (1.02, 1.0), 'hals': (.62, 1.6), 'hand': 1.42, 'oarm': (1.02, 1.36), 'uarm': (1.05, 1.34), 'brust': (1.02, 1.26, 1.30), 'bauch': (1., 1.24, 1.42), 'huefte': (1., 1.14), 'schluessel': (1.30, 1.3), 'oschenkel': (.84, 1.26), 'uschenkel': (.85, 1.32), 'fuss': 1.30})
    nur_haut(fig, 'kopf', 'kiefer', 'hals', 'brust', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'uarm.L', 'uarm.R', *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#4c5560', '#c4b29c'))
    brauen(fig, S.haar('#4a3626', '#6e543c'), .06, .02, .0045, 120)
    haare(fig, S.haar('#3f3128', '#5d4a3c'), .012, .0040, 330, 'unten', 'bart', krause=.6)
    eisen = S.eisen(rost=.85)

    # Geflickte Hose, umwickelte Füße
    hose(fig, S.tuch('#5a4c38', '#2f271c', boden=.45), .024, 1.7, 8)
    flicken = S.leder('#6b4a30', '#2f1d11')
    fig.teil('flicken', fig.huelle((fig.g('oschenkel.L') > .5) & (fig.laengs('oschenkel.L') > .80) & (fig.laengs('uschenkel.L') < .12) & (fig.koerper.v[:, 1] < fig.G['uschenkel.L'][0][1]), .034, .008, 5), flicken)
    wadenwickel(fig, S.tuch('#7d6d55', '#443827', boden=.4), .35, 1.0, 5, .026)
    stiefel(fig, S.leder('#3a281c', boden=.14), .10, .020)

    # Ärmelloser zerrissener Kittel in Teamfarbe, Strick, Schulterleder
    kittel = S.tuch(team='haupt')
    hemd(fig, kittel, .022, .16, .50, -.012, 7)
    fig.teil('schoss', fig.rock(.60, .345, weite=.08, falten=8, ab=.028, tiefe=.018, zipfel=.10, nu=110, nv=24), kittel, schwung=ueber_beine(fig, wehen(.03), .040))
    for i, z in enumerate((.612, .597)): fig.teil(f'strick{i}', fig.guertel(z, .022, .016, .036), S.tuch('#8f7d5c', '#4e4029'))
    strick = rohr([(0, 0, 0), (.01, -.02, -.10), (-.01, -.02, -.22), (.0, -.015, -.33)], [.014, .013, .013, .018], 7, 14)
    trage(fig, 'huefte', [('strickende', strick + strick.skaliert(1, 1, .75).verschoben(.03, 0, 0) + kugel((.034, .026, .026), 10, 7), S.tuch('#8f7d5c', '#4e4029'))], koerperpunkt(fig, 22, .605, .055), 1.1)
    leder = S.leder('#4a3222', '#1f120a')
    schulterplatte(fig, leder, .120, 3, 'R', S.eisen(rost=.8), stachel=3)
    riemen(fig, (-.10, .80), (.10, .645), leder, .055, .012, .034)
    schienen(fig, leder, ('uarm',), .016, .42, .96, 'R')
    for i in range(3): fig.teil(f'fessel{i}', fig.huelle((fig.g('uarm.L') > .5) & (np.abs(fig.laengs('uarm.L') - .52 - .14 * i) < .055), .016, .010, 3), eisen)

    # Eiserner Halsring mit abgerissener Kette
    a, b = fig.G['hals']
    mitte = a + (b - a) * .10
    hals = np.percentile(np.hypot(*(fig.koerper.v[(fig.g('hals') > .6)] - mitte)[:, :2].T), 70)
    halsring = ring(hals * 1.22, .021, 44, 10, 1.7).skaliert(1.02, 1.10, 1) + kasten(.055, .050, .060, .010).verschoben(0, -hals * 1.36, 0) + sum((ring(.024, .0075, 12, 6).skaliert(.8, 1.35, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(0, -hals * 1.42 - .012, -.045 - .048 * i) for i in range(5)), LEER)
    fig.starr('halsring', halsring.gedreht('x', 12).verschoben(*mitte), {'hals': .5, 'brust': .5}, S.eisen('#8a8782', '#3f3b38', rost=.7))
    gib_los(fig, 'R', nagelkeule(), 1.62, boden=.18)

    # Ruhe: Keule auf der Schulter, freie Faust geballt
    ruhe = Haltung().rumpf(8, dreh=8).kopf(8, neig=-4, dreh=-10).bein('L', vor=12, seit=13, knie=12, ein=-4).bein('R', vor=-8, seit=13, knie=12, ein=-18)
    ruhe.greif('R', (.12, -.55, -.10), (.28, .62, .55), pol=(1, .2, -.8)).arm('L', vor=10, seit=24, ein=10, beuge=36).faust('R').faust('L', .95, .9)

    # Angriff: weiter waagerechter Rundschlag, der ganze Leib dreht mit
    aus = Haltung(ruhe).dreh('huefte', 'z', -20).rumpf(6, dreh=-52).kopf(4, dreh=62).bein('L', vor=20, seit=13, knie=18, ein=4)
    aufsetzen(fig, aus, 'R', -18, 15, -22)
    aus.greif('R', (.72, .10, .12), (.70, .72, .42), pol=(1, .1, -.6)).frei('L').arm('L', vor=62, seit=30, ein=30, beuge=40)
    vorn = Haltung(ruhe).dreh('huefte', 'z', 4).rumpf(20, dreh=6).kopf(0, dreh=-4).bein('L', vor=36, seit=13, knie=38)
    aufsetzen(fig, vorn, 'R', -26, 15, -20)
    vorn.greif('R', (.10, -.92, -.08), (.10, -1, .06), pol=(1, .1, -.3)).arm('L', vor=10, seit=50, beuge=40)
    durch = Haltung(vorn).setz('huefte').dreh('huefte', 'z', 24).rumpf(24, dreh=50).kopf(2, dreh=-44).greif('R', (-.42, -.78, -.30), (-.85, -.42, -.22), pol=(1, .1, -.2)).arm('L', vor=-25, seit=58, beuge=35)
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.20, vorn), (.42, durch), (.60, durch), (1, misch(durch, ruhe, .75)))

    def stapfen(t): return A.gehen(ruhe, 25, 34, arme=26, vorlage=8, dreh=13, wiegen=9, seit=9, beuge=16)(t + .02 * np.sin(TAU * t))
    return Einheit(fig, 2.75, satz(ruhe, stapfen, schlag, sterben(ruhe, 'knie')), 'idle', .46)
