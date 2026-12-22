"""Ballista: vorn schleppt ein Knecht den nächsten mannslangen Bolzen heran, hinter ihm wird das Geschütz schon gespannt."""
from karten import *
from figuren.kurbelbogen import *


def lader():
    """Knecht mit einem Bolzen quer vor der Brust. → (Figur, Haltung)"""
    fig = knecht('kessel', ('#8a7a5c', '#443826'))
    schaft, eisen, federn = [n.gedreht('x', -90).verschoben(0, 0, -.72) for n in speerbolzen(1.7, .027)]
    gib(fig, 'R', [('schaft', schaft, S.holz('#8a6c48', '#3a2616')), ('spitze', eisen, S.eisen('#8d8f92', '#45464a', rost=.35, rauh=.35)), ('federn', federn, S.tuch('#8f3a2a', '#3a1610'))])
    h = Haltung().rumpf(8, dreh=-14, neig=5).kopf(-28, dreh=10, neig=-4).bein('L', vor=22, seit=8, knie=24).bein('R', vor=-14, seit=12, knie=14, ein=-20)
    setze(fig, h, 'R', (-.17, -.36, 1.26), norm(v3(-.36, -.06, .90)), pol=(-1, .3, -.6))
    return fig, h.mitgreifen('L', -.40)


def szene():
    fig, h = lader()
    b = Buehne(dreh=-38, ort=(.52, 1.75, 0))
    extra = b.teile(gestellt(balliste(()), {'zug': .8, 'kurbel': 60, 'bolzen': 1}) + bock() + [(rundbohlen(.86, .07, .19, .05, 4, (), 90), S.holz('#5a4530', '#20140c', achse=0, alt=.45))])
    mann = [b.figur(f, w(60), s, d) for f, s, d, w in (kurbler(1), kurbler(-1))]
    return dict(gruppe=[(fig, h, (-.16, 0), 16, 1.)] + mann, stimmung='sturm', el=9, hoehe=2.12, mitte=1.24, extra=extra + [lampe((-1.5, -2.2, 1.9), (-.1, 0, 1.6), .8, 5.)], saat=8)
