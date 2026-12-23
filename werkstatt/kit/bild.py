"""Rendern: Bildfolgen im Format der Engine (Sammelbild, Teammaske, JSON) und Kartenbilder. Cycles auf der CPU."""
import bpy, os, json, time, numpy as np, tempfile, math
from mathutils import Matrix, Vector
from . import figur as F, stoff as S
EL = math.radians(38)            # Blickwinkel der Bildfolgen (muss zu BAKE_EL in engine/sprites.js passen)
TMP = os.environ.get('WERKSTATT_TMP') or tempfile.gettempdir()
def neu(proben=32, faeden=0):
    """Leere Szene mit Grundeinstellung."""
    bpy.ops.wm.read_factory_settings(use_empty=True); S.leeren(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = proben; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.filter_width = 1.1; sc.render.film_transparent = True; sc.render.use_persistent_data = False; sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '16'
    if faeden: sc.render.threads_mode = 'FIXED'; sc.render.threads = faeden
    vl = sc.view_layers[0]; a = vl.aovs.add(); a.name = 'maske'; a.type = 'COLOR'; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; return sc
def sparsam(sc):
    """Einmal gestreutes Licht genügt für kleine Bilder: halbe Rechenzeit, kein sichtbarer Unterschied."""
    c = sc.cycles; c.max_bounces = 2; c.diffuse_bounces = c.glossy_bounces = 1
def himmel(sc, oben='#8fa3bd', unten='#4a4038', staerke=.55):
    """Umgebungslicht: kühl von oben, warm-dunkel vom Boden."""
    t = sc.world.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputWorld'); b = t.nodes.new('ShaderNodeBackground'); g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = -.4; r.inputs[2].default_value = .8; tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], m.inputs[0]); m.inputs[6].default_value = S.hexf(unten); m.inputs[7].default_value = S.hexf(oben); t.links.new(m.outputs[2], b.inputs[0]); lp = t.nodes.new('ShaderNodeLightPath'); mr = t.nodes.new('ShaderNodeMapRange'); t.links.new(lp.outputs['Is Glossy Ray'], mr.inputs[0]); mr.inputs[3].default_value = staerke; mr.inputs[4].default_value = staerke * 2.4; t.links.new(mr.outputs[0], b.inputs[1]); t.links.new(b.outputs[0], o.inputs[0])
def sonne(sc, richtung, staerke, farbe='#ffffff', winkel=6., schatten=True):
    """richtung: Ort, von dem das Licht kommt."""
    l = bpy.data.lights.new('l', 'SUN'); l.energy = staerke; l.color = S.hexf(farbe)[:3]; l.angle = math.radians(winkel); l.use_shadow = schatten; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(richtung).to_track_quat('Z', 'Y'); return o
def licht_figur(sc, k=1., gegen=True):
    """Licht der Bildfolgen: warme Sonne von links oben vorn, kaltes Gegenlicht für klare Umrisse (gegen=False: Gegenlicht ohne Schlagschatten, für Gebäude)."""
    himmel(sc, staerke=.75 * k); sonne(sc, (-9, -7, 14), 3.6 * k, '#ffe6c4', 4); sonne(sc, (7, 9, 7), 3.2 * k, '#a9c4e8', 8, gegen); sonne(sc, (8, -10, 5), .55 * k, '#c8b8a8', 20, gegen)
def kamera(sc, breite, px, py, mitte=(0, 0, 0), el=EL, az=0., fern=60):
    c = bpy.data.cameras.new('k'); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = breite; c.clip_end = 500; o = bpy.data.objects.new('k', c); sc.collection.objects.link(o); sc.camera = o; d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); o.location = Vector(mitte) + d * fern; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); sc.render.resolution_x = px; sc.render.resolution_y = py; sc.render.resolution_percentage = 100; return o
# ---- Netze in die Szene
def anlegen(fig, sammlung, feinheit=None):
    for T in fig.teile:
        me = bpy.data.meshes.new(T.name); me.from_pydata(T.netz.v.tolist(), [], T.netz.f); me.validate(); a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT')
        if len(me.vertices) == len(T.netz.v): a.data.foreach_set('vector', T.netz.v.astype(np.float32).ravel())
        me.materials.append(T.stoff)
        if T.glatt: me.shade_smooth(); (me.set_sharp_from_angle(angle=math.radians(T.kante)) if T.kante and not T.fein else None)
        o = bpy.data.objects.new(T.name, me); sammlung.objects.link(o); T.ob = o
        f = T.fein if feinheit is None else min(T.fein, feinheit) if feinheit < 2 else T.fein
        if f: m = o.modifiers.new('fein', 'SUBSURF'); m.levels = m.render_levels = f; m.boundary_smooth = 'PRESERVE_CORNERS'
def stelle(fig, h, phase=0.):
    for T, v in zip(fig.teile, fig.punkte(h, phase)): T.ob.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); T.ob.data.update()
def lies(pfad):
    """EXR → (Bild rgba linear, Maske rgb)."""
    import OpenEXR
    f = OpenEXR.File(pfad, separate_channels=True); g = {k: np.asarray(v.pixels, np.float32) for p in f.parts for k, v in p.channels.items()}
    def hol(*n):
        for a in n:
            for k in g:
                if k.endswith(a): return g[k]
        raise KeyError(n, list(g))
    rgba = np.stack([hol('Combined.' + c) for c in 'RGBA'], -1); m = np.stack([hol('maske.' + c, 'maske.' + {'R': 'X', 'G': 'Y', 'B': 'Z'}[c]) for c in 'RGB'], -1); return rgba, m
