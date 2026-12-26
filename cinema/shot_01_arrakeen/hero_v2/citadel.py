"""The 1.36 km Imperial Citadel and the air traffic that gives it scale.

Every wall is ONE welded height-sheet (relief depth over u,z) pushed through a position-only erosion field, so arrises chip,
notches bite through corners and no seam can open between neighbouring faces. Only the two camera-facing flanks are dense.
"""
import bpy, math, random
import numpy as np
from mathutils import Matrix, Vector
from config import *
from kernel import fbm, smooth, metric_box_uv
from mats import G, flat, mineral

STONE, DARK, GLOW, SAND_M, RED_A, RED_B, LIT = range(7)
FRONT, RIGHT, BACK, LEFT = range(4)                                          # local faces: LEFT takes the sun, FRONT is the broad shaded flank

# ---------------------------------------------------------------- fast mesh assembly (from_pydata on ~1M quads doubles peak RAM)
def _mesh(name, V, F, mats, col, mat_idx=None, attrs=None, smooth_deg=None):
    me = bpy.data.meshes.new(name); F = np.asarray(F, np.int32); n = len(F)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(n * 4); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32))
    for m in mats: me.materials.append(m)
    if mat_idx is not None: me.polygons.foreach_set('material_index', np.asarray(mat_idx, np.int32))
    me.update(calc_edges=True)
    if me.validate(clean_customdata=False): print('[citadel] repaired degenerate faces in', name)
    if smooth_deg: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(smooth_deg))
    metric_box_uv(me)
    for k, v in (attrs or {}).items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32))
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

class Boxes:
    """Accumulates oriented boxes (greeble) into a single mesh."""
    def __init__(s): s.V, s.F, s.M, s.n = [], [], [], 0
    def add(s, o, t, up, nn, size, mat=STONE, taper=1.0):
        w, h, d = size; o, t, up, nn = (np.asarray(q, float) for q in (o, t, up, nn)); c = []
        for k, q in ((-1, 1.0), (1, taper)):                                  # k: inner / outer along the normal
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c.append(o + t * a * w / 2 * q + up * b * h / 2 * q + nn * (d / 2 * k))
        s.V += c; n = s.n; s.F += [(n+4, n+5, n+6, n+7), (n, n+1, n+5, n+4), (n+1, n+2, n+6, n+5), (n+2, n+3, n+7, n+6), (n+3, n, n+4, n+7), (n+3, n+2, n+1, n)]; s.M += [mat] * 6; s.n += 8
    def build(s, name, mats, col): return _mesh(name, np.array(s.V), np.array(s.F), mats, col, s.M)

