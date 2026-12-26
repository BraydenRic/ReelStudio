"""Hero figure: a Fremen seen from behind. Cloth solve (heavy cloak + hooded mantle + belted tunic) over a posed body, two analytic wind sashes, then
hard gear (stillsuit harness, water-catch pack, hose, bracers, boots) fitted onto the cached cloth.

Bake:  blender -b --factory-startup -P figure.py -- --bake [--out DIR] [--frames 240] [--cell 0.019] [--sash-only]
Use :  figure.place(FIG_CACHE, collection)           # local axes: +X screen right, +Y away from camera, z=0 = soles
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # Blender does not add the script folder itself
import bpy, math, struct, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from config import *
from kernel import fbm, smooth, mesh_obj

PAD = 2                                                                   # extra cached frames each side so motion blur at f1/f240 samples real motion
BELT_Z = 1.015
# ------------------------------------------------------------------ pose: weight on the left leg, right leg eased out, shoulders countering the hips
J = dict(hipL=(-.088, 0, .925), kneeL=(-.104, .030, .505), ankL=(-.112, -.020, .115), hipR=(.088, 0, .905), kneeR=(.150, .095, .490), ankR=(.195, .070, .115),
         shL=(-.178, -.012, 1.378), elL=(-.258, -.045, 1.120), wrL=(-.234, .085, .905), shR=(.182, -.012, 1.360), elR=(.266, -.030, 1.105), wrR=(.292, .080, .888))
FOOT = dict(L=((-.112, -.020), 8.0), R=((.195, .070), -24.0))              # ankle xy, toe-out in degrees (+ = toward screen left)
MATS = ('cloak', 'mantle', 'tunic')

# ------------------------------------------------------------------ geometry helpers
def _capsule(a, b, r0, r1, n=20, m=8):
    a, b = np.array(a, float), np.array(b, float); w = b - a; w /= max(np.linalg.norm(w), 1e-9); u = np.cross(w, [0, 1, 0] if abs(w[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(w, u)
    rows = [(a + w * math.sin(t) * r0, r0 * math.cos(t)) for t in np.linspace(-math.pi / 2, 0, m)] + [(b + w * math.sin(t) * r1, r1 * math.cos(t)) for t in np.linspace(0, math.pi / 2, m)]
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([c + np.outer(np.cos(th), u) * max(r, 1e-4) + np.outer(np.sin(th), v) * max(r, 1e-4) for c, r in rows]); return V, _grid(len(rows), n, wrap=True)
def _grid(ni, nj, wrap=False):
    """Quads of an ni x nj vertex grid (row-major); wrap closes the j direction."""
    i, j = np.meshgrid(np.arange(ni - 1), np.arange(nj if wrap else nj - 1), indexing='ij'); k = (j + 1) % nj; return np.stack([i * nj + j, i * nj + k, (i + 1) * nj + k, (i + 1) * nj + j], -1).reshape(-1, 4)
def _spline(P, n):
    """Catmull-Rom through control points, resampled to n points."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 1 - 1e-9, n); i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def _tube(path, radii, n=32, m=60, wrinkle=0.0, wf=(26, 2.2), seed=0, squash=(1, 1)):
    """Swept tube. wrinkle = metres of compression folds: tight along the limb, long around it, which is how sleeves really bunch."""
    C = _spline(path, m); R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(radii)), radii); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [0, 1, .13]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T, u)
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); r = np.repeat(R[:, None], n, 1)
    if wrinkle:
        q = np.stack([np.repeat(s, n) * wf[0], np.tile(np.cos(th), m) * wf[1], np.tile(np.sin(th), m) * wf[1]], 1); f = fbm(q, 1.0, 4, seed); r = r + (wrinkle * (1 - 2 * np.abs(f)) + wrinkle * .8 * fbm(q * [.35, .7, .7], 1.0, 2, seed + 5)).reshape(m, n)
    V = (C[:, None, :] + (np.cos(th)[None, :, None] * u[:, None, :] * squash[0] + np.sin(th)[None, :, None] * v[:, None, :] * squash[1]) * r[..., None]).reshape(-1, 3)
    return V, _grid(m, n, wrap=True)
def _join(parts):
    V, F, o = [], [], 0
    for v, f in parts: V.append(v); F.append(np.asarray(f) + o); o += len(v)
    return np.concatenate(V), np.concatenate(F)

