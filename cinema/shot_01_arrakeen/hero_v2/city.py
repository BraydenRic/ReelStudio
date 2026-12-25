"""Arrakeen's city: V1's approved 4,114-block street plan and rise animation, re-populated with desert-brutalist architecture.

Layout is frozen (same districts, streets, landmarks); every slot of the old plan now draws from 1-3 new prototypes with the same footprint.
Prototypes are plain meshes: procedural massing with irregular recessed facades, sand-choked roofs and real scanned services joined in.
"""
import bpy, math, random
import numpy as np
from config import *
from kernel import mesh_obj, fbm, smooth, relief
from mats import G, S, mineral, flat, weather_prop
import assets

# ---------------------------------------------------------------------------------------------------------------- street plan
# (width, depth, height) of V1's ten prototypes. The shelf packer only ever sees these numbers, so blocks, alleys and the 4,114 count cannot drift.
V1_DIMS = ((24.0, 20.0, 13.0), (20.0, 18.0, 19.319986), (38.0, 14.0, 18.0), (32.0, 31.0, 15.409627), (30.0, 28.0, 27.0), (34.0, 26.0, 47.0), (35.0, 24.0, 43.0), (44.0, 20.0, 19.010656), (26.6, 25.0, 17.0), (56.0, 46.0, 38.556123))
CITY_COUNT = 4114
LANDMARKS = ((-.66, 600, 9, 1.35), (.46, 700, 6, 1.55), (-.62, 900, 9, 1.7), (.12, 990, 5, 1.7), (.66, 1180, 9, 1.9), (-.25, 1290, 5, 2.0), (.42, 1520, 6, 2.3), (-.60, 1640, 9, 2.3), (-.10, 1900, 5, 2.3), (.62, 2050, 6, 2.5))   # (fraction of canyon half width, y, slot, scale)

def canyon_half(y): return np.interp(y, [60, 300, 520, 760, 1150, 1700, 2400, 3000], [150, 125, 104, 185, 360, 600, 860, 1080])
def canyon_mid(y): return 42 * math.sin(y * .0021) + .02 * y
def basin_z(y): return max(0., (y - 900) * .028)
def avenue(y): return canyon_mid(y) + .10 * float(canyon_half(y)) * math.sin(y * .0031 + .6)       # one clear street leading the eye to the Citadel

def _v1_layout(seed, ymax=3000):
    """V1's shelf packer, untouched: any change to the order of random draws would reshuffle the whole approved city."""
    rng = random.Random(seed); dims = V1_DIMS; pts = []; keepout = []
    for fx, ly, i, s in LANDMARKS:
        lx = canyon_mid(ly) + fx * float(canyon_half(ly)); pts.append((lx, ly, basin_z(ly), i, rng.uniform(-.12, .12), s, s * 1.15, rng.uniform(0, .35), dims[i][2] * s * 1.15)); keepout.append((lx, ly, dims[i][0] * s / 2 + 2.5, dims[i][1] * s / 2 + 2.5))
    base = [14, 14, 10, 9, 7, .0, .0, 4, 11, .6]; y = 70.0
    while y < ymax:
        hw = float(canyon_half(y)); mid = canyon_mid(y); x = mid - hw; rowd = 0; ang = .10 * math.sin(y * .004)
        while x < mid + hw:
            w = base[:]
            if y > 380: w[5] = .9; w[6] = 1.1; w[9] = 2.2
            i = rng.choices(range(10), w)[0]; rot90 = rng.random() < .35; dw, dd, h = dims[i]; fw, fd = (dd, dw) if rot90 else (dw, dd)
            s = rng.uniform(.56, .82); sz = s * rng.uniform(1.10, 1.55)
            px, py = x + fw * s / 2 - 240, y - 3200; c, q = math.cos(math.radians(34)), math.sin(math.radians(34)); in_plinth = abs(px * c + py * q) < 590 and abs(-px * q + py * c) < 455
            bx = x + fw * s / 2; blocked = abs(bx - avenue(y)) < fw * s / 2 + 6 or any(abs(bx - kx) < kw + fw * s / 2 and abs(y - ky) < kd + fd * s / 2 for kx, ky, kw, kd in keepout)
            if rng.random() > .035 and not in_plinth and not blocked: pts.append((x + fw * s / 2, y + rng.uniform(-3, 3) + ang * (x - mid), basin_z(y), i, (math.pi / 2 if rot90 else 0) + rng.choice((0, math.pi)) + ang + rng.uniform(-.03, .03), s, sz, rng.random(), h * sz))
            x += fw * s + (rng.uniform(1.2, 3.5) if rng.random() > .10 else rng.uniform(7, 15)); rowd = max(rowd, min(fd * s, 30))
        y += rowd * .86 + (2.0 if rng.random() > .16 else 11)
    return np.array(pts)

def layout(P, seed=2026):
    """V1 row format: x, y, z, prototype, rotation, scale_xy, scale_z, seed, risen height."""
    pts = _v1_layout(seed)
    if seed == 2026 and len(pts) != CITY_COUNT: raise RuntimeError(f'street plan drifted: {len(pts)} blocks instead of {CITY_COUNT}')
    slots = {}
    for k, o in enumerate(P): slots.setdefault((int(o['slot']), bool(o['landmark'])), []).append(k)
    last = {}
    for n, row in enumerate(pts):
        key = (int(row[3]), n < len(LANDMARKS)); opts = slots.get(key) or slots[(key[0], False)]
        k = int(row[7] * 997) % len(opts)
        if len(opts) > 1 and last.get(key[0]) == k: k = (k + 1) % len(opts)                            # the same facade twice in a row is what gives instancing away
        last[key[0]] = k; row[3] = opts[k]
        if not key[1]: row[6] *= (.74 if key[0] in (5, 6) else 1.0) * float(np.interp(row[1], [1500, 2500], [1.0, .70]))     # minor towers stay below the landmarks; outer districts sit low, or 3 km of stepped roofs melts into a tree line
        row[8] = P[opts[k]]['h'] * row[6]
    return pts