# ---------------------------------------------------------------- one battered, eroded monolith
class Slab:
    def __init__(s, name, c, w, d, z0, z1, batter, seed, visible=(FRONT, LEFT), chips=1.0, round_=(3.5, 7.0)):
        s.name, s.c, s.w, s.d, s.z0, s.z1, s.b, s.seed, s.vis, s.chips, s.round = name, c, w, d, z0, z1, batter, seed, visible, chips, round_
        s.H = z1 - z0; s.rng = random.Random(seed); s.rings = []; s.feat = {k: [] for k in range(4)}; s.joint = {k: ([], []) for k in range(4)}
        X1, Y1 = s.X(1.0), s.Y(1.0); assert X1[1] - X1[0] > 20 and Y1[1] - Y1[0] > 20, f'{name}: batter closes the top'
        s._notches()
    def X(s, t): return (-s.w / 2 + s.b[0] * s.H * t + s.c[0], s.w / 2 - s.b[1] * s.H * t + s.c[0])
    def Y(s, t): return (-s.d / 2 + s.b[2] * s.H * t + s.c[1], s.d / 2 - s.b[3] * s.H * t + s.c[1])
    def length(s, side): return s.w if side in (FRONT, BACK) else s.d
    def cut(s, side, f0, f1, z0, z1, depth, mat=STONE, soot=0.0):              # f = fraction along the face, z = metres above the slab's own base; later cuts win
        L = s.length(side); s.feat[side].append((f0 * L, f1 * L, z0, z1, depth, mat, soot))
    def ring(s, z0, z1, depth, soot=.5):                                        # a break that runs right round the slab; handled apart so both faces inset the shared corner by the same vector
        s.rings.append((z0, z1, depth, soot))
    def wrap(s, z):
        D = np.zeros_like(z)
        for z0, z1, d, _ in s.rings: D = np.where((z > z0 + .3) & (z < z1 - .3), d, D)
        return D
    def courses(s, side, lo, hi, pool):
        """Cast-stone pours: continuous beds, staggered vertical joints from a shared pool. Depth is worn away by noise later."""
        z, Z = 0.0, []
        while z < s.H - 24: z += s.rng.uniform(lo, hi); Z.append(z)
        s.joint[side] = ([q for q in Z if q < s.H - 14], [((k + s.rng.uniform(.25, .75)) / pool) * s.length(side) for k in range(pool)])

    def _notches(s):
        """Planar fractures that knock wedges out of vertical arrises and out of the crown edge."""
        r = s.rng; s.cuts = []
        for sx, sy in ((-1, -1), (1, -1), (-1, 1)):
            for _ in range(int(s.H / 88 * s.chips)):
                big = r.random() < .20; dep = r.uniform(16, 34) if big else r.uniform(3, 11) * r.uniform(.6, 1.1)
                flip = r.random() < .5; s.cuts.append(('v', sx, sy, r.uniform(.02, .985) * s.H, dep, *((r.uniform(.35, .9), r.uniform(1.6, 4)) if flip else (r.uniform(1.6, 4), r.uniform(.35, .9)))))
        for side in (FRONT, LEFT):
            for _ in range(int(s.length(side) / 60 * s.chips)):
                big = r.random() < .25; s.cuts.append(('t', side, r.uniform(.04, .96), r.uniform(12, 26) if big else r.uniform(4, 10), r.uniform(.35, .9), r.uniform(1.2, 3)))

    def base(s, side, u, z, out):
        t = z / s.H; (xa, xb), (ya, yb) = s.X(t), s.Y(t); f = u / s.length(side); w = -s.wrap(z)
        xa, xb, ya, yb = xa + w, xb - w, ya + w, yb - w
        if side == FRONT: x, y = xa + (xb - xa) * f, ya - out
        elif side == RIGHT: x, y = xb + out, ya + (yb - ya) * f
        elif side == BACK: x, y = xb - (xb - xa) * f, yb + out
        else: x, y = xa - out, yb - (yb - ya) * f
        return np.stack([x, y, s.z0 + z], -1)

    def erode(s, P, side, u, z):
        """Position-only displacement: identical for the shared corner vertices of two faces, therefore watertight."""
        t = z / s.H; (xa, xb), (ya, yb) = s.X(t), s.Y(t); cx, cy = (xa + xb) / 2, (ya + yb) / 2; L = s.length(side); du = np.minimum(u, L - u); dt = s.H - z
        W = P + s.seed * 53.7; low = fbm(W, 1 / 95, 3, s.seed); mid = fbm(W, 1 / 26, 4, s.seed + 5); hi = fbm(W, 1 / 9, 3, s.seed + 9)
        diag = np.stack([np.sign(cx - P[:, 0]), np.sign(cy - P[:, 1]), 0 * t], -1) * .7071
        rad = s.round[0] + (s.round[1] - s.round[0]) * (.5 + 1.1 * low); rad = np.clip(rad, 1.2, None)
        e = rad * np.clip(1 - du / (rad * 1.7), 0, 1) ** 2 * (1 + .9 * mid); wear = np.clip(e / 7, 0, 1)
        for c in s.cuts:
            if c[0] == 'v':
                _, sx, sy, zc, dep, ku, kd = c; ax = np.where(sx < 0, xa, xb); ay = np.where(sy < 0, ya, yb)
                off = ((P[:, 0] - ax) * sx + (P[:, 1] - ay) * sy) * .7071; dz = z - zc
                q = off + dep * (1 + .22 * mid) + 2.2 * hi + 2.5 * mid - ku * np.maximum(dz, 0) - kd * np.maximum(-dz, 0)
                near = (np.abs(P[:, 0] - ax) + np.abs(P[:, 1] - ay)) < dep * 3; q = np.where(near, np.clip(q, 0, dep), 0); wear = np.maximum(wear, np.clip(q / 6, 0, 1)); e = np.maximum(e, q)
        P = P + diag * e[:, None]
        r = np.clip(rad * .9 * (1 + .8 * mid), .5, None); drop = r * np.clip(1 - dt / (r * 1.7), 0, 1) ** 2
        for c in s.cuts:
            if c[0] == 't' and c[1] == side:
                _, _, f, dep, ku, kd = c; dd = u - f * L; q = dep * (1 + .25 * mid) + 2.0 * hi - dt - ku * np.maximum(dd, 0) - kd * np.maximum(-dd, 0)
                q *= smooth(0, 14, du); drop = np.maximum(drop, np.clip(q, 0, dep)); wear = np.maximum(wear, np.clip(q / 6, 0, 1))
        inn = {FRONT: (0, 1), RIGHT: (-1, 0), BACK: (0, -1), LEFT: (1, 0)}[side]; k = smooth(0, 10, du)      # crown pull-back fades at the corner so the two faces still meet
        P = P + np.stack([inn[0] * drop * .6 * k, inn[1] * drop * .6 * k, -drop * k], -1)
        scab = smooth(.20, .25, fbm(W * np.array([1, 1, .8]), 1 / 120, 5, s.seed + 21, .58)) * k                 # sheets of facing that have fallen away
        n = 2.6 * low + 1.7 * mid + .7 * hi + 3.8 * scab; P = P + np.stack([inn[0] * n * k, inn[1] * n * k, 0 * n], -1)
        return P, np.clip(wear + .35 * scab, 0, 1)

    def depth(s, side, u, z, P):
        e = .55; D = np.zeros_like(u)
        Zj, Uj = s.joint[side]
        if Zj:
            wn = smooth(-.02, .34, fbm(P + 7.1 * s.seed, 1 / 130, 3, s.seed + 31)); zj = np.array(Zj); k = np.searchsorted(zj, z)
            dz = np.min(np.abs(z[:, None] - zj[None]), 1); D -= 2.8 * wn * smooth(2.2, .9, dz)
            r = np.random.default_rng(s.seed + side); has = r.random((len(zj) + 1, len(Uj))) < .30; D += (r.random(len(zj) + 1)[k] - .5) * 2.4
            for j, uu in enumerate(Uj): D -= 2.1 * wn * smooth(2.0, .9, np.abs(u - uu)) * has[k, j]
        D *= smooth(0, 9, np.minimum(u, s.length(side) - u))
        for u0, u1, z0, z1, d, *_ in s.feat[side]:
            m = (u > u0 + e * .5) & (u < u1 - e * .5) & (z > z0 + e * .5) & (z < z1 - e * .5); D = np.where(m, d, D)
        return D

    def surface(s, side, u, z):
        """Final eroded world-local position at arbitrary (u,z): lets greeble sit on the real surface."""
        u, z = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(z, float)); P0 = s.base(side, u, z, 0 * u); return s.erode(s.base(side, u, z, s.depth(side, u, z, P0)), side, u, z)[0]
    def frame(s, side, u, z):
        a = s.surface(side, [u - 3, u + 3, u, u], [z, z, z - 3, z + 3]); t = a[1] - a[0]; t /= np.linalg.norm(t); t[2] = 0; t /= np.linalg.norm(t); up = a[3] - a[2]
        n0 = {FRONT: (0, -1, 0), RIGHT: (1, 0, 0), BACK: (0, 1, 0), LEFT: (-1, 0, 0)}[side]; up = np.array([0, 0, 1.]); return a.mean(0), t, up, np.array(n0, float)

    def _lines(s, cuts, hi, cell):
        e = .55; must = sorted({0.0, hi} | {round(min(max(q, 0), hi), 3) for c in cuts for q in c}); keep = [must[0]]
        for q in must[1:]:
            if q - keep[-1] > .5: keep.append(q)
            elif q == hi: keep[-1] = hi
        out = []
        for a, b in zip(keep[:-1], keep[1:]): k = max(1, int(round((b - a) / cell))); out += list(np.linspace(a, b, k + 1)[:-1])
        return np.array(out + [hi])

    def build(s, cell):
        VV, FF, MM, AT, off = [], [], [], {k: [] for k in ('cit_soot', 'cit_edge', 'cit_tone', 'cit_glow')}, 0; e = .55
        corner_z = {}
        for side in range(4):
            c = cell if side in s.vis else 30.0; L = s.length(side); ft = s.feat[side]; Zj, Uj = s.joint[side] if side in s.vis else ([], [])
            U = s._lines([(f[0] - e, f[0] + e, f[1] - e, f[1] + e) for f in ft] + [(q - 2.2, q - .9, q + .9, q + 2.2) for q in Uj], L, c)
            Z = s._lines([(f[2] - e, f[2] + e, f[3] - e, f[3] + e) for f in ft] + [(q[0] - e, q[0] + e, q[1] - e, q[1] + e) for q in s.rings] + [(q - 2.2, q - .9, q + .9, q + 2.2) for q in Zj], s.H, c)
            u, z = [q.ravel() for q in np.meshgrid(U, Z, indexing='ij')]; P0 = s.base(side, u, z, 0 * u); D = s.depth(side, u, z, P0); P, wear = s.erode(s.base(side, u, z, D), side, u, z)
            nu, nz = len(U), len(Z); i = np.arange(nu - 1)[:, None] * nz + np.arange(nz - 1)[None, :]; F = np.stack([i, i + nz, i + nz + 1, i + 1], -1).reshape(-1, 4)
            cu = np.repeat((U[1:] + U[:-1]) / 2, nz - 1); cz = np.tile((Z[1:] + Z[:-1]) / 2, nu - 1); M = np.zeros(len(F), int)
            soot = np.zeros(len(u)); noise = .5 + .9 * fbm(P0 * np.array([1, 1, .10]), 1 / 22, 3, s.seed + 41)
            glow = np.zeros(len(u))
            for u0, u1, z0, z1, d, m, so in ft:
                q = -e if m == GLOW else e                                     # GLOW also claims the jamb strips
                if m != STONE: M[(cu > u0 + q) & (cu < u1 - q) & (cz > z0 + e) & (cz < z1 - e)] = m
                if m == GLOW: glow = np.maximum(glow, ((u > u0 - 2 * e) & (u < u1 + 2 * e) & (z > z0 - 2 * e) & (z < z1 + 2 * e)) * np.where(D <= d + 1, 1.0, .10) * np.clip(1.0 - (z - z0) / ((z1 - z0) * .95), .12, 1) ** 2.0)
                if so:                                                         # fumes stain upward from hangar mouths, damp streaks run down from every deep joint
                    ins = smooth(-18, 8, u - u0) * smooth(-18, 8, u1 - u); soot = np.maximum(soot, so * ins * np.where(z > (z0 + z1) / 2, np.exp(-np.maximum(z - z1, 0) / 75), np.exp(-np.maximum(z0 - z, 0) / 120)) * noise)
                    soot = np.where((D < -9), np.maximum(soot, .75), soot)
            for z0, z1, d, so in s.rings: soot = np.maximum(soot, so * np.where(z > z1, 0, np.exp(-np.maximum(z0 - z, 0) / 110)) * noise)
            Zj_ = np.array(Zj) if Zj else np.array([-1e4]); k = np.searchsorted(Zj_, z); tone = np.random.default_rng(s.seed * 7 + side).random(len(Zj_) + 1)[k]
            drip = (Zj_[np.clip(k, 0, len(Zj_) - 1)] - z); soot = np.maximum(soot, .45 * np.exp(-np.maximum(drip, 0) / 22) * (drip > 0) * np.clip(noise * 1.6 - .5, 0, 1))
            VV.append(P); FF.append(F + off); MM.append(M); off += len(P)
            for kk, v in (('cit_soot', soot), ('cit_edge', wear), ('cit_tone', tone), ('cit_glow', glow)): AT[kk].append(np.clip(v, 0, 1))
        # roof and floor lids: never seen from the terrace, needed so no light leaks through the crown
        X, Y = s.X(1.0), s.Y(1.0); lid = np.array([[X[0], Y[0], s.z1 - 9], [X[1], Y[0], s.z1 - 9], [X[1], Y[1], s.z1 - 9], [X[0], Y[1], s.z1 - 9]]); VV.append(lid); FF.append(np.array([[0, 1, 2, 3]]) + off); MM.append(np.array([SAND_M]))
        for kk in AT: AT[kk].append(np.zeros(4))
        return np.concatenate(VV), np.concatenate(FF), np.concatenate(MM), {k: np.concatenate(v) for k, v in AT.items()}

