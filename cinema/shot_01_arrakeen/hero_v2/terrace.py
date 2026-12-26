"""Foreground terrace. Floor and sand are two real heightfields that intersect, so sand edges are ragged by the stone itself."""
import bpy, math, random
import numpy as np
from mathutils import Vector
from config import *
from kernel import *
from mats import G, S, mineral, pack, flat, weather_prop, tex_mean
import assets, camera

PAR_A, PAR_C = math.radians(-17), (2.0, 2.55)                                  # parapet: steeper diagonal than V1, closer to D1, and raked by the sun at ~13 deg
WALL_T, WALL_H = 1.08, 1.12
POSTS = (-5.35, 3.05)                                                         # along-wall positions of the square piers
OBST = [  # x, y, radius, height, sand-tail strength: every solid thing on the deck grows a wind shadow of sand on its lee (+X) side
    (2.55, -2.35, .62, .46, 1.0), (-4.35, -.55, .75, .55, 1.0), (.62, -3.75, .55, .60, .9), (2.95, -3.75, .75, .60, .8), (3.25, 1.35, .70, .34, .6), (-2.9, -4.05, .9, .55, .6), (-1.75, .55, .22, .05, .5)]

def W(u, v): a, (cx, cy) = PAR_A, PAR_C; return cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)
def local(x, y): a, (cx, cy) = PAR_A, PAR_C; dx, dy = x - cx, y - cy; return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)

def in_view(x, y, z=TERRACE_Z, m=.12):
    """True where any sampled hero-camera pose sees the point (plus margin). Detail is only spent where the lens can find it."""
    ok = np.zeros(np.shape(x), bool); (p0, q0), (p1, q1) = camera.PATH[1], camera.PATH[240]; ty = 18 / 34; tx = ty * 9 / 16
    for t in np.linspace(0, 1, 7):
        p = np.array(p0) * (1 - t) + np.array(p1) * t; q = np.array(q0) * (1 - t) + np.array(q1) * t; f = q - p; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
        d = [np.asarray(c, float) - p[i] for i, c in enumerate((x, y, z))]; dep = sum(d[i] * f[i] for i in range(3)); sx = sum(d[i] * r[i] for i in range(3)); sy = sum(d[i] * u[i] for i in range(3))
        ok |= (dep > .5) & (np.abs(sx) < dep * tx * (1 + m) + .35) & (sy > -dep * ty * (1 + m) - .35) & (sy < dep * ty)
    return ok

# ------------------------------------------------------------------ heightfields (metres above TERRACE_Z)
_rows = None
def _slabs(u, v):
    """Irregular coursed paving: returns distance to nearest joint and a slab id."""
    global _rows
    if _rows is None:
        r = random.Random(11); e = [0.0]
        while e[-1] < 24: e.append(e[-1] + r.uniform(1.75, 2.65))
        _rows = (np.array(e), [np.cumsum([-16 + r.uniform(0, 2)] + [r.uniform(2.2, 4.1) for _ in range(14)]) for _ in e])
    e, J = _rows; q = np.clip(-v - WALL_T / 2 + .35, 0, 23.9); k = np.searchsorted(e, q) - 1; k = np.maximum(k, 0); dv = np.minimum(q - e[k], e[k + 1] - q); du = np.full_like(u, 9.0); sid = np.zeros_like(k)
    for i in np.unique(k):
        m = k == i; j = np.clip(np.searchsorted(J[i], u[m]) - 1, 0, len(J[i]) - 2); du[m] = np.minimum(u[m] - J[i][j], J[i][j + 1] - u[m]); sid[m] = i * 37 + j
    return np.minimum(du, dv), sid

def floor_h(x, y):
    P = np.stack([x, y, 0 * x], 1); wob = .022 * fbm(P, 1.4, 4, 3); u, v = local(x, y); d, sid = _slabs(u + wob, v + .022 * fbm(P, 1.4, 4, 4)); rng = np.random.default_rng(5); off = rng.normal(0, .009, 2000)[sid]; tu, tv = rng.normal(0, .0045, 2000)[sid], rng.normal(0, .0045, 2000)[sid]
    h = off + tu * u + tv * (v + 6) + .012 * fbm(P, .55, 3, 6) + .0022 * fbm(P, 6.0, 4, 7)
    chip = smooth(.12, .42, fbm(P, 2.3, 4, 8)); w = .010 + .055 * chip                                                   # arrises crumble in patches; uniform joints were V1's loudest tell
    h -= (.030 + .02 * chip) * np.exp(-(d / w) ** 2) + .007 * np.exp(-d / .05)
    crack = np.abs(fbm(P + .25 * fbm(P, 1.1, 3, 40)[:, None], .42, 4, 9)); on = smooth(.05, .30, fbm(P, .33, 2, 12)); h -= .020 * np.exp(-(crack / .0065) ** 2) * on      # wandering settlement cracks in some slabs only
    h -= .011 * smooth(.36, .60, fbm(P, 1.7, 5, 13)) + .004 * smooth(.32, .55, fbm(P, 7.5, 3, 14))                      # spalled skin
    return h

