"""Skelettwache: alter Söldner, der hinter dem Rundschild weiterkämpft. Verbeulter Nasalhelm mit Kettenrest, zerfressenes Kettenhemd, Speer, zerfetzter Schulterumhang."""
from kit import *
from figuren.teile_d import *


def bau():
    fig = gerippe(1.62, S.knochen('#c9b58c', '#6a5032'), kopf=1.30, kiefer=1.30, hand=1.45)
    rost, kette = S.eisen('#8f8a84', '#4a4038', rost=1.5, rauh=.5), S.kette('#94806a')
    augen(fig, S.glut('#d8641a', '#ffc070', 7.), .0105, tief=.66)

    fig.teil('hemd', rippenhemd(fig, .80, .47, .022, zipfel=.06, loecher=.40, saat=5), kette)
    fig.teil('gurt', fig.guertel(.585, .05, ab=.045), S.leder('#33221a'))
    fig.teil('gurt2', riemen(fig, .80, 1, .60, .05, .038), S.leder('#4a3220'))
    fig.teil('schurz', fig.rock(.575, .40, weite=.05, falten=6, zipfel=.10, bogen=(-150, 150), ab=.036, nu=50, nv=12), S.leder('#3a2a1e', boden=.1), schwung=wehen(.02))
    helm(fig, 'nasal', rost, S.bronze(), 1.17, hebe=.10)
    nackenkette(fig, kette, 1.15, offen=80)
    schulterplatte(fig, rost, .118, 2, 'R', hoch=.02)
    schienen(fig, rost, ('uschenkel',), .014, .12, .80)
    fig.teil('umhang', fig.umhang(.835, .42, .40, .62, .07, 5, .03, zipfel=.16), S.tuch(team='haupt'), schwung=wehen(.05))

    gib(fig, 'R', R.speer(1.75, .28, .72, .085, eis=rost, r=.017), 1.12)
    ruhe = Haltung().rumpf(18, dreh=-16).kopf(-14, dreh=12)
    ruhe.bein('L', vor=30, knie=36, seit=9).bein('R', vor=-12, knie=24, seit=12, ein=-25)
    ruhe.greif('R', (.22, -.10, -.52), (-.06, -1, .10), pol=(.6, 1, -.2)).greif('L', (.10, -.62, -.30), (0, 0, 1), pol=(1, .3, -.8))
    fest(ruhe, 'L', 'R')
    fig.stell(ruhe)
    c, _ = fig.griff('L')
    for n, z, st, *o in zerhauener_schild(rand=rost):
        fig.an_pose(n, z.gedreht('x', 6).gedreht('z', 8).verschoben(*(c + (.01, -.085, .0))), 'hand.L', st, ruhe)

    # Stoß über den Schildrand
    aus = Haltung(ruhe).greif('R', (.30, .30, .42), (-.10, -1, -.06), pol=(1, .6, .2)).rumpf(-2, dreh=-34).kopf(-6, dreh=28).bein('R', vor=-20, knie=34, seit=12, ein=-25).bein('L', vor=20, knie=16, seit=8)
    aus.greif('L', (.02, -.74, .02), (0, 0, 1), pol=(1, .3, -.8))
    zu = Haltung(ruhe).greif('R', (-.02, -.98, .22), (-.02, -1, .22), pol=(1, .4, .1)).rumpf(26, dreh=26).kopf(-20, dreh=-16).bein('R', vor=-34, knie=16, seit=10, ein=-25).bein('L', vor=44, knie=52, seit=8)
    zu.greif('L', (.30, -.40, -.18), (0, 0, 1), pol=(1, .3, -.8))
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.34, zu), (.55, zu), (1, misch(zu, ruhe, .8)))
    gang = A.gehen(ruhe, 26, 44, vorlage=4, dreh=5, wiegen=4, seit=8, beuge=26, rahmen=.05)
    return Einheit(fig, 1.8, satz(ruhe, gang, schlag, hinfallen(fig, ruhe, 'hinten', waffe='R')), schritt=.5)
