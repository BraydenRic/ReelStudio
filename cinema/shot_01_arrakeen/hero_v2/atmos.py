"""Sun, photographed sky, height fog, authored cloud strata and blowing sand. All participating media live in 06_Atmosphere."""
import bpy, math
import numpy as np
from mathutils import Vector
from config import *
from kernel import fbm, smooth
from mats import G, S

HDRI, HDRI_SUN_U = RAW / 'hdris' / 'valley_of_desolation_4k.exr', .6001      # measured: brightest texel column / width; sun sits 8.3 deg up in the photograph

def mark(o): o['cinema_is_atmosphere'] = True; return o                      # the render driver hides anything carrying this tag for clay/wire passes

def light_rig(s, col, sky=1.0, energy=SUN_ENERGY):
    d = bpy.data.lights.new('DesertSun', 'SUN'); d.energy = energy; d.angle = math.radians(.60); d.color = SUN_COLOR
    o = bpy.data.objects.new('DesertSun', d); col.objects.link(o); o.rotation_euler = (math.radians(90 - SUN_EL), 0, math.radians(SUN_AZ)); bpy.context.view_layer.update()
    ray = (o.rotation_euler.to_matrix() @ Vector((0, 0, -1))).normalized(); sun_yaw = math.atan2(-ray.y, -ray.x)
    w = bpy.data.worlds.new('Arrakeen_Sky'); s.world = w; g = G(w.node_tree); w.node_tree.nodes.clear(); L = w.node_tree.links.new
    out = g.n('ShaderNodeOutputWorld'); tc = g.n('ShaderNodeTexCoord').outputs['Generated']; env = g.n('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(str(HDRI), check_existing=True)
    # Mirrored (y flipped) so the photograph's clean mountain horizon lands in frame, then yawed so its real sun sits exactly behind our lamp.
    mp = g.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, -1, 1); mp.inputs['Rotation'].default_value = (0, 0, sun_yaw - (HDRI_SUN_U - .5) * 2 * math.pi); L(tc, mp.inputs[0]); L(mp.outputs[0], env.inputs[0])
    cl = g.n('ShaderNodeVectorMath', operation='MINIMUM'); L(env.outputs[0], cl.inputs[0]); cl.inputs[1].default_value = (7, 6.2, 5.0)       # the lamp owns the disc; an unclamped one would double the key and add fireflies
    z = g.xyz(tc)[2]; photo = cl.outputs[0]
    soft = g.n('ShaderNodeHueSaturation'); soft.inputs['Saturation'].default_value = .62; soft.inputs['Value'].default_value = 1.16; L(photo, soft.inputs['Color'])
    dusty = g.mix(g.ramp(z, -.02, .42, .72, .14), soft.outputs[0], (.78, .645, .490, 1))                                      # warm sunlit desert dust lifts the lower sky (D1 golden-champagne horizon)
    ground = g.mix(g.ramp(z, -.10, .0), (.21, .135, .080, 1), dusty)                                               # sand, not South African bush, bounces from below
    lp = g.n('ShaderNodeLightPath'); fill = g.mix(1.0, ground, (1.0, .93, .84, 1), 'MULTIPLY')
    c = g.mix(lp.outputs['Is Camera Ray'], fill, ground); b = g.n('ShaderNodeBackground'); g.set(b.inputs['Color'], c); b.inputs['Strength'].default_value = sky; L(b.outputs[0], out.inputs['Surface'])
    return o, ray