# ---------------------------------------------------------------- materials
def _stone():
    def tweak(g, c, rg, x):
        soot, edge, tone = g.attr('cit_soot'), g.attr('cit_edge'), g.attr('cit_tone'); pos = x['pos']; nx = g.xyz(x['nrm'])
        c = g.mix(1.0, c, g.mix(tone, (.80, .79, .78, 1), (1.16, 1.14, 1.10, 1)), 'MULTIPLY')
        wind = g.ramp(g.add(g.mul(nx[0], -.83), g.mul(nx[1], -.56)), .25, .95); c = g.mix(g.mul(wind, .55), c, g.mix(1.0, c, (1.30, 1.24, 1.15, 1), 'MULTIPLY'))      # centuries of west wind bleach one flank
        pour = g.noise(g.vec(0, 0, g.add(nx[2], g.xyz(pos)[2])), .11, 5, .72); c = g.mix(.55, c, g.mix(1.0, c, g.mix(g.ramp(pour, .40, .60), (.70, .675, .64, 1), (1.14, 1.12, 1.08, 1)), 'MULTIPLY'))
        zone = g.ramp(g.noise(g.vmap(pos, (1, 1, .35)), .0065, 4, .6), .38, .64); c = g.mix(g.mul(zone, .55), c, g.mix(1.0, c, (.66, .62, .58, 1), 'MULTIPLY'))                  # whole bays weather differently
        broad = g.ramp(g.noise(g.vmap(pos, (1, 1, .018)), .045, 5, .68), .43, .62); fine = g.ramp(g.noise(g.vmap(pos, (1, 1, .030)), .22, 5, .72), .44, .64)
        run = g.math('MAXIMUM', g.mul(broad, .78), g.mul(fine, .42)); vert = g.sub(1.0, g.math('ABSOLUTE', x['nz'])); c = g.mix(g.mul(run, vert), c, g.mix(1.0, c, (.44, .385, .335, 1), 'MULTIPLY'))
        c = g.mix(g.mul(soot, g.ramp(fine, 0, 1, .62, 1.0)), c, g.mix(1.0, c, (.26, .215, .185, 1), 'MULTIPLY'))
        fresh = g.mul(edge, g.ramp(g.noise(pos, .06, 5, .7), .35, .62)); c = g.mix(g.mul(fresh, .60), c, g.mix(1.0, c, (1.38, 1.27, 1.12, 1), 'MULTIPLY')); return c, rg
    return mineral('Citadel_Stone', 'concrete_wall_008', (.370, .322, .262), 260.0, hue=.18, contrast=1.35, detail=('Concrete012', 88.0, .55), macro=(.0042, .42), ao=(48.0, .85), dust=(.5, .55, .92, .02),
                   dust_col=(.40, .285, .175), nor=.8, bump=4.5, rough=(.82, .98), strata=(.30, 85.0), stain=(.45, .0075, (.62, .54, .46)), cavity_tint=(.34, .27, .22), spec=.15, tweak=tweak)

def _glow():
    """Hangar back wall: sodium light pooled on the deck, dying into black under the roof."""
    m = bpy.data.materials.new('Citadel_HangarGlow'); m.node_tree.nodes.clear(); g = G(m.node_tree); out = g.n('ShaderNodeOutputMaterial'); b = g.n('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Base Color'].default_value = (.05, .038, .028, 1); b.inputs['Roughness'].default_value = .9; b.inputs['Emission Color'].default_value = (1.0, .50, .20, 1)
    pos = g.n('ShaderNodeTexCoord').outputs['Object']; h = g.attr('cit_glow'); lamps = g.ramp(g.noise(g.vmap(pos, (1, 1, 0)), .035, 1, .4), .35, .65, .80, 1.15); g.set(b.inputs['Emission Strength'], g.mul(g.mul(h, lamps), 1.25)); return m

def _beacon(name, phase, peak=11.0, period=40, on=9):
    """Aviation obstruction lamp. Keyed CONSTANT blink, so any frame renders identically on any machine."""
    m = flat(name, (.10, .004, .002), .5, emit=(1.0, .012, .006), strength=peak); sock = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
    for f in range(phase - period, 260, period):
        for df, v in ((0, peak * .55), (1, peak), (on, peak * .35), (on + 2, peak * .05)): sock.default_value = v; sock.keyframe_insert('default_value', frame=f + df)
    _linear(m.node_tree); return m