def instancer(pts, proto_col, col, f0_prop='city_build_override', dur=20, spread=32):
    me = bpy.data.meshes.new('City_Points'); me.from_pydata(pts[:, :3].tolist(), [], [])
    def at(nm, ty, vals): a = me.attributes.new(nm, ty, 'POINT'); a.data.foreach_set('vector' if ty == 'FLOAT_VECTOR' else 'value', np.asarray(vals).ravel())
    at('proto', 'INT', pts[:, 3].astype(np.int32)); at('rot', 'FLOAT', pts[:, 4].astype(np.float32)); at('scl', 'FLOAT_VECTOR', np.stack([pts[:, 5], pts[:, 5], pts[:, 6]], 1).astype(np.float32)); at('seed', 'FLOAT', pts[:, 7].astype(np.float32)); at('hgt', 'FLOAT', pts[:, 8].astype(np.float32))
    d = (pts[:, 1] - pts[:, 1].min()) / np.ptp(pts[:, 1]); at('delay', 'FLOAT', np.clip(d * .82 + .18 * pts[:, 7], 0, 1).astype(np.float32))
    ob = bpy.data.objects.new('City_Instances', me); col.objects.link(ob)
    ng = bpy.data.node_groups.new('GN_City_Rise', 'GeometryNodeTree'); I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); sb = I.new_socket('Build Start', in_out='INPUT', socket_type='NodeSocketFloat'); sb.default_value = -1000; I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng); gi = g.n('NodeGroupInput'); go = g.n('NodeGroupOutput'); L = ng.links.new
    def named(nm, ty): x = g.n('GeometryNodeInputNamedAttribute', data_type=ty); x.inputs['Name'].default_value = nm; return x.outputs['Attribute']
    ci = g.n('GeometryNodeCollectionInfo', transform_space='ORIGINAL'); ci.inputs['Collection'].default_value = proto_col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    iop = g.n('GeometryNodeInstanceOnPoints'); L(gi.outputs['Geometry'], iop.inputs['Points']); L(ci.outputs[0], iop.inputs['Instance']); iop.inputs['Pick Instance'].default_value = True; L(named('proto', 'INT'), iop.inputs['Instance Index'])
    cx = g.n('ShaderNodeCombineXYZ'); L(named('rot', 'FLOAT'), cx.inputs[2]); e2r = g.n('FunctionNodeEulerToRotation'); L(cx.outputs[0], e2r.inputs[0]); L(e2r.outputs[0], iop.inputs['Rotation']); L(named('scl', 'FLOAT_VECTOR'), iop.inputs['Scale'])
    fr = g.n('GeometryNodeInputSceneTime').outputs['Frame']
    t = g.math('DIVIDE', g.math('SUBTRACT', g.math('SUBTRACT', fr, gi.outputs['Build Start']), g.math('MULTIPLY', named('delay', 'FLOAT'), spread)), dur, True)
    ease = g.math('POWER', g.math('SUBTRACT', 1.0, t), 3.0); dz = g.math('MULTIPLY', ease, g.math('MULTIPLY', g.math('ADD', named('hgt', 'FLOAT'), 12.0), -1.0))
    tz = g.n('ShaderNodeCombineXYZ'); g.set(tz.inputs[2], dz); tr = g.n('GeometryNodeTranslateInstances'); L(iop.outputs[0], tr.inputs['Instances']); L(tz.outputs[0], tr.inputs['Translation']); tr.inputs['Local Space'].default_value = False
    st = g.n('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='INSTANCE'); L(tr.outputs[0], st.inputs['Geometry']); st.inputs['Name'].default_value = 'b_seed'; L(named('seed', 'FLOAT'), st.inputs['Value']); L(st.outputs[0], go.inputs[0])
    md = ob.modifiers.new('CityRise', 'NODES'); md.node_group = ng; getattr(md.properties.inputs, sb.identifier).value = -1000.0
    fc = ob.driver_add(f'modifiers["CityRise"].properties.inputs.{sb.identifier}.value'); dr = fc.driver; dr.type = 'AVERAGE'; v = dr.variables.new(); v.type = 'SINGLE_PROP'; tg = v.targets[0]; tg.id_type = 'SCENE'; tg.id = bpy.context.scene; tg.data_path = f'["{f0_prop}"]'; tg.use_fallback_value = True; tg.fallback_value = -1000.0
    return ob

# ---------------------------------------------------------------------------------------------------------------- materials
WALL, CONC, VOID, ROOF, TRIM, CLOTH, METAL = range(7)
def _variety(g, c, rg, ctx):
    """Whole-building pigment from the instance seed: lime wash, ochre plaster, grey cast concrete, umber mud. Hue jitter alone still read as one paint tin."""
    x = g.n('ShaderNodeValToRGB'); r = x.color_ramp; r.interpolation = 'CONSTANT'; stops = [(0, (1.42, 1.40, 1.30)), (.14, (1.04, .89, .70)), (.32, (.80, .79, .77)), (.48, (1.12, 1.0, .82)), (.62, (.62, .50, .40)), (.76, (.94, .78, .60)), (.88, (1.22, 1.12, .96))]
    while len(r.elements) < len(stops): r.elements.new(.5)
    for e, (p, q) in zip(r.elements, stops): e.position = p; e.color = (*q, 1)
    g.set(x.inputs[0], g.math('FRACT', g.mul(ctx['seed'], 13.71))); c = g.mix(1.0, c, x.outputs[0], 'MULTIPLY')
    base = g.ramp(g.xyz(ctx['obj'])[2], 0.0, 5.0, .55, 0.0); c = g.mix(base, c, g.mix(1.0, c, (.62, .52, .42, 1), 'MULTIPLY'))    # splash-back and street grime darken the first storey
    return c, rg

def _lit_windows(m):
    """Dark reveals; a few per cent glow. The dice roll uses the instance seed so one prototype never lights the same window twice."""
    g = G(m.node_tree); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); uv = g.n('ShaderNodeUVMap', uv_map='UVm').outputs[0]; sd = g.attr('b_seed', 'INSTANCER')
    cell = g.n('ShaderNodeVectorMath', operation='FLOOR'); g.set(cell.inputs[0], g.vmap(uv, (1 / 3.1, 1 / 3.7, 1), g.vec(g.mul(sd, 71.3), g.mul(sd, 39.7), 0))); wn = g.n('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); g.set(wn.inputs['Vector'], cell.outputs[0]); v = wn.outputs['Value']
    g.set(b.inputs['Emission Strength'], g.mul(g.math('GREATER_THAN', v, .972), g.ramp(g.math('FRACT', g.mul(v, 311.0)), 0, 1, .08, .55))); b.inputs['Emission Color'].default_value = (1.0, .50, .20, 1); b.inputs['Roughness'].default_value = .45; return m

def _cloth():
    m = bpy.data.materials.new('City_Cloth'); g = G(m.node_tree); m.node_tree.nodes.clear(); L = m.node_tree.links.new; out = g.n('ShaderNodeOutputMaterial'); d = g.n('ShaderNodeBsdfDiffuse'); t = g.n('ShaderNodeBsdfTranslucent'); mx = g.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .35
    sd = g.attr('b_seed', 'INSTANCER'); obj = g.n('ShaderNodeTexCoord').outputs['Object']; x = g.n('ShaderNodeValToRGB'); r = x.color_ramp; r.interpolation = 'CONSTANT'; stops = [(0, (.44, .33, .21)), (.35, (.30, .15, .075)), (.5, (.50, .41, .29)), (.75, (.21, .175, .14)), (.9, (.36, .22, .11))]
    while len(r.elements) < len(stops): r.elements.new(.5)
    for e, (p, q) in zip(r.elements, stops): e.position = p; e.color = (*q, 1)
    g.set(x.inputs[0], g.math('FRACT', g.add(g.mul(sd, 23.1), g.math('FLOOR', g.mul(g.xyz(obj)[0], .13))))); c = g.mix(1.0, x.outputs[0], g.mix(g.noise(obj, .9, 5, .7), (.55, .5, .46, 1), (1.25, 1.2, 1.15, 1)), 'MULTIPLY')
    L(c, d.inputs[0]); L(c, t.inputs[0]); L(d.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface']); return m

def materials():
    dust = (.50, .345, .215); grime = (.62, .52, .43)                                                     # light crevice tint: path-traced occlusion already darkens gaps, doubling it turned shaded blocks to soot
    return [
        mineral('City_Plaster', 'plastered_wall_02', (.445, .342, .236), 9.0, hue=.5, contrast=1.5, seed=True, detail=('broken_wall', 7.0, .34), macro=(.075, .36), streak=.70, streak_freq=.42, ao=(4.0, .9), dust=(.55, .5, .9, .16), dust_col=dust, nor=1.0, bump=.10, stain=(.5, .10, (.62, .54, .46)), cavity_tint=grime, tweak=_variety),
        mineral('City_Concrete', 'concrete_wall_008', (.385, .322, .248), 8.0, hue=.35, contrast=1.8, seed=True, detail=('plastered_wall_02', 23.0, .3), macro=(.055, .38), streak=.85, streak_freq=.30, ao=(5.0, .9), dust=(.5, .5, .9, .14), dust_col=dust, nor=1.0, bump=.08, stain=(.6, .07, (.60, .54, .47)), cavity_tint=grime, tweak=_variety),
        _lit_windows(flat('City_Void', (.034, .026, .020))),
        mineral('City_Roof', 'coast_sand_02', (.630, .485, .335), 8.0, hue=.5, contrast=1.3, seed=True, macro=(.11, .32), ao=(3.0, .55), nor=.8, bump=.08, stain=(.45, .16, (.68, .61, .54)), cavity_tint=grime),
        mineral('City_Trim', 'broken_wall', (.460, .368, .268), 10.0, hue=.12, contrast=.65, seed=True, macro=(.16, .32), streak=.6, streak_freq=.6, ao=(2.5, .8), dust=(.7, .5, .9, .22), dust_col=dust, nor=.8, bump=.06, cavity_tint=grime),
        _cloth(), flat('City_Metal', (.085, .068, .052), .62, metallic=.4)]

# ---------------------------------------------------------------------------------------------------------------- massing grammar
class Block:
    """Accumulates one building. k = detail multiplier: landmark shells are enlarged 1.35-2.5x, so their storeys are authored smaller to stay human."""
    def __init__(s, seed, k=1.0): s.v, s.f, s.m, s.kit, s.rng, s.k, s.seed = [], [], [], [], random.Random(seed), k, seed
    def quad(s, a, b, c, d, mat=0): n = len(s.v); s.v += [a, b, c, d]; s.f.append((n, n + 1, n + 2, n + 3)); s.m.append(mat)

    def box(s, x, y, z, w, d, h, mat=TRIM, rot=0.0, taper=0.0):
        c, q = math.cos(rot), math.sin(rot); T = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
        lo = [(*T(a * w / 2, b * d / 2), z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; e = 1 - taper; hi = [(*T(a * w / 2 * e, b * d / 2 * e), z + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): j = (i + 1) % 4; s.quad(lo[i], lo[j], hi[j], hi[i], mat)
        s.quad(*hi, mat)

    def cyl(s, x, y, z, r, h, mat=METAL, n=14, axis='z'):
        th = np.linspace(0, 2 * np.pi, n, endpoint=False); P = (lambda a, t: (x + r * math.cos(a), y + r * math.sin(a), z + t)) if axis == 'z' else (lambda a, t: (x + t - h / 2, y + r * math.cos(a), z + r + r * math.sin(a)))
        for a, b in zip(th, np.roll(th, -1)): s.quad(P(a, 0), P(b, 0), P(b, h), P(a, h), mat)
        for t in ((0, h) if axis != 'z' else (h,)):
            for i in range(0, n - 2, 2): s.quad(P(th[0], t), P(th[i + 1], t), P(th[i + 2], t), P(th[(i + 3) % n], t), mat)

    def tarp(s, x, y, z, w, d, sag=.7, rot=0.0, poles=True, base=None):
        """Sun-rotted awning: four uneven corners, belly sag, scalloped hem."""
        r = s.rng; h = [r.uniform(-.45, .45) for _ in range(4)]; c, q = math.cos(rot), math.sin(rot); nu, nv = 9, 6; ph = r.uniform(0, 6)
        def P(i, j):
            u, v = i / nu, j / nv; e = 1 - .055 * math.sin(math.pi * v) * 2; a, b = (u - .5) * w * e, (v - .5) * d * (1 - .10 * math.sin(math.pi * u))
            zz = z + (h[0] * (1 - u) * (1 - v) + h[1] * u * (1 - v) + h[2] * u * v + h[3] * (1 - u) * v) - sag * 4 * u * (1 - u) * (.35 + .65 * 4 * v * (1 - v)) * .5 + .10 * math.sin(7 * u + ph) * math.sin(5 * v)
            return (x + a * c - b * q, y + a * q + b * c, zz)
        for i in range(nu):
            for j in range(nv): s.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), CLOTH)
        if poles:
            for i, j in ((0, 0), (nu, 0), (nu, nv), (0, nv)):
                p = P(i, j); b = base if base is not None else z - 2.4
                if p[2] > b + .3: s.box(p[0], p[1], b, .16, .16, p[2] - b, METAL)

    def stairs(s, x0, y0, x1, y1, w, z0, z1):
        """Solid masonry flight climbing from (x0,y0) to (x1,y1)."""
        L = math.hypot(x1 - x0, y1 - y0); n = max(4, int((z1 - z0) * s.k / .42)); rot = math.atan2(y1 - y0, x1 - x0)
        for i in range(n): t = (i + .5) / n; s.box(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 - .3, L / n + .02, w, (z1 - z0) * (i + 1) / n + .3, TRIM, rot)

    # ------------------------------------------------------------------------------------------ facades
    def facade(s, fh=3.7, bay=(2.4, 5.4), blank=.36, loggia=.16, niche=.14, slot=.06, pilaster=.14, gallery=0.0, cornice=.5, band=.3, hood=.25, win=(.8, 1.7), depth=.85, plinth=.4, sides=None, gates=()):
        """Irregular facade: each bay picks a role for its full height, then floors are knocked out at random. No two bays share a rhythm."""
        r, k = s.rng, s.k
        def f(L, H, side):
            R, U, Z = [], {0.0, L}, {0.0, H}
            def add(u0, u1, z0, z1, d, m=0):
                u0, u1, z0, z1 = max(0, u0), min(L, u1), max(0, z0), min(H, z1)
                if u1 - u0 > .15 / k and z1 - z0 > .15 / k: R.append((u0, u1, z0, z1, d, m)); U.update((u0, u1)); Z.update((z0, z1))
            quiet = sides is not None and side not in sides                                                  # party walls: nearly blank
            F = fh / k * r.uniform(.92, 1.08); top = H - (r.uniform(1.1, 1.9) / k); zf = [r.uniform(.3, 1.0) / k]
            while zf[-1] + F < top: zf.append(zf[-1] + F)
            floors = [(a, min(a + F, top)) for a in zf if top - a > F * .62]
            if r.random() < plinth: add(0, L, 0, r.uniform(.8, 1.6) / k, .28 / k, TRIM - 0)
            u = r.uniform(.5, 1.4) / k; bays = []
            while u < L - 1.6 / k: w = min(r.uniform(*bay) / k, L - .5 / k - u); bays.append((u, u + w)); u += w
            for a, b in bays:
                w = b - a; q = r.random() * (1 if not quiet else .52); c = (a + b) / 2
                if q < blank or w < 1.3 / k:
                    if r.random() < .3: add(a + .2 / k, b - .2 / k, r.uniform(.5, 2.0) / k, top - r.uniform(0, 2.0) / k, -.22 / k)      # shallow panel keeps blind walls from going flat
                    continue
                q = (q - blank) / (1 - blank)
                if q < loggia:                                                                               # deep shaded porch with its own piers
                    z0, z1 = r.choice(floors) if floors else (0, top); n = r.choice((1, 1, 2)); z1 = min(z1 + (n - 1) * F, top); add(a + .25 / k, b - .25 / k, z0 + .15 / k, z1 - .45 / k, -2.3 / k, CONC); add(a + .6 / k, b - .6 / k, z0 + .15 / k, z1 - 1.0 / k, -2.7 / k, VOID)
                    for t in range(1, max(1, int(w * k / 2.1))): x = a + w * t / max(1, int(w * k / 2.1)); add(x - .22 / k, x + .22 / k, z0 + .1 / k, z1 - .4 / k, -.05 / k, TRIM)
                    if r.random() < .6: add(a, b, z0, z0 + 1.0 / k, .12 / k, TRIM)
                elif q < loggia + niche:                                                                     # full-height recess with stacked openings
                    add(a + .3 / k, b - .3 / k, r.uniform(.2, 1.2) / k, top - r.uniform(.2, 1.4) / k, -r.uniform(.6, 1.3) / k, WALL if r.random() < .5 else CONC)
                    for z0, z1 in floors:
                        if r.random() < .75: ww = min(w * .5, r.uniform(*win) / k); add(c - ww / 2, c + ww / 2, z0 + 1.0 / k, z1 - .7 / k, -1.9 / k, VOID)
                elif q < loggia + niche + slot: sw = r.uniform(.5, 1.0) / k; add(c - sw / 2, c + sw / 2, r.uniform(1, 3) / k, top - r.uniform(.4, 2.5) / k, -1.6 / k, VOID)
                elif q < loggia + niche + slot + pilaster: pw = r.uniform(.7, 1.4) / k; add(c - pw / 2, c + pw / 2, 0, top - r.uniform(0, 1.8) / k, r.uniform(.45, .9) / k, TRIM)
                else:
                    ws = r.uniform(*win) / k; pair = w > 3.4 / k and r.random() < .55; xs = (a + w * .28, a + w * .72) if pair else (c + r.uniform(-.12, .12) * w,); hh = r.uniform(1.0, 2.1) / k; sill = r.uniform(.7, 1.2) / k
                    for z0, z1 in floors:
                        if r.random() < .30: continue
                        for x in xs:
                            if r.random() < .12: continue
                            add(x - ws / 2, x + ws / 2, z0 + sill, min(z0 + sill + hh, z1 - .35 / k), -depth / k, VOID)
                            if r.random() < hood: add(x - ws / 2 - .25 / k, x + ws / 2 + .25 / k, min(z0 + sill + hh, z1 - .35 / k), min(z0 + sill + hh, z1 - .35 / k) + .28 / k, .55 / k, TRIM)
            for z0, _ in floors[1:]:
                if r.random() < band: add(0, L, z0 - .18 / k, z0 + .20 / k, .20 / k, TRIM)
            if gallery and (not quiet) and H > 5 / k and r.random() < gallery:                              # D1's signature: a dark arcade slung under a heavy roof slab
                e = r.uniform(.05, .14) * L; gz1 = H - r.uniform(1.3, 1.9) / k; gz0 = gz1 - r.uniform(1.7, 2.6) / k; add(e, L - e, gz0, gz1, -2.2 / k, VOID); n = max(2, int((L - 2 * e) * k / r.uniform(1.9, 3.0)))
                for t in range(1, n): x = e + (L - 2 * e) * t / n; add(x - .25 / k, x + .25 / k, gz0, gz1, -.18 / k, TRIM)
            if r.random() < cornice: z0 = H - r.uniform(.9, 1.4) / k; add(0, L, z0, H, .32 / k, TRIM); add(.3 / k, L - .3 / k, z0 - .35 / k, z0, -.40 / k, CONC)
            for _ in range(int(L * H * k * k / 170)):                                                     # patched holes and fallen render
                x, z = r.uniform(.04, .9) * L, r.uniform(.05, .9) * H; add(x, x + r.uniform(.5, 1.8) / k, z, z + r.uniform(.4, 1.5) / k, -r.uniform(.12, .35) / k, r.choice((WALL, CONC, CONC)))
            if side == 0:
                for u, gw, gh in gates:                                                                   # tall processional gate: splayed frame, then real depth
                    c = L * u; add(c - gw * .72, c + gw * .72, 0, gh + 1.8 / k, .5 / k, TRIM); add(c - gw / 2 - .5 / k, c + gw / 2 + .5 / k, 0, gh, -1.6 / k, CONC); add(c - gw / 2, c + gw / 2, 0, gh - .6 / k, -7.0, VOID)
            def cuts(Q, lim):                                                                              # merge near-duplicate cuts, then split long spans so wear has vertices to bite
                o = [];
                for q in sorted(Q):
                    if o and q - o[-1] < .10 / k:
                        if q >= max(Q) - 1e-6: o[-1] = q
                        continue
                    o.append(q)
                res = [o[0]]
                for q in o[1:]: n = max(1, int((q - res[-1]) / lim)); p = res[-1]; res += [p + (q - p) * i / n for i in range(1, n + 1)]
                return res
            uc, zc = cuts(U, 5.0 / k), cuts(Z, 7.0 / k); cu, cz = [(a + b) / 2 for a, b in zip(uc, uc[1:])], [(a + b) / 2 for a, b in zip(zc, zc[1:])]
            D = np.zeros((len(cu), len(cz))); M = np.zeros_like(D, dtype=int); cu, cz = np.array(cu), np.array(cz)
            for u0, u1, z0, z1, d, m in R: ix = np.ix_((cu > u0) & (cu < u1), (cz > z0) & (cz < z1)); D[ix] = d; M[ix] = m
            return uc, zc, D, M
        return f

    # ------------------------------------------------------------------------------------------ battered mass with a worn parapet and a sand-choked roof
    def mass(s, x, y, w, d, z0, z1, batter=.03, wall=WALL, fac=None, par=(1.0, .55), roof=ROOF, worn=1.0, sand=1.0):
        r, k = s.rng, s.k; fac = fac or s.facade(); H = z1 - z0; bt = batter if isinstance(batter, (tuple, list)) else (batter,) * 4; ph, pt = par[0] / k * r.uniform(.7, 1.2), par[1] / k; n0, f0 = len(s.v), len(s.m)
        X = lambda t: (-w / 2 + bt[0] * H * t, w / 2 - bt[1] * H * t); Y = lambda t: (-d / 2 + bt[2] * H * t, d / 2 - bt[3] * H * t); (xa, xb), (ya, yb) = X(1), Y(1)
        if xb - xa < 3 * pt or yb - ya < 3 * pt: raise ValueError(f'batter collapses mass {w}x{d}x{H}')
        for q, L in enumerate((w, d, w, d)):
            uc, zc, D, M = fac(L, H, q)
            def P(u, z, o, L=L, q=q):
                t = z / H; (a, b), (c, e) = X(t), Y(t); f = u / L
                p = (a + (b - a) * f, c - o) if q == 0 else (b + o, c + (e - c) * f) if q == 1 else (b - (b - a) * f, e + o) if q == 2 else (a - o, e - (e - c) * f)
                return (x + p[0], y + p[1], z0 + z)
            relief(s, P, uc, zc, D, M)
            I = lambda u, z, q=q, L=L: (lambda p: (min(max(p[0], x + xa + pt), x + xb - pt), min(max(p[1], y + ya + pt), y + yb - pt), z))(P(u, H, 0))
            for a, b in zip(uc, uc[1:]): s.quad(P(a, H, 0), P(b, H, 0), I(b, z1), I(a, z1), TRIM); s.quad(I(a, z1), I(b, z1), I(b, z1 - ph), I(a, z1 - ph), WALL)
        V = np.array(s.v[n0:]); W = V * k + s.seed * 13.1                                                 # wear is a function of position only, so shared corners stay welded
        rim = np.abs(V[:, 2] - z1) < .02; chip = smooth(.10, .55, fbm(W * np.array([1, 1, 0]), .22, 3, s.seed)) * .75 * worn + .10 * worn * (.5 + .5 * fbm(W, .5, 2, s.seed + 4)); V[:, 2] -= np.where(rim, np.minimum(chip / k, ph * .85), 0)
        up = smooth(0, .15, (V[:, 2] - z0) / H); V[:, 0] += (.16 * fbm(W, .31, 3, s.seed + 1) + .22 * fbm(W, .07, 2, s.seed + 2)) / k * up * worn; V[:, 1] += (.16 * fbm(W + 91, .31, 3, s.seed + 1) + .22 * fbm(W + 47, .07, 2, s.seed + 2)) / k * up * worn
        s.v[n0:] = [tuple(p) for p in V]
        if wall != WALL: s.m[f0:] = [wall if m == WALL else m for m in s.m[f0:]]
        zr = z1 - ph; nx, ny = max(2, int((xb - xa) * k / 2.4)), max(2, int((yb - ya) * k / 2.4)); gx, gy = np.meshgrid(np.linspace(x + xa + pt * .8, x + xb - pt * .8, nx + 1), np.linspace(y + ya + pt * .8, y + yb - pt * .8, ny + 1), indexing='ij')
        edge = np.minimum.reduce([gx - gx.min(), gx.max() - gx, gy - gy.min(), gy.max() - gy]).ravel(); Q = np.stack([gx.ravel(), gy.ravel(), 0 * gx.ravel()], 1) * k + s.seed * 3.3
        gz = zr + (sand * ph * (.55 * np.exp(-edge * k / 1.6) * smooth(-.2, .5, fbm(Q, .12, 3, 5)) + .28 * smooth(-.1, .5, fbm(Q, .2, 3, 6)))); GV = np.stack([gx.ravel(), gy.ravel(), gz], 1); b0 = len(s.v); s.v += [tuple(p) for p in GV]
        for i in range(nx):
            for j in range(ny): a = b0 + i * (ny + 1) + j; s.f.append((a, a + ny + 1, a + ny + 2, a + 1)); s.m.append(roof)
        return dict(x0=x + xa + pt, x1=x + xb - pt, y0=y + ya + pt, y1=y + yb - pt, z=zr, top=z1)

    # ------------------------------------------------------------------------------------------ what people leave on roofs
    def windcatcher(s, x, y, z, h=5.2, w=2.3):
        k = s.k; h, w = h / k, w / k; s.box(x, y, z, w, w, h * .55, WALL, 0, .06); s.box(x, y, z + h * .55, w * .62, w * .62, h * .33, VOID)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, -1), (0, 1), (-1, 0), (1, 0)): s.box(x + a * w * .42, y + b * w * .42, z + h * .55, w * .14, w * .14, h * .33, TRIM)
        s.box(x, y, z + h * .88, w * 1.12, w * 1.12, h * .10, TRIM)
    def mast(s, x, y, z, h):
        k = s.k; s.box(x, y, z, .20 / k, .20 / k, h / k, METAL); r = s.rng
        for t in (.62, .78, .92): L = r.uniform(1.0, 2.4) / k; s.box(x, y, z + h / k * t, L, .12 / k, .12 / k, METAL, r.uniform(0, 3))
    def hut(s, x, y, z, w, d, h): s.mass(x, y, w / s.k, d / s.k, z - .3 / s.k, z + h / s.k, .02, s.rng.choice((WALL, CONC, TRIM)), s.facade(bay=(1.6, 3.0), blank=.45, loggia=.1, niche=.05, cornice=.4, gallery=0, hood=.1), (.45, .3))
    def scan(s, key, x, y, z, rot=0.0, scale=1.0): s.kit.append((key, (x, y, z), rot, scale / s.k))
    def roofscape(s, R, density=1.0, huts=1, tarps=.35, avoid=()):
        r, k = s.rng, s.k; x0, x1, y0, y1, z = R['x0'], R['x1'], R['y0'], R['y1'], R['z']; area = (x1 - x0) * (y1 - y0) * k * k; used = list(avoid)
        def spot(w, d, m=.35):
            w, d = w / k, d / k
            for _ in range(24):
                if x1 - x0 < w + .4 / k or y1 - y0 < d + .4 / k: return None
                a, b = r.uniform(x0 + w / 2 + .1 / k, x1 - w / 2 - .1 / k), r.uniform(y0 + d / 2 + .1 / k, y1 - d / 2 - .1 / k)
                if all(abs(a - u) > (w + p) / 2 + m / k or abs(b - v) > (d + q) / 2 + m / k for u, v, p, q in used): used.append((a, b, w, d)); return a, b
            return None
        for _ in range(huts):
            w, d, h = r.uniform(2.6, 4.8), r.uniform(2.4, 4.2), r.uniform(2.1, 3.2); p = spot(w, d)
            if p: s.hut(*p, z, w, d, h)
        for _ in range(int(area / 95 * density + r.random())):                                            # raised slabs and sunken trays: D1's roofs are layered, never one plane
            w, d, h = r.uniform(3, 7.5), r.uniform(2.5, 5.5), r.uniform(.35, 1.1); p = spot(w, d)
            if p: s.box(*p, z - .2, w / k, d / k, h / k + .2, r.choice((ROOF, TRIM, CONC, ROOF)), r.choice((0, 0, .04)))
        for _ in range(int(area / 130 * density + r.random())):                                          # low party walls
            L = r.uniform(3, 9); v = r.random() < .5; w, d = (L, .35) if v else (.35, L); p = spot(w, d, .2)
            if p: s.box(*p, z - .2, w / k, d / k, r.uniform(.6, 1.3) / k + .2, WALL)
        for _ in range(int(area / 210 * density + r.random() * .9)):
            q = r.random(); p = spot(2.6, 2.6)
            if not p: continue
            if q < .30: s.windcatcher(*p, z, r.uniform(3.6, 6.0), r.uniform(1.7, 2.6))
            elif q < .55: s.cyl(*p, z + .35 / k, r.uniform(.75, 1.2) / k, r.uniform(1.4, 2.4) / k, r.choice((METAL, TRIM))); s.box(*p, z, 1.5 / k, 1.5 / k, .4 / k, CONC)
            elif q < .75: s.mast(*p, z, r.uniform(5, 10))
            else: s.cyl(p[0], p[1], z + .3 / k, .7 / k, 2.6 / k, METAL, axis='x')
        for _ in range(int(area / 70 * density + r.random())):
            key, sc = r.choice((('ac', 2.0), ('ac', 1.8), ('ac2', 2.0), ('fan', 3.0), ('fan2', 3.4), ('duct3', 3.0), ('duct3', 2.6), ('barrel', 1.7), ('box1', 1.5), ('box2', 1.5), ('pipe', 1.8), ('pipe2', 1.8), ('barrel', 1.6))); p = spot(2.0, 2.0, .1)
            if p:
                s.scan(key, *p, z, r.choice((0, 1.5708, 3.1416, -1.5708)) + r.uniform(-.1, .1), sc)
                if key in ('ac', 'ac2') and r.random() < .5: s.scan(key, p[0] + 1.7 / k, p[1], z, r.uniform(-.1, .1), sc)
        if r.random() < tarps * density:
            w, d = r.uniform(4, 7.5), r.uniform(3, 5); p = spot(w, d, 0)
            if p: s.tarp(*p, z + r.uniform(2.1, 2.7) / k, w / k, d / k, r.uniform(.4, .9) / k, r.uniform(-.15, .15), base=z)
        for _ in range(int(area / 16 * density)): a, b, h = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.25, .7); s.box(a, b, z - .1, r.uniform(.35, 1.1) / k, r.uniform(.35, 1.0) / k, h / k, r.choice((TRIM, CONC, METAL, WALL, ROOF)), r.uniform(0, 3), .1)   # crates, rubble, parcels: sub-metre tooth
    def wall_kit(s, x0, y0, x1, y1, z0, z1, n):
        """AC units and risers bolted to a wall line; outward normal is to the right of travel."""
        r = s.rng; a = math.atan2(y1 - y0, x1 - x0); ox, oy = math.sin(a), -math.cos(a)
        for _ in range(n):
            t = r.uniform(.08, .92); z = r.uniform(z0, z1); q = r.choice(('ac', 'ac2', 'ac', 'pipeL', 'win', 'shut')); off = .40 if q.startswith('ac') else .16
            s.scan(q, x0 + (x1 - x0) * t + ox * off / s.k, y0 + (y1 - y0) * t + oy * off / s.k, z, a, dict(ac=1.6, ac2=1.6, pipeL=2.4, win=1.25, shut=.85)[q])