def _box(name, col, mat, c, size):
    me = bpy.data.meshes.new(name); x, y, z = [q / 2 for q in size]; p = [(a * x, b * y, d * z) for d in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata(p, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = c; return mark(o)

def _vol(name, color, aniso):
    m = bpy.data.materials.new(name); m.node_tree.nodes.clear(); g = G(m.node_tree); out = g.n('ShaderNodeOutputMaterial'); p = g.n('ShaderNodeVolumePrincipled')
    p.inputs['Color'].default_value = (*color, 1); p.inputs['Anisotropy'].default_value = aniso; p.inputs['Density Attribute'].default_value = ''; m.node_tree.links.new(p.outputs[0], out.inputs['Volume']); return m, g, p

def height_fog(col, layers=((1.9e-4, 45, 85), (2.7e-5, 0, 620)), patch=.45, scale=1.0, valley=(7.5e-4, 165, 78, 1500, 2700, 4200, 5600)):
    """Exponential height fog in one domain: box layers left visible horizon lines. layers = (density, z0, scale height); valley = (density, mean top, scale height, y where it starts, is full, starts to thin, is gone)."""
    m, g, p = _vol('V_DesertAir', (1.0, .925, .835), .58); pos = g.geo()['Position']; z = g.xyz(pos)[2]; dens = None
    for d, z0, h in layers:
        e = g.mul(g.math('EXPONENT', g.math('MINIMUM', g.math('DIVIDE', g.sub(z0, z), h), 0.0)), d * scale); dens = e if dens is None else g.add(dens, e)
    if patch:                                                                # smog is never even: slow 900 m billows, thicker where they pile up
        n = g.noise(g.vmap(pos, (1, 1, 2.6)), .0011, 3, .55); dens = g.mul(dens, g.ramp(n, .30, .70, 1 - patch, 1 + patch * 1.5))
    if valley:                                                               # smog pooled in the bowl round the Citadel: its top is a billowing surface, not a fade line, so the fortress base dissolves unevenly
        d, z0, h, y0, y1, y2, y3 = valley; b = g.noise(g.vmap(pos, (1, 1, 1.5)), .0021, 5, .58, .5); top = g.add(g.mul(g.sub(b, .5), 620.0), z0); e = g.math('EXPONENT', g.math('MINIMUM', g.math('DIVIDE', g.sub(top, z), h), 0.0)); y = g.xyz(pos)[1]
        dens = g.add(dens, g.mul(g.mul(e, d), g.mul(g.mul(g.ramp(y, y0, y1), g.ramp(y, y2, y3, 1.0, .12)), g.ramp(b, .34, .66, .35, 1.35))))
    g.set(p.inputs['Density'], dens); return _box('Haze_DesertAir', col, m, (0, 7500, 1240), (26000, 19000, 2500))

# ------------------------------------------------------------------ clouds
CLOUDPACK = RAW / 'vdbs' / 'CloudPack' / 'CloudPackVDB'
def cloud_mat(name, density, aniso=.62, color=(1, .985, .96), erode=0.0):
    m, g, p = _vol(name, color, aniso); d = g.n('ShaderNodeVolumeInfo').outputs['Density']
    if erode:                                                                # wind-torn edges: macro-scale smooth erosion (no grainy dot artifacts!)
        obj = g.n('ShaderNodeTexCoord').outputs['Object']; n = g.noise(g.vmap(obj, (.0045, .012, .022)), 1.0, 4, .58, .5); d = g.math('MAXIMUM', g.sub(d, g.mul(n, erode)), 0.0)
    g.set(p.inputs['Density'], g.mul(d, density)); return m

def sheared_cloud(name, col, idx, mat, center, size, rotz, drift):
    """JangaFX sim cloud stretched into a sheet of stratus. size = metres along (long, short, thick). drift = metres over the shot."""
    import openvdb
    path = str(CLOUDPACK / f'cloud_{idx:02d}_variant_0000.vdb'); lo, hi = [np.array(q, float) for q in openvdb.read(path, 'density').evalActiveVoxelBoundingBox()]; ext, mid = hi - lo, (hi + lo) / 2
    v = bpy.data.volumes.new(name); v.filepath = path; v.render.space = 'WORLD'; v.materials.append(mat); o = bpy.data.objects.new(name, v); col.objects.link(o)
    sc = Vector((size[1] / ext[0], size[0] / ext[1], size[2] / ext[2]))                                          # the pack's long axis is Y
    o.scale = sc; o.rotation_euler = (0, 0, rotz); M = o.rotation_euler.to_matrix(); off = M @ Vector([mid[i] * sc[i] for i in range(3)]); a = Vector(center) - off
    o.location = a - Vector(drift) / 2; o.keyframe_insert('location', frame=1); o.location = a + Vector(drift) / 2; o.keyframe_insert('location', frame=240); linear(o); return mark(o)

def linear(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    fc.extrapolation = 'LINEAR'                              # motion blur samples just outside 1..240
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'

VDB_CACHE = V2 / 'vdb_cache'
def author_wisps(name, shape=(300, 110, 34), seed=0, cover=.46, stretch=(2.2, 6.5, 4.2), shear=.9):
    """Write a wind-torn stratus sheet as OpenVDB: ridged, domain-warped noise pulled out along X, upper layers sheared ahead of lower ones."""
    f = VDB_CACHE / f'{name}.vdb'
    if f.is_file(): return f
    import openvdb
    nx, ny, nz = shape; X, Y, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny), np.linspace(0, 1, nz), indexing='ij'); out = np.empty(X.size, np.float32); fx, fy, fz = X.ravel(), Y.ravel(), Z.ravel()
    for i in range(0, fx.size, 200000):                                      # chunked so the authoring step stays under 1 GB
        x, y, z = fx[i:i + 200000], fy[i:i + 200000], fz[i:i + 200000]; P = np.stack([(x - shear * z * .35) * stretch[0], y * stretch[1], z * stretch[2]], 1) + seed * 11.3
        w = np.stack([fbm(P, .8, 3, seed + 1), fbm(P, .8, 3, seed + 2), fbm(P, .8, 3, seed + 3)], 1); Q = P + w * np.array([.55, .9, .5]); body = .5 + .5 * fbm(Q, .75, 5, seed + 4, .55); ridg = 1 - np.abs(fbm(Q * np.array([1, 1.6, 1.3]), 2.3, 5, seed + 5, .58)) * 2.1
        big = smooth(-.28, .34, fbm(np.stack([x * 1.7, y * 1.3, 0 * x], 1) + seed * 3.1, 1.0, 3, seed + 6)); env = smooth(1.0, .45, np.abs(x)) * smooth(1.0, .35, np.abs(y)) * smooth(0, .22, z) * smooth(1, .45, z)
        d = np.maximum(body * .62 + ridg * .38 - (1 - cover) - .42 * (1 - env * (.25 + .75 * big)), 0); out[i:i + 200000] = np.minimum(d * 2.6, 1) ** 1.25
    VDB_CACHE.mkdir(parents=True, exist_ok=True); g = openvdb.FloatGrid(); g.copyFromArray(out.reshape(shape), tolerance=.004); g.name = 'density'; g.gridClass = openvdb.GridClass.FOG_VOLUME; tmp = f.with_suffix('.tmp.vdb'); openvdb.write(str(tmp), grids=[g]); tmp.replace(f); print('T authored', f.name, 'fill %.2f' % (out > .004).mean()); return f

def sheet(name, col, path, mat, shape, center, size, rotz, tilt, drift):
    v = bpy.data.volumes.new(name); v.filepath = str(path); v.render.space = 'WORLD'; v.materials.append(mat); o = bpy.data.objects.new(name, v); col.objects.link(o); sc = Vector([size[i] / shape[i] for i in range(3)]); o.scale = sc; o.rotation_euler = (tilt[0], tilt[1], rotz)
    a = Vector(center) - o.rotation_euler.to_matrix() @ Vector([size[i] / 2 for i in range(3)]); o.location = a - Vector(drift) / 2; o.keyframe_insert('location', frame=1); o.location = a + Vector(drift) / 2; o.keyframe_insert('location', frame=240); linear(o); return mark(o)

def strata(col):
    """V3 Pass 3 Beer-Lambert Precision D1 Cloudscape:
    - Left & rear-right sculpted sunlit/shadowed JangaFX cumulus (erode=0 -> zero noise speckles, strictly outside Citadel corridor!)
    - Sheer translucent wisps (tau ~0.25-0.34 -> 70-78% transparent!) grazing the Citadel so 100% of louver bays, flutes & hero drop-ship shine cleanly!
    - Low warm golden desert dust plume curling up around the right Citadel plinth (D1 signature)."""
    shp = (300, 110, 34)
    wisp_a = author_wisps('wisps2_a', shp, seed=3, cover=.50, stretch=(2.6, 6.8, 4.4))
    wisp_b = author_wisps('wisps2_b', shp, seed=8, cover=.48, stretch=(3.1, 7.4, 4.8))
    high_c = author_wisps('wisps2_c', shp, seed=15, cover=.62, stretch=(1.7, 5.2, 3.4))
    h = math.radians(90)

    # Pure JangaFX VDB shaders (erode=0 -> crisp organic fluid silhouettes, zero dark edge speckles!)
    m_cumulus_L = cloud_mat('V_CloudCumulusL', .018, .48, (.95, .895, .815), erode=0.0)
    m_rear_glow = cloud_mat('V_CloudRearGlow', .014, .60, (1.0, .935, .845), erode=0.0)
    m_rear_mid  = cloud_mat('V_CloudRearMid',  .011, .56, (.98, .920, .835), erode=0.0)
    m_dust_base = cloud_mat('V_CanyonDustPlume', .0048, .58, (1.0, .860, .685), erode=0.0)
    # Sheer translucent citadel grazing wisps (optical depth tau ~0.25-0.34)
    m_wisp_hi = cloud_mat('V_CitadelWispHi', .0018, .66, (1.0, .955, .885), erode=0.0)
    m_wisp_lo = cloud_mat('V_CitadelWispLo', .0015, .64, (1.0, .945, .870), erode=0.0)
    m_deck    = cloud_mat('V_HighDeck', .0028, .58, (1.0, .975, .930))

    for nm, idx, mat, cen, sz, rz, dr in [
        # Monumental sunlit-top / shadowed-belly cumulus strictly in the LEFT sky (right edge at x=-1050, 750m clear of Citadel!)
        ('Cloud_Left_Hero', 3, m_cumulus_L, (-2150, 3650, 1020), (2200, 950, 460), h - .12, (62, 0, 2)),
        ('Cloud_Left_Far',  1, m_cumulus_L, (-2950, 5200, 1220), (3000, 1200, 560), h - .08, (74, 0, 2)),
        # Luminous backlit clouds strictly BEHIND the Citadel (y=5100+) framing its dark right silhouette
        ('Cloud_Rear_Right_Hi', 5, m_rear_glow, (1580, 5100, 1460), (2600, 1100, 580), h + .20, (82, 0, 3)),
        ('Cloud_Rear_Center',   2, m_rear_mid,  (180,  5400, 1160), (2800, 1100, 440), h + .06, (72, 0, 2)),
        # Warm golden desert dust plume curling low around the right Citadel plinth (y=2560, low z=260!)
        ('Dust_Plume_Base', 8, m_dust_base, (760, 2560, 260), (1320, 480, 250), h + .28, (42, 0, 10)),
    ]:
        sheared_cloud(nm, col, idx, mat, cen, sz, rz, dr)
    # Two delicate translucent wind-shredded tendrils skimming the Citadel without hiding architecture or drop-ship!
    sheet('Citadel_Wisp_Upper', col, wisp_a, m_wisp_hi, shp, (-260, 2520, 890), (2100, 320, 145), .07, (.03, -.04), (58, 0, 0))
    sheet('Citadel_Wisp_Right', col, wisp_b, m_wisp_lo, shp, (540,  2650, 740), (1650, 280, 125), -.08, (-.02, .05), (64, 0, 0))
    sheet('Strata_High', col, high_c, m_deck, shp, (400, 9200, 2600), (13000, 3900, 780), .10, (0, 0), (110, 0, 0))

def smog(col):
    """Haze_CitadelBase and street dust: sheets that pool in the bowl and hide the bottom 350-450 m of the Citadel unevenly."""
    m = cloud_mat('V_ValleySmog', .11, .55, (1, .90, .76), erode=.032); lo = cloud_mat('V_StreetDust', .060, .52, (1, .86, .69), erode=.055); h = math.radians(90)
    for a in [('Haze_CitadelBase_0', 6, m, (120, 2350, 215), (2700, 700, 330), h, (34, 0, 4)), ('Haze_CitadelBase_1', 4, m, (760, 2650, 300), (1700, 620, 380), h + .3, (30, 0, 6)), ('Haze_CitadelBase_2', 10, m, (-640, 2750, 190), (2200, 700, 260), h - .1, (30, 0, 3)),
              ('Haze_Street_0', 7, lo, (-40, 1280, 62), (1150, 420, 95), h + .2, (26, 0, 2)), ('Haze_Street_1', 8, lo, (130, 800, 45), (560, 260, 70), h - .3, (22, 3, 2))]: sheared_cloud(a[0], col, a[1], a[2], *a[3:])

# ------------------------------------------------------------------ blowing sand on the deck, 4-18 m from the lens
def _frame_driver(sock, expr, i=None):
    d = (sock.driver_add('default_value', i) if i is not None else sock.driver_add('default_value')).driver; d.type = 'SCRIPTED'; d.expression = expr        # simple expression: runs without auto-exec on any machine

def blowing_sand(col, amount=.80, wind=3.6):
    m, g, p = _vol('V_BlowingSand', (1, .88, .72), .60); pos = g.geo()['Position']; z = g.sub(g.xyz(pos)[2], TERRACE_Z)
    mv = g.n('ShaderNodeMapping'); mv.vector_type = 'POINT'; g.nt.links.new(pos, mv.inputs['Vector']); mv.inputs['Scale'].default_value = (.36, 1.25, 1.9); _frame_driver(mv.inputs['Location'], f'-frame/24*{wind * .36:.4f}', 0); _frame_driver(mv.inputs['Location'], f'-frame/24*{.35:.3f}', 1)      # streamers: long down-wind, thin across it
    n = g.noise(mv.outputs[0], 1.0, 5, .62, .55); gust = g.noise(g.vmap(mv.outputs[0], (.28, .30, .2)), 1.0, 2, .5); core = g.math('POWER', g.ramp(n, .42, .72), 1.5)
    fall = g.math('EXPONENT', g.mul(z, -1 / .17)); lift = g.mul(g.math('EXPONENT', g.mul(z, -1 / .55)), .16); g.set(p.inputs['Density'], g.mul(g.mul(core, g.ramp(gust, .36, .60)), g.mul(g.add(fall, lift), 2.6 * amount)))
    return _box('Haze_BlowingSand', col, m, (.8, -2.2, TERRACE_Z + .62), (19, 11.4, 1.36))

def cloud_shadow(col, ray, reach=9000.0):
    """The shot's lighting event: dramatic broken cloud shadow sweeping visibly across the megacity and Citadel flanks."""
    size = 9000; me = bpy.data.meshes.new('Cloud_Gobo'); a = size / 2; me.from_pydata([(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('Cloud_Gobo', me); col.objects.link(o); o.rotation_euler = ray.to_track_quat('-Z', 'Y').to_euler(); o.location = Vector((200, 2000, 300)) - ray * reach
    m = bpy.data.materials.new('M_CloudGobo'); nt = m.node_tree; nt.nodes.clear(); g = G(nt); out = g.n('ShaderNodeOutputMaterial'); tr = g.n('ShaderNodeBsdfTransparent'); mp = g.n('ShaderNodeMapping'); nt.links.new(g.n('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector']); mp.inputs['Scale'].default_value = (.00062, .0023, 1)
    _frame_driver(mp.inputs['Location'], '3.25+frame*0.00145', 0); _frame_driver(mp.inputs['Location'], '1.20-frame*0.00055', 1); n = g.noise(mp.outputs[0], 1.0, 4, .56, .35); t = g.ramp(n, .38, .56, .22, 1.0); cc = g.n('ShaderNodeCombineColor'); [g.set(cc.inputs[i], t) for i in range(3)]; nt.links.new(cc.outputs[0], tr.inputs['Color']); nt.links.new(tr.outputs[0], out.inputs['Surface']); me.materials.append(m)
    o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False; return mark(o)


def sand_motes(col, count=2200, seed=91):
    """Backlit wind-driven quartz sand sparks skimming across the terrace parapet; 180-deg shutter turns them into real dust streaks."""
    rng = np.random.default_rng(seed)
    pts = np.stack([
        rng.uniform(-5.8, 5.8, count),
        rng.uniform(-5.4, 2.8, count),
        TERRACE_Z + 0.05 + (rng.random(count) ** 1.8) * 1.65,
    ], axis=1)
    spd = rng.uniform(4.8, 7.6, count).astype(np.float32)
    rad = rng.uniform(0.0016, 0.0038, count).astype(np.float32)
    phs = rng.uniform(0.0, 6.283, count).astype(np.float32)

    me = bpy.data.meshes.new('Sand_Motes')
    me.from_pydata(pts.tolist(), [], [])
    for aname, vals in (('mote_spd', spd), ('mote_rad', rad), ('mote_phs', phs)):
        at = me.attributes.new(aname, 'FLOAT', 'POINT')
        at.data.foreach_set('value', vals)
    ob = bpy.data.objects.new('Sand_Motes', me)
    col.objects.link(ob)

    mat = bpy.data.materials.new('M_SandMote')
    b = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (.64, .48, .31, 1.0)
    b.inputs['Roughness'].default_value = .58
    b.inputs['Specular IOR Level'].default_value = .55
    b.inputs['Subsurface Weight'].default_value = .25

    # Low-poly grain mesh prototype (tetrahedron — invisible individually, crisp sparkling streak under motion blur)
    gme = bpy.data.meshes.new('Sand_Mote_Grain')
    gme.from_pydata([(0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)], [], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)])
    gme.materials.append(mat)
    gob = bpy.data.objects.new('Sand_Mote_Grain', gme)
    col.objects.link(gob)
    gob.location = (0, 0, TERRACE_Z - 50)
    gob.hide_render = True
    mark(gob)

    ng = bpy.data.node_groups.new('GN_SandMotes', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng); L = ng.links.new
    gi, go = g.n('NodeGroupInput'), g.n('NodeGroupOutput')
    def nat(nm):
        x = g.n('GeometryNodeInputNamedAttribute', data_type='FLOAT')
        x.inputs['Name'].default_value = nm
        return x.outputs['Attribute']
    tm = g.n('GeometryNodeInputSceneTime').outputs['Seconds']
    pos = g.n('GeometryNodeInputPosition').outputs[0]
    px, py, pz = g.xyz(pos)
    # Seamless wrap across [-5.8, +5.8] wind corridor along +X + subtle downwind gust wave in Z/Y
    span = 11.6
    x_adv = g.add(g.sub(px, -5.8), g.mul(tm, nat('mote_spd')))
    x_wrap = g.add(g.math('MODULO', x_adv, span), -5.8)
    z_wave = g.mul(g.math('SINE', g.add(g.mul(tm, 3.2), nat('mote_phs'))), 0.045)
    y_wave = g.mul(g.math('COSINE', g.add(g.mul(tm, 2.1), nat('mote_phs'))), 0.035)
    sp = g.n('GeometryNodeSetPosition')
    L(gi.outputs[0], sp.inputs['Geometry'])
    L(g.vec(x_wrap, g.add(py, y_wave), g.add(pz, z_wave)), sp.inputs['Position'])

    oi = g.n('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = gob
    iop = g.n('GeometryNodeInstanceOnPoints')
    L(sp.outputs[0], iop.inputs['Points'])
    L(oi.outputs['Geometry'], iop.inputs['Instance'])
    L(g.vec(nat('mote_rad'), nat('mote_rad'), nat('mote_rad')), iop.inputs['Scale'])
    L(iop.outputs[0], go.inputs[0])

    md = ob.modifiers.new('SandStream', 'NODES'); md.node_group = ng
    ob.visible_shadow = False  # Tiny grains shouldn't speckle shadow maps
    return mark(ob)
