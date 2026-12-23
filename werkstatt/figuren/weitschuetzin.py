"""Scharfschützin: einäugige Musketierin mit Kapuze und langem Mantel, überlange Luntenbüchse auf der Stützgabel; schießt kniend."""
from .teile_c import *

LAUF, AUFLAGE = 1.42, .82      # Länge des Laufs und Stelle, an der er in der Gabel liegt (Meter, vor der Vergrößerung)
K = 1.16                       # Größe der Büchse
GABEL = 1.14                   # Länge der Stützgabel
STAND = v3(-.095, -1.81, 0)    # wo die Gabel im Anschlag auf dem Boden steht (bei 1,8 m Körpergröße)


def buechse():
    """Luntenschlossbüchse: Lauf entlang z, Griff im Ursprung, Oberseite -y, Schloss auf der rechten Seite (+x)."""
    holz, eisen = S.holz('#5b3a22', '#22130a'), S.eisen('#7f8186', '#3c3d40', rost=.55)
    lauf = drehteil([(0, .08), (.026, .08), (.026, .30), (.021, .34), (.0185, LAUF - .04), (.026, LAUF - .035), (.026, LAUF), (.011, LAUF), (.010, LAUF - .06), (0, LAUF - .06)], 8, deckel=False).verschoben(0, -.030, 0)
    schaft = rohr([(0, .060, -.44), (0, .046, -.30), (0, .006, -.10), (0, 0, .06), (0, -.004, .50), (0, -.008, LAUF - .30)], [.046, .043, .028, .027, .025, .018], 10, 26, quer=.80, auf=(0, 1, 0))
    kolben = kasten(.050, .125, .075, .016).verschoben(0, .060, -.44)
    baender = sum((ring(.0275, .0045, 16, 6, 2.).skaliert(.95, 1.25, 1).verschoben(0, -.014, z) for z in (.42, .74, LAUF - .33)), LEER)
    schloss = kasten(.012, .045, .16, .004).verschoben(.028, -.004, .10) + rohr([(.036, .0, .13), (.040, -.045, .165), (.036, -.075, .13), (.034, -.080, .10)], [.007, .006, .005, .004], 6, 12) + kasten(.028, .030, .035, .006).verschoben(.034, -.036, .070)
    abzug = rohr([(0, .030, .06), (0, .060, .02), (0, .066, -.09)], .006, 6, 8)
    korn = kasten(.006, .022, .02, .002).verschoben(0, -.060, LAUF - .05) + kasten(.022, .018, .012, .003).verschoben(0, -.060, .20)
    lunte = rohr([(.034, -.080, .10), (.050, -.050, .16), (.055, .020, .20), (.045, .060, .10), (.030, .055, -.02)], .0055, 6, 16)
    return [('lauf', lauf, eisen, dict(kante=25)), ('schaft', schaft + kolben, holz), ('schloss', schloss + abzug + korn + baender, S.bronze()), ('lunte', lunte, S.tuch('#8a8068')), ('glut', kugel(.010, 8, 6, (.034, -.082, .092)), S.glut('#ff5a18', '#ffc070', 5.))]