def _linear(idb):
    for l in idb.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ---------------------------------------------------------------- scale hints: 4-10 m objects clustered where people would work
def _details(slabs, B, seed=5):
    r = random.Random(seed)
    def flat_area(S, side, u, z, w, h):                                        # refuse to bridge a seam or hang over a hangar
        uu, zz = np.meshgrid([u - w / 2, u, u + w / 2], [z - h / 2, z, z + h / 2]); uu, zz = uu.ravel(), zz.ravel()
        if uu.min() < 14 or uu.max() > S.length(side) - 14 or zz.min() < 6 or zz.max() > S.H - 16: return False
        return np.ptp(S.depth(side, uu, zz, S.base(side, uu, zz, 0 * uu))) < 6
    def windows(S, side, u, z, n, rows):
        for q in range(rows):
            for k in range(n):
                if r.random() < .10: continue
                uu, zz = u + (k - n / 2) * 6.5, z + q * 13
                if not flat_area(S, side, uu, zz, 6, 8): continue
                p, t, up, nn = S.frame(side, uu, zz); B.add(p + nn * .4, t, up, nn, (1.7, 5.2, 1.0), LIT if r.random() < .06 else DARK)
    def pad(S, side, u, z, w):
        if not flat_area(S, side, u, z, w, 26): return
        p, t, up, nn = S.frame(side, u, z); d = w * r.uniform(.55, .8); B.add(p + nn * (d / 2 - 2), t, up, nn, (w, 2.6, d + 4), STONE)
        B.add(p + nn * .4 + up * (w * .19 + 1.3), t, up, nn, (w * .62, w * .38, 2), DARK); B.add(p + nn * 1.2 + up * 2.1, t, up, nn, (w * .5, 1.1, 1.6), LIT)
        for k in (-1, 0, 1): B.add(p + nn * d * .28 - up * (w * .16 + 1), t, up, nn, (1.8, w * .32, d * .5), STONE)
        for k in (-1, 1): B.add(p + t * k * (w / 2 - .7) + nn * (d / 2) + up * 2.2, t, up, nn, (.8, 2.0, d * .9), STONE)
    def fins(S, side, u, z, n, h):
        for k in range(n):
            uu = u + k * 12.5
            if flat_area(S, side, uu, z, 5, h):
                zs = np.linspace(z - h / 2, z + h / 2, max(2, int(h / 12))); P = S.surface(side, 0 * zs + uu, zs)
                _, t, up, nn = S.frame(side, uu, z)
                for a, b in zip(P[:-1], P[1:]): d = b - a; L = np.linalg.norm(d); B.add((a + b) / 2 + nn * 1.6, t, d / L, nn, (2.6, L + .6, 6.5), STONE)
    def ledge(S, side, u, z, w):
        n = max(2, int(w / 11))
        for k in range(n):
            uu = u + (k - n / 2) * 11
            if r.random() < .12 or not flat_area(S, side, uu, z, 10, 6): continue
            p, t, up, nn = S.frame(side, uu, z); B.add(p + nn * 2.2, t, up, nn, (11.2, 2.2, 6.4), STONE)
            if r.random() < .5: B.add(p + nn * 3.6 + up * 2.4, t, up, nn, (r.uniform(2, 7), 3.0, 3.0), STONE if r.random() < .7 else DARK)
    def intake_bank(S, side, u, z, w, h):
        """Recessed pressurized air-intake / cooling louver bay with cheek walls & dark horizontal slats."""
        if not flat_area(S, side, u, z, w + 6, h + 6): return
        p, t, up, nn = S.frame(side, u, z)
        # Cheek walls + top/bottom lintels catching crisp 12.5 deg raking shadows
        for k in (-1, 1):
            B.add(p + t * k * (w / 2 + 1.8) + nn * 3.0, t, up, nn, (3.6, h + 4.0, 9.5), STONE)
        B.add(p + up * (h / 2 + 1.8) + nn * 3.4, t, up, nn, (w + 7.2, 3.6, 10.5), STONE)
        B.add(p - up * (h / 2 + 1.6) + nn * 2.4, t, up, nn, (w + 7.2, 3.2, 8.2), STONE)
        B.add(p + nn * .4, t, up, nn, (w, h, 2.0), DARK)
        ns = max(4, int(h / 4.2))
        for j in range(ns):
            zz = (j + .5) / ns * h - h / 2
            B.add(p + up * zz + nn * 2.8, t, up, nn, (w - 1.2, 1.3, 6.2), STONE if j % 2 == 0 else DARK)
        if r.random() < .42:
            B.add(p - up * (h * .35) + nn * 1.8, t, up, nn, (w * .45, 1.1, 1.4), LIT)
    def lift_spine(S, side, u, z, h):
        """Tall exterior structural elevator truss / conduit spine climbing the battered mid-flank."""
        if not flat_area(S, side, u, z, 14, h): return
        zs = np.linspace(z - h / 2, z + h / 2, max(4, int(h / 16)))
        P = S.surface(side, 0 * zs + u, zs)
        _, t, up, nn = S.frame(side, u, z)
        for a, b in zip(P[:-1], P[1:]):
            d = b - a; L = np.linalg.norm(d); mid = (a + b) / 2
            for k in (-1, 1):
                B.add(mid + t * k * 3.8 + nn * 2.4, t, d / L, nn, (2.2, L + .5, 7.2), STONE)
            B.add(mid + nn * 1.4, t, d / L, nn, (5.2, L + .4, 3.4), DARK)
            B.add(mid + nn * 4.4, t, up, nn, (10.5, 1.8, 3.2), STONE)
        # Warm lit service cab + intermediate landing balcony
        cidx = r.randint(1, len(P) - 2)
        B.add(P[cidx] + nn * 4.2, t, up, nn, (4.8, 6.2, 4.6), DARK)
        B.add(P[cidx] + nn * 6.5, t, up, nn, (3.2, 1.6, 1.0), LIT)
    def sensor_balcony(S, side, u, z, w):
        """Cantilevered radar/communications deck & vertical antenna masts breaking flat mid-flanks."""
        if not flat_area(S, side, u, z, w + 4, 24): return
        p, t, up, nn = S.frame(side, u, z)
        d = w * .52
        B.add(p + nn * (d / 2), t, up, nn, (w, 2.4, d + 3.0), STONE)
        for k in (-1, 1):
            B.add(p + t * k * (w * .38) + nn * (d * .35) - up * 5.2, t, up, nn, (2.2, 10.0, d * .7), STONE)
            B.add(p + t * k * (w * .32) + nn * (d * .75) + up * 9.0, t, up, nn, (1.2, 16.0, 1.2), DARK)
        B.add(p + nn * (d * .42) + up * 4.2, t, up, nn, (w * .45, 6.2, d * .55), STONE)
        B.add(p + nn * (d * .72) + up * 4.6, t, up, nn, (w * .30, 1.3, 1.2), LIT)
    for S, side, clusters in slabs:
        L = S.length(side)
        for _ in range(clusters):
            u, z = r.uniform(.07, .93) * L, S.H * r.betavariate(1.22, 1.18) * .94; k = r.random()
            if k < .28: windows(S, side, u, z, r.randint(5, 16), r.choice((1, 1, 2, 2)))
            elif k < .44: intake_bank(S, side, u, z, r.uniform(18, 36), r.uniform(16, 32))
            elif k < .58: pad(S, side, u, z, r.uniform(22, 42)); windows(S, side, u + r.uniform(-35, 35), z + r.uniform(16, 26), r.randint(4, 8), 1)
            elif k < .70: lift_spine(S, side, u, z, r.uniform(85, 210))
            elif k < .80: fins(S, side, u, z, r.randint(3, 6), r.uniform(36, 115))
            elif k < .89: sensor_balcony(S, side, u, z, r.uniform(16, 28))
            else: ledge(S, side, u, z, r.uniform(55, 175)); windows(S, side, u, z + 7, r.randint(5, 11), 1)