def _body(col, inflate=0.0):
    k = inflate; parts = [_capsule(J['hipL'], J['kneeL'], .085 + k, .064 + k), _capsule(J['kneeL'], J['ankL'], .064 + k, .058 + k), _capsule(J['hipR'], J['kneeR'], .085 + k, .064 + k), _capsule(J['kneeR'], J['ankR'], .064 + k, .058 + k),
        _capsule((-.055, .0, .965), (.055, .0, .950), .122 + k, .122 + k), _capsule((0, .0, 1.02), (.004, -.005, 1.30), .122 + k, .142 + k), _capsule((-.055, -.008, 1.455), (-.168, -.012, 1.372), .058 + k, .060 + k), _capsule((.055, -.008, 1.452), (.172, -.012, 1.354), .058 + k, .060 + k), _capsule((-.15, -.012, 1.36), (.15, -.012, 1.345), .072 + k, .072 + k), _capsule((0, 0, 1.44), (0, .015, 1.56), .058, .058), _capsule((0, .02, 1.645), (0, .028, 1.682), .088, .090),
        _capsule(J['shL'], J['elL'], .057 + k, .050 + k), _capsule(J['elL'], J['wrL'], .050 + k, .040 + k), _capsule(J['shR'], J['elR'], .057 + k, .050 + k), _capsule(J['elR'], J['wrR'], .050 + k, .040 + k)]
    V, F = _join(parts); b = mesh_obj('Fig_Collider', V, F, [], col, None, True); md = b.modifiers.new('vox', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .02; return b

# ------------------------------------------------------------------ garment patterns -> one cloth mesh
GUST = [(-69, .15), (-34, .65), (1, .75), (43, .50), (85, .98), (129, .55), (173, 1.05), (215, .62), (247, .90)]            # (shot frame, strength): 3.5 s swells shared by cloth wind and sashes
def gust(f):
    k, v = np.array(GUST, float).T; i = np.clip(np.searchsorted(k, f, 'right') - 1, 0, len(k) - 2); t = np.clip((f - k[i]) / (k[i + 1] - k[i]), 0, 1); return v[i] + (v[i + 1] - v[i]) * t * t * (3 - 2 * t)

def _sashes(F_):
    """Two narrow tails (neck wrap, right pack strap) as travelling waves riding the same gusts. Analytic: the cloth solver left strips this
    light either stiff or chaotic, while this is smooth, periodic-free and identical on every machine. Returns (samples, faces, uv, pin, hem)."""
    out, F, uv, pin, hem, o = [], [], [], [], [], 0; t = np.asarray(F_, float)[:, None] / 24.0; g = gust(np.asarray(F_, float))[:, None]
    for q, (root, L, wd, yaw) in enumerate((((.082, -.140, 1.512), .60, .046, -14.0), ((.146, -.270, 1.160), .46, .036, -50.0))):
        nu, nv = 5, 56; w = np.linspace(0, 1, nv)[None, :]; ds = L / (nv - 1); amp = smooth(.0, .75, w) ** .8; tau = 2 * np.pi; p = q * 2.1
        ph = np.radians(-68 + 46 * g + amp * ((30 * np.sin(tau * (1.10 * w - 1.35 * t) + p) + 13 * np.sin(tau * (2.1 * w - 2.3 * t) + 1.7 + p)) * (.55 + .5 * g)) - 10 * w)      # pitch: hangs in lulls, lifts in gusts
        ya = np.radians(yaw + amp * (20 * np.sin(tau * (.85 * w - .95 * t) + .8 + p) + 9 * np.sin(tau * (1.7 * w - 1.9 * t) + p)))
        T = np.stack([np.cos(ph) * np.cos(ya), np.cos(ph) * np.sin(ya), np.sin(ph)], -1); C = np.cumsum(T * ds, 1) - T[:, :1] * ds + np.array(root); up = np.stack([-np.sin(ph) * np.cos(ya), -np.sin(ph) * np.sin(ya), np.cos(ph)], -1); side = np.cross(T, up)
        tw = (.35 + amp * (.85 * np.sin(tau * (.75 * w - .80 * t) + 2.2 + p)))[..., None]; W = up * np.cos(tw) + side * np.sin(tw); a = ((np.linspace(0, 1, nu) - .5) * wd)[None, None, :, None] * (1 - .25 * w[..., None, None])
        out.append((C[:, :, None] + W[:, :, None] * a).reshape(len(t), -1, 3)); F.append(_grid(nv, nu) + o); ww = np.repeat(w[0], nu); uv.append(np.stack([np.tile(np.linspace(0, wd, nu), nv), ww * L], 1)); pin.append(ww < .02); hem.append((1 - ww) * L); o += nu * nv
    return np.concatenate(out, 1).astype(np.float32), np.concatenate(F), np.concatenate(uv), np.concatenate(pin), np.concatenate(hem)

def _garments(cell):
    """Each part returns grid verts, quads, metric UV, pin weight and distance to its loose hem (drives fray + dust)."""
    parts = []
    def sheet(kind, fn, nu, nv, wrap, pin, hemdist):
        U, W = np.meshgrid(np.linspace(0, 1, nu, endpoint=not wrap), np.linspace(0, 1, nv), indexing='ij'); u, w = U.ravel(), W.ravel(); P = fn(u, w); grid = P.reshape(nu, nv, 3)
        su = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(grid[:, nv // 2], axis=0), axis=1))]); sv = np.concatenate([np.zeros((nu, 1)), np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2), axis=1)], 1)
        F = _grid(nv, nu, wrap=wrap)                                        # built as (v,u) rows so wrap closes around the body
        re = (np.arange(nu * nv).reshape(nu, nv)).T.ravel()                 # map (v,u) row-major back onto the (u,v) storage order
        parts.append(dict(kind=kind, V=P, F=re[F], uv=np.stack([np.repeat(su, nv), sv.ravel()], 1), pin=np.clip(pin(P, u, w), 0, 1), hem=hemdist(u, w, sv, nu, nv)))
    ell = lambda th, rx, ry, yo, z: np.stack([np.cos(th) * rx, np.sin(th) * ry + yo, z], 1); D = np.radians

    # --- cloak: heavy, covers back and hips; only the windward edge lets tunic and left forearm show
    def cloak(u, w):
        th = D(202) + (D(368) - D(202)) * u; hem = .235 + .040 * np.sin(4.3 * u + .4) + .050 * fbm(np.stack([u * 8, 0 * u, 0 * u], 1), 1.0, 3, 41) + .07 * smooth(.85, 1.0, u) + .05 * smooth(.12, 0, u); z = 1.420 + (hem - 1.420) * w
        rx = np.interp(w, [0, .05, .16, .35, 1], [.172, .232, .298, .338, .45]); ry = np.interp(w, [0, .05, .16, .35, 1], [.098, .135, .182, .235, .40]); ph = u * 2 * np.pi * 7 + .8 * np.sin(u * 7 + .5)
        k = 1 + .155 * smooth(.04, .60, w) * (.78 + .30 * np.sin(3 * u + 1)) * np.sin(ph); th = th + .045 * smooth(.1, .8, w) * np.cos(ph); return ell(th, rx * k, ry * k, -.012 - .02 * w, z)
    def under_pack(P):                                                      # hard gear sits on this cloth: hold it still under the pack and along both shoulder straps
        x = np.abs(P[:, 0]); return np.maximum(smooth(.175, .115, x) * smooth(1.10, 1.17, P[:, 2]) * (P[:, 1] < 0), smooth(.055, .025, np.abs(x - .120)) * smooth(1.30, 1.37, P[:, 2]))
    sheet('cloak', cloak, int(2.15 / cell), int(1.10 / cell), False, lambda P, u, w: np.maximum(smooth(.075, .02, w), under_pack(P)), lambda u, w, sv, nu, nv: np.minimum((sv[:, -1:] - sv).ravel(), np.minimum(u, 1 - u) * 1.9))

    # --- hood flowing into a short shoulder mantle; cinched at the neck so head, neck and shoulders separate
    prof = np.array([(1.852, .003, .003, -.030), (1.838, .030, .036, -.030), (1.805, .068, .080, -.024), (1.760, .094, .113, -.018), (1.705, .113, .137, -.016), (1.650, .118, .149, -.022), (1.600, .118, .156, -.032), (1.560, .108, .142, -.030), (1.515, .096, .098, -.012), (1.488, .118, .106, -.012), (1.455, .180, .134, -.012), (1.415, .224, .160, -.012), (1.35, .276, .188, -.012), (1.24, .319, .222, -.016), (1.10, .354, .258, -.030)])
    up = prof[:, 0] > 1.53; prof[up, 0] = 1.53 + (prof[up, 0] - 1.53) * .92; prof[up, 1:3] *= .91                       # adult head-to-body ratio
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof[:, :3], axis=0), axis=1))]); s /= s[-1]
    def mantle(u, w):
        th = 2 * np.pi * u; back = smooth(-.2, -.9, np.sin(th)); w2 = w * (1 - .055 * fbm(np.stack([np.cos(th) * 2.2, np.sin(th) * 2.2, 0 * th], 1), 1.0, 3, 77) * smooth(.6, 1, w) - .10 * smooth(.6, 1, w) * back - .05 * smooth(.6, 1, w) * (np.cos(th) > 0))
        z, rx, ry, yo = [np.interp(w2, s, prof[:, i]) for i in range(4)]; fold = (np.sin(9 * th + 1.3 * np.sin(2 * th)) + .5 * np.sin(17 * th + 2.0)); k = 1 + .045 * fold * np.exp(-((z - 1.535) / .075) ** 2) + .060 * np.sin(8 * th + 1.1 + .7 * np.sin(3 * th)) * smooth(1.38, 1.14, z)
        P = ell(th, rx * k, ry * k, yo, z); hd = smooth(1.52, 1.59, z); out = P - np.stack([0 * z, yo, 0 * z], 1); out[:, 2] = 0; out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
        sag = np.sin((z + .075 * (1 - back) + .012 * np.sin(3 * th)) / .040 * 2 * np.pi) * np.exp(-((z - 1.600) / .046) ** 2) * (.35 + .65 * back)      # cloth piles in U-shaped swags at the nape
        crease = -np.abs(np.sin(2.5 * th + 6 * (z - 1.6) + .6)) ** .5 * smooth(1.59, 1.68, z) * smooth(1.815, 1.765, z) * .009                               # tension creases running from crown to neck
        P += out * ((.0125 * sag + crease + .020 * fbm(P * [1, 1, .55], 13, 3, 5)) * hd)[:, None]; P[:, 1] -= .026 * np.exp(-((z - 1.745) / .036) ** 2) * back      # soft peak pushed back off the crown
        c, sn = math.cos(math.radians(4.5)), math.sin(math.radians(4.5)); X, Z = P[:, 0].copy(), P[:, 2] - 1.53; P[:, 0] = np.where(hd > 0, X * (1 - hd) + (X * c + Z * sn) * hd, X); P[:, 2] = np.where(hd > 0, 1.53 + Z * (1 - hd) + (Z * c - X * sn) * hd, P[:, 2]); return P      # head tipped a few degrees: symmetry reads as a mannequin
    sheet('mantle', mantle, int(2.30 / cell), int(1.02 / cell), True, lambda P, u, w: np.maximum.reduce([smooth(1.440, 1.480, P[:, 2]) * smooth(1.555, 1.530, P[:, 2]), smooth(.035, .085, P[:, 1]) * smooth(1.50, 1.55, P[:, 2]), under_pack(P)]), lambda u, w, sv, nu, nv: (sv[:, -1:] - sv).ravel())

    # --- belted tunic skirt, slit up the back so the stride opens it
    def tunic(u, w):
        th = D(276) + 2 * np.pi * (.985 * u + .0075); hem = .565 + .035 * np.sin(2 * th + .6) + .04 * fbm(np.stack([u * 8, 0 * u, 0 * u], 1), 1.0, 3, 12); z = 1.045 + (hem - 1.045) * w; rx = np.interp(w, [0, .08, .35, 1], [.150, .158, .215, .285]); ry = np.interp(w, [0, .08, .35, 1], [.142, .150, .190, .245])
        k = 1 + .085 * smooth(.02, .5, w) * (np.sin(13 * th + 1.2 * np.sin(2 * th)) + .4 * np.sin(21 * th)); return ell(th, rx * k, ry * k, 0 * u, z)
    sheet('tunic', tunic, int(1.85 / cell), int(.55 / cell), False, lambda P, u, w: smooth(.12, .05, w), lambda u, w, sv, nu, nv: np.minimum((sv[:, -1:] - sv).ravel(), np.minimum(u, 1 - u) * 1.7))

    V, F, uv, pin, hem, kind, o = [], [], [], [], [], [], 0
    for i, p in enumerate(parts): V.append(p['V']); F.append(p['F'] + o); uv.append(p['uv'] + [i * 1.37, i * .61]); pin.append(p['pin']); hem.append(p['hem']); kind.append(np.full(len(p['F']), MATS.index(p['kind']))); o += len(p['V'])
    return [np.concatenate(q) for q in (V, F, uv, pin, hem, kind)]