# ---------------------------------------------------------------------------------------------------------------- scanned kit
KIT = {'ac': ('exterior_aircon_unit', '^exterior_aircon_unit$', .14), 'ac2': ('exterior_aircon_unit', 'rusted', .14), 'fan': ('modular_airduct_circular_01', 'circular_fan', .35), 'fan2': ('modular_airduct_circular_01', 'rectangular_vent_fan', .35),
       'duct3': ('modular_airduct_circular_01', 'smooth_triple', 1), 'barrel': ('Barrel_01', '', .35), 'box1': ('utility_box_01', '', .22), 'box2': ('utility_box_02', '', .22), 'pipe': ('modular_industrial_pipes_01', 'pipe03', .6), 'pipe2': ('modular_industrial_pipes_01', 'pipe05', .6),
       'pipeL': ('modular_industrial_pipes_01', 'pipe02', .6), 'win': ('modular_urban_apartments_facade', '^window_centered_large_03$', .7), 'shut': ('modular_factory_facade', '^door_garage_centered_01$', 1), 'glaz': ('modular_factory_facade', '^window_tall_large_03$', .5), 'arch': ('modular_factory_facade', '^window_centered_large_04$', 1),
       'pier': ('modular_factory_facade', '^wall_window_tall_large_09$', .5), 'aptw': ('modular_urban_apartments_facade', '^wall_window_centered_double_03$', .6), 'fort': ('modular_fort_01', 'wall_walkway_straight_02', 1), 'fortend': ('modular_fort_01', 'wall_walkway_end_01', 1)}
