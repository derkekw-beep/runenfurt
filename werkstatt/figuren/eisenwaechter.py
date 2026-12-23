"""Ritter: Kettenhemd, Waffenrock in Teamfarbe, Großhelm, Schwert und Dreieckschild."""
from kit import *
from figuren.teile_a import faellt, fuesse, haut_weg
from figuren.teile_e import bodenhaftung, fallenlassen
def bau():
    fig = Mensch('mann', hoehe=1.8, haut=S.haut(), masse={'kopf': 1.12, 'hand': 1.25, 'oarm': (.98, 1.22), 'uarm': (.98, 1.2), 'brust': (1., 1.14, 1.15), 'schluessel': (1.14, 1.15), 'oschenkel': (.93, 1.12), 'uschenkel': (.93, 1.15), 'fuss': 1.18})
    k = S.kette(); st = S.eisen(); hemd(fig, k, .016, 1.95, .44, .02); hose(fig, k, .013, 1.9); stiefel(fig, st, .30, .018); schienen(fig, st, ('uschenkel',), .026, .05, .85); schienen(fig, st, ('uarm',), .026, .10, .92); handschuh(fig, S.leder(), .15, .010)
    fig.teil('rock', fig.rock(.80, .30, weite=.09, falten=8, ab=.034, bogen=(-78, 78), nu=44, nv=22), S.tuch(team='haupt'), schwung=faellt(fig)); fig.teil('rock_h', fig.rock(.80, .30, weite=.09, falten=8, ab=.034, bogen=(102, 258), nu=44, nv=22), S.tuch(team='haupt'), schwung=faellt(fig))
    fig.teil('gurt', fig.guertel(.575, .045, ab=.046), S.leder('#33221a')); schulterplatte(fig, st, .115, 3); helm(fig, 'topf', st, S.bronze(), 1.14)
    haut_weg(fig, fuesse(fig)); n0 = len(fig.teile); gib(fig, 'R', R.schwert(.85, .062, .22, .18), 1.15); fallenlassen(fig, fig.teile[n0:], 'R', (-.5, -.85), (-.12, 0))
    ruhe = Haltung().rumpf(4, dreh=14).kopf(0, dreh=-10).bein('L', vor=14, knie=12, seit=7).bein('R', vor=-12, knie=12, seit=8, ein=-20).greif('R', (.22, -.50, -.46), (.12, -.55, .85)).greif('L', (.02, -.62, -.18), (0, 0, 1), pol=(1., .3, -.8)).faust('R').faust('L')
    fig.stell(ruhe); c, M = fig.griff('L'); sch = [(n, z.skaliert(1.12).gedreht('x', 4).gedreht('z', 12).verschoben(*(c + (.02, -.075, .02))), s, *o) for n, z, s, *o in R.dreieckschild(.46, .66)]
    for n, z, s, *o in sch: fig.an_pose(n, z, 'hand.L', s, ruhe)
    bodenhaftung(fig)
    return Einheit(fig, 2.15, satz(ruhe, A.gehen(ruhe, 28, 40), A.hieb(ruhe), A.fallen(ruhe)), schritt=.55)
