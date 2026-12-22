"""Totenacker: Knochenhände und Skelette brechen aus den Gräbern."""
from karten import *
from figuren.teile_d import *


def szene():
    e = fig('kiesel')
    finger_richten(e.fig)
    ruhe = Haltung(e.anims['idle'][1](0))
    nackt = Mensch('skelett', hoehe=1.5, haut=S.knochen(), masse=MASSE)
    finger_richten(nackt)
    augen(nackt, S.glut('#ff3a0a', '#ff9040', 5.), .011)

    # Der Vorderste stemmt sich bis zur Hüfte aus der Erde, eine Hand nach vorn gekrallt
    vorn = Haltung(ruhe).rumpf(30, neig=8, dreh=14).kopf(-34, neig=-10, dreh=-8).dreh('kiefer', 'x', 20)
    vorn.frei('R').arm('R', vor=112, seit=34, beuge=62, hand=(-30, 0, 0)).faust('R', .35, .2)
    vorn.greif('L', (.10, -.86, .20), (.4, -.1, 1)).faust('L', .30, .1)
    # Dahinter: einer bis zur Brust, einer schon auf den Beinen
    zweit = Haltung(ruhe).rumpf(14, neig=-12, dreh=-20).kopf(-20, dreh=18).dreh('kiefer', 'x', 18)
    zweit.frei('R').arm('R', vor=150, seit=24, beuge=30).faust('R', .35, .2).arm('L', vor=70, seit=40, beuge=50, hand=(-30, 0, 0)).faust('L', .3, .2)
    steht = e.anims['walk'][1](.55)
    hand = Haltung().arm('R', vor=176, seit=6, beuge=14).faust('R', .42, .25).arm('L', vor=0, seit=4, beuge=0)
    hand2 = Haltung(hand).arm('R', vor=168, seit=22, beuge=34).faust('R', .15, .1)
    for h in (vorn, zweit, hand, hand2):
        h.boden = False
    loecher = [((.02, -.05), .42, 1), ((-.86, 1.35), .36, 2), ((.62, -.62), .20, 3), ((-.62, -.50), .20, 4), ((1.02, .75), .22, 5), ((-.25, 2.7), .22, 6)]
    extra = [t for o, r, s in loecher for t in aufbruch(o, r, s, .12 + r * .16)]
    st = S.fels('#7a766c', '#38352d', .35)
    steine_ = [((-.34, .85), 1, 1.05, 8, (4, -9)), ((-.98, 2.0), 0, 1.0, 10, (-6, -5)), ((1.12, 1.5), 0, 1.05, -14, (-8, 8)), ((.55, 3.2), 1, 1.2, 4, (0, -6)), ((-1.75, 3.4), 2, 1.1, 0, (5, 9)), ((1.9, 3.6), 3, 1.2, 0, (0, 0)), ((-.35, 4.4), 0, 1.2, 0, (0, 4))]
    extra += [(sum((grabstein(o, a, k, d, n, i) for i, (o, a, k, d, n) in enumerate(steine_)), LEER()), st)]
    return dict(gruppe=[(nackt, vorn, (.02, .0, -.78), -8), (nackt, zweit, (-.86, 1.35, -.92), 14), (e.fig, steht, (.72, 2.35), -20),
                        (nackt, hand, (.44, -.60, -1.52), 0), (nackt, hand2, (-.86, -.44, -1.50), 24), (nackt, hand2, (.84, .78, -1.40), -30), (nackt, hand, (-.42, 2.72, -1.35), 10)],
                extra=extra, stimmung='gift', el=9, hoehe=1.60, mitte=.56, fuell=1.9, belichtung=1.2, dunst=.9, saat=5)