# ------------------------------------------------------------------ simulation
def _cloth(o, pin, mass, bend, stiff, quality, end):
    vg = o.vertex_groups.new(name='pin')
    for i in np.flatnonzero(pin > .004): vg.add([int(i)], float(pin[i]), 'REPLACE')
    c = o.modifiers.new('cloth', 'CLOTH'); q = c.settings; q.quality = quality; q.mass = mass; q.tension_stiffness = q.compression_stiffness = stiff; q.shear_stiffness = stiff * .3; q.bending_stiffness = bend
    q.tension_damping = q.compression_damping = 8; q.shear_damping = 6; q.bending_damping = .6; q.air_damping = 1.2; q.vertex_group_mass = 'pin'; q.pin_stiffness = 1.0
    cs = c.collision_settings; cs.use_collision = True; cs.distance_min = .006; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .006; cs.self_friction = 6; c.point_cache.frame_start = 1; c.point_cache.frame_end = end

def _write(out_dir, name, D, F, uv, pin, hem, kind):
    np.savez_compressed(f'{out_dir}/{name}.npz', rest=D[PAD], faces=F, uv=uv.astype(np.float32), pin=pin.astype(np.float32), hem=hem.astype(np.float32), kind=kind.astype(np.int32), first_frame=1 - PAD)
    with open(f'{out_dir}/{name}.pc2', 'wb') as fh: fh.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, D.shape[1], 0.0, 1.0, D.shape[0])); fh.write(D.astype('<f4').tobytes())
    st = np.linalg.norm(np.diff(D, axis=0), axis=2) * 1e3; ac = np.linalg.norm(np.diff(D, n=2, axis=0), axis=2) * 1e3
    print('T %s verts %d samples %d | step max %.1f mm (99.9pct %.1f) | accel max %.1f (99.9pct %.1f) | bounds %s %s' % (name, D.shape[1], len(D), st.max(), np.percentile(st, 99.9), ac.max(), np.percentile(ac, 99.9), D.min((0, 1)).round(2), D.max((0, 1)).round(2)), flush=True)

