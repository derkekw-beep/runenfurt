"""Skelett: der einfache Untote. Schartiges Kurzschwert, Reste eines Gürtels."""
from kit import *
from figuren.teile_d import hinfallen
from figuren.teile_e import bodenhaftung, fallenlassen
def bau():
    fig = Mensch('skelett', hoehe=1.5, haut=S.knochen(), fein=0, masse={'kopf': 1.42, 'kiefer': 1.42, 'hand': 1.5, 'oarm': (1.08, 1.7), 'uarm': (1.05, 1.75), 'oschenkel': (.92, 1.6), 'uschenkel': (.92, 1.7), 'fuss': 1.4, 'brust': (1.0, 1.22, 1.15), 'schluessel': (1.12, 1.35), 'huefte': (1., 1.15), 'bauch': (.95, 1.5), 'hals': (.9, 1.5)})
    m, h = kopfmass(fig); trage(fig, 'kopf', [('augen', kugel(.011, 8, 6, (.040, 0, 0)) + kugel(.011, 8, 6, (-.040, 0, 0)), S.glut('#ff3a0a', '#ff9040', 5.))], ort=m + (0, -h[1] * .60, -h[2] * .02))
    fig.teil('schurz', fig.rock(.60, .36, weite=.02, falten=7, zipfel=.10, bogen=(-42, 42), nu=26, ab=.03), S.tuch(team='haupt'), schwung=wehen(.03)); fig.teil('schurz_h', fig.rock(.60, .34, weite=.03, falten=7, zipfel=.10, bogen=(140, 220), nu=26, ab=.03), S.tuch(team='haupt'), schwung=wehen(.03)); fig.teil('gurt', fig.guertel(.595, .035, ab=.035), S.leder())
    n0 = len(fig.teile); gib(fig, 'R', R.schwert(.62, .062, .15, .14, eis=S.eisen(rost=1.), zier=S.eisen(rost=1.)), 1.25); fallenlassen(fig, fig.teile[n0:], 'R', (-.7, -.7), (-.10, 0))
    ruhe = Haltung().rumpf(12, dreh=8).kopf(-6).bein('L', vor=16, knie=18, seit=8).bein('R', vor=-12, knie=16, seit=8).greif('R', (.12, -.52, -.42), (.10, -.80, .55)).arm('L', vor=22, seit=18, beuge=48).faust('R').faust('L', .45, .4)
    bodenhaftung(fig)
    return Einheit(fig, 1.42, satz(ruhe, A.hinken(ruhe, schritt=30, heben=40), A.hieb(ruhe), hinfallen(fig, ruhe, 'knie'), (4, 6, 4, 5, 6)), schritt=.5)
