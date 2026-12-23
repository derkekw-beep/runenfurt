"""Wachturm: runder Steinturm mit Wehrgang, Banner und einem Bogenschützen auf der Plattform."""
from kit import *
from kit.bauwerk import *
def schuetze():
    """Turmwache mit Langbogen, Kesselhut und Waffenrock in Teamfarbe."""
    fig = Mensch('mann', hoehe=1.8, haut=S.haut(), masse={'kopf': 1.2, 'hand': 1.3, 'brust': (1., 1.1, 1.1), 'fuss': 1.15}); fig.teil('augen', fig.augen, S.auge())
    hemd(fig, S.kette(), .016, 1.6, .45, .02); hose(fig, S.leder('#4a3626'), .012, 1.9); stiefel(fig, S.leder('#33221a'), .5); fig.teil('rock', fig.rock(.80, .32, weite=.07, falten=8, ab=.032, nu=60, nv=18), S.tuch(team='haupt'), schwung=wehen(.03)); fig.teil('gurt', fig.guertel(.585, .045, ab=.044), S.leder()); helm(fig, 'kessel', S.eisen(), S.bronze(), 1.14); gib(fig, 'L', R.bogen(1.35), 1.)
    ruhe = Haltung().rumpf(0, dreh=-30).kopf(0, dreh=28).bein('L', vor=12, knie=10, seit=8).bein('R', vor=-10, knie=10, seit=8).greif('L', (.45, -.60, -.18), (0, 0, 1)).arm('R', vor=20, seit=14, beuge=50).faust('L'); return fig, ruhe, A.bogenschuss(ruhe)
def turm(z, r=.98, h=2.15, banner_=True):
    st = S.fels('#8a857a', '#4a463e', .28, 1.6, .25); hz = S.holz('#5a4028'); T = [(dreck(1.28, 3), ERDE())]
    if z == 'truemmer': return T + [(quaderschutt(1.15, 46, 5, .42), st), (rundmauer(r, .66, saat=4, fehlt=lambda a, q: q > .12 + .5 * (np.sin(np.radians(a * 2 + 40)) * .5 + .5)), st), (summe([balken((-.7, -.3, .30), (.5, .35, .52), .10), balken((.1, -.9, .12), (.65, .1, .45), .09), balken((-.4, .6, .2), (-.9, -.2, .55), .08)]), hz)] + [(b, s) for b, s in banner((.15, -.98, .55), .5, .5, 12)]
    kaputt = z == 'schaden'; loch = (lambda a, q: (abs((a - 292 + 180) % 360 - 180) < 26 and 1.2 < q < 1.9) or (q > 1.75 and abs((a - 200 + 180) % 360 - 180) < 34)) if kaputt else None
    T += [(rundmauer(r + .10, .44, saat=1, dicke=.3), st), (rundmauer(r, h, saat=2, verj=.05, fehlt=loch, tuer=(270, .52, .85)), st), (drehteil([(r - .26, 0), (r - .30, h)], 30), S.fels('#2c2a26', '#141210')), (boden_rund(r + .02, h - .02, .12), hz), (rundmauer(r + .12, .22, saat=7, z0=h - .06, dicke=.30, fehlt=(lambda a, q: abs((a - 200 + 180) % 360 - 180) < 30) if kaputt else None), st), (zinnen_rund(r + .12, h + .16, 11, .34, .30, .24, 3, (5, 6, 7) if kaputt else ()), st)]
    T += [(summe([kasten(.12, .3, .16, .02).verschoben(0, r + .08, h - .16).gedreht('z', i * 30) for i in range(12)]), st)]   # Kragsteine
    T += [(summe([kasten(.10, .06, .80, .01).verschoben(x, -r - .015, .40) for x in (-.18, -.06, .06, .18)]), hz), (summe([kasten(.50, .03, .06, .008).verschoben(0, -r - .05, q) for q in (.2, .62)]), S.schwarzstahl())]
    T += [(summe([kasten(.07, .10, .34, .01).verschoben(0, -r + .06, 1.25).gedreht('z', a) for a in (-60, 60)]), S.glatt('#080706', .9))]
    T += banner((0, -r - .06, h - .16), .50, .92, 0) + fackel((-.44, -r - .02, .78), 1.) + fackel((.44, -r - .02, .78), 1.)
    if kaputt: T += [(quaderschutt(.5, 9, 8, .1).verschoben(.9, -.75, 0), st), (steine((-.8, -.95), .4, 9, (.05, .13), 4, .1), st)]
    return T
def bau():
    fig, ruhe, sch = schuetze(); H = 2.15
    return Bauwerk(lambda z: turm(z, h=H), 3.6, Oben(fig, {'idle': (1, A.stehen(ruhe)), 'windup': (2, sch[0]), 'strike': (3, sch[1])}, (0, 0, H), .72), feuer=[(.35, -.95, 1.55), (-.5, .5, 2.3)], licht=[(-.44, -1.02, 1.18, .5), (.44, -1.02, 1.18, .5)])