def _calm(D):
    """1-2-1 temporal filter, twice: removes single-vertex solver chatter that would sparkle under a raking sun; swings last 40+ frames and are untouched."""
    for _ in range(2): E = D.copy(); E[1:-1] = .25 * D[:-2] + .5 * D[1:-1] + .25 * D[2:]; D = E
    return D

def _drag(D, frames):
    """Mean aerodynamic lean on top of the solve. Blender's wind only presses along cloth normals, so a cloak seen from behind never takes the
    steady sideways set real drag gives it. One smooth position-based field for every layer: neighbours move together and cannot start crossing."""
    f = np.asarray(frames, float); g = np.mean([gust(f - k) for k in range(0, 15, 2)], 0)                                      # heavy cloth lags the gust by about a third of a second
    A = (.085 + .115 * g + .15 * np.exp(-np.maximum(f + 1, 0) / 24))[:, None]                                                   # last term settles the solver's start-up swing against the wind
    h = np.clip((1.10 - D[..., 2]) / .80, 0, 1.15); dx = A * h ** 1.6 * (.35 + .65 * smooth(.05, -.15, D[..., 1])); out = D.copy(); out[..., 0] += dx; out[..., 1] -= .35 * dx; out[..., 2] += .8 * dx ** 2 / np.maximum(h, .25); return out

def bake(out_dir=FIG_CACHE, preroll=70, frames=240, cell=.019, wind=11000.0, yaw=-34.0, turb=9.0, seed=3, quality=7, sash_only=False):
    out_dir = str(out_dir); os.makedirs(out_dir, exist_ok=True); G2 = _sashes(np.arange(1 - PAD, frames + PAD + 1)); _write(out_dir, 'Fig_Sash', *G2, np.zeros(len(G2[1]), int))
    if sash_only: return
    s = bpy.context.scene; s.render.fps = 24; col = bpy.data.collections.new('FigSim'); s.collection.children.link(col); t0 = time.time(); end = preroll + frames + PAD + 1
    b = _body(col, .010); b.modifiers.new('c', 'COLLISION'); b.collision.thickness_outer = .006; b.collision.thickness_inner = .10; b.collision.cloth_friction = 12
    G1 = _garments(cell); o = mesh_obj('Fig_Cloth', G1[0], G1[1], [], col, None, True); k = (cell / .016) ** 2
    _cloth(o, G1[3], .50 * k, 1.6, 45, quality, end)                      # Blender mass is PER VERTEX, so it must follow cell area or drape changes with resolution
    a0 = preroll
    for nm, ty, st in (('W', 'WIND', wind), ('Tu', 'TURBULENCE', turb)):
        e = bpy.data.objects.new(nm, None); col.objects.link(e); e.location = (-3, 0, 1); e.rotation_euler = (0, math.radians(90), math.radians(yaw)); bpy.context.view_layer.objects.active = e; bpy.context.view_layer.update()      # field blows along local +Z -> screen right and off the back: Blender only pushes along cloth normals, so a pure side wind slides past a cloak
        with bpy.context.temp_override(object=e, active_object=e): bpy.ops.object.forcefield_toggle()
        e.field.type = ty; e.field.strength = st; e.field.seed = seed; e.field.noise = .6 if ty == 'WIND' else 0
        if ty == 'TURBULENCE': e.field.size = .8; e.field.flow = .4; e.location = (0, 0, 0); e.keyframe_insert('location', frame=1); e.location = (7, 0, 0); e.keyframe_insert('location', frame=preroll + frames)      # eddies travel downwind instead of standing still
        for f, g in GUST: e.field.strength = st * g; e.field.keyframe_insert('strength', frame=max(1, f + a0 - 1))
    s.frame_start, s.frame_end = 1, end; D = []
    for f in range(1, preroll + frames + PAD + 1):
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        if f % 25 == 0: print('T frame', f, '%.0fs' % (time.time() - t0), flush=True)
        if f >= a0 - PAD:                                                    # sample 0 == shot frame 1-PAD
            me = o.evaluated_get(dg).data; a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); D.append(a.reshape(-1, 3).copy())
    _write(out_dir, 'Fig_Cloth', _drag(_calm(np.stack(D)), np.arange(len(D)) + 1 - PAD), G1[1], *G1[2:]); print('T bake %.0fs' % (time.time() - t0), flush=True)

