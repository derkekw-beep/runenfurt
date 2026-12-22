"""Totenkönig: aus dem Grab gestiegener Herrscher. Gezackte Eisenkrone, weißes Resthaar, zerfressener Königsmantel mit Pelzkragen, rostiger Prunkharnisch über den Rippen, Runenschwert, kaltes Licht in den Augen."""
from kit import *
from figuren.teile_d import *


def krone(fig, gold):
    """Schwerer Reif mit hohen, ungleichen Zacken; zwei sind abgebrochen."""
    z = [1.30, .82, 1.05, .40, 1.12, .86, 1.20, .52, .98, .80]
    k = drehteil([(1.05, .10), (1.10, .14), (1.08, .30), (1.13, .48), (1.13, .54)], 48, deckel=False).verdickt(.08)
    k = k + ring(1.10, .045, 48, 8).verschoben(0, 0, .13) + ring(1.14, .045, 48, 8).verschoben(0, 0, .50)
    for i, hz in enumerate(z):
        spitz = hz > .6
        kopf = [(.075, hz * .72), (0, hz), (-.075, hz * .72)] if spitz else [(.10, hz), (.02, hz * .74), (-.06, hz * .96), (-.10, hz * .62)]
        n = umriss([(-.20, 0), (.20, 0), (.14, hz * .34)] + kopf + [(-.14, hz * .34)], .085, .02)
        k = k + n.gedreht('x', 9).verschoben(0, -1.10, .48).gedreht('z', i * 36)
        k = k + kugel((.075, .05, .075), 10, 8, (0, -1.14, .31)).gedreht('z', i * 36 + 18)
    m, h = kopfmass(fig)
    fig.starr('krone', k.gedreht('x', -7).gedreht('y', 4).skaliert(*(h * (1.03, 1.03, .98))).verschoben(*(m + (0, 0, h[2] * .12))), 'kopf', gold)