_kit = {}
def _kit_mesh(name, M, full=False):
    if name in _kit and _kit[name].name in bpy.data.meshes: return _kit[name]
    key, pat, ratio = KIT[name]; ratio = 1 if full else ratio; src = next(iter(assets.scan(key, pat).values())); assets.center(src); me = src.copy(); me.name = f'Kit_{name}'
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    if me.uv_layers: me.uv_layers[0].name = 'UVMap'
    for i, m in enumerate(me.materials):                                                                # one regraded copy per scanned atlas; glass joins the dark reveals, brick and pink render become our plaster
        n = m.name.split('.')[0]; tag = 'City_Kit_' + n
        if 'glass' in n: me.materials[i] = M[VOID]; continue
        if tag not in bpy.data.materials:
            c = m.copy(); c.name = tag; masonry = any(q in n for q in ('brick', 'plaster', 'trim', 'fort')); b = next(x for x in c.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
            weather_prop(c, sat=.10 if masonry else .22, tint=(.86, .66, .46) if masonry else (.86, .72, .56), dark=.62 if 'brick' in n or 'plaster' in n else .8, dust=.45)
            for x in c.node_tree.nodes:                                                                  # layers were renamed to one shared 'UVMap'; a stale name samples nothing and renders black
                if x.type in ('UVMAP', 'NORMAL_MAP'): x.uv_map = 'UVMap'
            if b.inputs['Metallic'].is_linked: c.node_tree.links.remove(b.inputs['Metallic'].links[0])
            b.inputs['Metallic'].default_value = .15
        me.materials[i] = bpy.data.materials[tag]
    if ratio < 1:
        o = bpy.data.objects.new('dec', me); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = ratio; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); me = new; me.name = f'Kit_{name}'
    _kit[name] = me; return me