def rendere(sc, name='bild'):
    p = os.path.join(TMP, f'{name}_{os.getpid()}.exr'); sc.render.filepath = p; bpy.ops.render.render(write_still=True); r = lies(p); os.remove(p); return r
def entwickeln(rgba, belichtung=1., kontrast=1.12, saett=1.08, schaerfe=.6):
    """linear vormultipliziert → sRGB (0..1) unvormultipliziert + Alpha; Filmkurve, etwas Kontrast, Schärfe."""
    a = np.clip(rgba[..., 3:], 0, 1); c = rgba[..., :3] / np.maximum(a, 1e-4) * belichtung; c = c * (1 + c / 16.) / (1 + c * .55) ; l = (c * [.2126, .7152, .0722]).sum(-1, keepdims=True); c = np.maximum(l + (c - l) * saett, 0); c = np.clip(c, 0, 1); s = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); s = np.clip((s - .42) * kontrast + .42, 0, 1)
    if schaerfe:
        from scipy.ndimage import gaussian_filter as G
        w = G(a[..., 0], .8) + 1e-4; 
        for i in range(3): g = G(s[..., i] * a[..., 0], .8) / w; s[..., i] = np.clip(s[..., i] + (s[..., i] - g) * schaerfe * np.clip(w, 0, 1), 0, 1)
    return s, a[..., 0]
def _szene_figur(fig, h, phase, winkel, abstand, reihe=None, feinheit=None):
    """Eine Haltung, mehrere Blickrichtungen nebeneinander (Instanzen einer Sammlung). winkel: Drehung je Zelle in Grad."""
    sc = bpy.context.scene; col = bpy.data.collections.new('fig'); anlegen(fig, col, feinheit); stelle(fig, h, phase); n = len(winkel); reihe = reihe or n
    for i, w in enumerate(winkel):
        o = bpy.data.objects.new('i', None); o.instance_type = 'COLLECTION'; o.instance_collection = col; sc.collection.objects.link(o); z = i // reihe; o.location = ((i % reihe - (min(n, reihe) - 1) / 2) * abstand, 0, 0); o.rotation_euler = (0, 0, math.radians(w))
        if z: o.location.z = -z * abstand * 1.25 / math.cos(EL)
    return col
def probe(fig, posen, ziel, px=420, winkel=(-35,), el=math.radians(12), proben=40, hoch=1.25, breit=1.0, hinter='#3a3733', feinheit=None, sprites=True, groesse=None):
    """Schnelle Vorschau: große Ansicht je Haltung und Blickwinkel; darunter dieselben Haltungen in Spielgröße (dreifach vergrößert)."""
    from PIL import Image
    t0 = time.time(); sc = bpy.context.scene; bilder = []; H = fig.h; sparsam(sc)
    for (h, ph) in posen:
        for w in winkel:
            col = _szene_figur(fig, h, ph, [w], 1, feinheit=feinheit); k = kamera(sc, H * breit, int(px * breit / hoch), px, (0, 0, H * hoch * .43), el); s, a = entwickeln(rendere(sc)[0]); bg = np.array(S.hexf(hinter)[:3]) ** (1 / 2.2); g = np.linspace(1.25, .6, s.shape[0])[:, None, None]; bilder.append(np.clip(s * a[..., None] + bg * g * (1 - a[..., None]), 0, 1)); aufraeumen(col)
    gross = np.concatenate(bilder, 1); 
    if sprites:   # unterste Reihe: so groß wie im Spiel (Feldlinien alle 80 Bildpunkte = 1 Feld), 8 Richtungen, danach auf Bildbreite vergrößert
        g = groesse or 2.; V = np.vstack([v for v in fig.punkte(*posen[0])]); weit = max(1.35 * g / 2, float(np.hypot(V[:, 0], V[:, 1]).max()) * 2.15 * g / H); ab = weit * H / g; ppm = 64 * g / H; hoch_ = float(V[:, 2].max()) * .79 + float(np.abs(V[:, 1]).max()) * 1.3; col = _szene_figur(fig, posen[0][0], posen[0][1], [0, 45, 90, 135, 180, 225, 270, 315], ab, feinheit=0); W_ = int(ab * 8 * ppm); H_ = max(40, int(hoch_ * ppm * 1.15)); k = kamera(sc, ab * 8, W_, H_, (0, 0, (V[:, 2].max() + min(0, V[:, 2].min())) * .5)); rgba, m = rendere(sc); s, a = entwickeln(rgba); team = np.array([.10, .20, .38]); lum = s / .693; s = s * (1 - m[..., :1]) + lum * team * m[..., :1]; s = s * (1 - m[..., 1:2]) + lum * team * .5 * m[..., 1:2]; bg = np.ones((H_, W_, 3)) * np.array([.33, .33, .24]); bg[:, ::80] *= .85; x = np.clip(s * a[..., None] + bg * (1 - a[..., None]), 0, 1); aufraeumen(col); im = Image.fromarray((x * 255).astype(np.uint8)); f = gross.shape[1] / im.width; im = im.resize((gross.shape[1], max(1, int(im.height * f))), Image.LANCZOS); gross = np.concatenate([gross, np.asarray(im) / 255.], 0)
    Image.fromarray((gross * 255).astype(np.uint8)).save(ziel, quality=92); print(f'{ziel}  {gross.shape[1]}x{gross.shape[0]}  {time.time() - t0:.1f} s', flush=True)
def aufraeumen(col):
    sc = bpy.context.scene
    for o in list(sc.collection.objects):
        if o.type in ('EMPTY', 'CAMERA'): bpy.data.objects.remove(o)
    for o in list(col.objects): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bpy.data.collections.remove(col)