def pelzkragen(fig, st, haar_, saat=3):
    """Wulst aus struppigem Pelz über Schultern und Brustansatz."""
    f = fig.h / 1.7
    a = fig.G['hals'][0]
    A = np.linspace(0, TAU, 64, endpoint=False)
    vorn = np.cos(A)
    P = np.stack([np.sin(A) * .215, -np.cos(A) * .155 + .015, .015 - .075 * np.clip(vorn, 0, 1) ** 1.5 - .035 * np.abs(np.sin(A)) ** 3 + .035 * np.clip(-vorn, 0, 1)], 1) * f + a
    T = norm(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    aus = norm(np.cross(T, v3(0, 0, 1)) * -1)
    r = (.060 + .010 * np.sin(A * 7) + .008 * np.sin(A * 13 + 1)) * f
    n = gitter(np.array([[p + (e * np.cos(w) + norm(np.cross(e, t)) * np.sin(w) * .8) * rr for w in np.linspace(0, TAU, 12, endpoint=False)] for p, e, t, rr in zip(P, aus, T, r)]), True, True)
    if (n.normalen() * (n.v - np.repeat(P, 12, 0))).sum() < 0:
        n.f = [q[::-1] for q in n.f]
    n.w = fig.w_starr(len(n.v), 'brust')
    fig.teil('kragen', n, st)
    rg = np.random.default_rng(saat)
    i = rg.choice(len(n.v), 1900)
    no = n.normalen()[i]
    L = R.straehnen(n.v[i], norm(no + norm(n.v[i] - a - v3(0, 0, .02)) * .4 + (0, 0, -.35)), .082 * f, .0052 * f, 4, 3, .30, .55, saat)
    L.w = fig.w_starr(len(L.v), 'brust')
    fig.teil('kragenhaar', L, haar_, kante=0)


def runenschwert():
    """Breites Königsschwert, schartig, mit goldtauschierten Zeichen in der Hohlkehle."""
    eis, gold = S.eisen('#7f858c', '#34373c', rost=.7), S.bronze(farbe='#8d6c38', rost=.3)
    n = klinge(1.42, .150, .026, .16, 26, verjuengung=.78)
    rg = np.random.default_rng(8)
    for z, g, t in zip(rg.uniform(.25, 1.2, 7), rg.choice((-1, 1), 7), rg.uniform(.010, .026, 7)):
        nah = np.exp(-((n.v[:, 2] - z) / .022) ** 2) * (np.sign(n.v[:, 0]) == g) * (np.abs(n.v[:, 0]) > .03)
        n.v[:, 0] -= g * t * nah
    z0 = .20
    T = [('klinge', n.verschoben(0, 0, z0), eis)]
    parier = rohr([(-.27, 0, z0 + .055), (-.24, 0, z0 - .01), (0, 0, z0 - .02), (.24, 0, z0 - .01), (.27, 0, z0 + .055)], [.020, .030, .034, .030, .020], 10, 22) + kasten(.13, .075, .10, .02).verschoben(0, 0, z0 - .01)
    knauf = kugel((.058, .042, .058), 14, 10, (0, 0, -.36)) + ring(.050, .012, 20, 6).gedreht('x', 90).verschoben(0, 0, -.36)
    T += [('parier', parier + knauf, gold), ('griff', zylinder((0, 0, -.32), (0, 0, z0), .024, .021, 12) + R.wickel(-.30, z0 - .06, .023, 13), S.leder('#2a1c16'))]
    runen = LEER()
    formen = ([(0, -.035, 0, .035), (0, .035, .022, .012), (0, .005, .022, -.018)], [(0, -.035, 0, .035), (0, .010, -.022, .032), (0, .010, .022, .032)], [(-.016, -.035, .016, .0), (.016, .0, -.016, .035)], [(-.016, -.035, -.016, .035), (.016, -.035, .016, .035), (-.016, .012, .016, -.012)])
    for i in range(7):
        for x0, y0, x1, y1 in formen[(i * 3) % 4]:
            for s in (1, -1):
                runen = runen + zylinder((x0, s * .0095, z0 + .16 + i * .135 + y0), (x1, s * .0095, z0 + .16 + i * .135 + y1), .0045, None, 5)
    return T + [('runen', runen, S.gold(farbe='#c79a4a', rauh=.3))]


def bau():
    fig = gerippe(2.45, S.knochen('#c2b08c', '#5e4c34', '#1c140e', s=.75), ('oschenkel.L', 'oschenkel.R', 'huefte', 'bauch'), kopf=1.34, kiefer=1.34, hand=1.75, brust=(1.0, 1.32, 1.22), schluessel=(1.25, 1.5), oarm=(1.05, 1.9), uarm=(1.05, 1.95), fuss=1.5)
    f = fig.h / 1.5
    gold = S.bronze(farbe='#94713a', dunkel='#3a2a16', rost=.35)
    platte = S.eisen('#8d8f92', '#45464a', rost=1.1, rauh=.46)
    team, dunkel = S.tuch(team='haupt'), S.tuch('#2b2729', '#121012', boden=.3)
    augen(fig, S.glut('#6cc6ee', '#e4f8ff', 5.), .0115, tief=.64)

    # Gewand, Harnisch, Mantel
    fig.teil('robe', fig.rock(.585, .035, weite=.20, falten=11, tiefe=.032, ab=.020, zipfel=.10, nu=96, nv=22), dunkel, schwung=schleppe(wehen(.03)))
    fig.teil('latz', fig.rock(.585, .10, weite=.215, falten=11, tiefe=.032, ab=.046, zipfel=.09, bogen=(-30, 30), nu=30, nv=22), team, schwung=schleppe(wehen(.03)))
    fig.teil('harnisch', rippenhemd(fig, .805, .60, .024, zug=.42, loecher=.13, saat=11, dicke=.012), platte)
    fig.teil('ketten', rippenhemd(fig, .61, .50, .030, zug=0, zipfel=.03, saat=3, nv=8), S.kette('#6f665a'))
    fig.teil('gurt', fig.guertel(.585, .06, dicke=.018, ab=.050), S.leder('#2c1d16'))
    vorn = fig.koerper.v[np.abs(fig.koerper.v[:, 2] - fig.z(.585)) < .06, 1].min()
    fig.starr('schnalle', drehteil([(0, 0), (.075, 0), (.085, .02), (.05, .04), (0, .05)], 20).gedreht('x', 90).verschoben(0, min(vorn, -.10) - .07, fig.z(.585)), 'huefte', gold)
    schulterplatte(fig, platte, .122, 4, 'LR', hoch=.01)
    schienen(fig, platte, ('uarm',), .020, .10, .90)
    schienen(fig, platte, ('uschenkel',), .022, .10, .95)
    fig.teil('mantel', fig.umhang(.845, .03, .56, 1.02, .30, 7, .050, zipfel=.22, nu=64, nv=26), team, schwung=schleppe(wehen(.06)))
    pelzkragen(fig, S.fell('#4e463d', '#8a8173', '#181411'), S.haar('#6a6156', '#a59b8b'))
    haare(fig, S.haar('#9a958a', '#d6d2c6'), .42, .0062, 260, bereich='kranz', krause=.22, schwer=1.)
    krone(fig, gold)
    # Kette mit Siegel auf der Brust
    a = np.linspace(-1, 1, 15)
    o, br = fig.G['hals'][0], fig.koerper.v[fig.g('brust') > .5, 1].min()
    pk = np.stack([a * .16 * f, np.full(15, br - .045 * f) + .05 * f * a ** 2, o[2] - .10 * f - .16 * f * (1 - a ** 2)], 1)
    fig.starr('halskette', sum((ring(.016 * f, .005 * f, 10, 5).skaliert(1.35, 1, 1).gedreht('x', 90 * (i % 2)).matrix(ausrichten((1, 0, 0), q - p), (p + q) / 2) for i, (p, q) in enumerate(zip(pk, pk[1:]))), LEER())
              + drehteil([(0, 0), (.040, 0), (.044, .008), (.030, .014), (0, .014)], 18).gedreht('x', 90).skaliert(f).verschoben(*(pk[7] + (0, -.008, -.045 * f))), 'brust', gold)

    gib(fig, 'R', runenschwert(), 1.05)
    ruhe = Haltung().rumpf(2, dreh=8).kopf(2, dreh=-8)
    ruhe.bein('L', vor=8, knie=8, seit=8).bein('R', vor=-10, knie=10, seit=9, ein=-20)
    ruhe.greif('R', (.42, -.22, -.72), (.30, -.62, -.72), rahmen='welt', pol=(1, .6, .2))
    fest(ruhe, 'R')
    ruhe.arm('L', vor=34, seit=30, beuge=58, hand=(-15, 0, 0)).faust('L', .42, .3)

    # Überkopfhieb mit beiden Händen
    aus = Haltung(ruhe).greif('R', (-.12, -.06, .86), (.10, .95, .30), pol=(1, -.1, .2)).mitgreifen('L', -.19, pol=(1, -.1, .2)).rumpf(-14, dreh=-16).kopf(8, dreh=14)
    fest(aus, 'L')
    aus.bein('L', vor=20, knie=18, seit=8).bein('R', vor=-14, knie=20, seit=10, ein=-20)
    mitte = Haltung(aus).greif('R', (-.12, -.76, .46), (-.02, -.45, .90), pol=(1, .2, -.2)).rumpf(6, dreh=0)
    zu = Haltung(aus).greif('R', (-.26, -.84, -.34), (-.05, -.98, -.18), pol=(1, .3, -.3)).rumpf(30, dreh=10).kopf(-16, dreh=-6)
    zu.bein('L', vor=36, knie=42, seit=8).bein('R', vor=-24, knie=22, seit=10, ein=-20)
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.20, mitte), (.42, zu), (.66, zu), (1, misch(zu, aus, .15)))
    gang = A.gehen(ruhe, 22, 30, arme=12, vorlage=3, dreh=6, wiegen=3, seit=7, beuge=8, wind=.10)
    return Einheit(fig, 3.3, satz(ruhe, gang, schlag, hinfallen(fig, ruhe, 'knie', waffe='R')), schritt=.42, ppu=48)