def citadel(col, quality='local'):
    cell = QUALITY[quality]['cit_cell']
    mats = [_stone(), flat('Citadel_Void', (.022, .018, .015), .95), _glow(), flat('Citadel_RoofSand', (.36, .25, .15), .97), _beacon('Citadel_Beacon_A', 6), _beacon('Citadel_Beacon_B', 24), flat('Citadel_Window', (.05, .04, .03), .6, emit=(1.0, .55, .22), strength=1.5)]
    #            name        centre        w     d    z0    z1    batter(left,right,front,back)
    core   = Slab('Core',   (45, 68),     950,  614,  258, 1240, (.235, .27, .16, .14), 31)
    slab_n = Slab('SlabN',  (-332, -196), 326,  364,  246, 1300, (.215, -.10, .165, .0), 12, chips=1.25)
    slab_f = Slab('SlabF',  (-332, 216),  326,  340,  246, 1262, (.215, -.10, .0, .165), 13, visible=(LEFT, FRONT), chips=1.25)
    prow   = Slab('Prow',   (92, -126),   404,  470,  252, 1360, (.03, .20, .182, .02), 14, chips=1.1)
    should = Slab('Shoulder', (410, -84), 340,  500,  244,  985, (.02, .285, .185, .02), 15, chips=1.2)
    crown  = Slab('Crown',  (120, 150),   300,  300, 1180, 1338, (.05, .22, .0, .1), 16)
    waist  = Slab('Waist',  (-6, 30),     912,  650,  196,  270, (.0,) * 4, 17, chips=0)
    # feet: the plinth is broken into separate flared toes under each slab, as in D1, instead of one toy pedestal. Each toe must stay wider than the slab it carries or the tower reads as a lampshade
    foot_n = Slab('FootN',  (-405, -232), 470,  404,  -70,  214, (.33, .10, .34, .02), 18, chips=1.6, round_=(5, 10))
    foot_f = Slab('FootF',  (-405, 236),  470,  392,  -70,  206, (.33, .10, .02, .34), 19, visible=(LEFT, FRONT), chips=1.6, round_=(5, 10))
    foot_p = Slab('FootP',  (98, -250),   452,  420,  -70,  222, (.05, .08, .31, .02), 20, chips=1.6, round_=(5, 10))
    foot_r = Slab('FootR',  (508, -160),  446,  520,  -70,  208, (.04, .36, .33, .05), 21, chips=1.6, round_=(5, 10))
    back   = Slab('PlinthBack', (30, 90), 1060, 640,  -70,  200, (.30, .30, .05, .30), 22, chips=.4)
    S = [core, slab_n, slab_f, prow, should, crown, waist, foot_n, foot_f, foot_p, foot_r, back]
    # -- monumental seams (few, very deep)
    for T, side, f, w, d, z0, z1 in ((core, FRONT, .735, 44, -74, 0, 982), (core, FRONT, .245, 40, -66, 0, 982), (prow, FRONT, .36, 34, -58, 118, 1108), (should, FRONT, .52, 30, -52, 0, 640)):
        a = w / T.length(side) / 2; T.cut(side, f - a, f + a, z0 - 2, z1 + 2, d, STONE, .55); T.cut(side, f - a * .35, f + a * .35, z0 - 2, z1 + 2, d - 22, DARK)
    # -- the two great pour breaks that ring every slab at the same height (D1), plus dark overhang shadow below them
    for zw, h, d in ((596, 9, -13), (1040, 8, -11)):
        for T in (core, slab_n, slab_f, prow, should):
            if 20 < zw - T.z0 < T.H - 40: T.ring(zw - T.z0, zw - T.z0 + h, d)
    a = 19 / prow.length(FRONT); prow.cut(FRONT, .165 - a * 1.5, .165 + a * 1.5, 14, 268, -9, STONE, .5); prow.cut(FRONT, .165 - a, .165 + a, 20, 250, -66, DARK)      # the tall gate slot of D1
    # -- courses
    for T, side, lo, hi, pool in ((core, FRONT, 38, 62, 9), (core, LEFT, 40, 66, 6), (slab_n, LEFT, 36, 60, 4), (slab_n, FRONT, 36, 60, 4), (slab_f, LEFT, 36, 60, 4), (slab_f, FRONT, 40, 60, 3), (prow, FRONT, 40, 64, 5), (prow, LEFT, 40, 64, 4), (should, FRONT, 34, 58, 4), (should, LEFT, 40, 60, 3),
                                  (foot_n, LEFT, 34, 52, 4), (foot_n, FRONT, 34, 52, 4), (foot_f, LEFT, 34, 52, 4), (foot_p, FRONT, 34, 52, 5), (foot_r, FRONT, 34, 52, 4), (back, LEFT, 40, 60, 3)): T.courses(side, lo, hi, pool)
    # -- hangars: (slab, face, centre fraction, sill z above the slab base, width, height, depth)
    hang = [(prow, FRONT, .60, 26, 128, 78, 96), (core, FRONT, .865, 420, 86, 46, 70), (foot_p, FRONT, .52, 126, 150, 70, 90), (foot_n, LEFT, .52, 122, 92, 48, 70), (slab_n, FRONT, .52, 356, 74, 40, 60), (foot_r, FRONT, .42, 128, 88, 44, 64)]
    for T, side, f, z, w, h, d in hang:
        a = w / T.length(side) / 2; q = 16 / T.length(side); T.cut(side, f - a - q, f + a + q, z - 12, z + h + 20, -15, STONE, .95); T.cut(side, f - a, f + a, z, z + h, -d, GLOW, .9)
    # -- access galleries: long shadow slots, never stacked (stacked bands read as a sandcrawler grille)
    for T, side, f0, f1, z in ((core, FRONT, .30, .52, 214), (core, FRONT, .78, .95, 676), (prow, FRONT, .44, .90, 742), (slab_n, LEFT, .18, .70, 468), (slab_f, LEFT, .30, .86, 206), (should, FRONT, .10, .46, 512), (slab_n, FRONT, .16, .80, 850)): T.cut(side, f0, f1, z, z + 9, -10, DARK, .5)
    VV, FF, MM, AT, off = [], [], [], {}, 0
    for T in S:
        v, f, m, a = T.build(cell); VV.append(v); FF.append(f + off); MM.append(m); off += len(v)
        for k, q in a.items(): AT.setdefault(k, []).append(q)
    root = _mesh('Citadel', np.concatenate(VV), np.concatenate(FF), mats, col, np.concatenate(MM), {k: np.concatenate(v) for k, v in AT.items()}, smooth_deg=32)
    # -- greeble (V3: 3x denser kilometer-scale intake louvers, lift spines, balconies, pads & windows across mid-height flanks)
    B = Boxes(); _details([(core, FRONT, 26), (slab_n, LEFT, 22), (slab_n, FRONT, 20), (slab_f, LEFT, 18), (prow, FRONT, 30), (should, FRONT, 18), (foot_n, LEFT, 10), (foot_n, FRONT, 10), (foot_f, LEFT, 10), (foot_p, FRONT, 14), (foot_r, FRONT, 10)], B)
    r = random.Random(77)
    for z in (330, 452, 640, 706, 905, 1120):                                   # bridges and service mains inside the great flute between the sunlit slabs
        x = -332 - 163 + .215 * (z - 246) + r.uniform(18, 34); B.add((x, 17, z), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (74, r.uniform(5, 9), r.uniform(9, 15)), STONE); B.add((x - 5, 17, z + 7), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (74, 1.2, 1.2), DARK)
    for y in (-8, 3, 30, 39):
        for z in np.arange(250, 1230, 24): B.add((-332 - 163 + .235 * (z - 246) + 58, y, z), (0, 1, 0), (.22, 0, .975), (-1, 0, 0), (r.choice((3, 4.5)), 25, 5), STONE)
    for T, side, f, z, w, h, d in hang:                                         # deck lips, parked craft and gantries: something to be 78 m tall next to
        L = T.length(side); p = T.base(side, np.array([f * L]), np.array([z]), np.array([0.0]))[0]; nn = np.array({FRONT: (0, -1, 0), LEFT: (-1, 0, 0)}[side], float); t = np.cross((0, 0, 1), nn) * -1; up = (0, 0, 1)
        B.add(p + nn * 4 - np.array(up) * 1.6, t, up, nn, (w + 26, 3.4, 26), STONE)
        for k in range(int(w / 11)): B.add(p + t * ((k + .5) * 11 - w / 2) + nn * 15.5 + np.array((0, 0, .8)), t, up, nn, (1.1, .9, 1.1), LIT)
        for _ in range(3): B.add(p + t * r.uniform(-.42, .42) * w - nn * r.uniform(6, d * .5) + np.array((0, 0, 4)), t, up, nn, (r.uniform(9, 20), r.uniform(5, 11), r.uniform(9, 22)), DARK)
        for k in (-1, 1): B.add(p + t * k * w * .30 - nn * d * .25 + np.array((0, 0, h * .5)), t, up, nn, (3.2, h, 5), DARK)
        B.add(p - nn * d * .2 + np.array((0, 0, h * .8)), t, up, nn, (w * .98, 3, 4), DARK)
    # -- crown: masts, blockhouses, beacons on the real corners
    def tip(T, sx, sy, m, mast=0.0):
        X, Y = T.X(1.0), T.Y(1.0); p = np.array([X[0] + 9 if sx < 0 else X[1] - 9, Y[0] + 9 if sy < 0 else Y[1] - 9, T.z1 - 2.0])
        if mast: B.add(p + (0, 0, mast / 2), (1, 0, 0), (0, 0, 1), (0, 1, 0), (2.2, mast, 2.2), DARK); [B.add(p + (0, 0, mast * q), (1, 0, 0), (0, 0, 1), (0, 1, 0), (9 * (1 - q) + 2, 1.0, 1.4), DARK) for q in (.35, .55, .75)]
        else: B.add(p + (0, 0, 2.5), (1, 0, 0), (0, 0, 1), (0, 1, 0), (6, 7, 6), STONE)
        B.add(p + (0, 0, (mast or 6) + 1.6), (1, 0, 0), (0, 0, 1), (0, 1, 0), (3.0, 3.0, 3.0), m)
    tip(prow, -1, -1, RED_A, 52); tip(prow, 1, -1, RED_B); tip(slab_n, -1, -1, RED_B); tip(slab_f, -1, 1, RED_A, 34); tip(core, 1, -1, RED_A); tip(should, 1, -1, RED_B); tip(should, -1, -1, RED_A)
    for T, n in ((prow, 9), (slab_n, 6), (slab_f, 5), (core, 9), (should, 6)):
        X, Y = T.X(1.0), T.Y(1.0)
        for _ in range(n): h = r.uniform(5, 19); B.add((r.uniform(X[0] + 20, X[1] - 20), Y[0] + r.uniform(12, 60), T.z1 - 9 + h / 2), (1, 0, 0), (0, 0, 1), (0, 1, 0), (r.uniform(10, 44), h, r.uniform(10, 30)), STONE)
        for _ in range(2): h = r.uniform(16, 46); B.add((r.uniform(X[0] + 14, X[1] - 14), Y[0] + r.uniform(10, 30), T.z1 - 9 + h / 2), (1, 0, 0), (0, 0, 1), (0, 1, 0), (1.5, h, 1.5), DARK)
    gre = B.build('Citadel_Detail', mats, col)
    # -- outer bastions that seat the mass in the city haze
    bast = []
    for k, (x, y, w, d, h) in enumerate([(-690, -470, 170, 150, 150), (620, -560, 190, 150, 205), (-250, -640, 250, 120, 118), (330, -650, 140, 110, 92), (-760, 40, 150, 280, 172), (860, -300, 170, 210, 140)]):
        T = Slab(f'Bastion{k}', (x, y), w, d, -70, h, (.17, .17, .17, .10), 40 + k, chips=1.4, round_=(3, 6)); T.courses(FRONT, 26, 40, 3); T.courses(LEFT, 26, 40, 3)
        T.cut(FRONT, .40, .56, 90, h + 40, -13, DARK, .6); v, f, m, a = T.build(cell * 1.2); bast.append(_mesh(f'Citadel_Bastion_{k}', v, f, mats, col, m, a, smooth_deg=32))
    parts = [root, gre] + bast
    for o in parts: o.location = CIT_LOC; o.rotation_euler = (0, 0, CIT_YAW)
    print('[citadel] polys', {o.name: len(o.data.polygons) for o in parts}, 'total', sum(len(o.data.polygons) for o in parts)); return parts