# ------------------------------------------------------------------ materials (all noise lives in cloth UV space: position-driven noise would swim through moving cloth)
def _fabric(name, src, color, tile, sheen=.85, translucent=.20, bleach=.0, fray=True, slub=.30, weave=.0016, dust_reach=.34):
    from mats import G, pack, tex_mean
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); g = G(nt); L = nt.links.new; P = pack(src); uv = g.n('ShaderNodeUVMap', uv_map='UVm').outputs[0]; v = g.vmap(uv, (1 / tile,) * 3)
    bw = g.n('ShaderNodeRGBToBW'); L(g.img(P['diff'], v, False), bw.inputs[0]); mean = tex_mean(P['diff']); lum = g.math('DIVIDE', bw.outputs[0], max(.02, .2126 * mean[0] + .7152 * mean[1] + .0722 * mean[2]))      # luminance only: rough_linen was photographed in blue
    lum = g.math('POWER', lum, 1.6)
    gray = g.n('ShaderNodeCombineColor'); [g.set(gray.inputs[i], lum) for i in range(3)]; c = g.mix(1.0, (*color, 1), gray.outputs[0], 'MULTIPLY')
    sl = g.math('MAXIMUM', g.ramp(g.noise(g.vmap(uv, (95, 5, 1)), 1.0, 3, .6), .50, .78), g.ramp(g.noise(g.vmap(uv, (5, 95, 1)), 1.0, 3, .6), .52, .80)); c = g.mix(g.mul(sl, slub), c, g.mix(1.0, c, (1.75, 1.62, 1.45, 1), 'MULTIPLY'))      # hand-spun slubs: the only weave scale that survives at 14 m
    wear = g.noise(uv, 5.5, 6, .66); c = g.mix(1.0, c, g.mix(g.ramp(wear, .32, .68), (.66, .62, .57, 1), (1.24, 1.20, 1.14, 1)), 'MULTIPLY')
    hem = g.attr('hem'); caked = g.mul(g.ramp(hem, .0, dust_reach, 1, 0), g.ramp(g.noise(uv, 9.0, 6, .7), .30, .66, .35, 1.0))
    if bleach: c = g.mix(g.mul(g.attr('bleach'), g.ramp(g.noise(uv, 7.0, 5, .65), .3, .65, bleach * .45, bleach)), c, (.40, .29, .185, 1))
    c = g.mix(g.mul(caked, .42), c, (*DUST, 1)); occ = g.ramp(g.ao(.11, 4), .25, .90); c = g.mix(g.sub(1.0, occ), c, g.mix(1.0, c, (.40, .33, .28, 1), 'MULTIPLY'))
    b = g.n('ShaderNodeBsdfPrincipled'); g.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .12; b.inputs['Diffuse Roughness'].default_value = .8
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .55; b.inputs['Sheen Tint'].default_value = (.72, .54, .37, 1)
    nm = g.n('ShaderNodeNormalMap', uv_map='UVm'); nm.inputs['Strength'].default_value = 1.0; L(g.img(P['nor'], v), nm.inputs['Color']); bp = g.n('ShaderNodeBump'); bp.inputs['Distance'].default_value = weave; h = g.add(g.img(P['disp'], v), g.add(g.mul(sl, .9), g.mul(g.noise(uv, 34, 5, .68), 1.6))); g.set(bp.inputs['Height'], h); L(nm.outputs[0], bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
    sh = b.outputs[0]
    if translucent:                                                         # single-sheet cloth, so low sun really passes through and lights the lee side of each fold
        t = g.n('ShaderNodeBsdfTranslucent'); g.set(t.inputs['Color'], g.mix(1.0, c, (2.1, 1.55, 1.05, 1), 'MULTIPLY')); L(bp.outputs[0], t.inputs['Normal']); mx = g.n('ShaderNodeMixShader'); mx.inputs[0].default_value = translucent; L(sh, mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    if fray:                                                                # hem dissolves into threads instead of ending on a polygon edge
        teeth = g.add(g.mul(g.noise(g.vmap(uv, (260, 14, 1)), 1.0, 3, .7), .030), g.mul(g.noise(uv, 22, 4, .7), .026)); keep = g.ramp(g.sub(hem, teeth), -.016, -.011); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.set(mx.inputs[0], keep); L(tr.outputs[0], mx.inputs[1]); L(sh, mx.inputs[2]); sh = mx.outputs[0]
    out = g.n('ShaderNodeOutputMaterial'); L(sh, out.inputs['Surface']); return m

def _leather(name, color, tile=.5, rough=(.42, .78), dust=.5, metallic=0.0, src='fabric_leather_01'):
    from mats import G, pack, tex_mean
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); g = G(nt); L = nt.links.new; P = pack(src); uv = g.n('ShaderNodeUVMap', uv_map='UVm').outputs[0]; v = g.vmap(uv, (1 / tile,) * 3); obj = g.n('ShaderNodeTexCoord').outputs['Object']
    d = g.n('ShaderNodeVectorMath', operation='DIVIDE'); L(g.img(P['diff'], v, False), d.inputs[0]); d.inputs[1].default_value = [max(.02, x) for x in tex_mean(P['diff'])]; c = g.mix(1.0, d.outputs[0], (*color, 1), 'MULTIPLY'); c = g.mix(.35, c, (*color, 1))
    scuff = g.ramp(g.noise(obj, 28, 6, .7), .52, .72); c = g.mix(g.mul(scuff, .35), c, g.mix(1.0, c, (2.2, 2.0, 1.7, 1), 'MULTIPLY')); occ = g.ramp(g.ao(.05, 4), .25, .9); c = g.mix(g.sub(1.0, occ), c, g.mix(1.0, c, (.30, .24, .20, 1), 'MULTIPLY'))
    cover = g.mul(g.math('MAXIMUM', g.mul(g.ramp(g.xyz(g.geo()['Normal'])[2], .15, .85), .8), g.ramp(g.noise(obj, 14, 6, .7), .50, .72)), dust); c = g.mix(cover, c, (*DUST, 1))
    b = g.n('ShaderNodeBsdfPrincipled'); g.set(b.inputs['Base Color'], c); g.set(b.inputs['Roughness'], g.mixf(cover, g.ramp(g.img(P['rough'], v), 0, 1, *rough, smooth=False), .95)); g.set(b.inputs['Metallic'], g.mul(g.sub(1.0, cover), metallic)); b.inputs['Specular IOR Level'].default_value = .4
    nm = g.n('ShaderNodeNormalMap', uv_map='UVm'); nm.inputs['Strength'].default_value = .9; L(g.img(P['nor'], v), nm.inputs['Color']); bp = g.n('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0025; g.set(bp.inputs['Height'], g.noise(obj, 60, 5, .65)); L(nm.outputs[0], bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
    out = g.n('ShaderNodeOutputMaterial'); L(b.outputs[0], out.inputs['Surface']); return m

# ------------------------------------------------------------------ hard gear
def _fuse(name, parts, col, voxel=.007, smooth_it=6, floor=None):
    """Union capsules into one organic solid (glove, boot) and freeze it, so nothing is remeshed at render time."""
    V, F = _join(parts); t = mesh_obj('tmp', V, F, [], col, None, True); r = t.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; k = t.modifiers.new('s', 'SMOOTH'); k.factor = .6; k.iterations = smooth_it
    bpy.context.view_layer.update(); me = t.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = np.array([list(p.vertices) + ([p.vertices[-1]] if len(p.vertices) == 3 else []) for p in me.polygons]); bpy.data.objects.remove(t)
    if floor is not None: v[:, 2] = np.maximum(v[:, 2], floor)
    return v, f
def _place_pts(V, xy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.stack([V[:, 0] * c - V[:, 1] * s + xy[0], V[:, 0] * s + V[:, 1] * c + xy[1], V[:, 2]], 1)
def _boot(col, xy, deg, knee):
    k = np.array([knee[0] - xy[0], knee[1] - xy[1]]); a = math.radians(-deg); k = np.array([k[0] * math.cos(a) - k[1] * math.sin(a), k[0] * math.sin(a) + k[1] * math.cos(a)]); top = (k[0] * .55, k[1] * .55, .335)      # shaft follows the shin
    v, f = _fuse('boot', [_capsule((0, -.055, .050), (0, -.020, .056), .040, .046), _capsule((0, -.02, .058), (0, .105, .046), .046, .046), _capsule((-.012, .10, .042), (-.004, .172, .036), .040, .033), _capsule((.014, .10, .040), (.010, .160, .036), .036, .030), _capsule((0, -.030, .07), (0, -.022, .16), .049, .054), _capsule((0, -.022, .16), top, .054, .073)], col, .0075, 5, .020)
    y = np.linspace(-.105, .222, 22); wd = np.interp(y, [-.105, -.06, .02, .10, .16, .222], [.046, .048, .043, .054, .052, .046]); n = 26; th = np.linspace(0, 2 * np.pi, n, endpoint=False); S = []
    for z, q in ((0, .97), (.010, 1.0), (.026, 1.0), (.030, .94)): S.append(np.stack([np.interp(np.sin(th) * .152 + .056, y, wd) * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .55 * q, np.sin(th) * .152 * q + .056, np.full(n, z)], 1))
    sole = (np.concatenate(S), _grid(4, n, wrap=True))
    # Continuous helical cloth puttee winding organically up the shin (kills V2's 3 stacked rubber rings!)
    nt = 132; t = np.linspace(0, 5.5 * 2 * np.pi, nt); u = np.linspace(0, 1, nt); zz = 0.112 + u * 0.205
    cx = np.where(zz > .16, top[0] * (zz - .16) / .175, 0.0)
    cy = np.where(zz > .16, top[1] * (zz - .16) / .175 - .022 * (1 - (zz - .16) / .175), -.022)
    rad = np.interp(zz, [.112, .16, .335], [.055, .058, .076]) + .0025 * np.sin(t * 2.3 + u * 9.0)
    strip = []
    for o, h in ((-.003, -.016), (.0038, -.014), (.0042, .014), (-.003, .016)):
        strip.append(np.stack([cx + np.cos(t) * (rad + o), cy + np.sin(t) * (rad + o), zz + h + .0035 * np.sin(t * 1.7)], 1))
    puttee = (np.concatenate(strip), _grid(4, nt, wrap=False))
    return (_place_pts(v, xy, deg), f), [(_place_pts(a, xy, deg), b) for a, b in (sole, puttee)]
def _hand(col, wr, el, side):
    """Relaxed glove: palm, four curled fingers, thumb. Two pixels per finger at hero distance, but it kills the stump."""
    wr, el = np.array(wr), np.array(el); d = wr - el; d /= np.linalg.norm(d); d = d * .6 + np.array([0, -.05, -.62]); d /= np.linalg.norm(d); x = np.cross(d, [side, 0, 0]); x /= np.linalg.norm(x); nrm = np.cross(d, x); p = [_capsule(wr - d * .02, wr + d * .055, .030, .034)]
    for i, o in enumerate((-.027, -.009, .009, .027)): a = wr + d * .055 + x * o; b = a + d * (.040 - .004 * abs(i - 1.3)) + nrm * -.008 * side; e = b + d * .030 + nrm * -.022 * side; p += [_capsule(a, b, .0115, .0105), _capsule(b, e, .0105, .009)]
    a = wr + d * .015 + x * .030; p.append(_capsule(a, a + d * .045 + x * .020, .013, .010)); return _fuse('hand', p, col, .0055, 3)
def _ring(z, rx, ry, rad, tilt=(0, 0), yo=0, n=84, m=14, twist=(3, 11), amp=.16, seed=0, flat=1.0, xo=0):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); ph = np.linspace(0, 2 * np.pi, m, endpoint=False); T, Q = np.meshgrid(th, ph, indexing='ij'); r = rad * (1 + amp * np.sin(twist[0] * Q + twist[1] * T) + .30 * fbm(np.stack([np.cos(T).ravel() * 3, np.sin(T).ravel() * 3, Q.ravel() * .4], 1), 1.2, 3, seed).reshape(T.shape))
    V = np.stack([xo + np.cos(T) * (rx + np.cos(Q) * r), yo + np.sin(T) * (ry + np.cos(Q) * r), z + np.sin(Q) * r * flat + np.cos(T) * tilt[0] + np.sin(T) * tilt[1]], -1).reshape(-1, 3); F = _grid(m, n, wrap=True); g = np.arange(n * m).reshape(n, m); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); return V, np.stack([g[i, j], g[(i + 1) % n, j], g[(i + 1) % n, (j + 1) % m], g[i, (j + 1) % m]], -1).reshape(-1, 4)
def _rbox(c, size, r=.02, n=7):
    """Rounded box as a cheap superellipsoid-free grid: clamp a subdivided cube to an inner core and push out by r."""
    h = np.array(size) / 2; r = min(r, h.min() * .95); V, F, o = [], [], 0
    for ax in range(3):
        a, b = [(1, 2), (2, 0), (0, 1)][ax]; e = lambda q: np.concatenate([[-h[q], -h[q] + r * .3, -h[q] + r], np.linspace(-h[q] + r, h[q] - r, n)[1:-1], [h[q] - r, h[q] - r * .3, h[q]]]); A, B = np.meshgrid(e(a), e(b), indexing='ij')
        for s in (-1, 1): p = np.zeros((A.size, 3)); p[:, ax] = s * h[ax]; p[:, a] = A.ravel(); p[:, b] = B.ravel(); f = _grid(*A.shape); V.append(p); F.append((f if s < 0 else f[:, ::-1])[:, ::-1] + o); o += len(p)
    V = np.concatenate(V); core = np.clip(V, -(h - r), h - r); d = V - core; V = core + d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * r; return V + np.array(c), np.concatenate(F)
def _strap(bvh, pts, width, thick=.006, n=40, centre=(0, 0, 1.25), lift=.004):
    """Leather strap projected onto the cached cloth, so it lies on the garment instead of hovering or cutting through."""
    P = _spline(pts, n); c = np.array(centre); out = []
    for p in P:
        d = p - c; d /= np.linalg.norm(d); h = bvh.ray_cast(Vector(c + d * .8), Vector(-d), .8); out.append((np.array(h[0]) if h[0] is not None else p) + d * lift)
    P = np.array(out); K = np.array([.25, .5, .25])
    for _ in range(3): P[1:-1] = P[:-2] * K[0] + P[1:-1] * K[1] + P[2:] * K[2]                      # tension straightens it over folds
    N = P - c; N /= np.linalg.norm(N, axis=1, keepdims=True); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, T); w = width / 2
    prof = [(-w, -thick), (-w, thick * .6), (-w * .8, thick), (w * .8, thick), (w, thick * .6), (w, -thick)]; V = np.stack([P + S * a + N * b for a, b in prof], 1).reshape(-1, 3); return V, _grid(n, len(prof))

