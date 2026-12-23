"""Henker: wartet mit der Richtaxt am Block, hinter ihm der Galgen."""
from karten import *


def szene():
    e = fig('hammerschmied')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(12, dreh=-6).kopf(10, dreh=10)
    h.bein('L', vor=16, knie=14, seit=12, ein=-10).bein('R', vor=-6, knie=10, seit=12, ein=-22)
    h.greif('R', (-.02, -.48, -.52), (-.62, -.12, .78), pol=(1, .4, -.5)).mitgreifen('L', .36, pol=(.8, .3, -.8))
    galgen = summe([balken((1.15, 3.0, -.2), (1.15, 3.0, 3.3), .20), balken((1.25, 3.0, 3.2), (-1.15, 3.0, 3.2), .17),
                    balken((1.15, 3.0, 2.5), (.50, 3.0, 3.15), .12)])
    strick = zylinder((-.80, 3.0, 3.15), (-.80, 3.0, 2.25), .022, .022, 7) + ring(.15, .022, 22, 7).gedreht('x', 90).verschoben(-.80, 3.0,
        2.10)
    block = drehteil([(0, 0), (.30, 0), (.27, .10), (.26, .46), (.24, .50), (0, .50)], 26).genarbt(.018, 5, 3).verschoben(-.62, -.42, 0)
    extra = [(galgen, S.holz('#3d2e20')), (strick, S.tuch('#7a6648', '#3e3222')), (block, S.holz('#5b432c', '#20130a'))]
    return dict(gruppe=[(e.fig, h, (-.10, 0), 16)], stimmung='gruft', el=0, hoehe=1.80, mitte=1.12, extra=extra)