def _wall_drift(x, y):
    u, v = local(x, y); dw = np.maximum(-v - WALL_T / 2, 0); P = np.stack([x, y, 0 * x], 1); amp = .05 + .36 * smooth(-.15, .55, fbm(np.stack([u * .36, 0 * u, 0 * u], 1), 1.0, 3, 21)) + .20 * smooth(1.2, 4.2, u); reach = .55 + .75 * smooth(-.3, .5, fbm(np.stack([u * .5, 0 * u, 0 * u + 7], 1), 1.0, 2, 22))
    return amp * np.exp(-(dw / reach) ** 1.25)

def sand_h(x, y):
    P = np.stack([x, y, 0 * x], 1); h = _wall_drift(x, y) - .055
    # sheets of blown sand run with the wind (+X), long and thin; isotropic noise reads as puddles
    s1 = fbm(np.stack([x * .16, y * .62, 0 * x], 1), 1.0, 5, 23); s2 = fbm(np.stack([x * .45, y * 1.5, 0 * x], 1), 1.0, 4, 24); h = np.maximum(h, -.055 + .105 * smooth(-.10, .50, s1 + .35 * s2)) + .35 * np.minimum(h + .055, .05)
    for ox, oy, r, hh, k in OBST:
        dx, dy = x - ox, y - oy; tail = np.exp(-np.maximum(dx, 0) / (3.6 * r)) * np.exp(-(dy / (r * (.95 + .10 * np.maximum(dx, 0)))) ** 2) * smooth(-1.5 * r, .2 * r, dx); h = np.maximum(h, -.05 + .62 * hh * k * tail)
    right = smooth(2.2, 5.0, x - .35 * y); h = h + .16 * right * smooth(-.35, .35, fbm(P, .38, 3, 27))
    h += .020 * fbm(P, .8, 4, 28)
    F = floor_h(x, y); pts = np.array([f[:2] for f in footprints()]); d = np.full(x.shape, 9.0)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]): q = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - ax - q * (bx - ax), y - ay - q * (by - ay)))
    h = np.maximum(h, F - .012 + .070 * np.exp(-((d + .16 * fbm(P, 1.3, 3, 41)) / .46) ** 2))                                               # a drift lies along the line the figure walked, deep enough to hold a trail; prints on bare paving look like dropped soles
    deep = smooth(.004, .060, h - F); bank = smooth(.012, .085, h - F)                                                                      # ripples & fine grit stay crisp even in foreground shadow
    # aeolian ripples: ~10 cm, asymmetric, forking; crests stand across the wind and fade in and out
    lam = .092 * (1 + .16 * fbm(P, .45, 2, 35)); ph = (x + .16 * y + .30 * fbm(P, .62, 3, 31) + .070 * fbm(P, 2.4, 3, 32) + .018 * fbm(P, 7.0, 2, 36)) / lam * 2 * np.pi
    rip = (np.sin(ph) + .30 * np.sin(2 * ph + 1.0)) * .0038 * smooth(-.25, .55, fbm(P, .50, 3, 33)) * (.30 + 1.0 * smooth(-.35, .5, fbm(P, 1.6, 3, 34))) + .0058 * fbm(P, 3.6, 4, 37); h += rip * bank
    dent = np.zeros_like(h); rim = np.zeros_like(h)
    for fx, fy, fa, side in footprints():
        c, s = math.cos(fa), math.sin(fa); dx, dy = x - fx, y - fy; a = dx * c + dy * s; b = -dx * s + dy * c; wid = .050 * (1 - .28 * np.exp(-((a + .02) / .045) ** 2)) + .008 * (a > 0); e = (a / .145) ** 2 + (b / wid) ** 2; dent = np.maximum(dent, smooth(1.35, .55, e) * (1 - .25 * smooth(-.02, .04, a) * smooth(.10, .03, a))); rim = np.maximum(rim, np.exp(-((e - 1.7) / .55) ** 2))
    h += deep * (.010 * rim - .026 * dent); return h, dent

def footprints():
    a, b = np.array([3.05, -5.6]), np.array([-1.62, .28]); mid = np.array([1.15, -1.35]); n = 11; out = []
    for i in range(n):
        t = i / (n - .5); p = (1 - t) ** 2 * a + 2 * t * (1 - t) * mid + t * t * b; d = 2 * (1 - t) * (mid - a) + 2 * t * (b - mid); d /= np.linalg.norm(d); s = 1 if i % 2 else -1; r = random.Random(i); out.append((p[0] - d[1] * s * .105 + r.uniform(-.02, .02), p[1] + d[0] * s * .105, math.atan2(d[1], d[0]) + s * -.12 + r.uniform(-.07, .07), s))
    return out

# ------------------------------------------------------------------ materials
def _attr_dust(name):
    def f(g, c, r, x):
        a = g.attr(name); f = g.ramp(g.add(a, g.mul(g.sub(g.noise(x['pos'], 9.0, 6, .7), .5), .55)), .25, .80); fine = g.ramp(g.noise(x['pos'], 1.6, 6, .72), .44, .60, 0, .55); f = g.math('MAXIMUM', f, fine)
        return g.mix(f, c, (*[q * .97 for q in SAND], 1)), g.mixf(f, r, .97)
    return f

