"""Goblin: krumm, hager, große Ohren, gelbe Augen, rohes Hackmesser."""
from kit import *
from figuren.teile_e import bodenhaftung, fallenlassen
from figuren.teile_f import formen, gebiss, tod, ueber_bein, warzen, wichthaut
def bau():
    fig = Mensch('mann', hoehe=1.25, haut=wichthaut(), formen=formen(goblingesicht(), warzen(60, 2)), masse={'kopf': (1.45, 1.55, 1.6), 'hals': (.7, 1.0), 'hand': 1.55, 'oarm': (1.06, .92), 'uarm': (1.12, 1.02), 'oschenkel': (.72, .95), 'uschenkel': (.72, .98), 'fuss': 1.35, 'brust': (.92, .95), 'bauch': (.95, 1.0, 1.15), 'schluessel': (.9, .95)})
    fig.teil('augen', fig.augen, S.auge('#c89a18', '#b8a060', .8)); f = fig.h / 1.8
    m, h = kopfmass(fig); trage(fig, 'kopf', [('hauer', sum((rohr([(g * .24, -1.02, -.80), (g * .27, -1.16, -.70), (g * .28, -1.18, -.50)], [.055, .045, .005], 7, 8) for g in (1, -1)), Netz(np.zeros((0, 3)), [])), S.knochen())], m, h)
    gebiss(fig, 5, .06, 2)
    hose(fig, S.leder('#4a3626', boden=.12), .016, 1.35); fig.teil('schurz', fig.rock(.56, .30, weite=.05, falten=6, zipfel=.09, bogen=(-60, 60), nu=30, ab=.028), S.tuch(team='haupt'), schwung=ueber_bein(fig)); fig.teil('schurz_h', fig.rock(.56, .30, weite=.05, falten=6, zipfel=.09, bogen=(125, 235), nu=30, ab=.028), S.tuch(team='haupt'), schwung=ueber_bein(fig)); fig.teil('gurt', fig.guertel(.555, .05, ab=.032), S.leder('#33221a'))
    hemd(fig, S.leder('#5c452c'), .016, .0, .56); schulterplatte(fig, S.eisen(rost=1.), .10, 2, 'R', stachel=2); schienen(fig, S.leder('#33221a'), ('uarm',), .012, .35, .95)
    n0 = len(fig.teile); gib(fig, 'R', R.hackmesser(), 1.35); fallenlassen(fig, fig.teile[n0:], 'R', (-.6, -.8), (-.10, 0))
    ruhe = Haltung().rumpf(26, dreh=10).kopf(-22).bein('L', vor=30, knie=42, seit=12, ein=-10).bein('R', vor=10, knie=40, seit=12, ein=-10).greif('R', (.20, -.60, -.40), (.10, -.55, .8)).arm('L', vor=30, seit=24, beuge=62).faust('R').faust('L', .5, .4)
    bodenhaftung(fig)
    return Einheit(fig, 1.40, satz(ruhe, A.gehen(ruhe, 38, 62, vorlage=12, wiegen=5, beuge=26), A.hieb(ruhe, vor=18), tod(fig, ruhe, 'hinten', hand=0), (4, 8, 4, 5, 6)), schritt=.62)
