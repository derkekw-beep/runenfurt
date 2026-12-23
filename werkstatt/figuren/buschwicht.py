"""Buschgoblin: kauernder Meuchler unter einem Tarnmantel aus Laub und Zweigen, Kapuze in Teamfarbe, zwei Dolche im Rückhandgriff."""
from kit import *
from figuren.teile_f import *


def tarnmantel(fig, saat=0):
    """Laub in dichten Lagen auf Schultern, Rücken und Kapuze, dazwischen sperrige Zweige."""
    f = fig.h / 1.3
    v, a = fig.koerper.v, fig.koerper.normalen()
    oben = fig.G['hals'][0][2]
    rg = np.random.default_rng(saat)
    m = (fig.g('brust', 'bauch', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R') > .6) & (v[:, 2] > oben - .30 * f) & ((v[:, 1] > .0) | (v[:, 2] > oben - .10 * f))
    i = rg.choice(np.where(m)[0], 560)
    p = v[i] + a[i] * (rg.uniform(.012, .045, len(i)) * f)[:, None]
    N = blaetter(p, a[i] * .55 + (0, .15, -.8) + v[i] * (2., 1., 0), .072 * f, saat)
    N.w = np.repeat(fig.koerper.w[i], 7, 0)
    fig.teil('laubmantel', N, laub(), kante=0)
    holz_, laub_ = LEER, LEER
    k = 0
    for x, y, z, neig, dreh, l in ((-.10, .07, .02, 34, -52, .34), (.11, .07, .02, 30, 46, .38), (-.04, .10, .0, 46, -14, .42), (.05, .10, -.03, 58, 20, .34), (-.09, .10, -.10, 74, -30, .28), (.08, .10, -.12, 78, 32, .26)):
        d = rot('z', dreh) @ rot('x', -neig) @ v3(0, 0, 1)
        h_, orte, ri = zweig(fig.G['brust'][1] + f * v3(x, y, z), d, l * f, .010 * f, 1, saat + k)
        holz_ = holz_ + h_
        w = np.repeat(np.arange(len(orte)), 4)
        laub_ = laub_ + blaetter(orte[w], ri[w] + rg.normal(size=(len(w), 3)) * .8, .060 * f, saat + k)
        k += 1
    fig.starr('zweige', holz_, 'brust', S.holz('#4a3826', '#1c130b'))
    fig.starr('zweiglaub', laub_, 'brust', laub('#44521f', '#7a6430'), kante=0)
    # Büschel auf der Kapuze: zwei gespreizte Reiser wie ein kahles Geweih, dazu Blätter
    mk, h = kopfmass(fig)
    holz_, laub_ = LEER, LEER
    for g, neig, l in ((1, 30, .24), (-1, 36, .21), (.25, 12, .17)):
        h_, orte, ri = zweig(mk + h * (g * .45, .15, .95), rot('y', g * neig) @ rot('x', -18) @ v3(0, 0, 1), l * f, .009 * f, 1, saat + k)
        holz_ = holz_ + h_
        w = np.repeat(np.arange(len(orte)), 2)
        laub_ = laub_ + blaetter(orte[w], ri[w], .050 * f, saat + k)
        k += 1
    kopf = fig.g('kopf') > .6
    q = np.where(kopf & (v[:, 2] > mk[2] + .35 * h[2]) & (v[:, 1] > mk[1] - .5 * h[1]) & (np.abs(v[:, 0]) < h[0]))[0]
    i = rg.choice(q, 60)
    laub_ = laub_ + blaetter(v[i] + a[i] * .24 * h[0], a[i] * .4 + (0, .8, -.2), .055 * f, saat)
    fig.starr('reiser', holz_, 'kopf', S.holz('#4a3826', '#1c130b'))
    fig.starr('kopflaub', laub_, 'kopf', laub(), kante=0)


def bau():
    spitz = Gesicht(goblingesicht()).ohren(.85, .12, .75).kinn(.4, 0, .3)
    fig = goblin(1.25, wichthaut('#3d4526', '#5d5c38', '#171c10', '#4f3a28', bemalung='#1c2212'), spitz, {'kopf': (1.34, 1.42, 1.5), 'oarm': (1.12, .90), 'uarm': (1.22, .98), 'oschenkel': (.78, .95), 'uschenkel': (.80, .95)}, auge=('#d8b020', '#a09050', 1.4), saat=21, zaehne=4)
    f = fig.h / 1.3
    hose(fig, S.leder('#33291c', boden=.12), .014, 1.25)
    hemd(fig, S.tuch('#4a4430', '#1f1c12', boden=.1), .012, .9, .50)
    fig.teil('rock', fig.rock(.60, .33, weite=.10, falten=8, zipfel=.13, ab=.030, nu=70), S.tuch(team='haupt'), schwung=ueber_bein(fig, .03))
    fig.teil('gurt', fig.guertel(.575, .05, ab=.036), S.leder('#2a1c12'))
    halstuch(fig, tief=.11, spitze=.12, ab=.026)
    gugel(fig, S.tuch(team='haupt'))
    tarnmantel(fig)
    for q in 'LR':
        binden(fig, 'uarm.' + q, S.leder('#33261a'), .30, .95, 6, saat=1)
        binden(fig, 'uschenkel.' + q, S.leder('#33261a'), .50, .95, 5, saat=2)
        dolch_ = [(n, z.gedreht('x', 180), st) for n, z, st in R.schwert(.25, .050, .085, .12, eis=S.eisen(rost=.8, dunkel='#34322e'), zier=S.eisen(rost=1.), knauf=.018)]
        gib(fig, q, dolch_, 1.30 * f)
    ruhe = Haltung().rumpf(48, dreh=-6).kopf(-44, dreh=6).bein('L', vor=62, knie=82, seit=18, ein=-12).bein('R', vor=30, knie=80, seit=20, ein=-20)
    for q, y in (('L', -.62), ('R', -.40)):
        ruhe.greif(q, (.42, y, -.10), (-.45, .15, 1), pol=(1, .5, .1)).faust(q)
    hoch = Haltung(ruhe).rumpf(8, dreh=0).kopf(-10).bein('L', vor=30, knie=40, seit=14).bein('R', vor=-6, knie=44, seit=16)
    tief = Haltung(ruhe).rumpf(64, dreh=0).kopf(-54).bein('L', vor=80, knie=78, seit=12).bein('R', vor=-34, knie=34, seit=12)
    nach = Haltung(tief).rumpf(56)
    for q in 'LR':
        hoch.greif(q, (.42, .10, .82), (.1, .45, .9), pol=(1, .3, 0))
        lege(fig, tief, q, (.10 if q == 'L' else -.10, -.62, .52), (0, 1, .45), pol=(1, .3, .2))
        nach.greif(q, (.62, -.50, -.34), (.9, .1, .5), pol=(1, .4, .2))
    schleichen = Haltung(ruhe).rumpf(56).kopf(-50)
    gang = A.gehen(schleichen, 38, 64, vorlage=2, wiegen=6, beuge=66, dreh=12, seit=14, rahmen=.14)
    return Einheit(fig, 1.40, satz(ruhe, gang, (A.folge((0, ruhe), (1, hoch)), A.folge((0, hoch), (.36, tief), (.48, tief), (.70, nach), (1, misch(nach, ruhe, .7)))), tod(fig, ruhe, 'vorn', 72), (4, 6, 4, 6, 6)), schritt=.60)