def concrete_mat(name, tile=2.3, target=CONCRETE, spall=.5, dust=.6, disp=.030):
    """Board-formed concrete: formwork seams, tie holes and air voids in the skin; fractured arrises and spalls expose the aggregate core. All true displacement."""
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); g = G(nt); L = nt.links.new; out = g.n('ShaderNodeOutputMaterial'); b = g.n('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs['Surface'])
    geo = g.geo(); pos = geo['Position']; nz = g.xyz(geo['Normal'])[2]; rnd = g.n('ShaderNodeObjectInfo').outputs['Random']; off = g.vec(g.mul(rnd, 7.7), g.mul(rnd, 3.1), 0); uv = g.n('ShaderNodeUVMap', uv_map='UVm').outputs[0]
    A, R, B = pack('concrete_wall_008'), pack('broken_wall'), pack('Concrete012'); ua, ur, ub = g.vmap(uv, (1 / tile,) * 3, off), g.vmap(uv, (1 / 1.25,) * 3, off), g.vmap(uv, (1 / 1.6,) * 3, off)
    def ratio(mp, u, hue):
        d = g.n('ShaderNodeVectorMath', operation='DIVIDE'); L(g.img(mp['diff'], u, False), d.inputs[0]); d.inputs[1].default_value = tex_mean(mp['diff']); bw = g.n('ShaderNodeRGBToBW'); L(d.outputs[0], bw.inputs[0]); return g.mix(hue, bw.outputs[0], d.outputs[0])
    n1 = g.noise(pos, 1.05, 7, .62, .5); n2 = g.noise(pos, 6.0, 6, .7); arr = g.attr('arris'); frac = g.attr('frac')
    sp = g.ramp(g.add(g.add(n1, g.mul(g.sub(n2, .5), .20)), g.mul(arr, .115)), .735 - spall * .10, .765 - spall * .10)                       # spalls start at arrises, where water gets in
    skin = g.mix(1.0, g.mix(.40, ratio(A, ua, .25), ratio(B, ub, .30)), (*target, 1), 'MULTIPLY'); core = g.mix(1.0, ratio(R, ur, .45), (target[0] * 1.02, target[1] * .93, target[2] * .84, 1), 'MULTIPLY'); brk = g.mix(1.0, ratio(B, g.vmap(uv, (1 / .8,) * 3, off), .3), (target[0] * 1.16, target[1] * 1.08, target[2] * .99, 1), 'MULTIPLY')
    skin = g.mix(1.0, skin, g.mix(g.ramp(g.noise(pos, .62, 7, .66), .34, .66), (.58, .55, .53, 1), (1.22, 1.20, 1.17, 1)), 'MULTIPLY')
    vert = g.sub(1.0, g.math('ABSOLUTE', nz)); st = g.noise(g.vmap(pos, (1, 1, .06)), 4.2, 6, .72); skin = g.mix(g.mul(g.mul(g.ramp(st, .47, .68), vert), .70), skin, g.mix(1.0, skin, (.40, .35, .30, 1), 'MULTIPLY'))
    pale = g.noise(g.vmap(pos, (1, 1, .10)), 2.4, 6, .72); skin = g.mix(g.mul(g.mul(g.ramp(pale, .57, .72), vert), .45), skin, (.44, .40, .345, 1))
    void = g.n('ShaderNodeTexVoronoi', feature='F1'); L(pos, void.inputs['Vector']); void.inputs['Scale'].default_value = 26; void.inputs['Randomness'].default_value = 1.0; sc = g.n('ShaderNodeSeparateColor'); L(void.outputs['Color'], sc.inputs[0]); vd = g.mul(g.ramp(void.outputs['Distance'], .10, .20, 1, 0), g.ramp(sc.outputs[0], .62, .70))     # bug holes left by trapped air
    c = g.mix(frac, g.mix(sp, skin, core), brk); c = g.mix(g.mul(vd, .5), c, g.mix(1.0, c, (.42, .36, .30, 1), 'MULTIPLY')); occ = g.ramp(g.ao(.12, 6), .30, .92); c = g.mix(g.mul(g.sub(1.0, occ), .70), c, g.mix(1.0, c, (.42, .34, .27, 1), 'MULTIPLY'))
    foot = g.ramp(g.xyz(pos)[2], TERRACE_Z + .02, TERRACE_Z + .50, 1, 0); dm = g.math('MAXIMUM', g.mul(g.ramp(nz, .55, .95), g.ramp(n2, .70 - dust * .42, .86 - dust * .42, 0, .85)), g.mul(foot, g.ramp(n2, .38, .62, 0, .75))); c = g.mix(dm, c, (*DUST, 1))
    ha = g.img(A['disp'], ua); hb = g.img(B['disp'], ub); hr = g.img(R['disp'], ur); hs = g.sub(g.add(g.mul(g.sub(ha, .60), disp), g.mul(g.sub(hb, .5), .006)), g.mul(vd, .007)); hc = g.sub(g.mul(hr, .046), .058); hf = g.mul(g.sub(g.noise(pos, 15, 7, .72), .5), .030)
    grit = g.mul(g.sub(g.noise(pos, 60, 5, .74), .5), .0040); h = g.add(g.mixf(frac, g.mixf(sp, hs, hc), hf), grit)
    d = g.n('ShaderNodeDisplacement'); d.inputs['Midlevel'].default_value = 0; d.inputs['Scale'].default_value = 1.0; L(h, d.inputs['Height']); L(d.outputs[0], out.inputs['Displacement']); m.displacement_method = 'BOTH'; m.max_vertex_displacement = .12
    g.set(b.inputs['Base Color'], c); g.set(b.inputs['Roughness'], g.mixf(dm, g.ramp(g.img(A['rough'], ua), 0, 1, .70, .92, False), .97)); b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Diffuse Roughness'].default_value = .6; return m

def dice(o, q):
    """True micro-displacement. OBJECT space on small GPUs; PIXEL space against a frozen dicing camera on big ones. Neither can swim."""
    u = o.modifiers.new('MicroDisp', 'SUBSURF'); u.subdivision_type = 'SIMPLE'; u.levels = u.render_levels = 0; u.use_adaptive_subdivision = True; u.adaptive_space = q['dice_space']
    if q['dice_space'] == 'OBJECT': u.adaptive_object_edge_length = q['dice_edge']
    else: u.adaptive_pixel_size = q['dice_px']
    return o

# ------------------------------------------------------------------ geometry
def cast_block(name, size, mats, col, loc, rot=0.0, cell=.034, bites=5, bite=(.03, .15), r=(.004, .020), chip=.05, rough=.006, seed=0):
    """Cast concrete breaks in flat facets, it does not melt: crisp arrises, then planar bites knocked out of the exposed edges."""
    h = np.array(size) / 2; o = worn_block(name, size, mats, col, loc, rot, cell, r, chip, rough, seed); me = o.data; n = len(me.vertices); V = np.empty(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); rng = np.random.default_rng(seed + 9000); frac = np.zeros(n)
    N1 = fbm(V + seed, 5.0, 5, seed + 1); N2 = fbm(V + seed, 17.0, 4, seed + 2)
    for k in range(bites):
        ax = rng.choice(3, p=[.45, .45, .10]); E = h * rng.choice([-1, 1], 3); E[2] = h[2] if rng.random() < .8 else E[2]; E[ax] = rng.uniform(-1, 1) * h[ax]; nv = np.sign(E) * rng.uniform(.35, 1.0, 3); nv[ax] = rng.uniform(-.45, .45); nv /= np.linalg.norm(nv)
        d = rng.uniform(*bite); s = (V - E) @ nv + d + .030 * N1 + .010 * N2; reach = np.linalg.norm(V - E, axis=1); s = s - 1.6 * np.maximum(reach - d * 3.2 - .10, 0); cut = np.maximum(s, 0); V = V - nv * cut[:, None]; frac = np.maximum(frac, smooth(.002, .014, cut))
    me.vertices.foreach_set('co', V.ravel()); d = np.sort(h - np.minimum(np.abs(V), h), 1)[:, 1]
    for k, v in (('frac', frac), ('arris', np.exp(-d / .10))): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.astype(np.float32))
    metric_box_uv(me); me.update(); return o

