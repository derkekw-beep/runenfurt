"""Fertige Dateien fürs Spiel: Bildfolge (Sammelbild .webp, Teammaske _m.webp, .json) und Kartenbild."""
import os, json, math, time, numpy as np, bpy
from PIL import Image
from . import bild as B, stoff as S
from .figur import rot
RI = [0, 45, 90, 135, 180, 225, 270, 315]
def _proj(v, w):
    """Punkte (Meter, Figur) bei Drehung w → Bildebene der Kamera (x rechts, y oben), in Metern."""
    a = math.radians(w); x = v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a); y = v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a); return x, v[:, 2] * math.cos(B.EL) + y * math.sin(B.EL)
def bildfolge(name, e, ziel, proben=8, faeden=0, breite=2048, nur=None):
    """(Szene vorher mit bild.neu anlegen.) Rendert alle Bewegungen einer Einheit und schreibt sie im Format der Engine nach ziel."""
    t0 = time.time(); sc = bpy.context.scene; sc.cycles.samples = proben; sc.render.use_persistent_data = True; B.sparsam(sc); fig = e.fig; k = e.groesse / fig.h; ppm = e.ppu * k; frames = {}; plan = []
    for an, (n, fn) in e.anims.items():
        if nur and an not in nur: continue
        kreis = an in ('idle', 'walk', 'run'); ri = [45, 135, 225, 315] if an == 'die' else RI
        for i in range(n): t = i / n if kreis else (i + 1) / n if an in ('windup', 'die') else (i + .55) / n; plan.append((an, i, ri, fn(t), t))
    if faeden: sc.render.threads_mode = 'FIXED'; sc.render.threads = faeden
    B.licht_figur(sc); col = bpy.data.collections.new('fig'); B.anlegen(fig, col, 1); inst = []
    for i in range(8): o = bpy.data.objects.new('i', None); o.instance_type = 'COLLECTION'; o.instance_collection = col; sc.collection.objects.link(o); inst.append(o)
    cam = B.kamera(sc, 1, 64, 64)
    for an, i, ri, h, t in plan:
        P = fig.punkte(h, t)
        for T, v in zip(fig.teile, P): T.ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); T.ob.data.update()
        V = np.vstack([p[::max(1, len(p) // 6000)] for p in P]); xs, ys = zip(*(_proj(V, w) for w in ri)); hx = max(np.abs(x).max() for x in xs) + 4 / ppm; y0 = min(y.min() for y in ys) - 4 / ppm; y1 = max(y.max() for y in ys) + 4 / ppm; ab = max(2 * hx, fig.h * 1.05); cw = math.ceil(ab * ppm); ab = cw / ppm; ch = math.ceil((y1 - y0) * ppm); n = len(ri); W = cw * n
        for j, o in enumerate(inst): o.hide_render = j >= n; o.location = ((j - (n - 1) / 2) * ab, 0, 0); o.rotation_euler = (0, 0, math.radians(ri[j])) if j < n else (0, 0, 0)
        # Kamera: Bildmitte liegt in der Bildebene bei (0, ym)
        ym = y0 + ch / ppm / 2; cam.data.ortho_scale = W / ppm; sc.render.resolution_x = W; sc.render.resolution_y = ch; d = np.array([0, -math.cos(B.EL), math.sin(B.EL)]); up = np.array([0, math.sin(B.EL), math.cos(B.EL)]); cam.location = tuple(up * ym + d * 40)
        rgba, m = B.rendere(sc, name); s, a = B.entwickeln(rgba, getattr(e, 'belichtung', 1.) or 1.); m = np.clip(m, 0, 1); a = np.where(a < .02, 0, a)
        # feine dunkle Kontur: hebt die Figur vom Boden ab
        from scipy.ndimage import maximum_filter, gaussian_filter; from .malerei import nachziehen
        r = np.clip(gaussian_filter(maximum_filter(a, 3), .55) - a, 0, 1) * .62; al = a + r * (1 - a); s = s * (a / np.maximum(al, 1e-4))[..., None] + np.array([.035, .03, .03]) * (1 - a / np.maximum(al, 1e-4))[..., None]
        for j, w in enumerate(ri):
            q = al[:, j * cw:(j + 1) * cw]; idx = np.argwhere(q > .03)
            if not len(idx): frames[(an, w, i)] = (np.zeros((2, 2, 4), np.uint8), np.zeros((2, 2, 3), np.uint8), 0, 0); continue
            (r0, c0), (r1, c1) = idx.min(0), idx.max(0) + 1; im = np.dstack([nachziehen(s[r0:r1, j * cw + c0:j * cw + c1], q[r0:r1, c0:c1]), q[r0:r1, c0:c1]]); mm = m[r0:r1, j * cw + c0:j * cw + c1]; ox = c0 - cw / 2; oy = y0 * ppm + (ch - r1); frames[(an, w, i)] = ((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), (mm * 255 + .5).astype(np.uint8), ox, oy)
    # Reihenfolge: je Richtung alle Bewegungen, zum Schluss der Tod in vier Richtungen
    per = 0; anims = {}; reihe = []
    for an, (n, fn) in e.anims.items():
        if an != 'die': anims[an] = {'start': per, 'n': n, 'loop': an in ('idle', 'walk', 'run')}; per += n
    for w in RI:
        for an, (n, fn) in e.anims.items():
            if an != 'die': reihe += [(an, w, i) for i in range(n)]
    if 'die' in e.anims: n = e.anims['die'][0]; anims['die'] = {'base': len(reihe), 'n': n, 'dirs': 4, 'loop': False}; reihe += [('die', w, i) for w in (45, 135, 225, 315) for i in range(n)]
    pos = {}; x = y = 2; zh = 0
    for key in sorted(reihe, key=lambda q: -frames[q][0].shape[0]):
        h, w = frames[key][0].shape[:2]
        if x + w + 2 > breite: x = 2; y += zh + 3; zh = 0
        pos[key] = (x, y); x += w + 3; zh = max(zh, h)
    H = (y + zh + 2 + 3) // 4 * 4; A = np.zeros((H, breite, 4), np.uint8); M = np.zeros((H, breite, 3), np.uint8)
    for key, (x, y) in pos.items(): im, mm, *_ = frames[key]; A[y:y + im.shape[0], x:x + im.shape[1]] = im; M[y:y + im.shape[0], x:x + im.shape[1]] = mm
    os.makedirs(ziel, exist_ok=True); Image.fromarray(A, 'RGBA').save(f'{ziel}/{name}.webp', quality=84, method=6, alpha_quality=90); Image.fromarray(M).resize((breite // 2, H // 2), Image.BOX).save(f'{ziel}/{name}_m.webp', quality=72, method=6)
    info = {'name': name, 'size': [breite, H], 'ppu': e.ppu, 'dirs': 8, 'per': per, 'h': round(e.groesse, 3), 'hold': e.halt, 'anims': anims, 'frames': [[pos[q][0], pos[q][1], frames[q][0].shape[1], frames[q][0].shape[0], round(frames[q][2], 1), round(frames[q][3], 1)] for q in reihe]}
    if e.flug: info['flap'] = e.flug
    else: info['stride'] = round(e.schritt * e.groesse, 3)
    json.dump(info, open(f'{ziel}/{name}.json', 'w'), separators=(',', ':')); print(f'{name}: {breite}x{H}, {len(reihe)} Bilder, {time.time() - t0:.0f} s', flush=True)

# ---------------------------------------------------------------- Kartenbild
KB, KH = 420, 546     # Kartenbild in Bildpunkten
STIMMUNG = {   # Himmel oben, Dunst, Boden, Hauptlicht, Gegenlicht
    'gruft': ('#141a22', '#3d4a4c', '#2a2622', ('#ffdcae', 4.2), ('#6fb0c8', 7.)), 'wald': ('#18221c', '#5b6a4a', '#2c2a1a', ('#ffe2b4', 4.4), ('#b8d08a', 6.)), 'burg': ('#2a3442', '#8a8478', '#3a342c', ('#ffe4bc', 4.8), ('#9fc0e6', 6.)), 'glut': ('#1c0e0a', '#7a3416', '#241410', ('#ffc68a', 4.2), ('#ff6a24', 9.)),
    'frost': ('#1e2c3a', '#8fa8b8', '#5a6a74', ('#e8eefc', 4.4), ('#8cc8f0', 8.)), 'gift': ('#121a10', '#4d6a34', '#1f2414', ('#ffe0a8', 4.), ('#8fe05a', 8.)), 'nacht': ('#0e1018', '#2e3450', '#1c1a22', ('#ffd8b0', 3.8), ('#8a7ae0', 9.)), 'sturm': ('#1a2028', '#5a6878', '#2a2c2e', ('#e8ecf4', 4.2), ('#a8c8ff', 10.)), 'sonne': ('#4a5a6a', '#c8a878', '#4a3c2a', ('#fff0cc', 5.4), ('#ffd890', 6.))}
def boden(sc, art, saat=0, r=9.):
    """Unebener Boden mit Steinen, Gras und Trümmern passend zur Stimmung."""
    from .netz import gitter, fraktal, stein, umriss, zylinder, rohr, kasten, Netz, TAU
    rg = np.random.default_rng(saat); n = 110; u = np.linspace(-r, r, n); X, Y = np.meshgrid(u, u, indexing='ij'); p = np.stack([X, Y, X * 0], -1).reshape(-1, 3); z = fraktal(p, .35, 4, saat) * .30 + fraktal(p, 1.6, 4, saat + 3) * .07; d = np.hypot(p[:, 0], p[:, 1]); z = z * np.clip(d / 2.2, .12, 1) + np.clip(d - 5, 0, 9) ** 1.4 * .05; p[:, 2] = z; g = gitter(p.reshape(n, n, 3)); g.f = [t for t in g.f]
    st = {'frost': S.fels('#c4d0d8', '#7d8e9a', 0., 1., .1), 'glut': S.lava('#1c1512', skala=1.1, staerke=5., breit=.05), 'wald': S.fels('#4a4230', '#231d12', .85, 2.), 'gift': S.fels('#3c3e28', '#16180e', .8, 2., .5, '#4a5c20'), 'sonne': S.fels('#8a7452', '#4e3c26', .35, 2.)}.get(art, S.fels('#5a544a', '#2a2620', .45, 2.)); T = [(g, st)]
    fe = {'frost': S.fels('#8d9aa4', '#48545e'), 'glut': S.fels('#2e2824', '#120e0c')}.get(art, S.fels('#6e695f', '#2e2b26', .35)); hoehe = lambda x, y: z[np.argmin((p[:, 0] - x) ** 2 + (p[:, 1] - y) ** 2)]; k = None
    for i in range(46):
        a = rg.uniform(0, TAU); q = rg.uniform(1.1, 6.5); x, y = np.cos(a) * q, np.sin(a) * q; s = rg.uniform(.05, .22) * (1 + q * .22); m = stein((s, s * rg.uniform(.7, 1.2), s * .7), int(rg.integers(99)), .4, 14).gedreht('z', rg.uniform(0, 360)).verschoben(x, y, hoehe(x, y) + s * .15); k = m if k is None else k + m
    T.append((k, fe)); gs = {'wald': ('#4d5a24', '#8a8a44'), 'gift': ('#38461a', '#76843a'), 'sonne': ('#7a6a34', '#b89a54'), 'burg': ('#4e5630', '#8a8250'), 'gruft': ('#3c4028', '#6a6644'), 'sturm': ('#3e4430', '#6e6e50')}.get(art)
    if gs:
        from .ruestung import straehnen
        N = 2600; b = rg.uniform(0, TAU, N); q = np.sqrt(rg.uniform(.05, 1, N)) * 5.5; w = np.stack([np.cos(b) * q, np.sin(b) * q, b * 0], 1); m = fraktal(w, .9, 3, saat + 9) > -.05; w = w[m]; w[:, 2] = [hoehe(*c[:2]) for c in w]; T.append((straehnen(w, np.tile([0, 0, 1.], (len(w), 1)), .20, .007, 5, 3, .9, .35, saat), S.haar(*gs)))
    return T
def hintergrund(art, saat=0):
    """Ferne Umrisse: Ruinen, kahle Bäume, Grabsteine, Felsnadeln."""
    from .netz import kasten, stein, rohr, zylinder, Netz, TAU, norm
    rg = np.random.default_rng(saat + 50); T = []; f = S.fels('#4c4842', '#24221e', .3); h = S.holz('#3a2e24', '#17110c')
    def baum(x, y, k):
        N = Netz(np.zeros((0, 3)), [])
        def ast(a, d, l, r, t):
            nonlocal N
            b = a + d * l; m = (a + b) / 2 + rg.normal(size=3) * l * .08; N = N + rohr([a, m, b], [r, r * .8, r * .6], 7, 8)
            if t: [ast(b, norm(d + rg.normal(size=3) * .55 + (0, 0, .15)), l * rg.uniform(.6, .8), r * .6, t - 1) for _ in range(3 if t > 2 else 2)]
        ast(np.array([x, y, -.3]), np.array([rg.normal() * .1, 0, 1.]), 1.5 * k, .16 * k, 4); return N
    if art in ('wald', 'gift', 'nacht', 'gruft', 'sturm'): T += [(baum(x, y, k), h) for x, y, k in ((-2.9, 5.0, 1.1), (3.4, 6.5, 1.35), (1.2, 9.0, 1.4))]
    if art in ('burg', 'gruft', 'sonne', 'sturm', 'nacht'):
        w = Netz(np.zeros((0, 3)), [])
        for x, y, b, hh in ((-4.2, 7.5, 2.4, 4.6), (3.9, 8.5, 2.0, 5.6), (.4, 11., 4., 3.2)):
            for i in range(int(hh / .5)):
                for j in range(int(b / .7)):
                    if rg.uniform() < .10 + .5 * max(0, (i * .5 / hh) - .65) * 2: continue
                    w = w + kasten(.68, .7, .47, .04).verschoben(x - b / 2 + j * .7 + (i % 2) * .3 + rg.normal() * .015, y + rg.normal() * .03, i * .5)
        T.append((w, f))
    if art == 'gruft':
        g = Netz(np.zeros((0, 3)), [])
        for x, y, a in ((-1.9, 2.6, 8), (2.1, 3.1, -12), (-3.2, 4.2, -6), (3.3, 4.6, 10)): g = g + kasten(.62, .16, 1.0, .06).gedreht('y', a).verschoben(x, y, .38)
        T.append((g, f))
    if art in ('glut', 'frost'): T += [(stein((.9 * k, .8 * k, 2.6 * k), i, .6, 20).verschoben(x, y, .4), S.fels('#2a2420', '#100c0a') if art == 'glut' else S.eis()) for i, (x, y, k) in enumerate(((-3.4, 6., 1.1), (3.6, 7., 1.4), (.6, 10., 1.5)))]
    return T
def karte(name, gruppe, ziel, stimmung='burg', proben=48, faeden=0, el=6., brenn=62., hoehe=None, mitte=None, drehung=-28, team=(.12, .17, .26), extra=None, saat=0, belichtung=1.05, dunst=1., px=None, glanz=1., fuell=1., blass=.72, malen=1.):
    """Kartenbild 420×546: Figuren in einer beleuchteten Szene. gruppe: [(einheit.fig, haltung, (x, y), drehung, maßstab)] – die erste ist die Hauptfigur.
    hoehe: sichtbare Höhe in Metern (Vorgabe: Hauptfigur füllt das Bild), mitte: Blickhöhe, extra: [(Netz, Stoff)] für weitere Dinge. fuell: Licht von vorn unten aufs Gesicht, glanz: Gegenlicht, blass: Farbsättigung, malen: Stärke des Stichs (kit/malerei.py stich). px: (b, h) für Proben."""
    t0 = time.time(); sc = bpy.context.scene; hi, du, bo, (hl, hs), (gl, gs) = STIMMUNG[stimmung]; B.himmel(sc, du, bo, .26); B.sonne(sc, (-6, -9, 7), hs * 1.3, hl, 4); B.sonne(sc, (7, 8, 5), gs * .75 * glanz, gl, 6); B.sonne(sc, (-8, 6, 4), gs * .30 * glanz, gl, 10); lp = bpy.data.lights.new('fuell', 'AREA'); lp.energy = 85 * fuell; lp.size = 2.2; lp.color = S.hexf('#ffd9b0')[:3]; lo = bpy.data.objects.new('fuell', lp); sc.collection.objects.link(lo); H = gruppe[0][0].h * (gruppe[0][4] if len(gruppe[0]) > 4 else 1); lo.location = (1.1, -3.4, H * .55); lo.rotation_euler = (math.radians(97), 0, math.radians(17))
    for i, (g, st) in enumerate(boden(sc, stimmung, saat) + hintergrund(stimmung, saat) + list(extra or [])):
        me = bpy.data.meshes.new('k'); me.from_pydata(g.v.tolist(), [], g.f); me.validate(); a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT')
        if len(me.vertices) == len(g.v): a.data.foreach_set('vector', g.v.astype(np.float32).ravel())
        me.materials.append(st); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); o = bpy.data.objects.new('k', me); sc.collection.objects.link(o)
    for i, g in enumerate(gruppe):
        fig, h, ort, dr = g[:4]; mk = g[4] if len(g) > 4 else 1.; col = bpy.data.collections.new(f'f{i}'); P = fig.punkte(h, .3); 
        for T, v in zip(fig.teile, P):
            me = bpy.data.meshes.new(T.name); me.from_pydata(v.tolist(), [], T.netz.f); a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', T.netz.v.astype(np.float32).ravel()); me.materials.append(T.stoff)
            if T.glatt: me.shade_smooth(); (me.set_sharp_from_angle(angle=math.radians(T.kante)) if T.kante and not T.fein else None)
            o = bpy.data.objects.new(T.name, me); sc.collection.objects.link(o); o.location = (*ort[:2], ort[2] if len(ort) > 2 else 0); o.rotation_euler = (0, 0, math.radians(dr)); o.scale = (mk,) * 3
            if T.fein: m = o.modifiers.new('fein', 'SUBSURF'); m.levels = m.render_levels = T.fein
    hoehe = hoehe or H * 1.16; mitte = H * .50 if mitte is None else mitte; c = bpy.data.cameras.new('k'); c.lens = brenn; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('k', c); sc.collection.objects.link(o); sc.camera = o; ab = hoehe * brenn / 36; e = math.radians(el); from mathutils import Vector
    d = Vector((0, -math.cos(e), math.sin(e))); o.location = Vector((0, 0, mitte)) + d * ab; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); b, hh = px or (KB, KH); sc.render.resolution_x, sc.render.resolution_y = b, hh; sc.cycles.samples = proben; sc.view_layers[0].use_pass_mist = True; ms = sc.world.mist_settings; ms.start = ab + 1.2; ms.depth = 13; ms.falloff = 'LINEAR'; p = os.path.join(B.TMP, f'karte_{name}_{os.getpid()}.exr'); sc.render.filepath = p; bpy.ops.render.render(write_still=True); rgba, m = B.lies(p); import OpenEXR; f = OpenEXR.File(p, separate_channels=True); mi = next(np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items() if 'Mist' in k); os.remove(p)
    s, a = B.entwickeln(rgba, belichtung, 1.28, 1.02, .55); m = np.clip(m, 0, 1); lum = s / .693; t = np.array(team); s = s * (1 - m[..., :1]) + lum * t * m[..., :1]; s = s * (1 - m[..., 1:2]) + lum * t * .5 * m[..., 1:2]
    sr = lambda x: np.array([int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]); y, x = np.mgrid[0:hh, 0:b] / np.array([hh, b])[:, None, None]; from scipy.ndimage import gaussian_filter, zoom; rg = np.random.default_rng(saat + 7); wo = zoom(rg.uniform(0, 1, (7, 6)), (hh / 7, b / 6), order=3)[:hh, :b] * .6 + zoom(rg.uniform(0, 1, (15, 12)), (hh / 15, b / 12), order=3)[:hh, :b] * .4; v = np.clip(y * 1.5, 0, 1)[..., None]; hg = sr(hi) * (1 - v) + sr(du) * v; hg = hg * (.50 + .62 * wo[..., None]); schein = np.exp(-(((x - .5) / .42) ** 2 + ((y - .42) / .36) ** 2))[..., None]; hg = hg + sr(du) * schein * .50; nebel = np.clip(mi ** .8 * 1.05 * dunst, 0, .92)[..., None]; s = s * (1 - nebel) + (sr(du) * (.70 + .30 * wo[..., None]) + sr(du) * schein * .25) * nebel; r = s * a[..., None] + hg * (1 - a[..., None])
    gl_ = gaussian_filter(np.clip(r - .78, 0, 1) + m[..., 2:3] * r * .6, (8, 8, 0)); r = r + gl_ * .7; vi = 1 - .52 * np.clip(np.hypot((x - .5) * 1.25, (y - .47) * 1.05) - .33, 0, 1)[..., None] * 1.5; r = r * vi; g_ = (r @ np.array([.3, .59, .11]))[..., None]; leucht = np.clip(gaussian_filter(m[..., 2], 3) * 3, 0, 1)[..., None]; bl = blass + (1.1 - blass) * leucht; r = np.clip(g_ + (r - g_) * bl, 0, 1); r = r * np.array([1.03, 1., .95]) + np.array([.0, .004, .010]) * (1 - g_)
    if malen: from .malerei import stich; r = stich(r, saat, malen, a * (1 - nebel[..., 0]))
    Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).save(ziel, quality=88, method=6); print(f'{ziel}: {time.time() - t0:.0f} s', flush=True)
