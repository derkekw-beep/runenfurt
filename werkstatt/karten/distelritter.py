"""Todesritter: hält im Nachtlicht auf den Betrachter zu, der Flegel kreist über dem Dornenkamm."""
from karten import *
from figuren.teile_b import schwung


def szene():
    e = fig('distelritter')
    ross, reiter = e.anims['windup'][1](.55).glied
    ross.dreh('hals1', 'x', 10).dreh('hals1', 'z', -14).dreh('kopf', 'z', -8).dreh('kiefer', 'x', 8)
    reiter.rumpf(4, dreh=-12).kopf(4, dreh=8).greif('R', (.50, -.30, .30), (.25, -.25, .95), pol=(1, .5, -.1)).greif('L', (.30, -.48, -.62), (-.35, -.2, .9), pol=(1., .3, -.6))
    schwung(reiter, 'f', (.80, -.30, -.28))
    held = e.anims['idle'][1](0)
    held.glied = [ross, reiter]
    return dict(gruppe=[(e.fig, held, (.15, 0), -26)], stimmung='nacht', el=-4, hoehe=2.70, mitte=1.52, fuell=1.3)