def _finish(b, name, slot, M, col, dims, landmark=False, full=False):
    """Mesh -> fit to the slot's footprint -> join scanned kit. Footprint fit is what lets the frozen street plan keep its alleys."""
    V = np.array(b.v, float); W, D = dims[0], dims[1]; lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; f = np.array([W / (hi[0] - lo[0]), D / (hi[1] - lo[1]), 1.0]); c[2] = 0; V = (V - c) * f
    o = mesh_obj(name, V, np.array(b.f), M, col, np.array(b.m), False)
    if len(o.data.polygons) != len(b.f): raise RuntimeError(f'{name}: degenerate faces shifted the material map')
    uv = o.data.uv_layers.new(name='UVMap'); parts = []
    for key, loc, rot, sc in b.kit:
        p = bpy.data.objects.new('k', _kit_mesh(key, M, full).copy()); col.objects.link(p); p.location = [(loc[i] - c[i]) * f[i] for i in range(3)]; p.rotation_euler = (0, 0, rot); p.scale = (sc,) * 3; parts.append(p)
    if parts:
        bpy.context.view_layer.update()
        with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o] + parts, selected_editable_objects=[o] + parts): bpy.ops.object.join()
    o.data.uv_layers['UVMap'].active_render = True; o.data.uv_layers.active = o.data.uv_layers['UVMap']       # scanned atlases read the render UV; our stone names UVm explicitly
    o['slot'], o['landmark'], o['w'], o['d'], o['h'], o['polys'] = slot, landmark, W, D, float(V[:, 2].max()), len(o.data.polygons); return o

# ---------------------------------------------------------------------------------------------------------------- the buildings
B0 = -6.0                                                                                               # every mass starts below grade: the basin is not flat
def court_house(b, W, D):
    f = b.facade; r = b.rng; R = []
    for x, y, w, d, h, wl in ((-W / 2 + 3.6, 0, 7.2, D, 9.2, WALL), (W / 2 - 3.1, .5, 6.2, D - 1, 7.0, WALL), (.6, D / 2 - 3.2, W - 12, 6.4, 11.4, CONC), (.6, -D / 2 + 2.4, W - 12.4, 4.8, 5.8, WALL)): R.append(b.mass(x, y, w, d, B0, h, .025, wl, f(gallery=.35)))
    b.mass(.6, .2, W - 12, D - 10, B0, .8, 0, WALL, f(blank=1), (.3, .3)); b.tarp(-.6, 1.2, 5.6, 6, 5, 1.0, .06, poles=False); b.stairs(-3.4, -3.6, 3.6, -3.6, 1.3, .6, 6.6)
    for q, n in zip(R, (1, 1, 1, 0)): b.roofscape(q, 1.0, n)
    b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 4.5, 3); b.wall_kit(-W / 2, D / 2, -W / 2, -D / 2, 2, 7, 3); b.wall_kit(W / 2, -D / 2, W / 2, D / 2, 2, 5, 2)