def _field(name, mat, col, x, y, h, keep, attrs):
    nx, ny = x.shape; idx = np.arange(nx * ny).reshape(nx, ny); Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); Q = Q[keep.ravel()[Q].any(1)]; used = np.unique(Q); re = np.full(nx * ny, -1); re[used] = np.arange(len(used))
    P = np.stack([x.ravel(), y.ravel(), h.ravel()], 1)[used]; o = mesh_obj(name, P, re[Q], [mat], col, None, True); o.location.z = TERRACE_Z
    for k, v in attrs.items(): a = o.data.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.ravel()[used].astype(np.float32))
    return o

def _sampler(xs, ys, Z):
    def f(x, y):
        i = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001); j = np.clip((y - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
        return Z[a, b] * (1 - u) * (1 - v) + Z[a + 1, b] * u * (1 - v) + Z[a, b + 1] * (1 - u) * v + Z[a + 1, b + 1] * u * v
    return f

def scatter(name, col, meshes, pts, rot, scl, idx):
    """Geometry-Nodes instancer over explicit points: deterministic, one mesh per stone, thousands of stones for free."""
    src = bpy.data.collections.new(name + '_src'); col.children.link(src)
    for i, me in enumerate(meshes): o = assets.put(f'{name}_src_{i:02d}', me, src, (i * .5, 0, -60)); o.hide_render = True
    me = bpy.data.meshes.new(name); me.from_pydata(pts.tolist(), [], [])
    for n, t, v in (('rot', 'FLOAT_VECTOR', rot), ('scl', 'FLOAT', scl), ('idx', 'INT', idx)): a = me.attributes.new(n, t, 'POINT'); a.data.foreach_set('vector' if t == 'FLOAT_VECTOR' else 'value', np.asarray(v).ravel())
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ng = bpy.data.node_groups.new('GN_' + name, 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); g = G(ng); L = ng.links.new
    gi, go = g.n('NodeGroupInput'), g.n('NodeGroupOutput'); at = lambda n, t: (lambda x: (setattr(x.inputs['Name'], 'default_value', n), x.outputs['Attribute'])[1])(g.n('GeometryNodeInputNamedAttribute', data_type=t))
    ci = g.n('GeometryNodeCollectionInfo', transform_space='ORIGINAL'); ci.inputs['Collection'].default_value = src; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    iop = g.n('GeometryNodeInstanceOnPoints'); L(gi.outputs[0], iop.inputs['Points']); L(ci.outputs[0], iop.inputs['Instance']); iop.inputs['Pick Instance'].default_value = True; L(at('idx', 'INT'), iop.inputs['Instance Index']); e = g.n('FunctionNodeEulerToRotation'); L(at('rot', 'FLOAT_VECTOR'), e.inputs[0]); L(e.outputs[0], iop.inputs['Rotation']); L(at('scl', 'FLOAT'), iop.inputs['Scale']); L(iop.outputs[0], go.inputs[0])
    md = ob.modifiers.new('Scatter', 'NODES'); md.node_group = ng; return ob

def flutter_strip(name, col, mat, root, length, width, droop=.35, seed=0, amp=.5):
    """Weathered pennant: pinned at one end, travelling-wave noise driven by scene time, so every frame is reproducible anywhere."""
    n, m = 46, 5; V, F, K = [], [], []; r = np.random.default_rng(seed); fray = r.uniform(.72, 1.0, m + 1)
    for i in range(n + 1):
        for j in range(m + 1): t = i / n * fray[j]; V.append((t * length, (.5 - j / m) * .08 * t, -(j / m) * width * (1 - .25 * t) - droop * t * t * length)); K.append(t)
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; F.append((a, a + m + 1, a + m + 2, a + 1))
    o = mesh_obj(name, np.array(V), np.array(F), [mat], col, None, True); o.location = root; a = o.data.attributes.new('pin', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array(K, np.float32))
    ng = bpy.data.node_groups.get('GN_Flutter')
    if ng is None:
        ng = bpy.data.node_groups.new('GN_Flutter', 'GeometryNodeTree'); I = ng.interface; I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Phase', in_out='INPUT', socket_type='NodeSocketFloat'); I.new_socket('Amp', in_out='INPUT', socket_type='NodeSocketFloat'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); g = G(ng); L = ng.links.new
        gi, go = g.n('NodeGroupInput'), g.n('NodeGroupOutput'); at = g.n('GeometryNodeInputNamedAttribute', data_type='FLOAT'); at.inputs['Name'].default_value = 'pin'; k = at.outputs['Attribute']; tm = g.n('GeometryNodeInputSceneTime').outputs['Seconds']; p = g.n('GeometryNodeInputPosition').outputs[0]
        tr = g.n('ShaderNodeVectorMath', operation='SUBTRACT'); L(p, tr.inputs[0]); L(g.vec(g.mul(tm, 2.3), g.mul(gi.outputs['Phase'], -5.1), 0), tr.inputs[1]); nz = g.n('ShaderNodeTexNoise', noise_dimensions='4D'); L(tr.outputs[0], nz.inputs['Vector']); g.set(nz.inputs['W'], g.add(g.mul(tm, .9), gi.outputs['Phase'])); nz.inputs['Scale'].default_value = 1.9; nz.inputs['Detail'].default_value = 2.5
        c = g.n('ShaderNodeVectorMath', operation='SUBTRACT'); L(nz.outputs[1], c.inputs[0]); c.inputs[1].default_value = (.5, .5, .5); sc = g.n('ShaderNodeVectorMath', operation='SCALE'); L(c.outputs[0], sc.inputs[0]); g.set(sc.inputs['Scale'], g.mul(g.math('POWER', k, .8), gi.outputs['Amp'])); wt = g.n('ShaderNodeVectorMath', operation='MULTIPLY'); L(sc.outputs[0], wt.inputs[0]); wt.inputs[1].default_value = (.25, 1.0, .85)
        sp = g.n('GeometryNodeSetPosition'); L(gi.outputs['Geometry'], sp.inputs['Geometry']); L(wt.outputs[0], sp.inputs['Offset']); L(sp.outputs[0], go.inputs[0])
    md = o.modifiers.new('Flutter', 'NODES'); md.node_group = ng; ids = {s.name: s.identifier for s in ng.interface.items_tree if s.in_out == 'INPUT'}; getattr(md.properties.inputs, ids['Phase']).value = seed * 3.7; getattr(md.properties.inputs, ids['Amp']).value = amp; return o

def cable(name, col, mat, pts, r=.014):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.resolution_u = 10; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    cu.materials.append(mat); o = bpy.data.objects.new(name, cu); col.objects.link(o); return o

def build(col, quality='local'):
    q = QUALITY[quality]; rng = random.Random(5); T = TERRACE_Z
    M_par = concrete_mat('Terrace_Parapet'); M_blk = concrete_mat("Terrace_Blocks", 2.2, (.290, .250, .203), .62, .7)
    M_floor = mineral('Terrace_Paving', 'Concrete012', (.345, .275, .200), 2.9, hue=.35, contrast=1.15, detail=('coast_sand_02', 1.7, .45), macro=(.7, .34), stain=(.55, .9, (.52, .42, .33)), ao=(.10, .85), nor=.9, bump=.010, tweak=_attr_dust('film'))
    def _sand_grit(g, c, rg, x):
        # Fine 5-12mm quartz & pebble grain contrast so shadowed foreground sand at f=1 never looks smooth!
        gr = g.noise(x['pos'], 48.0, 7, .74)
        c = g.mix(1.0, c, g.mix(g.ramp(gr, .28, .72), (.78, .75, .71, 1), (1.22, 1.18, 1.12, 1)), 'MULTIPLY')
        v = g.n('ShaderNodeTexVoronoi', feature='F1'); g.nt.links.new(x['pos'], v.inputs['Vector']); v.inputs['Scale'].default_value = 140.0
        sparkle = g.ramp(v.outputs['Distance'], .08, .22, 1.0, 0.0)
        return c, g.mixf(g.mul(sparkle, .35), rg, .42)
    M_sand = mineral('Terrace_Sand', 'coast_sand_02', SAND, 1.25, coords='world', hue=.32, contrast=.92, detail=('Ground096B', .38, .34), macro=(.75, .20), ao=(.06, .45), bump=.016, disp=(.013, .5), rough=(.88, .99), cavity_tint=(.58, .46, .35), spec=.16, tweak=_sand_grit)
    # ---- parapet: mortar core first, so an open joint shows recessed mortar instead of a black slit
    mb = MB(); hu = 15.0
    cx, cy = W(0, 0); core = cast_block('Parapet_Core', (2 * hu, WALL_T - .34, WALL_H - .16), [M_blk], col, (cx, cy, T + (WALL_H - .16) / 2 - .02), PAR_A, .06, 0, seed=50)
    u, i = -hu, 0
    while u < hu:
        post = any(abs(u - p) < .9 for p in POSTS); L = 1.42 if post else rng.uniform(2.3, 3.9); nxt = min([p for p in POSTS if p > u + .9] or [99]); L = nxt - u if (not post and u + L > nxt - 1.1) else L
        h, d = (1.46, 1.46) if post else (WALL_H + rng.uniform(-.035, .045), WALL_T + rng.uniform(-.05, .05)); x, y = W(u + L / 2, rng.uniform(-.018, .018)); vis = in_view(np.array([x - L / 2, x, x + L / 2]), np.array([y, y, y]), T + 1).any()
        o = cast_block(f'Parapet_{i:02d}', (L - rng.uniform(.004, .022), d, h + .35), [M_par], col, (x, y, T + h / 2 - .175), PAR_A + rng.uniform(-.007, .007), .034 if vis else .12, rng.choice((3, 5, 7)), seed=i); o.rotation_euler[0] = rng.uniform(-.006, .006); o.rotation_euler[1] = rng.uniform(-.004, .004)
        if vis: dice(o, q)
        u += L; i += 1
    # ---- low inner walls that frame the bottom of the picture, like D1; dark because the sun is behind them
    for k, (x, y, sx, sy, sz, r, nb) in enumerate([(-3.62, -3.42, 2.2, .80, .84, -.30, 7), (-5.9, -2.6, 2.4, .85, .90, -.34, 5), (3.72, -1.95, .62, 1.35, .72, -.42, 6)]):
        o = cast_block(f'InnerWall_{k}', (sx, sy, sz + .3), [M_blk], col, (x, y, T + sz / 2 - .15), r, .034, nb, (.05, .24), (.006, .034), .09, .011, seed=400 + k); o.rotation_euler[0] = rng.uniform(-.02, .02); dice(o, q)
    # ---- heightfields
    c = q['floor_cell'] * .7; xs, ys = np.arange(-8.0, 8.5, c), np.arange(-8.2, 4.6, c); X, Y = np.meshgrid(xs, ys, indexing='ij'); fx, fy = X.ravel(), Y.ravel(); F = np.empty(fx.size); Sd = np.empty(fx.size); D = np.empty(fx.size)
    for a in range(0, fx.size, 200000): sl = slice(a, a + 200000); F[sl] = floor_h(fx[sl], fy[sl]); Sd[sl], D[sl] = sand_h(fx[sl], fy[sl])      # chunked: vectorised fbm over 1M points would peak past the RAM budget
    vis = in_view(fx, fy) & (local(fx, fy)[1] < .3); film = smooth(-.050, .004, Sd - F) * (1 - .8 * D * (Sd - F < .02))
    _field('Paving', M_floor, col, X, Y, F, vis & (Sd - F < .03), dict(film=film)); sand_ob = _field('Sand', M_sand, col, X, Y, Sd, vis & (Sd - F > -.012), {}); dice(sand_ob, q)
    top = _sampler(xs, ys, np.maximum(F, Sd).reshape(X.shape)); dep = _sampler(xs, ys, (Sd - F).reshape(X.shape))
    far = MB(); far.quad((-40, -40, T - 1.35), (40, -40, T - 1.35), (40, 3.4, T - 1.35), (-40, 3.4, T - 1.35)); far.quad((-40, -40, T - .06), (-7.9, -40, T - .06), (-7.9, 4.5, T - .06), (-40, 4.5, T - .06)); far.quad((5.5, -5, T - .10), (40, -5, T - .10), (40, -2, T - .10), (5.5, -2, T - .10)); far.build('Terrace_Apron', [M_sand], col)     # bounce card outside the frame
    mass = MB(); a = 13.0
    for (u0, v0), (u1, v1) in (((-40, .45), (40, .45)),): p0, p1 = W(u0, v0), W(u1, v1); mass.quad((*p0, T - 160), (*p1, T - 160), (*p1, T + .3), (*p0, T + .3))
    mass.build('Rampart_Face', [M_blk], col)
    # ---- scanned pieces, bedded into the sand
    keep = {}
    def rock(name, key, pat, loc, rz, s, sink, tilt=(0, 0), tint=(.270, .195, .128), lod=None, dst=.55):
        me = next(iter(assets.scan(key, pat, lod or q['near_lod']).values())); assets.center(me)
        if key not in keep: maps = assets.scan_maps(me); keep[key] = mineral(f'Terrace_{key}', maps, tint, coords='model', hue=.40, contrast=1.1, detail=('coast_sand_02', .55, .22), macro=(1.6, .22), ao=(.12, .8), dust=(dst, .45, .95, 4.0), nor=1.0, bump=.004)
        me.materials.clear(); me.materials.append(keep[key]); return assets.put(name, me, col, (loc[0], loc[1], T + float(top(np.array(loc[0]), np.array(loc[1]))) - sink), (tilt[0], tilt[1], rz), s)
    rock('Boulder_R', 'namaqualand_boulder_02', '', (2.55, -2.35), .5, .50, .10); rock('Boulder_L', 'namaqualand_boulder_04', '', (-4.35, -.55), 1.2, .40, .20); rock('Boulder_Front', 'namaqualand_boulder_02', '', (-1.95, -4.15), 2.6, .95, .34, (.06, -.05))
    cc = (.315, .262, .200)
    rock('Barrier_A', 'concrete_road_barrier_02', '', (.62, -3.75), 1.05, 1.0, .16, (.05, -.07), cc); rock('Barrier_B', 'concrete_road_barrier_02', '', (3.0, -3.75), -.30, 1.05, .30, (-.16, .10), cc)
    bs = list(assets.scan('namaqualand_boulders_01', '', q['near_lod']).values()); rr = np.random.default_rng(8)
    for k, (x, y, s) in enumerate([(3.35, -2.75, .8), (1.85, -1.75, .55), (-3.65, -1.05, .85), (-3.9, .35, .5), (1.4, -4.55, .7), (-.75, -3.55, .6), (3.9, .15, .9), (.35, 1.75, .45), (-3.2, 2.1, .7)]):
        me = bs[k % len(bs)]; assets.center(me)
        if 'bs' not in keep: keep['bs'] = [mineral(f'Terrace_Rubble_{j}', assets.scan_maps(m), (.255, .188, .125), coords='model', hue=.45, macro=(2.0, .2), ao=(.08, .8), dust=(.55, .4, .95, 5.0), nor=1.0) for j, m in enumerate(bs)]
        me.materials.clear(); me.materials.append(keep['bs'][k % len(bs)]); assets.put(f'Rubble_{k}', me, col, (x, y, T + float(top(np.array(x), np.array(y))) - .05 * s), (rr.uniform(-.4, .4), rr.uniform(-.3, .3), rr.uniform(0, 6.28)), s)
    # ---- stones: thousands, log-normal sizes, collected where wind and brooms leave them (wall foot, joints, sand edges, lee of obstacles)
    st = list(assets.scan('namaqualand_stones_01', '', q['pebble_lod']).values()) + list(assets.scan('namaqualand_rocks_01', '', 'LOD3').values()); sm = {}
    for me in st:
        assets.center(me, False); k = me['scan']; me.materials.clear()
        if k not in sm: pass
    # stones keep their photographed colour; but the scan is pink granite: bleach the hue out and let local dust carry the colour
    for key, lod in (('namaqualand_stones_01', q['pebble_lod']), ('namaqualand_rocks_01', 'LOD3')):
        with bpy.data.libraries.load(str(next((V2 / 'models' / key).glob('*.blend')))) as (src, dst): dst.materials = list(src.materials)
        for m in dst.materials:
            if m: weather_prop(m, sat=.08, tint=(.90, .74, .55), dark=.52, dust=.55)
        ms = [m for m in dst.materials if m]
        for me in st:
            if me['scan'] == key: me.materials.append(ms[0] if len(ms) == 1 else ms[0])
    r = np.random.default_rng(77); n = 60000; px, py = r.uniform(-7, 7, n), r.uniform(-7.5, 3.4, n); lu, lv = local(px, py); dw = -lv - WALL_T / 2; e = dep(px, py); w = .05 + 1.0 * np.exp(-np.maximum(dw, 0) / .28) + .75 * np.exp(-(e / .022) ** 2) + .22 * (e < -.01) * (_slabs(lu, lv)[0] < .05)
    for ox, oy, rad, hh, k in OBST[:5]: w += .9 * np.exp(-((np.hypot(px - ox, py - oy) - rad * 1.05) / (.35 * rad)) ** 2)
    clump = smooth(-.10, .45, fbm(np.stack([px, py, 0 * px], 1), .9, 3, 78)); w *= .25 + 1.5 * clump; ok = in_view(px, py) & (dw > .02) & (np.hypot(px + 1.75, py - .55) > .45); pick = r.random(n) * 1.9 < w * ok
    pick = np.flatnonzero(pick); big = pick[:q['pebbles']]; grit = pick[q['pebbles']:q['pebbles'] + 9 * q['pebbles']]; ns = len(st)
    s1 = np.clip(np.exp(r.normal(-1.25, .55, len(big))), .10, 1.15); s2 = np.clip(np.exp(r.normal(-2.35, .38, len(grit))), .05, .20)
    for nm, sel, sc in (('Stones', big, s1), ('Grit', grit, s2)):
        ix = r.integers(0, ns, len(sel)); ix = np.where(sc > .8, r.integers(5, ns, len(sel)), ix); z = T + top(px[sel], py[sel]) + sc * .018; scatter(nm, col, st, np.stack([px[sel], py[sel], z], 1), np.stack([r.uniform(-.5, .5, len(sel)), r.uniform(-.5, .5, len(sel)), r.uniform(0, 6.28, len(sel))], 1), sc, ix)
    relay(col, top); casters(col, M_blk); return dict(top=top)

def relay(col, top):
    """A dead perimeter relay by the pier: human-scale, half buried, slowly being sandblasted. Gives the eye millimetre detail beside a kilometre."""
    T = TERRACE_Z; M_cable = flat('Relay_Cable', (.028, .023, .019), .75); M_rag = mineral('Relay_Rag', 'hessian_380', (.20, .115, .062), .45, hue=.2, macro=(3.0, .35), bump=.002, nor=1.0)
    x, y = W(2.12, -WALL_T / 2 - .33); z = T + float(top(np.array(x), np.array(y)))
    M_iron = flat('Relay_RustIron', (.095, .072, .054), .78, metallic=.55)
    M_led = flat('Relay_StatusLED', (.08, .03, .01), .4, emit=(1.0, .42, .06), strength=7.5)
    for key, dx, dy, rz, s in (('utility_box_01', 0, 0, math.pi + PAR_A + .06, .88),):
        me = next(iter(assets.scan(key).values())); assets.weathered(me, sat=.12, tint=(.84, .68, .50), dark=.46, dust=.68); assets.put('Relay_Box', me, col, (x + dx, y + dy, z - .22), (.04, -.055, rz), s)
    # Armored sun-hood, concrete mounting plinth & weathered shroud so Relay_Box reads as an Arrakeen telemetry station, not a plain steel cabinet
    cast_block('Relay_Plinth', (.78, .66, .42), [concrete_mat('Relay_Plinth_Conc', 1.6, (.28, .24, .19), .7, .8)], col, (x, y, z - .10), PAR_A + .05, .03, 4, seed=812)
    worn_block('Relay_SunHood', (.68, .56, .08), [M_iron], col, (x - .04, y + .02, z + .88), PAR_A + .06, .025, (.005, .015), .03, .004, seed=813)
    pipes = assets.scan('modular_industrial_pipes_01', 'pipe0[1235]$'); [assets.weathered(m, sat=.35, tint=(.90, .72, .52), dark=.8, dust=.45) for m in pipes.values()]
    for m in pipes.values(): assets.center(m)
    P = {k[-6:]: m for k, m in pipes.items()}; mx, my = W(1.52, -WALL_T / 2 - .16)
    assets.put('Relay_Mast', P['pipe02'], col, (mx, my, z - .10), (.02, .035, .4), (.62, .62, 1.12)); assets.put('Relay_Mast_Upper', P['pipe01'], col, (mx + .075, my - .04, z + 2.06), (.02, .035, 1.0), (.42, .42, 1.05))
    sl = next(iter(assets.scan('portable_searchlight').values())); assets.weathered(sl, sat=.2, tint=(.85, .7, .52), dark=.6, dust=.4); assets.put('Relay_Sensor', sl, col, (mx + .11, my - .06, z + 3.02), (.15, 0, 2.5), 1.35)
    # Tiny pulsing warm-amber status beacon on the mast sensor
    led = worn_block('Relay_BeaconLED', (.028, .028, .032), [M_led], col, (mx + .14, my - .11, z + 3.16), PAR_A, .01, (.003, .005), 0.0, 0.0, seed=814)
    lsock = next(n for n in M_led.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    for fr in range(0, 250, 36):
        for df, val in ((0, 0.4), (3, 9.5), (10, 1.2), (16, 0.3)):
            lsock.default_value = val; lsock.keyframe_insert('default_value', frame=fr + df)
    lx, ly = W(2.85, -WALL_T / 2 - .10); assets.put('Relay_Pipe_Low', P['pipe02'], col, (lx, ly, z + .10), (0, math.pi / 2, PAR_A), (.45, .45, .95))
    cz = lambda a, b, h=.0: T + float(top(np.array(a), np.array(b))) + h
    cable('Relay_Cable_0', col, M_cable, [(mx + .02, my - .05, z + 1.75), (mx + .22, my - .16, z + 1.25), (x - .12, y - .10, z + .84)], .011); cable('Relay_Cable_1', col, M_cable, [(mx + .05, my - .05, z + 2.02), (mx + .34, my - .10, z + 1.42), (x + .06, y - .06, z + .83)], .008)
    run = [(x + .05, y - .20), (x - .35, y - .75), (x - .95, y - .85), (x - 1.35, y - 1.45), (x - 1.1, y - 2.2), (x - 1.7, y - 2.9)]; cable('Relay_Cable_Ground', col, M_cable, [(a, b, cz(a, b, .010 if k % 2 == 0 else -.012)) for k, (a, b) in enumerate(run)], .015)
    for k, (h, L, wd) in enumerate([(2.70, 1.15, .15), (2.52, .80, .10), (2.30, .55, .08)]): flutter_strip(f'Relay_Rag_{k}', col, M_rag, (mx + .08, my - .04, z + h), L, wd, .30, 11 + k, .55)

def casters(col, M):
    """Off-screen ruin to camera-left. At 12.5 deg every metre of wall throws 4.5 m of shadow: this is what cuts the deck into light and dark."""
    T = TERRACE_Z
    for k, (x, y, sx, sy, sz) in enumerate([(-15.5, -5.75, 1.6, 5.2, 3.75), (-15.0, -.55, 1.4, .8, 2.9), (-13.0, 2.35, 1.2, .75, 2.2), (-17.5, -11.5, 1.6, 4.0, 4.5)]): worn_block(f'Caster_{k}', (sx, sy, sz), [M], col, (x, y, T + sz / 2), .05 * k, .20, (.05, .15), .5, .06, seed=700 + k)
