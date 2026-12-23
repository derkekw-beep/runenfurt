"""Bombenskelett: ein in der Mine verbrannter Sprengmeister. Verrußte Knochen, zerrissene Gugel in Teamfarbe, Lederschürze, Bombengurt, glimmende Lunte um den Unterarm."""
from kit import *
from figuren.teile_d import *


def bau():
    fig = gerippe(1.5, S.knochen('#a08a66', '#37291c', '#120d09'), kopf=1.36, kiefer=1.36, hand=1.55, uarm=(1.12, 1.8))
    augen(fig, S.glut('#ff5a14', '#ffc060', 4.5), .010)
    leder, seil, stahl = S.leder('#4a3020'), S.tuch('#8a7452', '#4a3820'), S.schwarzstahl(rauh=.62, rost=.8)
    f = fig.h / 1.5

    fig.teil('schuerze', fig.rock(.66, .36, weite=.06, falten=4, tiefe=.010, bogen=(-50, 50), ab=.045, zipfel=.05, nu=34, nv=18, beine=.9), S.leder('#4a3222', boden=.12), schwung=wehen(.012))
    fig.teil('schurz_h', fig.rock(.60, .36, weite=.05, falten=6, zipfel=.12, bogen=(105, 255), ab=.03, nu=34, nv=12, beine=.9), S.tuch('#3a322a', '#1c1712'), schwung=wehen(.03))
    fig.teil('gurt', fig.guertel(.60, .055, ab=.05), leder)
    fig.teil('riemen', riemen(fig, .81, -1, .62, .06, .045), leder)
    gugel(fig, S.tuch(team='haupt'), 1.12, ueber=.24, spitze=.38, saat=2)

    # Bombengurt: faustgroße Sprengkugeln auf dem Schulterriemen und am Gürtel
    for w, z in ((-28, .735), (4, .700), (34, .660)):
        a = np.radians(w)
        r = umfang(fig, [z * fig.h], np.array([a]))[0] + .085 * f
        o = np.array([np.sin(a) * r, -np.cos(a) * r, z * fig.h])
        fig.starr('kugel', kugel(.042 * f, 14, 10, o), 'brust', stahl)
        fig.starr('docht', rohr([o + (0, -.01, .038 * f), o + (.01, -.035, .062 * f), o + (.03, -.03, .072 * f)], .006 * f, 6, 6), 'brust', seil)

    # Lunte: um den linken Unterarm gewickelt, das glimmende Ende in der Faust
    a, b = fig.G['uarm.L']
    e = norm(b - a)
    fig.starr('lunte', sum((ring(.040 * f, .010 * f, 18, 6).gedreht('x', 8 * (-1) ** i).matrix(ausrichten((0, 0, 1), e), a + (b - a) * t) for i, t in enumerate(np.linspace(.30, .72, 6))), LEER()), 'uarm.L', seil)
    gib(fig, 'L', [('stock', zylinder((0, 0, -.10), (0, 0, .20), .012, .010, 8), S.holz('#4a3422')), ('docht', rohr([(0, 0, .12), (.02, 0, .22), (-.01, 0, .29), (.02, 0, .34)], .011, 7, 14), seil), ('glut', flamme(.020, 2).verschoben(.02, 0, .345), FUNKE())], 1.15)

    # Die Bombe liegt auf der offenen rechten Hand; nach dem Wurf ist sie fort
    r = .165 * f
    for n, z, st, *o in R.bombe(r, FUNKE()):
        z = flamme(r * .19, 5).verschoben(r * .37, 0, r * 1.75) if n == 'funke' else z
        st = stahl if n == 'bombe' else st
        fig.halte(n, z.gedreht('x', -90).gedreht('y', 25), 'R', st, schieb=(.035 * f, r * 1.02, 0), schwung=entleert())

    ruhe = Haltung().rumpf(16, neig=4, dreh=-12).kopf(-12, dreh=10)
    ruhe.bein('L', vor=22, knie=26, seit=10).bein('R', vor=-8, knie=22, seit=12, ein=-20)
    ruhe.greif('R', (.34, -.42, .16), (1, .25, .10), pol=(.8, .5, -1)).faust('R', .22, .1)
    ruhe.greif('L', (.10, -.52, -.36), (-.05, -.45, 1))
    fest(ruhe, 'L')
    ruhe.extra['leer'] = 0

    # Wurf wie ein Schleuderer: weit zurücklehnen, die Lunte zeigt aufs Ziel
    aus = Haltung(ruhe).greif('R', (.42, .52, .46), (1, .1, -.2), pol=(1, .3, -.6)).rumpf(-20, neig=10, dreh=-44).kopf(6, dreh=40)
    aus.greif('L', (.12, -.92, .22), (0, -.5, 1)).bein('L', vor=52, knie=30, seit=6).bein('R', vor=-12, knie=44, seit=14, ein=-20)
    los = Haltung(aus).greif('R', (.05, -.70, .72), (1, .5, .1), pol=(1, .3, -.3)).rumpf(6, dreh=10).kopf(-4, dreh=-4).bein('L', vor=30, knie=30, seit=6).bein('R', vor=-26, knie=26, seit=12, ein=-20)
    los.greif('L', (.30, -.40, -.30), (0, -.5, 1))
    aus_ = Haltung(ruhe).greif('R', (-.30, -.86, -.20), (.6, .2, .8), pol=(1, .3, -.2)).rumpf(36, dreh=38).kopf(-26, dreh=-24)
    aus_.greif('L', (.42, .10, -.42), (0, -.4, 1)).bein('L', vor=44, knie=50, seit=6).bein('R', vor=-40, knie=22, seit=10, ein=-20)
    los.extra['leer'] = aus_.extra['leer'] = 1
    ende = misch(aus_, ruhe, .7)
    ende.extra['leer'] = 1
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.28, los), (.52, aus_), (1, ende))
    gang = A.gehen(ruhe, 30, 58, vorlage=6, dreh=8, wiegen=9, seit=10, beuge=16, rahmen=.02)
    return Einheit(fig, 1.6, satz(ruhe, gang, schlag, hinfallen(fig, ruhe, 'vorn', ('bombe',))), schritt=.55)
