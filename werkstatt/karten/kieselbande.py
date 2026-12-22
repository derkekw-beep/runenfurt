"""Skelettheer: ein Haufen Skelette bricht aus der Gruft."""
from karten import *
def szene():
    e = fig('kiesel'); f = e.fig; an = e.anims; p = [((0, 0), -22, 'windup', 1.), ((-.95, .75), -30, 'walk', .2), ((.95, .65), -12, 'strike', .4), ((-.35, 1.7), -20, 'walk', .6), ((.55, 1.8), -25, 'windup', .8), ((-1.5, 2.2), -18, 'walk', .1), ((1.6, 2.1), -30, 'walk', .8), ((-.9, 3.1), -20, 'windup', 1.), ((.1, 3.2), -20, 'walk', .4), ((1.2, 3.4), -20, 'walk', .0)]
    return dict(gruppe=[(f, an[a][1](t), o, d) for o, d, a, t in p], stimmung='gruft', el=13, hoehe=2.0, mitte=.86)
