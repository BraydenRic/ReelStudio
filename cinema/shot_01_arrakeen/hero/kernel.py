import bpy, math, random
import numpy as np

# ---------- vectorised noise (deterministic, no mathutils loops) ----------
def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64)*374761393 + iy.astype(np.int64)*668265263 + iz.astype(np.int64)*2147483647 + seed*1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0xFFFFFF)

def vnoise(P, seed=0):
    i = np.floor(P).astype(np.int64); f = P - i; u = f*f*f*(f*(f*6-15)+10); r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:,0] if dx else 1-u[:,0])*(u[:,1] if dy else 1-u[:,1])*(u[:,2] if dz else 1-u[:,2])
                r = r + w*_hash(i[:,0]+dx, i[:,1]+dy, i[:,2]+dz, seed)
    return r*2-1

def fbm(P, freq=1.0, octaves=4, seed=0, gain=0.5):
    P = np.asarray(P, float)*freq; a, s, n = 1.0, 0.0, 0.0
    for o in range(octaves):
        s = s + a*vnoise(P + 17.3*o, seed+o); n += a; a *= gain; P = P*2.03
    return s/n

def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ---------- mesh builder with metric box UVs ----------
class MB:
    def __init__(self): self.v, self.f, self.m = [], [], []
    def quad(self, a, b, c, d, mat=0):
        n = len(self.v); self.v += [a, b, c, d]; self.f.append((n, n+1, n+2, n+3)); self.m.append(mat)
    def build(self, name, mats, col, smooth_shade=False):
        return mesh_obj(name, np.array(self.v, float), np.array(self.f), mats, col, np.array(self.m), smooth_shade)

def mesh_obj(name, V, F, mats, col, mat_idx=None, smooth_shade=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist()); me.validate(clean_customdata=False)
    for m in mats: me.materials.append(m)
    if mat_idx is not None and len(mat_idx) == len(me.polygons): me.polygons.foreach_set('material_index', mat_idx.astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth_shade))
    metric_box_uv(me); me.update()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob

def metric_box_uv(me, layer='UVm'):
    """UV in METRES by dominant face axis -> one lookup per map and correct tangent-space normal maps."""
    uv = me.uv_layers.get(layer) or me.uv_layers.new(name=layer)
    nl, nv, nf = len(me.loops), len(me.vertices), len(me.polygons)
    co = np.empty(nv*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi)
    no = np.empty(nf*3); me.polygons.foreach_get('normal', no); no = np.abs(no.reshape(-1, 3))
    lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt)
    ax = np.repeat(np.argmax(no*np.array([1, 1, 1.15]), 1), lt); p = co[vi]
    u = np.where(ax == 0, p[:,1], p[:,0]); v = np.where(ax == 2, p[:,1], p[:,2])
    uv.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32).ravel())

# ---------- worn chiselled block: rounded box whose edge radius is noise-driven ----------
def worn_block(name, size, mats, col, loc=(0,0,0), rot=0.0, cell=0.05, r=(0.015, 0.05), chip=0.11, rough=0.006, seed=0):
    h = np.array(size)/2; V, F, off = [], [], 0
    for ax in range(3):
        a, b = [(1,2),(2,0),(0,1)][ax]
        na, nb = max(2, int(size[a]/cell)), max(2, int(size[b]/cell))
        A, B = np.meshgrid(np.linspace(-h[a], h[a], na+1), np.linspace(-h[b], h[b], nb+1), indexing='ij')
        for s in (-1, 1):
            p = np.zeros((A.size, 3)); p[:,ax] = s*h[ax]; p[:,a] = A.ravel(); p[:,b] = B.ravel(); V.append(p)
            i = np.arange(na)[:,None]*(nb+1) + np.arange(nb)[None,:]; i = i.ravel()+off
            q = np.stack([i, i+nb+1, i+nb+2, i+1], 1); F.append(q if s > 0 else q[:, ::-1]); off += A.size
    V = np.concatenate(V); F = np.concatenate(F); W = V + np.array(loc) + seed*7.7
    rad = r[0] + (r[1]-r[0])*(0.5+0.5*fbm(W, 1.7, 3, seed)) + chip*smooth(0.30, 0.62, fbm(W, 2.6, 3, seed+9))
    rad = np.minimum(rad, h.min()*0.9)[:,None]
    inner = np.clip(V, -(h-rad), h-rad); d = V-inner; L = np.linalg.norm(d, axis=1, keepdims=True); n = d/np.maximum(L, 1e-9)
    V = inner + n*rad
    V = V + n*((rough*fbm(W, 9, 4, seed+3) + 0.012*fbm(W, 1.1, 2, seed+5))[:,None])
    ob = mesh_obj(name, V, F, mats, col, None, True); ob.location = loc; ob.rotation_euler = (0, 0, rot); return ob