def gabel_an(fig):
    """Stützgabel: extra['gabel'] 1 steht sie unter dem Lauf auf dem Boden, 0 trägt sie die linke Hand als Stock."""
    f = fig.h / 1.8
    L = GABEL * f
    schaft = zylinder((0, 0, .05), (0, 0, L - .02), .0155, .0145, 9) + wickel(L * .62, L * .78, .017, 9)
    a = np.radians(np.linspace(-200, 20, 15))
    eisen = rohr(np.stack([.052 * np.cos(a), 0 * a, L + .035 + .052 * np.sin(a)], 1), [.006, .011, .013, .011, .006], 7) + zylinder((0, 0, .07), (0, 0, 0), .017, .003, 8) + zylinder((0, 0, L - .06), (0, 0, L - .005), .019, .016, 9)

    def lage(h):
        g = h.extra.get('gabel', 0.)
        c, M = fig.griff('L')
        oben, ax, quer = c + M[:, 2] * L * .30, M[:, 2], M[:, 0]
        if g > 0:
            # Der Fuß bleibt stehen, der Lauf gleitet beim Rückstoß durch die Gabel: Stelle am Lauf im Abstand L vom Fuß
            r, F = waffenlage(fig, 'R', h)
            d, z = r - (0, 0, .045 * f) - STAND * f, F[:, 2]
            mitte = -(d @ z)
            halb = np.sqrt(max(0, mitte ** 2 - d @ d + L * L))
            t = d + z * np.clip(mitte - halb, AUFLAGE * K - .15, LAUF * K - .10)
            oben, ax, quer = oben * (1 - g) + (STAND * f + t) * g, norm(ax * (1 - g) + norm(t) * g), quer * (1 - g) + F[:, 0] * g
        x = norm(quer - ax * (quer @ ax))
        return fallen_gelassen(h, oben, np.stack([x, np.cross(ax, x), ax], 1))

    def form(netz): return lambda h, phase: (lambda o, F: o + (netz.v - (0, 0, L)) @ F.T)(*lage(h))
    for name, n, st in (('gabelschaft', schaft, S.holz('#6b4c2f')), ('gabel', eisen, S.eisen(rost=.6))): beweglich(fig, name, n, form(n), st)


def pulverflaschen(fig, winkel, hoehen):
    """Die 'zwölf Apostel': gedrechselte Pulvermaße am Bandelier."""
    for w, z in zip(winkel, hoehen):
        n = drehteil([(0, -.115), (.016, -.112), (.019, -.09), (.018, -.035), (.012, -.025), (.013, -.008), (0, -.004)], 12, deckel=False)
        trage(fig, 'brust' if z > .72 else 'bauch', [('pulvermass', n, S.holz('#7a5636', '#3a2413')), ('schnur', rohr([(0, 0, -.01), (0, .012, .03)], .004, 5), S.leder('#2a1c12'))], koerperpunkt(fig, w, z, .072), 1.15, rot('z', w))