# ---------------------------------------------------------------- air traffic
def _ship_mats():
    def hull(name, base, wear):
        m = bpy.data.materials.new(name); m.node_tree.nodes.clear(); g = G(m.node_tree); out = g.n('ShaderNodeOutputMaterial'); b = g.n('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0], out.inputs[0])
        p = g.n('ShaderNodeTexCoord').outputs['Object']; geo = g.geo(); n = g.noise(p, .55, 7, .68); st = g.noise(g.vmap(p, (.12, 1, 1)), 1.4, 5, .7)      # streaks trail aft along the airflow
        c = g.mix(g.ramp(n, .35, .68), (*[q * .62 for q in base], 1), (*[q * 1.35 for q in base], 1)); c = g.mix(g.mul(g.ramp(st, .5, .75), .6), c, (*[q * .38 for q in base], 1))
        c = g.mix(g.mul(g.sub(1.0, g.ramp(g.ao(3.0, 4), .3, .95)), .8), c, (.018, .015, .012, 1)); c = g.mix(g.mul(g.ramp(g.xyz(geo['Normal'])[2], .25, .9), wear), c, (*DUST, 1))
        g.set(b.inputs['Base Color'], c); g.set(b.inputs['Roughness'], g.ramp(n, .3, .7, .48, .82)); b.inputs['Metallic'].default_value = .35
        bp = g.n('ShaderNodeBump'); bp.inputs['Distance'].default_value = .10; g.set(bp.inputs['Height'], g.noise(p, 2.2, 6, .7)); g.set(b.inputs['Normal'], bp.outputs[0]); return m
    blade = bpy.data.materials.new('Ship_Blade'); b = next(n for n in blade.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.10, .085, .068, 1); b.inputs['Roughness'].default_value = .45; b.inputs['Alpha'].default_value = .92
    return [hull('Ship_Hull', (.135, .112, .086), .45), hull('Ship_Dark', (.040, .035, .030), .18), flat('Ship_Engine', (.03, .02, .015), .6, emit=(1.0, .50, .20), strength=1.6), blade]

def _loft(prof, n, L, M=0, sq=.55):
    """Superellipse loft along X. prof rows: (x, half width, half height, z) in hull lengths. sq<1 squares the section off."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n; c, s_ = np.cos(th), np.sin(th); V = []
    for x, ry, rz, zc in prof: V.append(np.stack([0 * th + x * L, np.sign(c) * np.abs(c) ** sq * ry * L, zc * L + np.sign(s_) * np.abs(s_) ** sq * rz * L], -1))
    k = len(prof); i = np.arange(k - 1)[:, None] * n + np.arange(n)[None, :]; j = np.arange(k - 1)[:, None] * n + (np.arange(n) + 1)[None, :] % n; return np.concatenate(V), np.stack([i, i + n, j + n, j], -1).reshape(-1, 4)

def _hauler(L, seed):
    """Heavy lifter: tall blunt stern, low chisel bow, one container slung in a visible gap below. Freight, not a blimp."""
    r = random.Random(seed); B = Boxes(); X, Y, Z = np.eye(3); prof = [(-.50, .085, .034, .012), (-.485, .120, .050, .010), (-.30, .135, .054, .008), (-.05, .138, .046, .004), (.24, .130, .036, .0), (.40, .112, .025, -.005), (.475, .088, .013, -.012), (.50, .070, .006, -.016)]
    V, F = _loft(prof, 28, L, sq=.34); px = [p[0] for p in prof]; hw = lambda x: np.interp(x, px, [p[1] for p in prof]) * L; top = lambda x: np.interp(x, px, [p[3] + p[2] for p in prof]) * L; bot = lambda x: np.interp(x, px, [p[3] - p[2] for p in prof]) * L
    add = lambda c, sz, m=0, tp=1.0: B.add(c, X, Y, Z, sz, m, tp)
    for x, l, w, h in ((-.335, .20, .15, .030), (-.375, .085, .085, .060), (-.36, .035, .050, .078), (-.08, .16, .07, .012)): add((x * L, .008 * L, top(x) + h * L / 2 - .4), (l * L, w * L, h * L), 0, .84)      # stepped, off-centre deckhouse
    zc = bot(-.08) - .040 * L; add((-.035 * L, 0, zc), (.50 * L, .160 * L, .040 * L), 1, .97)
    for x in (-.24, -.09, .06, .18): add((x * L, 0, (zc + bot(x)) / 2 + .01 * L), (.012 * L, .110 * L, .060 * L), 1)
    for x in np.arange(-.27, .21, .034): add((x * L, 0, zc), (.0035 * L, .166 * L, .044 * L), 0)                                     # container ribs
    for sy in (-1, 1):
        add((-.36 * L, sy * (hw(-.36) + .012 * L), -.004 * L), (.22 * L, .030 * L, .040 * L), 0, .86); add((-.480 * L, sy * (hw(-.36) + .012 * L), -.004 * L), (.028 * L, .022 * L, .026 * L), 1); B.add((-.4945 * L, sy * (hw(-.36) + .012 * L), -.004 * L), Y, Z, -X, (.014 * L, .012 * L, .1), 2)
    for _ in range(320):                                                       # pipework, hatches, vents: small, many, uneven
        x = r.uniform(-.47, .36); y = r.uniform(-.85, .85) * hw(x); up = r.random() < .75; l, w, h = r.uniform(.4, 3.4), r.uniform(.3, 1.4), r.uniform(.25, 1.1); add((x * L, y, top(x) if up else bot(x)), (l, w, h), 0 if r.random() < .6 else 1)
    for _ in range(110): x = r.uniform(-.46, .34); add((x * L, r.choice((-1, 1)) * hw(x) * .985, np.interp(r.random(), [0, 1], [bot(x), top(x)]) * .7), (r.uniform(.6, 5), .8, r.uniform(.25, 1.0)), 1 if r.random() < .5 else 0)
    for x, h in ((-.39, .075), (-.35, .050), (.12, .030)): add((x * L, r.uniform(-.01, .02) * L, top(x) + .05 * L + h * L / 2), (.30, .30, h * L + .05 * L), 1)
    return V, F, B

def _thopter(L, seed):
    r = random.Random(seed); B = Boxes(); X, Y, Z = np.eye(3)
    V, F = _loft([(-.62, .003, .004, .040), (-.44, .007, .008, .034), (-.22, .013, .015, .024), (-.08, .036, .040, .008), (.06, .052, .058, .000), (.18, .050, .054, -.006), (.28, .036, .038, -.018), (.36, .015, .016, -.030), (.385, .005, .005, -.036)], 20, L, sq=.78)
    add = lambda c, sz, m=0, tp=1.0: B.add(np.array(c) * L, X, Y, Z, tuple(q * L for q in sz), m, tp)
    for s in (-1, 1): add((.02, s * .082, .020), (.17, .034, .040), 0, .8); add((-.085, s * .082, .020), (.02, .026, .028), 1); add((-.55, s * .036, .050), (.055, .060, .004), 0); add((.06, s * .058, -.105), (.010, .008, .075), 1); add((.05, s * .062, -.143), (.13, .010, .006), 1)
    add((.25, 0, .034), (.10, .060, .020), 1, .6); add((.0, 0, .078), (.16, .05, .020), 1, .7); add((.34, 0, -.060), (.05, .014, .014), 1)
    for _ in range(70): x = r.uniform(-.16, .24); s = r.choice((-1, 1)); add((x, s * r.uniform(.030, .066), r.uniform(-.05, .06)), (r.uniform(.006, .03), r.uniform(.006, .02), r.uniform(.004, .014)), 1 if r.random() < .55 else 0)
    return V, F, B

def _blade_mesh(L, mats):
    """Dragonfly wing: root spar at the origin along +Y, 1% thick, chord tapering to nothing."""
    n = 9; t = np.linspace(0, 1, n); ch = L * .026 * np.interp(t, [0, .12, .6, .92, 1], [.35, .95, 1.0, .55, .10]); y = t * L * .78; z = -.035 * L * t ** 2; sw = -.03 * L * t ** 1.5
    V = np.concatenate([np.stack([sw + ch * a, y, z + b * L * .0012 * (1.2 - t)], -1) for a, b in ((-.7, 0), (0, 1), (.4, 0), (0, -1))]); F = []
    for a in range(4):
        b = (a + 1) % 4; F += [(a * n + i, a * n + i + 1, b * n + i + 1, b * n + i) for i in range(n - 1)]
    me = bpy.data.meshes.new('Ship_BladeMesh'); me.from_pydata(V.tolist(), [], F); me.materials.append(mats[3]); me.update(); return me

def _drift(f, seed, amp):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.283, 3); t = np.asarray(f, float) / 24; return amp * sum(w * np.sin(2 * np.pi * q * t + p) for q, w, p in zip((.09, .17, .37), (1, .6, .25), ph)) / 1.85

# V3 Living Sky Traffic: includes a colossal 132m Hero Imperial Drop-Ship descending smoothly into the main glowing Citadel hangar
# PLUS two closer banking flapping ornithopters sweeping across the sunlit megacity canyon!
SHIPS = [
    # High-altitude heavy Imperial freighters & patrol craft
    ((-520, 1650, 560), (-160, 1740, 590), 'hauler', 64, 'cruise'),
    ((480, 1450, 460), (180, 1540, 480), 'thopter', 27, 'cruise'),
    ((-260, 2150, 790), (110, 2240, 815), 'hauler', 92, 'cruise'),
    ((-320, 1200, 390), (-80, 1280, 410), 'thopter', 23, 'cruise'),
    ((280, 1980, 945), (530, 2060, 965), 'hauler', 78, 'cruise'),
    ((-650, 2350, 680), (-340, 2400, 700), 'thopter', 30, 'cruise'),
    # HERO DESCENDING IMPERIAL DROP-SHIP banking cleanly in front of the sunlit Citadel flank toward the glowing main hangar!
    ((-340, 1960, 680), (220, 2660, 398), 'hauler', 132, 'approach'),
    # TWO CLOSER MIDGROUND FLAPPING ORNITHOPTERS sweeping dynamically over the sunlit canyon city
    ((-235, 810, 238), (185, 920, 274), 'thopter', 22, 'bank'),
    ((230, 1050, 295), (-145, 1160, 326), 'thopter', 19, 'bank'),
    # Distant high escort banking near the right Citadel shoulder
    ((640, 2420, 820), (310, 2540, 760), 'thopter', 28, 'cruise'),
]

def ships(col):
    M = _ship_mats(); out = []; F_ = list(range(-3, 245, 4))
    for i, (p0, p1, kind, L, mode) in enumerate(SHIPS):
        V, F, B = (_hauler if kind == 'hauler' else _thopter)(L, 60 + i); n = len(V); V = np.concatenate([V, np.array(B.V)]); F = np.concatenate([F, np.array(B.F) + n]); mi = np.concatenate([np.zeros(len(F) - len(B.M), int), np.array(B.M)])
        o = _mesh(f'Ship_{i}', V, F, M, col, mi, smooth_deg=30); o.rotation_mode = 'XYZ'; p0, p1 = np.array(p0, float), np.array(p1, float); yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); heavy = kind == 'hauler'; f = np.array(F_, float); t = (f - 1) / 239
        if mode == 'approach':
            # Decelerating smooth descent arc toward the glowing hangar lip with realistic landing flare
            tc = np.clip(t, 0.0, 1.0)
            e = tc * (1.35 - 0.35 * tc)
            P = p0 + (p1 - p0) * e[:, None]
            P[:, 2] += 42.0 * np.sin(np.pi * tc)  # gentle gliding descent arc
            bank = np.radians(-6.5) * np.sin(np.pi * tc) + _drift(f, 100 + i, math.radians(.6))
            nose = np.radians(-4.0 + 7.5 * (tc ** 1.4)) + _drift(f, 110 + i, math.radians(.3))
            yw = _drift(f, 120 + i, math.radians(.4))
        elif mode == 'bank':
            # Sweeping canyon patrol curve with organic banking roll
            tc = np.clip(t, 0.0, 1.0)
            P = p0 + (p1 - p0) * t[:, None]
            P[:, 1] += 45.0 * np.sin(np.pi * tc)
            P[:, 2] += 14.0 * np.sin(2.0 * np.pi * tc) + _drift(f, 80 + i, 1.8)
            bank = np.radians(14.0 if p1[0] > p0[0] else -14.0) * np.sin(np.pi * tc) + _drift(f, 100 + i, math.radians(3.5))
            nose = _drift(f, 110 + i, math.radians(2.2))
            yw = np.radians(8.0 * np.cos(np.pi * tc)) + _drift(f, 120 + i, math.radians(1.6))
        else:
            P = p0 + (p1 - p0) * t[:, None]; P[:, 2] += _drift(f, 80 + i, .35 if heavy else 1.5); P[:, 1] += _drift(f, 90 + i, .4 if heavy else 1.2)
            bank, nose, yw = _drift(f, 100 + i, math.radians(.9 if heavy else 4.5)), _drift(f, 110 + i, math.radians(.4 if heavy else 2.0)), _drift(f, 120 + i, math.radians(.4 if heavy else 1.6))
        for k, fr in enumerate(F_): o.location = P[k]; o.rotation_euler = (bank[k], math.radians(1.0 if heavy else 4.0) + nose[k], yaw + yw[k]); o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
        _linear(o); out.append(o)
        if not heavy:                                                          # four wing pairs beating a couple of frames per cycle; the 180-degree shutter turns them into a shimmer
            me = _blade_mesh(L, M)
            for s in (-1, 1):
                for q, sw in enumerate((-.62, -.24, .14, .50)):
                    b = bpy.data.objects.new(f'Ship_{i}_Blade_{q}{"L" if s < 0 else "R"}', me); col.objects.link(b); b.parent = o; b.location = ((.075 - q * .045) * L, s * .085 * L, .040 * L); b.scale = (1, s, 1)
                    base = math.radians(9 + 5 * q); amp = math.radians(8); per = 2.7; ph = q * .55
                    for df, sg in ((0, -1), (per / 2, 1), (per, -1)): b.rotation_euler = (s * (base + sg * amp), 0, -s * sw); b.keyframe_insert('rotation_euler', frame=1 + ph + df)
                    _linear(b)
                    for l in b.animation_data.action.layers:
                        for st in l.strips:
                            for cb in st.channelbags:
                                for fc in cb.fcurves: fc.modifiers.new('CYCLES')
    print('[ships] polys', sum(len(o.data.polygons) for o in out)); return out
