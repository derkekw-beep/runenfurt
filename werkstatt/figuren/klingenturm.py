"""Klingenturm: schmaler Turm aus schwarzem Basalt mit hölzernem Wehrgang, Eisendornen, Galgenkäfig und einem Rad voller Wurfklingen;
oben wirft eine vermummte Messerwerferin."""
from figuren.teile_tuerme import *
from figuren.teile_c import schulterkragen, wadenwickel, riemen, fuehre, haube

RAD, H = .64, 2.50
WEHR = .80                              # Halbmesser des hölzernen Wehrgangs
BASALT = ('#77757a', '#605e64', '#8b898d')


def basalt(moos=.05): return S.fels('#6f6d71', '#424045', moos, .9, .15, '#3e4428')
def boeschung(z): return 1.10 - .10 * np.clip(z / 1.6, 0, 1) + .30 * np.clip(1 - z / .55, 0, 1) ** 1.5


def wurfklinge(k=1.):
    """Schwere Wurfklinge mit Ring am Heft, Griff im Ursprung, Spitze +z → (Stahl, Wickel)."""
    blatt = [(0, .06), (.030, .07), (.052, .16), (.046, .27), (.0, .43), (-.034, .27), (-.030, .16), (-.026, .07)]
    n = umriss(blatt, .020, .007)
    n.v[:, 1] *= np.clip(1.15 - np.abs(n.v[:, 0]) / .055, .15, 1)
    return (n + zylinder((0, 0, -.10), (0, 0, .07), .011, None, 7) + ring(.030, .009, 14, 6).gedreht('x', 90).verschoben(0, 0, -.125)).skaliert(k), R.wickel(-.08, .05, .014, 8).skaliert(k)


def klingenrad(ort, r=.46, klingen=8, leer=(), kipp=-34):
    """Eisenrad auf Bock, in dessen Nabe acht Wurfklingen stecken, Spitzen nach außen."""
    x, y, z = ort
    kl, wi = wurfklinge(1.30)
    lage = [i * 360 / klingen + 22.5 for i in range(klingen) if i not in leer]
    kippe = lambda n: n.gedreht('x', kipp)               # Rad lehnt zurück, die Klingen stehen dem Betrachter offen
    stahl = summe([kl.verschoben(0, -.05, r * .40).gedreht('y', a) for a in lage])
    wickel_ = summe([wi.verschoben(0, -.05, r * .40).gedreht('y', a) for a in lage])
    rad = summe([ring(r * .78, .026, 36, 7, 1.).gedreht('x', 90), ring(r * .30, .022, 24, 7).gedreht('x', 90), zylinder((0, -.09, 0), (0, .12, 0), .075, None, 14, .012), kugel(.050, 10, 7, (0, -.09, 0))] + [zylinder((0, 0, r * .10), (0, 0, r * .78), .013, None, 6).gedreht('y', i * 360 / klingen) for i in range(klingen)])
    bock = summe([balken((g * .30, .16, -z + H + .02), (g * .05, .10, .02), .075) for g in (1, -1)] + [balken((0, .42, -z + H + .02), (0, .10, .0), .065), balken((-.24, .15, -z + H + .20), (.24, .15, -z + H + .20), .05)])
    return [(n.verschoben(x, y, z), s) for n, s in ((kippe(stahl), S.eisen(farbe='#a9adb2', dunkel='#5a5d62', rost=.35)), (kippe(wickel_), S.leder('#33221a')), (kippe(rad), S.schwarzstahl(rost=.6)), (bock, eiche()))]


