"""Wolfsreiter: der Wolf setzt über den Waldboden, die Bola kreist."""
from karten import *
from figuren.teile_b import schwung


def szene():
    e = fig('rankenreiterin')
    wolf = e.anims['strike'][1](.26).glied[0]
    wolf.dreh('hals', 'z', -4).dreh('kopf', 'z', -11).dreh('kopf', 'x', 4)
    jaeger = e.anims['windup'][1](1.).glied[1]
    jaeger.rumpf(8, dreh=-16).kopf(-14, dreh=12).greif('R', (.46, -.12, .60), (.3, .1, 1), pol=(1, .5, .1))
    schwung(jaeger, 'b', (.70, -.30, .50), weg=0)
    held = e.anims['idle'][1](0)
    held.glied = [wolf, jaeger]
    return dict(gruppe=[(e.fig, held, (.42, .5), -24)], stimmung='wald', el=0, hoehe=2.36, mitte=1.54, fuell=1.6)