def cube_stack(b, W, D):
    f = b.facade
    for i, (x, y, w, d, h, wl) in enumerate(((-6.4, -3.8, 11, 12.2, 7.2, WALL), (5.6, -4.6, 12.6, 10.6, 5.2, CONC), (-5.2, 5.6, 13, 8.6, 10.2, WALL), (6.6, 5.2, 10.6, 9.4, 8.0, WALL), (.6, 1.6, 7.4, 6.8, 13.0, CONC), (-8.6, 3.4, 5, 5.6, 12.2, WALL))): b.roofscape(b.mass(x, y, w, d, B0, h, .03, wl, f(blank=.42, gallery=.2, loggia=.2)), 1.0, int(i in (0, 1, 3)))
    b.stairs(9.0, -9.4, 1.0, -9.4, 1.1, 0, 5.0); b.wall_kit(-W / 2 + .5, -D / 2, 0, -D / 2, 2, 5, 2); b.wall_kit(W / 2 - .5, -9, W / 2 - .5, 9, 2, 4, 3)
def loggia_block(b, W, D):
    f = b.facade; R = b.mass(0, 0, W, D, B0, 7.6, .03, WALL, f(loggia=.3, gallery=.7)); T = b.mass(-2.0, 1.6, 15.5, 12.6, 7.0, 12.4, .02, CONC, f(gallery=1.0, loggia=.25, cornice=1)); b.roofscape(R, .9, 0, .5, [(-2.0, 1.6, 15.5, 12.6)]); b.roofscape(T, 1.1, 1)
    b.stairs(11.0, -8.6, 11.0, .5, 1.3, 0, 7.4); b.tarp(9.0, 5.0, 10.0, 4.6, 6.4, .6, base=7.0); b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 5, 4); b.box(W / 2 - 2, -D / 2 + 1.6, 7, 3.6, .4, 1.3, WALL)
def tower_house(b, W, D):
    f = b.facade; T = b.mass(-1.8, 1.0, 13.6, 13.4, B0, 15.6, .045, WALL, f(gallery=1.0, niche=.25, slot=.12)); A = b.mass(6.8, -2.4, 6.6, 12.4, B0, 8.6, .02, CONC, f(blank=.5)); C = b.mass(-3.0, -7.2, 13.6, 3.8, B0, 4.4, .02, WALL, f(loggia=.4)); H = b.mass(-4.0, 3.4, 5.4, 5.6, 14.5, 18.4, .02, CONC, f(blank=.6, gallery=.6))
    b.roofscape(T, 1.1, 0, .4, [(-4.0, 3.4, 5.4, 5.6)]); b.roofscape(A, 1, 1); b.roofscape(C, 1, 0); b.roofscape(H, .8, 0, 0); b.mast(-5, 4.4, 17.4, 7); b.wall_kit(W / 2 + .1, -8, W / 2 + .1, 4, 2, 7, 3); b.wall_kit(-W / 2 + 1.4, 7, -W / 2 + 1.4, -5, 3, 12, 3)
def slot_tower(b, W, D):
    f = b.facade; L = b.mass(-5.4, .8, 8.6, 15.6, B0, 16.8, (.05, 0, .04, .04), WALL, f(pilaster=.35, niche=.25, gallery=.5)); R = b.mass(5.2, 1.4, 8.8, 14.4, B0, 14.4, (0, .05, .04, .04), CONC, f(blank=.5, slot=.15)); b.mass(0, 1.6, 3.2, 11, B0, 12.2, 0, WALL, f(blank=.1, niche=.4)); F = b.mass(0, -7.2, W, 3.6, B0, 5.2, .02, WALL, f(loggia=.45, blank=.25))
    b.roofscape(L, 1.1, 1); b.roofscape(R, 1.1, 1); b.roofscape(F, 1, 0, .8); b.windcatcher(-6.6, 5.8, 15.9, 5.0); b.wall_kit(9.6, -5, 9.6, 8, 3, 11, 3)
def setback(b, W, D):
    f = b.facade; A = b.mass(0, 0, W, D, B0, 6.6, .035, WALL, f(loggia=.25, gallery=.4)); C = b.mass(-1.6, 1.4, 14.6, 12.6, 6.0, 11.8, .03, WALL, f(gallery=.6)); E = b.mass(-3.4, 2.6, 8.8, 8.0, 11.2, 16.8, .03, CONC, f(gallery=.8, cornice=1))
    b.roofscape(A, .9, 0, .8, [(-1.6, 1.4, 14.6, 12.6)]); b.roofscape(C, 1, 0, .5, [(-3.4, 2.6, 8.8, 8.0)]); b.roofscape(E, 1.1, 1, 0); b.stairs(8.4, -7.6, 8.4, 3.0, 1.2, 0, 6.2); b.stairs(5.9, -2.0, 5.9, 5.4, 1.1, 5.6, 11.4); b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 4, 3)
def row_houses(b, W, D):
    f = b.facade; r = b.rng; x = -W / 2; n = 0
    while x < W / 2 - 3:
        w = min(r.uniform(5.0, 8.2), W / 2 - x); w = W / 2 - x if W / 2 - x - w < 3.6 else w; d = D - r.uniform(0, 3.4); h = r.choice((5.4, 6.8, 8.2, 9.6, 11.4, 13.0)) + r.uniform(-.4, .4); y = r.choice((-1, 1)) * (D - d) / 2 * r.random()
        R = b.mass(x + w / 2, y, w + .1, d, B0, h, .012, r.choice((WALL, WALL, CONC)), f(gallery=.25, loggia=.22, hood=.35, sides=(0, 2))); b.roofscape(R, 1.05, int(r.random() < .7), .4); b.wall_kit(x, y - d / 2, x + w, y - d / 2, 2, h - 2.5, 2); x += w; n += 1
def workshop(b, W, D):
    f = b.facade; R = b.mass(-2.6, 0, W - 5.2, D, B0, 9.0, .015, CONC, f(pilaster=.6, blank=.25, bay=(3, 4.6), cornice=1, niche=.3)); T = b.mass(W / 2 - 3.2, .4, 6.4, D - 2.4, B0, 16.6, .03, WALL, f(gallery=.9, slot=.2))
    for i in range(4):                                                                                  # north-light monitors: long glazed roof ridges
        x = -15.6 + i * 7.4; b.mass(x, .2, 4.0, D - 4.4, 8.2, 11.6, .05, CONC, f(blank=.85, cornice=1), (.3, .3))
        for y in (-3.2, 0, 3.2): b.scan('arch', x + 2.02, y, 9.4, 1.5708, 1.4)
    for i in range(6): b.scan('pier' if i % 2 else 'glaz', -W / 2 + 3.2 + i * 5.0, -D / 2 - .05, .4, 0, 1.45)
    b.roofscape(T, 1.1, 1); b.roofscape(R, .55, 0, 0, [(-15.6 + i * 7.4, .2, 4.4, D - 4) for i in range(4)]); b.stairs(-W / 2 + 1, D / 2 - .5, -W / 2 + 10, D / 2 - .5, 1.0, 0, 8.4); b.mast(W / 2 - 4, 3, 16, 8)
def caravanserai(b, W, D):
    f = b.facade; inner = dict(loggia=.55, blank=.12, bay=(3, 4.4)); A = [b.mass(0, D / 2 - 4, W, 8, B0, 11.8, .025, WALL, f(gallery=.6, **inner)), b.mass(0, -D / 2 + 3.6, W, 7.2, B0, 8.6, .025, WALL, f(gallery=.6, **inner)), b.mass(-W / 2 + 4, 0, 8, D - 14, B0, 9.4, .02, CONC, f(**inner)), b.mass(W / 2 - 3.6, 0, 7.2, D - 14, B0, 7.8, .02, WALL, f(**inner))]
    b.mass(.3, 0, W - 14, D - 14, B0, .5, 0, WALL, f(blank=1), (.2, .2)); G0 = b.mass(3, -D / 2 + 3.4, 7.4, 7.4, B0, 14.0, .05, CONC, f(niche=.5, gallery=.8))
    for q in A: b.roofscape(q, 1.05, 1, .35)
    b.roofscape(G0, 1, 0, 0); b.tarp(-4, 3, 7.5, 6, 4.0, 1.0, .1, base=.4); b.tarp(4.6, -2, 5.5, 5, 3.8, .8, -.1, base=.4); b.stairs(-6, 5.6, 6, 5.6, 1.5, .4, 8.8); b.cyl(1, 0, .4, 1.6, .9, TRIM); b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 5, 4); b.wall_kit(W / 2, -D / 2, W / 2, D / 2, 2, 5, 4)
def insula(b, W, D):
    f = b.facade; r = b.rng; xs = np.cumsum([0, 10.2, 11.4, 10.4]) - W / 2; ys = np.cumsum([0, 9.6, 11.0, 10.4]) - D / 2
    for i in range(3):
        for j in range(3):
            if (i, j) == (1, 1): b.mass((xs[1] + xs[2]) / 2, (ys[1] + ys[2]) / 2, 11, 10.6, B0, 1.2, 0, WALL, f(blank=1), (.2, .2)); b.tarp((xs[1] + xs[2]) / 2 + 1, (ys[1] + ys[2]) / 2 - 1, 8, 6, 5.4, 1.1, .1, poles=False); continue
            h = r.choice((6.2, 7.4, 8.8, 10.2, 11.6)); w, d = xs[i + 1] - xs[i] - r.choice((0, 0, .9)), ys[j + 1] - ys[j] - r.choice((0, 0, 1.1)); R = b.mass((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, w, d, B0, h, .015, r.choice((WALL, WALL, CONC)), f(gallery=.25)); b.roofscape(R, 1.05, int(r.random() < .75), .3)
    b.mass(xs[2] + 3.4, ys[2] + 3.4, 5.6, 5.4, 6, 15.0, .035, CONC, f(slot=.3, gallery=.8)); b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 5, 4); b.wall_kit(-W / 2, D / 2, -W / 2, -D / 2, 2, 5, 4)
