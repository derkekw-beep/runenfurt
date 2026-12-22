"""Goblins."""
from karten import *
def szene(): e = fig('wicht'); a = e.anims; return dict(gruppe=[(e.fig, a['idle'][1](0), (0, 0), -18), (e.fig, a['windup'][1](1), (-.85, .9), -10), (e.fig, a['walk'][1](.3), (.85, .8), -30), (e.fig, a['walk'][1](.7), (.1, 1.9), -20)], stimmung='wald', el=5, hoehe=1.45, mitte=.86, fuell=1.2)