# ---------- relief wall: crisp real recesses from a cut grid (used by city AND citadel) ----------
def relief(mb, P, uc, zc, D, M):
    nu, nz = len(uc)-1, len(zc)-1
    for i in range(nu):
        u0, u1 = uc[i], uc[i+1]
        for j in range(nz):
            z0, z1, d = zc[j], zc[j+1], D[i][j]
            mb.quad(P(u0,z0,d), P(u1,z0,d), P(u1,z1,d), P(u0,z1,d), int(M[i][j]))
            dl = D[i-1][j] if i else 0.0; db = D[i][j-1] if j else 0.0
            if abs(dl-d) > 1e-6: mb.quad(P(u0,z0,dl), P(u0,z0,d), P(u0,z1,d), P(u0,z1,dl), 0)
            if abs(db-d) > 1e-6: mb.quad(P(u0,z0,db), P(u1,z0,db), P(u1,z0,d), P(u0,z0,d), 0)
            if i == nu-1 and abs(d) > 1e-6: mb.quad(P(u1,z0,d), P(u1,z0,0), P(u1,z1,0), P(u1,z1,d), 0)
            if j == nz-1 and abs(d) > 1e-6: mb.quad(P(u0,z1,d), P(u1,z1,d), P(u1,z1,0), P(u0,z1,0), 0)

def tier(mb, c, w, d, z0, z1, batter, facade, parapet=(1.1, 0.7), roof_mat=3):
    """Battered box with 4 relief walls, a real parapet lip and a sunken sand-filled roof."""
    H = z1-z0; cx, cy = c; bt = batter if isinstance(batter, (tuple, list)) else (batter,)*4   # (left, right, front, back)
    X = lambda t: (-w/2+bt[0]*H*t, w/2-bt[1]*H*t); Y = lambda t: (-d/2+bt[2]*H*t, d/2-bt[3]*H*t)
    assert X(1)[1]-X(1)[0] > 2*parapet[1] and Y(1)[1]-Y(1)[0] > 2*parapet[1], 'batter collapses tier top'
    for s, L in enumerate((w, d, w, d)):
        uc, zc, D, M = facade(L, H, s)
        def P(u, z, o, L=L, s=s):
            t = z/H; (xa, xb), (ya, yb) = X(t), Y(t); f = u/L
            if s == 0: p = (xa+(xb-xa)*f, ya-o)
            elif s == 1: p = (xb+o, ya+(yb-ya)*f)
            elif s == 2: p = (xb-(xb-xa)*f, yb+o)
            else: p = (xa-o, yb-(yb-ya)*f)
            return (cx+p[0], cy+p[1], z0+z)
        relief(mb, P, uc, zc, D, M)
    (xa, xb), (ya, yb) = X(1), Y(1); ph, pt = parapet; zr = z1-ph
    o = [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]; i = [(xa+pt,ya+pt),(xb-pt,ya+pt),(xb-pt,yb-pt),(xa+pt,yb-pt)]
    for q in range(4):
        r = (q+1) % 4
        mb.quad((cx+o[q][0],cy+o[q][1],z1),(cx+o[r][0],cy+o[r][1],z1),(cx+i[r][0],cy+i[r][1],z1),(cx+i[q][0],cy+i[q][1],z1),0)
        mb.quad((cx+i[q][0],cy+i[q][1],z1),(cx+i[r][0],cy+i[r][1],z1),(cx+i[r][0],cy+i[r][1],zr),(cx+i[q][0],cy+i[q][1],zr),0)
    mb.quad(*[(cx+p[0], cy+p[1], zr) for p in i], roof_mat)

def plain(L, H, s): return [0, L], [0, H], [[0.0]], [[0]]

def city_facade(rng, floor=3.6, bay=3.4, slit=(0.55, 1.9), depth=0.9, lit=0.07, skip=0.35, cornice=True, colonnade=False):
    """Slits + shadow-gap cornice. mat 0 stone, 1 dark reveal, 2 warm interior, 3 sand."""
    def f(L, H, side):
        nb = max(1, int((L-1.6)/bay)); m = (L-nb*bay)/2; uc = [0.0]; col = [None]
        for b in range(nb):
            wv = slit[0]*(2.6 if colonnade else 1.0); c = m+(b+0.5)*bay
            uc += [c-wv/2, c+wv/2]; col += [b, None]
        uc.append(L); zc, row = [0.0], []; top = H-(1.9 if cornice else 0.4); z, fl = 1.2, 0
        while z+slit[1]+0.5 < top:
            hh = slit[1]*(1.35 if colonnade else 1.0); zc += [z, min(z+hh, top-0.2)]; row += [None, fl]; z += floor; fl += 1
        if cornice: zc += [H-1.55, H-0.75, H]; row += [None, 'gap', None]
        else: zc.append(H); row.append(None)
        D = [[0.0]*(len(zc)-1) for _ in col]; M = [[0]*(len(zc)-1) for _ in col]
        for i, c in enumerate(col):
            for j, r in enumerate(row):
                if r == 'gap' and 0 < i < len(col)-1: D[i][j] = -0.7; M[i][j] = 1
                elif c is not None and r is not None and r != 'gap' and rng.random() > skip:
                    D[i][j] = -depth; M[i][j] = 2 if rng.random() < lit else 1
        return uc, zc, D, M
    return f
