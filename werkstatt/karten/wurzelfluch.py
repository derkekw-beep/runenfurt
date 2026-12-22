"""Goblinfluch: ein Krieger bricht in grünem Licht in die Knie, Gesicht und Hände werden schon zum Goblin; der Helm liegt im Gras."""
from karten import *
from figuren.teile_f import goblin, wichthaut, lege, ueber_bein, lederriemen


def halb(fig, v):
    """Goblinzüge zu vier Fünfteln – der Mensch ist noch zu erkennen."""
    return v + .82 * (Gesicht(goblingesicht()).ohren(1.05, .15, .9)(fig, v.copy()) - v)


def verwandelter():
    haut_ = wichthaut('#6d6a3c', '#968656', '#38461e', '#4c6024', falten=.9)
    masse = {'kopf': 1.20, 'hals': 1.0, 'hand': 1.55, 'oarm': (.98, 1.10), 'uarm': (1.02, 1.05), 'oschenkel': (.93, 1.05), 'uschenkel': (.93, 1.05), 'fuss': 1.15, 'brust': (1., 1.10), 'bauch': 1., 'schluessel': (1.10, 1.1)}
    f = goblin(1.75, haut_, halb, masse, auge=('#9ad83a', '#c8d890', 5.), saat=81, zaehne=5, hauer=.10)
    k, st = S.kette(), S.eisen(rost=.5)
    hemd(f, k, .016, 1.35, .44, .02)
    hose(f, k, .013, 1.9)
    stiefel(f, S.leder('#33221a'), .5)
    f.teil('rock', f.rock(.60, .30, weite=.10, falten=8, ab=.034, zipfel=.05, nu=80, nv=20), S.tuch(team='haupt'), schwung=ueber_bein(f, 0., .05))
    f.teil('gurt', f.guertel(.575, .045, ab=.046), S.leder('#33221a'))
    lederriemen(f, 'R', breite=.05, ab=.034)
    schulterplatte(f, st, .115, 3)
    schienen(f, st, ('uschenkel',), .026, .05, .85)
    haare(f, S.haar('#3a2a1c', '#6b5238'), .15, .005, 420, bereich='kranz', krause=.4)
    return f


def irrlicht():
    """Ranken aus grünem Licht winden sich um den Verfluchten nach oben."""
    N = Netz(np.zeros((0, 3)), [])
    for i, (r, start, hoch, dick) in enumerate(((.74, .2, 1.10, .012), (.84, 2.4, .95, .010), (.66, 4.3, 1.20, .009), (.92, 5.4, .80, .008))):
        t = np.linspace(0, 1, 60)
        a = start + t * 7.2
        q = r * (1 - .45 * t) * (1 + .10 * np.sin(t * 17 + i))
        N = N + rohr(np.stack([np.cos(a) * q, np.sin(a) * q, .04 + hoch * t ** 1.15 + .05 * np.sin(t * 13 + i)], 1), dick * np.sin(np.pi * np.clip(t * .96 + .03, 0, 1)) ** .7, 6)
    rg = np.random.default_rng(3)
    for i in range(60):
        w, z = rg.uniform(0, TAU), rg.uniform(.05, 1.9)
        q = rg.uniform(.35, .95) * (1 - .25 * z)
        N = N + stein(rg.uniform(.004, .014), i, .2, 8).verschoben(np.cos(w) * q, np.sin(w) * q, z)
    return N


def szene():
    f = verwandelter()
    h = Haltung().rumpf(8, neig=6, dreh=-6).kopf(-26, neig=-10, dreh=-6).bein('L', vor=84, knie=96, seit=20).bein('R', vor=2, knie=96, seit=14, fuss=-40)
    f.stell(h)
    kopf = f.punkt('kopf', kopfmass(f)[0])
    lege(f, h, 'R', kopf + (-.20, -.02, -.06), (.15, .2, 1), pol=(1, -.1, -.3)).faust('R', .40, .3)
    lege(f, h, 'L', kopf + (.24, -.40, -.34), (.3, -.1, 1), pol=(1, .3, -.8)).faust('L', .30, .15)
    k = kopfmass(fig('eisenwaechter').fig)[1]
    helm_ = drehteil([(.98, -1.05), (1.06, -.98), (1.10, -.1), (1.06, .35), (.98, .74), (.70, .98), (0, 1.04)], 32, deckel=False).verdickt(.06).skaliert(*(k * 1.15))
    kreuz = (kasten(.12, .06, 1.75, .02).verschoben(0, -1.12, -.12) + kasten(1.62, .10, .05, .02).verschoben(0, -1.075, .06)).skaliert(*(k * 1.15))
    liegt = lambda n: n.gedreht('x', -78).gedreht('z', 38).verschoben(-.50, -.52, .15)
    klinge_ = [(z.gedreht('x', 90).gedreht('z', 118).verschoben(.50, -.50, .05), st) for _, z, st in R.schwert(.85, .062, .22, .18)]
    extra = [(liegt(helm_), S.eisen()), (liegt(kreuz), S.bronze()), (irrlicht().verschoben(0, -.05, 0), S.glut('#38b428', '#b4f070', 4.))] + klinge_
    return dict(gruppe=[(f, h, (.0, 0), -16)], stimmung='gift', el=2, hoehe=1.62, mitte=.93, extra=extra, fuell=1.3, glanz=1.3, team=(.12, .17, .26))
