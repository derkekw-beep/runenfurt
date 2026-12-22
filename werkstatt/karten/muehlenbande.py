"""Diebesbande: vorn der Schläger, der die Nagelkeule in die flache Hand legt, dahinter zwei Diebinnen."""
from karten import *


def szene():
    s, d = fig('muellerbursche'), fig('steinwerferin')
    h = Haltung(s.anims['idle'][1](.2)).rumpf(6, dreh=-6).kopf(6, neig=-5, dreh=6)
    h.greif('R', (.12, -.50, -.70), (-.76, -.26, .60), pol=(1, .4, -.4)).mitgreifen('L', .72, (1, .3, -.6)).faust('L', .55, .5)
    return dict(gruppe=[(s.fig, h, (-.08, 0), 8), (d.fig, d.anims['windup'][1](.95), (-.86, .75), 24), (d.fig, d.anims['idle'][1](.2), (.92, .95), -16)],
                stimmung='burg', el=-1, hoehe=2.2, mitte=1.20, fuell=1.4)