def galgenkaefig(ort, kaputt=False):
    """Hängender Eisenkorb mit einem alten Gerippe an einem Balken, der aus dem Wehrgang ragt. ort: Ende des Balkens."""
    x, y, z = ort
    h, r = .74, .165
    zb = -.18
    staebe = [rohr([(np.cos(a) * .02, np.sin(a) * .02, zb), (np.cos(a) * r * .8, np.sin(a) * r * .8, zb - .10), (np.cos(a) * r, np.sin(a) * r, zb - .30), (np.cos(a) * r * .9, np.sin(a) * r * .9, zb - h + .08), (np.cos(a) * r * .5, np.sin(a) * r * .5, zb - h)], .011, 5, 12) for a in np.linspace(0, TAU, 8, endpoint=False)]
    korb = summe(staebe + [ring(q, .013, 22, 5).verschoben(0, 0, zb - t) for q, t in ((r * .82, .10), (r * 1.01, .32), (r * .92, .60), (r * .5, h))] + [ring(.026, .008, 10, 5).skaliert(.8, 1.3, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(0, 0, -.02 - .042 * i) for i in range(5)])
    d = np.load(f'{R.HIER}/basis/schaedel.npz')
    kopf = Netz(d['v'].astype(float), [tuple(int(i) for i in q if i >= 0) for q in d['f']])
    kopf = kopf.verschoben(*(-kopf.v.mean(0))).skaliert(.95).gedreht('x', 24).gedreht('y', 14).verschoben(.02, -.05, zb - .26)
    rippen = summe([rohr([(0, .05, t), (g * .085, .01, t - .01), (g * .070, -.06, t - .035), (g * .012, -.075, t - .045)], .009, 5, 10) for g in (1, -1) for t in zb - .37 - np.arange(5) * .034] + [zylinder((0, .05, zb - .32), (0, .05, zb - .60), .014, None, 6)])
    glieder = summe([kapsel(a, b, .015, .013, 7, 4) for a, b in (((.08, 0, zb - .36), (.13, -.06, zb - .52)), ((.13, -.06, zb - .52), (.05, -.13, zb - .60)), ((-.08, 0, zb - .36), (-.12, -.10, zb - .50)), ((-.12, -.10, zb - .50), (-.16, -.19, zb - .62)), ((.05, .02, zb - .60), (.06, -.12, zb - .56)), ((.06, -.12, zb - .56), (.05, -.13, zb - .72)), ((-.05, .02, zb - .60), (-.07, -.10, zb - .58)), ((-.07, -.10, zb - .58), (-.10, -.15, zb - .82)))])
    arm = summe([balken((.62, 0, .03), (-.05, 0, .06), .085), balken((.55, 0, -.42), (.12, 0, .0), .055)])
    T = [(korb, S.schwarzstahl(rost=.9)), (kopf + rippen + glieder, S.knochen('#a8977a', '#5a4630')), (arm, eiche(0))]
    if kaputt: T = [(n.gedreht('y', 22), s) for n, s in T]
    return [(n.verschoben(x, y, z), s) for n, s in T]


def schabracke(r, z, tief=.36, kaputt=False):
    """Zerfetztes Tuch in Teamfarbe rund um den Wehrgang; hinten offen, wo es niemand sieht."""
    rg = np.random.default_rng(6)
    a = np.radians(np.linspace(-118, 118, 121))
    zack = .62 + .38 * np.abs(np.sin(a * 6.5)) ** .7 + rg.uniform(-.10, .06, 121)
    if kaputt: zack *= np.where((a > .25) & (a < .95), .28, 1.) * rg.uniform(.75, 1., 121)
    g = np.array([[(np.sin(w) * (r + .015 + .020 * t * np.sin(w * 26)), -np.cos(w) * (r + .015 + .020 * t * np.sin(w * 26)), z - tief * k * t) for t in np.linspace(0, 1, 9)] for w, k in zip(a, zack)])
    return gitter(g[::-1]).verdickt(-.014), S.tuch(team='haupt')


def heil(kaputt=False, rad=True):
    hz, eis = eiche(), S.schwarzstahl(rost=.6)
    T = grund(1.36, 7, 130, 20, 1.02, ('#3f3830', '#1f1b17'))
    # Turm wächst aus zerklüftetem Fels
    rg = np.random.default_rng(3)
    T.append((summe([stein((s, s * .9, s * k), i, .8, 16).gedreht('z', i * 47).verschoben(np.cos(a) * .80, np.sin(a) * .80, .10) for i, (a, s, k) in enumerate(zip(np.linspace(0, TAU, 13, endpoint=False), rg.uniform(.20, .32, 13), rg.uniform(.8, 1.5, 13)))]), S.fels('#4d4b4c', '#1c1b1c', .14, 1.4, .6, '#3e4428')))
    loch = (lambda a, z: (abs((a - 302 + 180) % 360 - 180) < 30 + 12 * np.sin(z * 11) and .95 < z < 1.75)) if kaputt else None
    w, kern = rundturm(RAD, H, lage=.215, block=.36, saat=33, fehlt=loch)
    T += gemischt(verzogen(w, boeschung), BASALT, 3, .05, '#3e4428') + [(verzogen(kern, boeschung), S.fels('#1c1b1c', '#0c0b0c', 0., 1.2, .1))]
    T += scharte((-.24, -.655, 1.42), -20, .44, .06, False) + scharte((.30, -.98, .55), 20, .40, .06, False) + scharte((.27, -.665, 1.86), 22, .36, .05, False)
    # Eiserne Klammern an der Mauer
    T.append((summe([kasten(.030, .03, .30, .005).verschoben(0, -RAD * float(boeschung(np.array([z]))[0]) - .02, z).gedreht('z', a) for a, z in ((-38, 1.05), (42, 1.30), (-8, 1.95), (50, .72))]), eis))
    # Hölzerner Wehrgang auf Knaggen
    fehlt = (3, 4) if kaputt else ()
    T.append((summe([balken((0, -.58, H - .46), (0, -WEHR + .03, H - .02), .075).gedreht('z', i * 36 + 18) for i in range(10)] + [kasten(.09, .40, .09, .012).verschoben(0, -WEHR + .18, H - .02).gedreht('z', i * 36 + 18) for i in range(10)]), hz))
    T += [(boden_rund(WEHR, H + .05, .06, 36), hz), (bretter(1.08, 1.08, H + .06, .14, .035, 5), altholz(1))]
    T.append((summe([kasten(.150, .035, .30, .008).verschoben(0, -WEHR + .005, H + .16 + .012 * (i % 3)).gedreht('z', i / 32 * 360) for i in range(32) if i // 2 not in fehlt] + [ring(WEHR + .015, .020, 48, 5, 1.6).verschoben(0, 0, H + .07)]), hz))
    # Dornenkranz
    dorn = rohr([(0, -WEHR, H + .12), (0, -WEHR - .10, H + .26), (0, -WEHR - .17, H + .44), (0, -WEHR - .21, H + .66)], [.034, .032, .022, .001], 6, 10)
    T.append((summe([dorn.gedreht('z', i * 30 + 15) for i in range(12) if i not in fehlt] + [ring(WEHR + .025, .017, 48, 6, 2.2).verschoben(0, 0, H + .25)]), S.schwarzstahl(rost=.4)))
    T.append(schabracke(WEHR + .025, H + .10, .40, kaputt))
    T += wappentuch((0, -RAD - .10, H - .42), .50, 1.16, risse=.6 if kaputt else .20, saat=8, bild=.95)
    T += galgenkaefig((-1.22, -.30, H - .06), kaputt)
    if rad: T += klingenrad((0, .62, H + .62), leer=(1, 2, 6) if kaputt else ())
    T += wandfackel((-.36, -.92, .60), 1., 1)
    return T


def schaden():
    st = basalt()
    T = geschwaerzt(heil(True), [(.45, -.55, 1.35), (.55, -.55, H + .2)], .42)
    return T + [(quaderschutt(.35, 12, 8, .14, (.28, .18, .16)).verschoben(.82, -.95, .02), st), (steine((.75, -1.1), .45, 14, (.04, .10), 4, .05), st), (balkenschutt(.3, 4, 3, .07, (.4, .7), .16).verschoben(.8, -.95, .02), verbrannt()),
                flamme((.44, -.60, 1.02), 1.15, 7), flamme((.55, -.58, H + .08), 1.0, 9)]


def truemmer():
    st = basalt(.12)
    T = grund(1.36, 7, 110, 24, 1.05, ('#3f3830', '#1f1b17'))
    hoch = lambda a: .52 + .24 * np.sin(np.radians(a + 20)) + .12 * np.sin(np.radians(a * 5))
    w, _ = rundturm(RAD, 1.0, lage=.215, block=.36, saat=33, fehlt=lambda a, z: z > hoch(a))
    T += gemischt(verzogen(w, boeschung), BASALT, 3, .12, '#3e4428') + gemischt(quaderschutt(.80, 40, 6, .44, (.34, .22, .19)), BASALT, 4, .12, '#3e4428') + [(steine((0, 0), 1.02, 60, (.05, .15), 7, .30), st), (balkenschutt(.72, 9, 5, .08, (.5, 1.1), .52), verbrannt())]
    dorn = rohr([(0, 0, 0), (0, -.17, .08), (0, -.24, .26), (0, -.18, .46)], [.028, .026, .016, .001], 7, 12)
    T.append((summe([dorn.gedreht('x', w).gedreht('z', a).verschoben(x, y, z) for x, y, z, w, a in ((.5, -.5, .42, 50, 30), (-.6, -.4, .36, 80, 140), (.1, -.85, .24, 65, 250), (.75, .1, .30, 30, 80))]), S.schwarzstahl(rost=.6)))
    T += liegt([(n.verschoben(0, 0, -H - .62), s) for n, s in klingenrad((0, 0, H + .62), leer=(1, 2, 5, 6))[:3]], (-.18, -.36, .62), 25, 66)
    T += liegt(wappentuch((0, 0, 0), .55, .75, risse=.5, saat=5), (.42, -.10, .74), -30, 64)
    return geschwaerzt(T + [flamme((-.35, .35, .50), 1., 3)], [(-.3, .3, .5), (.4, .2, .4)], .38)


def werferin():
    """Vermummte Messerwerferin: Kapuze, Gesichtstuch, zerfetzter Schulterumhang in Teamfarbe, Klingen kreuzweis über der Brust."""
    fig = Mensch('frau', hoehe=1.74, haut=S.haut('#a98066', '#8c5644', '#4d3426', .45, .6), formen=Gesicht().wangen(.6, .5).braue(.3, .4), masse={'kopf': 1.16, 'hand': 1.32, 'oarm': (1., 1.16), 'uarm': (1., 1.18), 'brust': (1., 1.04, 1.02), 'oschenkel': (.94, 1.08), 'uschenkel': (.94, 1.12), 'fuss': 1.2})
    team, dunkel, leder, stahl = S.tuch(team='haupt'), S.tuch('#2b2826', '#100e0d'), S.leder('#3a281c'), S.eisen(farbe='#a9adb2', dunkel='#5a5d62', rost=.35)
    fig.teil('augen', fig.augen, S.auge('#6a7a5a', '#c9bda8'))
    hose(fig, dunkel, .014, 1.95)
    hemd(fig, dunkel, .022, 1.85, .50, .02)
    stiefel(fig, S.leder('#241810', boden=.12), .60, .015)
    wadenwickel(fig, S.tuch('#4a4238', '#221d17'), .30, .95, 7, .024, 'LR', 'uarm')
    brustplatte(fig, leder, .036, True, 10)
    for a, b in ((-48, 48), (128, 232)): fig.teil(f'schurz{a}', fig.rock(.61, .30, weite=.10, falten=6, ab=.040, bogen=(a, b), nu=32, zipfel=.10), team, schwung=wehen(.03))
    fig.teil('gurt', fig.guertel(.605, .055, ab=.052), leder)
    riemen(fig, (.10, .80), (-.10, .62), leder, .055, .014, .056)
    riemen(fig, (-.10, .80), (.10, .62), leder, .055, .014, .064, 'riemen2')
    kl, wi = wurfklinge(.50)
    for i, (x, z, w) in enumerate(((.075, .765, 34), (.035, .725, 34), (-.035, .725, -34), (-.075, .765, -34))):
        o = v3(x * fig.h, -.175, z * fig.h)
        trage(fig, 'brust', [('klinge', kl, stahl), ('heft', wi, dunkel)], o, 1., rot('y', w) @ rot('x', 8))
    schulterkragen(fig, team, .85, .665, .09, .046, 8, 11, .07, .8, 'kragen')
    haube(fig, team, 1.02, .34, .30, .25, .55)
    m, h = kopfmass(fig)
    fig.starr('gesichtstuch', drehteil([(.80, -1.25), (1.04, -.95), (1.10, -.55), (1.06, -.22)], 26, deckel=False).verdickt(.05).skaliert(*(h * 1.03)).verschoben(*(m + (0, -.02, 0))), 'kopf', dunkel)
    haut_unter_kleidung_weg(fig)
    kl, wi = wurfklinge(1.30)
    for q in 'RL': fuehre(fig, q, [('wurfklinge' + q, kl, stahl), ('heft' + q, wi, dunkel)], 1., achse=1, sichtbar='messer' + q)
    ruhe = Haltung().rumpf(12, dreh=-14).kopf(-6, dreh=12).bein('L', vor=22, knie=28, seit=12, ein=-6).bein('R', vor=-14, knie=24, seit=13, ein=-24)
    ruhe.greif('R', (.42, -.30, -.42), (.45, -.70, .30), pol=(1, .6, -.5)).greif('L', (.20, -.62, -.22), (-.25, -.85, .35), pol=(1, .3, -.7)).faust('R').faust('L')
    ruhe.extra.update(messerR=1, messerL=1)
    aus = Haltung(ruhe).rumpf(-8, dreh=-46).kopf(-2, dreh=44).bein('L', vor=30, knie=20, seit=12).bein('R', vor=-18, knie=36, seit=14, ein=-26)
    aus.greif('R', (.50, .34, .52), (.10, .75, .65), pol=(1, .4, .2)).greif('L', (.26, -.86, .16), (0, -.5, .85), pol=(1, .3, -.6))
    wurf = Haltung(ruhe).rumpf(22, dreh=34).kopf(-14, dreh=-28).bein('L', vor=40, knie=46, seit=12).bein('R', vor=-34, knie=16, seit=12, ein=-24)
    wurf.greif('R', (-.10, -.96, .06), (-.1, -.95, -.15), pol=(1, .3, .1)).greif('L', (.42, .10, -.35), (.3, .1, .9), pol=(1, .8, -.3)).faust('R', .25, .2)
    wurf.extra.update(messerR=0, messerL=1)
    nach = Haltung(wurf).rumpf(18, dreh=20)
    return fig, {'idle': (1, A.stehen(ruhe)), 'windup': (2, A.folge((0, ruhe), (1, aus))), 'strike': (4, A.folge((0, aus), (.30, wurf), (.6, nach), (1, ruhe)))}


def bau():
    fig, anims = werferin()
    return Bauwerk(lambda z: {'heil': heil, 'schaden': schaden, 'truemmer': truemmer}[z](), 3.75, Oben(fig, anims, (0, -.12, H + .07), .72),
                   feuer=[(.48, -.60, 1.25), (.55, -.58, H + .3)], licht=[(-.36, -.99, .88, .4)])