def bau():
    gesicht = Gesicht().alt(.42).wangen(.5, .5).nase(.18, 0, .2).braue(.3, .6)
    fig = Mensch('frau', hoehe=1.72, haut=S.haut('#b08a70', '#94604c', '#543628', falten=.35, dreck=.55), formen=gesicht,
                 masse={'kopf': 1.18, 'hand': 1.28, 'oarm': (1., 1.04), 'uarm': (1., 1.05), 'brust': (1., 1.0, .98), 'schluessel': (1.05, 1.02), 'oschenkel': (.95, 1.02), 'uschenkel': (.95, 1.10), 'fuss': 1.15})
    nur_haut(fig, *KOPF, *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#6a7f8a', '#c6bcab'))
    m, h = kopfmass(fig)
    grau = S.haar('#6e675c', '#a59c8a')
    schlaefenhaar(fig, grau, .18, 100)
    haaransatz(fig, grau)
    brauen(fig, S.haar('#5e574c', '#8d8472'), .13, .08)
    klappe = S.leder('#1c1410', abrieb='#5a4632')
    trage(fig, 'kopf', [('klappe', kugel((.27, .10, .22), 14, 8), klappe), ('klappenband', ring(1.04, .035, 40, 5, 2.2).gedreht('y', -14).verschoben(-.30, .98, .03), klappe)], m + h * (.36, -.96, -.06), h)

    # Beine und Stiefel
    leder = S.leder('#3f2c1f', boden=.14)
    hose(fig, S.tuch('#57503f', '#2f2b22', boden=.3), .015, 1.6)
    stiefel(fig, leder, .80, .022, stulpe=.08)

    # Langer Ledermantel, vorn offen; Halstuch, Kapuze, kurzer Radmantel in Teamfarbe
    mantel = S.leder('#4b3a2b', '#231810', '#7c6246', boden=.25)
    hemd(fig, mantel, .026, 1.88, .57, .012)
    fig.teil('schoesse', fig.rock(.62, .20, weite=.17, falten=7, ab=.034, tiefe=.018, bogen=(28, 332), nu=74, nv=18, zipfel=.03, dicke=.008), mantel, schwung=wehen(.04))
    fig.teil('gurt', fig.guertel(.612, .055, ab=.048), S.leder('#241810'))
    schienen(fig, S.leder('#33251a'), ('uarm',), .034, .30, .92)
    team = S.tuch(team='haupt')
    fig.teil('schurz', fig.rock(.612, .36, weite=.05, falten=3, ab=.034, tiefe=.012, bogen=(-26, 26), nu=24, nv=14, zipfel=.03, beine=.95), team, schwung=wehen(.03))
    haube(fig, S.tuch('#3e382f', '#211d18'), 1.04, .34, .12, hals=.60)
    fig.teil('umhang', fig.umhang(.80, .27, .40, .86, .26, 5, .028, zipfel=.05), team, schwung=wehen(.05))
    schulterkragen(fig, team, .86, .655, .075, .058, 8, 0, 0, .9, 'radmantel', nv=14, offen=60)

    # Bandelier mit Pulvermaßen, Kugelbeutel, Pulverhorn
    riemen(fig, (.085, .81), (-.095, .60), S.leder('#5e4128'), .048, .010, .052)
    pulverflaschen(fig, (34, 16, -2, -20, -40), (.765, .735, .705, .675, .645))
    trage(fig, 'huefte', tasche(.12, .13, .055, S.leder('#5e4128')), koerperpunkt(fig, -62, .605, .085), 1.1, rot('z', -62))
    horn = rohr([(0, 0, 0), (.03, -.01, -.08), (.09, -.01, -.14), (.17, 0, -.14)], [.036, .031, .021, .007], 12, 18)
    trage(fig, 'huefte', [('horn', horn, S.knochen('#8a7650', '#3c2c18')), ('hornring', ring(.036, .006, 18, 6), S.bronze())], koerperpunkt(fig, 66, .60, .09), 1.2, rot('z', 80))
    fuehre(fig, 'R', buechse(), K)
    gabel_an(fig)

    # Ruhe: Büchse geschultert, Gabel als Stock
    ruhe = Haltung().rumpf(2, dreh=-8).kopf(4, dreh=12).bein('L', vor=10, seit=8, knie=8).bein('R', vor=-8, seit=6, knie=8, ein=-16)
    ruhe.greif('R', (-.06, -.44, -.38), (-.10, .56, .80), pol=(.7, .4, -1)).greif('L', (.30, -.52, -.36), (.10, -.10, 1), pol=(.8, .4, -.7)).faust('R').faust('L')
    ruhe.extra.update(gabel=0)

    # Anschlag kniend: linkes Bein vorn aufgestellt, rechtes Knie am Boden
    f = fig.h / 1.8
    knien = Haltung(ruhe).dreh('huefte', 'z', -26).rumpf(14, dreh=-14).kopf(6, neig=15, dreh=38).bein('L', vor=84, seit=14, knie=88, ein=-20).bein('R', vor=2, seit=14, knie=106, ein=-6)
    knien.setz('fuss.R').dreh('fuss.R', 'x', -12)

    def anschlag(ort, stiel, koerper=knien):
        k = setze(fig, Haltung(koerper), 'R', np.array(ort) * f, stiel, (1, .4, -.3)).mitgreifen('L', .50, (.5, .2, -1)).faust('L', .7, .6)
        k.extra['gabel'] = 1
        return k
    heben = anschlag((-.13, -.24, .985), (.03, -1, -.03))
    ziel = anschlag((-.105, -.24, 1.045), (.02, -1, -.045))
    stoss = anschlag((-.125, -.10, 1.085), (.03, -1, .10), Haltung(knien).rumpf(3, dreh=-20).kopf(0, neig=8, dreh=42))
    ab = anschlag((-.13, -.22, 1.00), (.03, -1, .02))
    marsch = Haltung(ruhe).rumpf(5, dreh=0).kopf(0)
    return Einheit(fig, 2.05, satz(ruhe, A.gehen(marsch, 27, 40, vorlage=5, wiegen=3, rahmen=.09), (A.folge((0, heben), (.7, ziel), (1, ziel)), A.folge((0, ziel), (.07, stoss), (.25, stoss), (.8, ab), (1, heben))), sterben(ruhe, 'seite')), 'windup', .50)