def terraces(b, W, D):
    f = b.facade; z = 0; prev = None; steps = ((0, 0, W, D, 7.0), (-1.6, 1.8, 23.4, 21.6, 13.2), (-3.0, 3.4, 16.4, 15.0, 19.6), (-4.0, 4.4, 9.2, 8.6, 25.6))
    for i, (x, y, w, d, h) in enumerate(steps):
        R = b.mass(x, y, w, d, B0 if i == 0 else steps[i - 1][4] - .8, h, .07 if i < 2 else .04, (WALL, CONC, WALL, CONC)[i], f(gallery=(.3, .9, .6, 1.0)[i], loggia=.24, pilaster=.25)); b.roofscape(R, .95, int(i in (0, 3)), .5, [steps[i + 1][:4]] if i < 3 else [])
    b.stairs(11.8, -12.4, 11.8, .6, 1.8, 0, 6.6); b.stairs(8.2, -7.4, -2.2, -7.4, 1.4, 6.2, 12.6); b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 5, 4)
def keep(b, W, D):
    f = b.facade; S0 = b.mass(0, 0, W, D, B0, 7.2, .05, CONC, f(loggia=.2, gallery=.3, blank=.45)); K = b.mass(-1.2, 1.4, 19.4, 18.0, 6.4, 23.0, .055, WALL, f(pilaster=.40, niche=.26, slot=.10, gallery=1.0, bay=(2.0, 4.0), cornice=1)); C = b.mass(-1.2, 1.4, 11.4, 10.6, 22.0, 26.0, .03, CONC, f(gallery=.5))
    for x, y in ((-9.6, -6.2), (7.2, -6.2), (-9.6, 9.0), (7.2, 9.0)): b.mass(x, y, 5.0, 5.0, B0, 18.6, .045, CONC, f(blank=.8, slot=.15, gallery=0))
    b.roofscape(S0, .9, 1, .6, [(-1.2, 1.4, 19.4, 18)]); b.roofscape(K, 1, 0, 0, [(-1.2, 1.4, 11.4, 10.6)]); b.roofscape(C, 1.1, 1, 0); b.stairs(12.6, -12, 12.6, 6, 1.8, 0, 6.6); b.mast(-3, 3, 25, 9)
def twin_slabs(b, W, D):
    """D1's paired pylons: two leaning slabs, a cut of darkness between them, a flush cap and nothing decorative."""
    f = b.facade; g = dict(blank=.5, pilaster=.45, niche=.2, slot=.08, loggia=.04, bay=(3.2, 6.4), band=.05, cornice=0, hood=.05); S0 = b.mass(0, 0, W, D, B0, 7.5, .09, CONC, f(loggia=.2, blank=.4, gallery=.3))
    L = b.mass(-7.9, .6, 13.6, 19.6, 4, 35.0, (.10, .01, .08, .08), WALL, f(**g), (1.0, .7)); R = b.mass(7.7, 1.2, 12.8, 18.4, 4, 31.0, (.01, .10, .08, .08), WALL, f(**g), (1.0, .7)); M = b.mass(0, 2.2, 4.4, 12, 4, 25, .0, CONC, f(blank=.2, niche=.5, loggia=.2))
    for q, x, w, d in ((L, -6.6, 9.4, 13.6), (R, 6.5, 8.8, 13.0)): c = b.mass(x, .9, w, d, q['top'] - .9 / b.k, q['top'] + 2.4, .02, CONC, f(gallery=1.0, blank=.8, cornice=0)); b.roofscape(c, 1.1, 1, 0)
    for x in (-11.6, 10.4): b.box(x, -9.6, B0, 3.0, 6.4, 19, CONC, 0, .55)
    b.roofscape(S0, .8, 2, .5, [(-7.9, .6, 13.6, 19.6), (7.7, 1.2, 12.8, 18.4), (0, 2.2, 4.4, 12)]); b.roofscape(M, 1, 0, 0); b.mast(-6, 2, 36, 9); b.mast(6.4, 0, 32.5, 7)
def monolith(b, W, D):
    """D1's great tower at right: battered flanks, one deep slot, roof slab sitting on a shadow gap, low stepped crown."""
    f = b.facade; g = dict(blank=.55, pilaster=.35, niche=.2, slot=.06, loggia=.03, bay=(3.4, 7.0), band=.04, cornice=0, hood=.04); q = dict(blank=1.0, pilaster=0, plinth=0, cornice=0, band=0)
    b.mass(-7.3, .4, 13.2, 19.6, B0, 34.6, (.12, .004, .09, .09), WALL, f(**g), (.4, .6)); b.mass(7.3, .4, 13.2, 19.6, B0, 34.6, (.004, .12, .09, .09), WALL, f(**g), (.4, .6)); b.mass(0, 1.6, 3.6, 13.2, B0, 33.6, 0, CONC, f(blank=0, slot=1.0, bay=(3, 4)))
    b.mass(0, .4, 16.0, 11.4, 33.6, 35.8, 0, VOID, f(**q), (.2, .3)); K = b.mass(0, .4, 19.2, 14.2, 35.6, 39.0, .03, CONC, f(blank=.7, cornice=0, plinth=0, band=0, loggia=0, slot=0, niche=.2), (.6, .6)); C = b.mass(-.6, .6, 12.4, 9.0, 38.2, 41.0, .03, WALL, f(blank=.6, gallery=.6), (.6, .5)); E = b.mass(-.8, .8, 6.6, 5.2, 40.2, 42.6, .02, CONC, f(blank=.7), (.5, .4))
    A = b.mass(-10.8, -8.6, 13.4, 6.8, B0, 8.2, .05, CONC, f(blank=.5, gallery=.4)); F = b.mass(11.2, -8.4, 12.6, 7.2, B0, 6.4, .04, WALL, f(loggia=.3)); b.roofscape(A, 1, 1); b.roofscape(F, 1, 1, .6); b.roofscape(K, 1, 0, 0, [(-.6, .6, 12.4, 9)]); b.roofscape(C, 1, 0, 0, [(-.8, .8, 6.6, 5.2)]); b.mast(3, 1, 40, 8)
    for x, h in ((-3.2, 13), (3.2, 10)): b.box(x, -9.0, B0, 2.6, 5.0, h, TRIM, 0, .5)
def colonnade(b, W, D):
    f = b.facade; r = b.rng; k = b.k; b.mass(0, 0, W, D, B0, 1.2, .02, CONC, f(blank=1, cornice=0), (.1, .5)); H = 11.6; R = b.mass(-2, 1.8, W - 8, D - 7.6, .6, H, 0, WALL, f(blank=.15, niche=.45, loggia=.2, bay=(2.8, 3.6), cornice=0)); n = 15
    for i in range(n): x = -W / 2 + 3.4 + i * (W - 11.2) / (n - 1); b.box(x, -D / 2 + 1.5, .8, 1.1, 1.4, H - .8, TRIM, 0, .08)
    T = b.mass(-2, .1, W - 4.8, D - 1.6, H, 15.0, -.01, CONC, f(blank=.75, cornice=1, gallery=0, bay=(4, 8)), (1.0, .8)); E = b.mass(W / 2 - 3.2, 0, 6.4, D, B0, 9.4, .03, WALL, f(gallery=.5)); K = b.mass(-8, .6, 15, 8.0, 14.0, 18.2, .02, WALL, f(gallery=1.0)); b.roofscape(T, .9, 1, .4, [(-8, .6, 15, 8)]); b.roofscape(E, 1, 1); b.roofscape(K, 1, 1, 0)
    for i in range(4): b.stairs(-12 + i * 7.5, -D / 2 - .2, -12 + i * 7.5, -D / 2 + 1.2, 5.0, -.3, 1.1)
def granary(b, W, D):
    f = b.facade; r = b.rng
    for i, (x, y, h) in enumerate(((-1, -1, 9), (0, -1, 12.2), (1, -1, 7.4), (-1, 0, 13.4), (0, 0, 16.6), (1, 0, 10.4), (-1, 1, 7.8), (0, 1, 11), (1, 1, 14.6))):
        w, d = r.uniform(7.8, 9.0), r.uniform(7.4, 8.4); R = b.mass(x * 8.9 + r.uniform(-.2, .2), y * 8.3, w, d, B0, h, .06, (WALL, CONC)[i % 3 == 0], f(blank=.62, pilaster=.5, slot=.12, niche=.18, gallery=.35, bay=(2.0, 3.6))); b.roofscape(R, 1.0, int(i % 2), .25)