def _gear(bvh, col, M):
    hit = lambda x, z: (lambda h: h[0].y if h[0] is not None else -.22)(bvh.ray_cast(Vector((x, -1.2, z)), Vector((0, 1, 0)), 1.6)); yb = min(hit(x, z) for x in (-.09, 0, .09) for z in (1.18, 1.27, 1.36)); G = {k: [] for k in M}
    # water-catch pack: padded shell, two reclaim canisters, manifold, ribs, bedroll
    G['leather'] += [_rbox((0, yb - .030, 1.275), (.232, .085, .275), .030), _rbox((0, yb - .078, 1.215), (.150, .034, .110), .014), _rbox((0, yb - .074, 1.352), (.178, .030, .060), .012)]
    x = -.090; G['metal'].append(_tube([(x, yb - .074, 1.170), (x, yb - .074, 1.27), (x, yb - .074, 1.372)], [.010, .024, .027, .027, .027, .027, .023, .010], 20, 24)); G['strap'] += [_tube([(x, yb - .074, z - .008), (x, yb - .074, z + .008)], [.030, .030], 20, 3) for z in (1.215, 1.325)]
    G['strap'] += [_rbox((.070, yb - .078, 1.262), (.092, .038, .120), .016), _rbox((.070, yb - .086, 1.314), (.098, .036, .040), .012, 5)]; G['metal'] += [_rbox((.070, yb - .106, 1.296), (.014, .008, .020), .003, 3), _rbox((-.012, yb - .076, 1.245), (.050, .020, .072), .006, 4)]
    for z in (1.222, 1.238, 1.254, 1.270): G['rubber'].append(_rbox((-.012, yb - .087, z), (.044, .008, .008), .003, 3))
    G['rubber'].append(_tube([(-.060, yb - .058, 1.402), (.0, yb - .064, 1.418), (.062, yb - .058, 1.402)], [.011, .013, .013, .011], 12, 16))
    G['linen'].append(_tube([(-.165, yb - .040, 1.118), (0, yb - .058, 1.108), (.160, yb - .036, 1.120)], [.020, .040, .043, .044, .043, .040, .020], 28, 70, .006, (40, 1.6), 21)); G['strap'] += [_tube([(x - .011, yb - .055, 1.110), (x + .011, yb - .055, 1.110)], [.0475, .0475], 24, 3) for x in (-.085, .085)]
    # hoses: one climbs beside the neck wrap to the nose plug, one loops out over the windward ribs to the thigh pads
    def hose(p, r=.0095): n = 150; v, f = _tube(p, [r, r], 10, n); C = np.repeat(_spline(p, n), 10, 0); rib = np.repeat(1 + .16 * np.sign(np.sin(np.arange(n) * 1.55)), 10)[:, None]; return C + (v - C) * rib, f
    G['rubber'] += [hose([(-.050, yb - .062, 1.408), (-.098, yb - .046, 1.470), (-.132, -.085, 1.515), (-.140, .010, 1.505), (-.105, .105, 1.480)]), hose([(-.100, yb - .055, 1.190), (-.205, yb - .020, 1.130), (-.262, -.120, 1.045), (-.225, .020, .985), (-.165, .130, .990)], .0085)]
    # harness, belt, pouch
    for q in (-1, 1): G['strap'].append(_strap(bvh, [(q * .100, yb + .01, 1.375), (q * .122, -.140, 1.440), (q * .128, -.010, 1.470), (q * .124, .110, 1.400), (q * .105, .170, 1.270)], .044))
    belt = _ring(BELT_Z, .172, .160, .010, (.012, 0), 0, 72, 10, (0, 0), 0, 3, 2.4); G['strap'] += [belt, _ring(BELT_Z + .034, .168, .156, .006, (-.016, .01), 0, 72, 8, (0, 0), 0, 4, 1.6)]
    G['leather'] += [_rbox((-.196, .020, .965), (.062, .120, .105), .018), _rbox((-.205, .020, 1.000), (.056, .126, .040), .012, 5)]; G['metal'].append(_rbox((-.232, .020, .985), (.008, .022, .016), .003, 3))
    # neck wrap: three slack turns of twisted linen, then the rolled rim of the hood
    G['wrap'] += [_ring(1.488, .118, .122, .033, (.012, .010), -.012, seed=1, twist=(2, 9)), _ring(1.522, .112, .116, .030, (-.014, .016), -.010, seed=2, twist=(3, 13)), _ring(1.550, .106, .112, .023, (.010, .022), -.008, seed=3, twist=(2, 11)), _tube([(.050, -.128, 1.524), (.078, -.136, 1.512), (.100, -.128, 1.494)], [.006, .015, .016, .007], 14, 18, .003, (70, 2), 9)]
    rim = []                                                              # rolled hem lying ON the hood shell's front edge (ray-cast), so no daylight can open between them
    for t in np.linspace(math.radians(-38), math.radians(218), 60):
        d = Vector((math.cos(t), 0, math.sin(t))); h = bvh.ray_cast(Vector((.006, .072, 1.665)) + d * .5, -d, .5)
        if h[0] is not None and .03 < (h[0] - Vector((.006, .072, 1.665))).length < .20: rim.append(np.array(h[0]) + np.array(d) * .001)
    if len(rim) > 8: G['rim'].append(_tube(rim[::4], [.005, .0075, .008, .008, .0075, .005], 12, 90, .002, (60, 2), 14))
    # sleeves, bracers, gloves, trousers, boots
    for sd, q in (('L', -1), ('R', 1)):
        sh, el, wr = J['sh' + sd], J['el' + sd], J['wr' + sd]; e, w = np.array(el), np.array(wr); G['linen'].append(_tube([sh, el, e + (w - e) * .62], [.058, .057, .055, .056, .053, .043], 36, 110, .0080, (34, 2.0), 31 + q))
        G['strap'].append(_tube([e + (w - e) * .52, e + (w - e) * .98], [.043, .046, .042, .038, .039], 28, 26, .0018, (90, 3), 5)); G['strap'] += [_tube([e + (w - e) * (k - .025), e + (w - e) * (k + .025)], [.0475, .0475], 24, 3) for k in (.62, .84)]; G['leather'].append(_hand(col, wr, el, q))
        hp, kn, an = np.array(J['hip' + sd]), np.array(J['knee' + sd]), np.array(J['ank' + sd]); t = kn + (an - kn) * .52; G['trouser'].append(_tube([hp, (hp + kn) / 2, kn, t], [.082, .084, .083, .079, .076, .079, .087, .092, .080, .066], 44, 170, .0100, (24, 1.9), 51 + q))
        boot, rest = _boot(col, *FOOT[sd], kn); G['boot'].append(boot); G['sole'].append(rest[0]); G['wrap'] += rest[1:]
    return G

def place(out_dir=FIG_CACHE, col=None, loc=FIG_LOC, rot=FIG_ROT, quality='local'):
    """Build the whole figure under one Empty and return the Empty. Needs a cache from bake()."""
    col = col or bpy.context.scene.collection; out_dir = str(out_dir)
    for n in ('Fig_Cloth', 'Fig_Sash'):
        for x in ('.npz', '.pc2'):
            if not os.path.isfile(f'{out_dir}/{n}{x}'): raise FileNotFoundError(f'{out_dir}/{n}{x} missing: run  blender -b --factory-startup -P figure.py -- --bake')
    root = bpy.data.objects.new('Hero_Figure', None); col.objects.link(root); root.location = loc; root.rotation_euler = (0, 0, rot); parts = []
    for i, f in enumerate(range(-11, 262, 13)):                            # natural breathing sway + subtle 3.5-deg gaze turn tracking the descending drop-ship
        prog = max(0.0, min(1.0, (f - 1) / 239.0))
        turn = math.radians(-3.5 * (prog * prog * (3.0 - 2.0 * prog)))
        root.rotation_euler = (math.radians(.22 * math.sin(i * 1.31 + .4)), math.radians(.26 * math.sin(i * .93 + 2.0)), rot + turn); root.keyframe_insert('rotation_euler', frame=f)
    cloak = _fabric('Fig_Hessian_Cloak', 'hessian_380', (.058, .038, .025), .42, bleach=.0, translucent=.13, dust_reach=.26); hood = _fabric('Fig_Hessian_Hood', 'hessian_380', (.084, .056, .036), .38, bleach=.30, translucent=.10, dust_reach=.16); tunic = _fabric('Fig_Linen_Tunic', 'rough_linen', (.170, .120, .077), .50, sheen=.5, translucent=.16, slub=.18)
    sash = _fabric('Fig_Linen_Sash', 'rough_linen', (.050, .030, .020), .30, sheen=.35, translucent=.04, dust_reach=.06)
    M = dict(leather=_leather('Fig_Leather_Pack', (.070, .046, .031)), strap=_leather('Fig_Leather_Strap', (.095, .054, .032), .35, dust=.38), metal=_leather('Fig_Metal', (.085, .070, .052), .4, (.38, .65), .62, .7), rubber=_leather('Fig_Rubber', (.040, .034, .029), .3, (.5, .8), .40), boot=_leather('Fig_Leather_Boot', (.080, .052, .034), .45, dust=.80), sole=_leather('Fig_Sole', (.045, .036, .028), .4, dust=.85),
             linen=_fabric('Fig_Linen_Sleeve', 'rough_linen', (.165, .116, .073), .45, sheen=.4, translucent=0, fray=False, slub=.18, dust_reach=.001), trouser=_fabric('Fig_Linen_Trouser', 'rough_linen', (.080, .057, .038), .45, sheen=.4, translucent=0, fray=False, slub=.2, dust_reach=.001), wrap=_fabric('Fig_Linen_Wrap', 'rough_linen', (.180, .126, .080), .40, sheen=.6, translucent=0, fray=False, slub=.25, dust_reach=.001))
    M['rim'] = _fabric('Fig_Hessian_Rim', 'hessian_380', (.070, .046, .029), .30, sheen=.6, translucent=0, fray=False, dust_reach=.001); bvh = None
    for n, mats in (('Fig_Cloth', [cloak, hood, tunic]), ('Fig_Sash', [sash])):
        z = np.load(f'{out_dir}/{n}.npz'); o = mesh_obj(n, z['rest'], z['faces'], mats, col, z['kind'], True); me = o.data; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); me.uv_layers['UVm'].data.foreach_set('uv', z['uv'][vi].ravel())
        V = z['rest']; bl = smooth(1.34, 1.50, V[:, 2]) if n == 'Fig_Cloth' else np.zeros(len(V))
        for k, a in (('hem', z['hem']), ('bleach', bl)): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a.astype(np.float32))
        c = o.modifiers.new('Cache', 'MESH_CACHE'); c.cache_format = 'PC2'; c.filepath = f'{out_dir}/{n}.pc2'; c.frame_start = float(z['first_frame']); c.frame_scale = 1; c.interpolation = 'LINEAR'; u = o.modifiers.new('Sub', 'SUBSURF'); u.levels = u.render_levels = 2 if quality == 'ultra' else 1; parts.append(o)
        if n == 'Fig_Cloth': bvh = BVHTree.FromPolygons([Vector(p) for p in V], [tuple(int(q) for q in f) for f in z['faces'][z['kind'] < 2]])
    for k, g in _gear(bvh, col, M).items():
        V, F = _join(g); o = mesh_obj(f'Fig_{k.capitalize()}', V, F, [M[k]], col, None, True); parts.append(o)
        if k in ('linen', 'trouser', 'wrap', 'rim'): o.data.attributes.new('hem', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(V), 9.0, np.float32))
    for o in parts: o.parent = root
    root['polys'] = sum(len(o.data.polygons) * (4 if any(m.type == 'SUBSURF' for m in o.modifiers) else 1) for o in parts); return root

if __name__ == '__main__':
    import argparse
    A = argparse.ArgumentParser(); A.add_argument('--bake', action='store_true'); A.add_argument('--out', default=str(FIG_CACHE)); A.add_argument('--frames', type=int, default=240); A.add_argument('--preroll', type=int, default=70); A.add_argument('--cell', type=float, default=.019); A.add_argument('--wind', type=float, default=11000.0); A.add_argument('--yaw', type=float, default=-34.0); A.add_argument('--steps', type=int, default=7); A.add_argument('--sash-only', action='store_true')
    a = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if a.bake: bpy.ops.wm.read_factory_settings(use_empty=True); bake(a.out, a.preroll, a.frames, a.cell, a.wind, a.yaw, quality=a.steps, sash_only=a.sash_only)