def medina(b, W, D):
    f = b.facade; r = b.rng; xs = np.linspace(-W / 2, W / 2, 5); ys = np.linspace(-D / 2, D / 2, 4)
    for i in range(4):
        for j in range(3):
            g = r.choice((0, 0, 1.3)); w, d = xs[i + 1] - xs[i] - g, ys[j + 1] - ys[j] - r.choice((0, 0, 1.4)); h = r.choice((4.6, 5.6, 6.8, 8.2, 9.8)); x, y = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            R = b.mass(x, y, w, d, B0, h, .012, r.choice((WALL, WALL, CONC)), f(gallery=.12, blank=.45)); b.roofscape(R, 1.05, int(r.random() < .5), .3)
            if g: b.tarp(x + w / 2 + .6, y, 1.8, 5.0, h * .62, .4, 0, poles=False)
    b.mass(xs[1] + 2, ys[1] + 4, 4.2, 4.2, 4, 16.2, .03, CONC, f(slot=.3, gallery=1.0)); b.wall_kit(-W / 2, -D / 2, W / 2, -D / 2, 2, 3.5, 5)
def fortress(b, W, D):
    """D1's stepped fort at left: battered base cut by one tall gate, wedge buttresses, dark arcade under an oversailing roof slab, layered crown."""
    f = b.facade; k = b.k; g = dict(blank=.38, pilaster=.42, niche=.22, slot=.08, loggia=.05, bay=(2.6, 5.6), band=.12, cornice=0); q = dict(cornice=0, plinth=0, band=.0, loggia=0, slot=0)
    A = b.mass(0, 1.5, W - 6, D - 7, B0, 20.0, .165, WALL, f(gates=((.635, 5.2, 21.5),), **g), (.4, .6)); b.mass(0, 1.5, 38, 26, 18.6, 22.4, 0, VOID, f(blank=1, **q), (.2, .3))
    for x in np.linspace(-20.4, 20.4, int(17 * k)): b.box(x, -12.4, 19.2, .9 / k, 1.0 / k, 3.2, TRIM); b.box(x, 15.4, 19.2, .9 / k, 1.0 / k, 3.2, TRIM)
    for y in np.linspace(-11.6, 14.6, int(11 * k)): b.box(-21.0, y, 19.2, 1.0 / k, .9 / k, 3.2, TRIM); b.box(21.0, y, 19.2, 1.0 / k, .9 / k, 3.2, TRIM)
    T = b.mass(0, 1.5, 46.4, 32.6, 22.0, 27.4, .045, CONC, f(blank=.62, niche=.3, pilaster=.1, **q), (.8, .8)); U = b.mass(.6, 2.0, 33, 21.6, 26.4, 30.6, .05, WALL, f(gallery=.7, blank=.5, **q), (.7, .7)); C = b.mass(.2, 2.4, 21, 12.6, 29.8, 33.8, .04, CONC, f(gallery=1.0), (.7, .6)); E = b.mass(-1, 2.4, 10, 6.4, 33, 36.4, .03, WALL, f(blank=.6))
    for x, w, h in ((-21.0, 7.0, 13.5), (-2.4, 5.6, 18.5), (14.4, 6.2, 15.5)): b.mass(x, -D / 2 + 7.0, w, 14.0, B0, h, (.02, .02, .42, 0), CONC, f(blank=.7, gallery=0, cornice=0, plinth=0, loggia=0), (.4, .5))
    for q_, n, av in ((T, 1, [(.6, 2, 33, 21.6)]), (U, 1, [(.2, 2.4, 21, 12.6)]), (C, 1, [(-1, 2.4, 10, 6.4)]), (E, 0, [])): b.roofscape(q_, .8, n, .25, av)
    F = b.mass(-W / 2 + 6, -D / 2 + 4, 12, 8, B0, 5.2, .03, WALL, f(gallery=.3)); G1 = b.mass(W / 2 - 6, D / 2 - 5, 12, 10, B0, 7.4, .03, WALL, f(gallery=.3)); b.roofscape(F, 1, 1); b.roofscape(G1, 1, 1); b.mast(3, 3, 35.5, 11)
def court_fort(b, W, D):
    """D1's lower right: broad low bastion, slab roofs stacked like plates, deep walled courts, rubble retaining walls."""
    f = b.facade; g = dict(blank=.42, pilaster=.3, niche=.25, loggia=.12, bay=(3, 6.4)); q = dict(cornice=0, plinth=0)
    A = b.mass(-10, 6, 34, 32, B0, 15.0, .08, WALL, f(gallery=.5, **g)); C = b.mass(-10, 6.4, 30.4, 27.6, 15.6, 19.0, -.02, CONC, f(blank=.7, **q), (.9, .8)); b.mass(-10, 6.2, 25.6, 23.4, 14.2, 16.2, 0, VOID, f(blank=1, band=0, **q), (.2, .3)); E = b.mass(-11, 7.4, 20, 15.6, 18.2, 22.6, .03, WALL, f(gallery=1.0)); K = b.mass(-12, 8.4, 10.4, 8.2, 21.8, 26.4, .03, CONC, f(gallery=.6))
    c = [b.mass(18, D / 2 - 4.4, 20, 8.8, B0, 11.0, .03, WALL, f(gallery=.6, **g)), b.mass(W / 2 - 3.8, 1, 7.6, 26, B0, 8.4, .03, CONC, f(gallery=.4, **g)), b.mass(8, -D / 2 + 5, W - 18, 10, B0, 7.6, .04, WALL, f(gallery=.6, **g)), b.mass(12, 4, 5, 18, B0, 9.4, .02, WALL, f(gallery=.3, **g))]
    b.mass(17, 2, 18, 26, B0, .8, 0, WALL, f(blank=1), (.2, .2)); b.mass(19.6, -3, 8, 6, B0, 5.0, .02, WALL, f(gallery=.4)); b.tarp(19, 7, 7.6, 6, 4.4, 1.0, .1, base=.6)
    b.roofscape(C, .8, 1, .3, [(-11, 7.4, 20, 15.6)]); b.roofscape(E, .9, 0, .4, [(-12, 8.4, 10.4, 8.2)]); b.roofscape(K, 1, 1, 0)
    for z in c: b.roofscape(z, .9, 1, .4)
    for i in range(3): b.scan('fort', -20.4 + i * 14.4, -D / 2 + .2, -3.0, 0, 1.0 * b.k)
    b.scan('fortend', -W / 2 + 2, -9.4, -3.0, -1.5708, 1.0 * b.k); b.stairs(-14, -15.4, 2, -15.4, 3.0, 0, 7.2)

#        name            builder        slot  seed  detail  landmark
BUILDS = (('P01_CourtHouse', court_house, 0, 11, 1.0, False), ('P02_CubeStack', cube_stack, 0, 12, 1.0, False), ('P03_LoggiaBlock', loggia_block, 0, 13, 1.0, False),
          ('P04_TowerHouse', tower_house, 1, 14, 1.0, False), ('P05_SlotTower', slot_tower, 1, 15, 1.0, False), ('P06_Setback', setback, 1, 16, 1.0, False),
          ('P07_RowHouses', row_houses, 2, 17, 1.0, False), ('P08_Workshop', workshop, 2, 18, 1.0, False), ('P09_Caravanserai', caravanserai, 3, 19, 1.0, False), ('P10_Insula', insula, 3, 20, 1.0, False),
          ('P11_Terraces', terraces, 4, 21, 1.0, False), ('P12_Keep', keep, 4, 22, 1.0, False), ('P13_TwinSlabs', twin_slabs, 5, 23, 1.0, False), ('P14_Monolith', monolith, 6, 24, 1.0, False), ('P15_Colonnade', colonnade, 7, 25, 1.0, False),
          ('P16_Granary', granary, 8, 26, 1.0, False), ('P17_Medina', medina, 8, 27, 1.0, False), ('P18_Fortress', fortress, 9, 28, 1.0, False), ('P19_CourtFort', court_fort, 9, 29, 1.0, False),
          ('P20_LM_Fortress', fortress, 9, 30, 1.55, True), ('P21_LM_CourtFort', court_fort, 9, 31, 1.45, True), ('P22_LM_Monolith', monolith, 6, 32, 1.7, True), ('P23_LM_TwinSlabs', twin_slabs, 5, 33, 1.7, True))

def prototypes(col, quality='local'):
    M = materials(); P = []; _kit.clear()
    for name, fn, slot, seed, k, lm in BUILDS:
        b = Block(seed, k); fn(b, V1_DIMS[slot][0], V1_DIMS[slot][1]); P.append(_finish(b, name, slot, M, col, V1_DIMS[slot], lm, quality == 'ultra'))
    for me in list(_kit.values()): bpy.data.meshes.remove(me)
    _kit.clear(); print(f'[city] {len(P)} prototypes, {sum(o["polys"] for o in P):,} unique polys'); return P
