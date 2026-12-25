"""Canyon walls kitbashed from photogrammetry, scree aprons, the basin floor and a satellite-measured horizon."""
import bpy, math, random
import numpy as np
from config import *
from kernel import *
from mats import G, S, mineral, pack
import assets
from city import canyon_half, canyon_mid, basin_z

def rock_mats():
    """Every scan is regraded to one iron-oxide sandstone; strata and cliff_side detail run in world space, so beds continue from one piece into the next."""
    kw = dict(coords='model', hue=.30, contrast=1.15, macro=(.010, .34), streak=.55, streak_freq=.10, strata=(.62, 13.0), dust=(.42, .72, .95, .055), nor=1.1, cavity_tint=(.40, .27, .20))
    out = {}
    for key, d, bump in (('namaqualand_cliff_01', 26, .55), ('namaqualand_cliff_02', 30, .55), ('coastal_cliff_02', 24, .50), ('mountainside', 34, .60)):
        me = next(iter(assets.scan(key, '', 'LOD3').values())); out[key] = mineral(f'Cliff_{key}', assets.scan_maps(me), OCHRE, detail=('cliff_side', d, .42), ao=(9.0, .85), bump=bump, **kw)
    out['core'] = mineral('Cliff_Core', 'cliff_side', OCHRE, 42, coords='world', hue=.30, contrast=1.1, detail=('cliff_side', 15, .35), macro=(.010, .34), streak=.55, streak_freq=.10, strata=(.62, 13.0), dust=(.50, .66, .93, .055), ao=(9.0, .85), bump=.9, cavity_tint=(.40, .27, .20))
    for key in ('namaqualand_boulder_02', 'namaqualand_boulder_04'):
        me = next(iter(assets.scan(key, '', 'LOD3').values())); out[key] = mineral(f'Scree_{key}', assets.scan_maps(me), tuple(c * .95 for c in OCHRE), coords='model', hue=.30, macro=(.05, .3), ao=(2.0, .8), dust=(.55, .5, .9, .25), nor=1.0)
    return out

def pieces(q, M):
    P = {}
    for key, lod in (('namaqualand_cliff_01', q['cliff_lod']), ('namaqualand_cliff_02', q['cliff_lod']), ('coastal_cliff_02', q['coastal_lod']), ('mountainside', q['cliff_lod']), ('namaqualand_boulder_02', 'LOD3'), ('namaqualand_boulder_04', 'LOD3')):
        me = next(iter(assets.scan(key, '', lod).values())); size = assets.center(me); me.materials.clear(); me.materials.append(M[key]); P[key] = (me, size)
    return P

def mesa(name, col, P, M, c, R, H, z0, seed, face=None, talus=1.0, detail=1.0):
    """
    One butte: an eroded core hidden behind courses of scanned cliff, each piece turned to face outward and sunk ~35 % into the core.
    face = bearing (rad) the camera sees; pieces are only spent on the side the lens can see.
    """
    rng = random.Random(seed); r0 = np.random.default_rng(seed); nt, nz = 340, 120; th = np.linspace(0, 2 * np.pi, nt, endpoint=False); zz = np.linspace(0, 1, nz); T, Z = np.meshgrid(th, zz, indexing='ij')
    u = np.stack([np.cos(T).ravel(), np.sin(T).ravel(), Z.ravel()], 1); plan = lambda t: 1 + .20 * fbm(np.stack([np.cos(t) * 1.3, np.sin(t) * 1.3, 0 * t], 1), 1.0, 3, seed + 1) - .26 * smooth(.30, .02, np.abs(fbm(np.stack([np.cos(t) * 1.9, np.sin(t) * 1.9, 0 * t], 1), 1.0, 3, seed + 2)))
    k = plan(T.ravel()) * (1 - .15 * Z.ravel() - .09 * smooth(.40, .46, Z.ravel()) - .08 * smooth(.70, .75, Z.ravel())); V = np.stack([u[:, 0] * R[0] * k, u[:, 1] * R[1] * k, Z.ravel() * H], 1)
    bed = np.sin(Z.ravel() * 41 + 2.2 * fbm(V, .02, 3, seed + 21)) * .5 + np.sin(Z.ravel() * 97 + 3 * fbm(V, .03, 3, seed + 22)) * .3; joint = smooth(.10, .0, np.abs(fbm(V * np.array([1, 1, .22]), .045, 3, seed + 23))); V[:, :2] *= .90; V[:, :2] += (u[:, :2] * (R[0] * (.045 * fbm(V * np.array([1, 1, .8]), .022, 4, seed + 3) + .012 * fbm(V, .12, 4, seed + 24) + .016 * bed - .070 * joint))[:, None]); rim = H * (1 + .10 * fbm(np.stack([V[:, 0], V[:, 1], 0 * V[:, 0]], 1), .012, 4, seed + 4)); V[:, 2] *= rim / H
    i = np.arange(nt)[:, None] * nz + np.arange(nz - 1)[None, :]; j = ((np.arange(nt) + 1) % nt)[:, None] * nz + np.arange(nz - 1)[None, :]; F = [np.stack([i, j, j + 1, i + 1], -1).reshape(-1, 4)]; VV = [V]; top = V.reshape(nt, nz, 3)[:, -1]; cen = top.mean(0); prev = np.arange(nt) * nz + nz - 1; off = len(V)
    for w in np.linspace(.03, 1, 26):                                                                             # caprock: undulating table top, not a dome
        ring = top * (1 - w * .985) + cen * w * .985; ring[:, 2] = cen[2] + (top[:, 2] - cen[2]) * (1 - w) ** 2 + H * .050 * fbm(ring * np.array([1, 1, 0]), .030, 6, seed + 6) * min(1, w * 4); VV.append(ring); cur = np.arange(nt) + off; off += nt; a = np.arange(nt); b = (a + 1) % nt; F.append(np.stack([prev[a], prev[b], cur[b], cur[a]], 1)); prev = cur
    o = mesh_obj(name + '_Core', np.concatenate(VV), np.concatenate(F), [M['core']], col, None, True); o.location = (c[0], c[1], z0)
    # (scan, target height as fraction of H, widest allowed as fraction of local radius, allowed z band). Width is capped because a scan is a
    # sheet with a sawn edge: anything wider than the butte sticks out past the silhouette as a square slab.
    COURSES = [('namaqualand_cliff_02', .58, 1.55, (-.1, .40)), ('coastal_cliff_02', .34, 1.55, (-.1, .95)), ('namaqualand_cliff_02', .40, 1.25, (.30, .95)), ('coastal_cliff_02', .26, 1.2, (.30, .95)), ('mountainside', .42, .60, (-.1, .05))]; n = 0
    if face is None: face = math.atan2(-c[1] - 15, -c[0])
    SWEEP = 1.76                                                                                                   # rad either side of the camera. Beyond it a sheet is seen from behind: a black, hollow shard hanging off the skyline
    def reach(x, y, rz, wid, z):
        """How far a sheet's ends stand out from the core, 1 = on the plan outline. The butte is a lobed ellipse, so this must be measured per direction, not guessed from a mean radius."""
        far = 0
        for e in (-.5, 0, .5): ex, ey = (x + e * wid * math.cos(rz) - c[0]) / R[0], (y + e * wid * math.sin(rz) - c[1]) / R[1]; far = max(far, math.hypot(ex, ey) / (float(plan(np.array([math.atan2(ey, ex)]))[0]) * (1 - .15 * max(z, 0) - .09 * (z > .40) - .08 * (z > .68))))
        return far
    z = -.06
    while z < .90:
        t = face - 2.0 + rng.uniform(0, .3); band = [q for q in COURSES if q[3][0] <= z <= q[3][1]]; step = 1.0
        while t < face + 2.0:
            key, hf, wf, _ = rng.choice(band); me, sz = P[key]; r = float(plan(np.array([t]))[0]) * (1 - .15 * max(z, 0) - .09 * (z > .40) - .08 * (z > .68)); rx, ry = R[0] * r * math.cos(t), R[1] * r * math.sin(t); rad = math.hypot(rx, ry)
            s = min(H * hf * rng.uniform(.85, 1.2) / sz[2], rad * wf * rng.uniform(.8, 1.0) / sz[0]); wid = sz[0] * s; hgt = sz[2] * s; sag = rad - math.sqrt(max(rad * rad - wid * wid / 4, 0))                       # chord sagitta: how far a flat sheet's ends would hang off a round butte
            mir = -1 if rng.random() < .5 else 1; dz1, dz2 = rng.uniform(-.05, .05), rng.uniform(-.05, .05); tilt = (rng.uniform(-.12, .04), rng.uniform(-.05, .05)); rz = t + math.pi / 2 + rng.uniform(-.20, .20); fy, fz = rng.uniform(1.0, 1.45), rng.uniform(1.0, 1.2); spacing = .62 * wid / rad
            back = sag * (.78 if wf > 1.2 else .62) + sz[1] * s * .02; x, y = c[0] + rx - math.cos(t) * back, c[1] + ry - math.sin(t) * back
            zz_ = min(z + dz1, .99 + .075 * float(fbm(np.array([[x * .021, y * .021, seed]]), 1.0, 2, seed + 9)[0]) + dz2 - hgt / H)
            if abs(t - face) < SWEEP: assets.put(f'{name}_{n:03d}_{key[-8:]}', me, col, (x, y, z0 + H * zz_), (*tilt, rz), (s * mir, s * fy, s * fz)); n += 1
            t += spacing; step = min(step, hgt / H)
        z += max(.10, min(.30, step * .66))
    for k in range(30):                                                                                            # broken caprock: scans laid along the rim so no edge of the core is ever the skyline
        t = face - 2.0 + 4.0 * (k + rng.random()) / 30; key = rng.choice(('namaqualand_cliff_02', 'coastal_cliff_02', 'coastal_cliff_02')); me, sz = P[key]; r = float(plan(np.array([t]))[0]) * .70 * rng.uniform(.70, 1.0); rx, ry = R[0] * r * math.cos(t), R[1] * r * math.sin(t); s = math.hypot(rx, ry) * rng.uniform(.45, .85) / sz[0]
        lift = rng.uniform(.93, 1.03); tilt = (rng.uniform(-.14, .05), rng.uniform(-.06, .06)); rz = t + math.pi / 2 + rng.uniform(-.3, .3); mir = rng.choice((-1, 1))
        if abs(t - face) > SWEEP: continue
        for _ in range(10):                                                                                        # over a notch in the plan the rim piece would float, so walk it inward until the core carries it
            if reach(c[0] + rx, c[1] + ry, rz, sz[0] * s, .9) < .84: break
            rx, ry, s = rx * .90, ry * .90, s * .94
        else: continue
        assets.put(f'{name}_rim_{k:02d}', me, col, (c[0] + rx, c[1] + ry, z0 + H * lift - sz[2] * s * .74), (*tilt, rz), (s * mir, s * 1.3, s))
    for k in range(int(46 * talus)):                                                                             # scree fans: scanned boulders, big at the toe
        t = face + rng.uniform(-1.7, 1.7); d = 1 + abs(rng.gauss(0, .13)) + .02; me, sz = P[rng.choice(('namaqualand_boulder_02', 'namaqualand_boulder_04'))]; r = float(plan(np.array([t]))[0]) * d; s = H * .011 * math.exp(rng.gauss(0, .65)); assets.put(f'{name}_scree_{k:03d}', me, col, (c[0] + R[0] * r * math.cos(t), c[1] + R[1] * r * math.sin(t), z0 + H * .16 * max(0, 1.10 - d) * 1.0 - s * .5), (rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.uniform(0, 6.28)), s)
    return n

# canyon walls: (side, y, half-extents, height, extra offset). Heights and gaps are composed so the low sun slots between them and slashes the city.
WALLS = [(-1, 505, (74, 92), 150, 62), (1, 455, (86, 80), 146, 84), (-1, 815, (80, 62), 62, 40), (1, 760, (96, 100), 126, 70), (-1, 1190, (120, 92), 96, 60), (1, 1180, (120, 130), 118, 90), (-1, 1820, (150, 120), 120, 90), (1, 1700, (150, 150), 132, 110), (-1, 2500, (190, 150), 150, 130), (1, 2360, (180, 160), 140, 120), (1, 250, (70, 60), 120, 90), (-1, 265, (60, 70), 118, 92)]
def walls(col, quality='local'):
    q = QUALITY[quality]; M = rock_mats(); P = pieces(q, M); n = 0
    for k, (sd, y, R, H, extra) in enumerate(WALLS): n += mesa(f'Cliff_{k:02d}', col, P, M, (canyon_mid(y) + sd * (float(canyon_half(y)) + extra), y), R, H, basin_z(y) - 6, 100 + k, talus=1.3 if y < 1000 else .6)
    print('T cliff pieces', n); return M

def basin(col, mat):
    ys = np.concatenate([np.arange(-400, 3600, 16), np.geomspace(3600, 9000, 40)]); xs = np.concatenate([-np.geomspace(1500, 9000, 26)[::-1], np.arange(-1490, 1500, 16), np.geomspace(1500, 9000, 26)]); X, Y = np.meshgrid(xs, ys, indexing='ij'); P = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1); P[:, 2] = np.where(P[:, 1] < 3300, np.maximum(0, (P[:, 1] - 900) * .028), 67.2)
    hw = canyon_half(P[:, 1]); out = smooth(1.0, 1.5, np.abs(P[:, 0] - .02 * P[:, 1]) / hw); P[:, 2] += out * (10 * fbm(P, .004, 4, 51) + 4 * fbm(P, .02, 3, 52)) - 40 * smooth(6500, 9000, P[:, 1]) - 40 * smooth(5000, 8500, np.abs(P[:, 0]))
    n0, n1 = X.shape; i = np.arange(n0 * n1).reshape(n0, n1); return mesh_obj('Basin_Floor', P, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), [mat], col, None, True)

def horizon(col, quality='local', yaw=math.radians(118), shift=(-2200, 14800), z_scale=1.15):
    """Wadi Rum itself: z13 terrain tiles, 16.6 m per sample, 1,009 m of relief, standing 4-20 km behind the Citadel."""
    step = QUALITY[quality]['dem_step']; e = np.load(V2 / 'dem' / 'wadi_rum_z13_elev_m.npy').astype(np.float64); from_edge = 16.619
    e = (e[::1, ::1] + np.roll(e, 1, 0) + np.roll(e, 1, 1) + np.roll(np.roll(e, 1, 0), 1, 1)) / 4 if step > 1 else e                     # tiny box filter: the tiles carry +-2 m quantisation that rakes into stair-steps at 12 deg sun
    from numpy.lib.stride_tricks import sliding_window_view as sw
    p = np.pad(e, 1, 'edge'); e = sw(p, (3, 3)).mean((2, 3)); e = e[::step, ::step]; n = e.shape[0]; ax = (np.arange(n) - n / 2) * from_edge * step; X, Y = np.meshgrid(ax, ax, indexing='ij'); base = np.percentile(e, 12)
    P = np.stack([X.ravel(), Y.ravel(), (e.ravel() - base) * z_scale], 1); det = np.stack([P[:, 0], P[:, 1], P[:, 2] * 2.2], 1); slope = np.hypot(*np.gradient(e, from_edge * step)).ravel(); steep = smooth(.12, .55, slope)
    rg = lambda f, k: 1 - 2.2 * np.abs(fbm(det, f, 4, k)); P[:, 2] += steep * (58 * rg(.0032, 61) + 24 * rg(.011, 62) + 9 * fbm(det, .034, 3, 63))      # jointed sandstone fluting the 16 m posts cannot resolve
    d2 = np.stack([fbm(det, .004, 4, 64), fbm(det, .004, 4, 65)], 1) * 38 * steep[:, None]; P[:, :2] += d2; c, s = math.cos(yaw), math.sin(yaw); x, y = P[:, 0] * c - P[:, 1] * s + shift[0], P[:, 0] * s + P[:, 1] * c + shift[1]; P = np.stack([x, y, P[:, 2] + 58], 1)
    ring = smooth(0, 1400, y - 4300); P[:, 2] = 58 + (P[:, 2] - 58) * ring - 45 * (1 - ring)                                               # tuck the near edge under the basin so there is no seam
    idx = np.arange(n * n).reshape(n, n); Q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); keep = (y[Q].min(1) > 4000) & (np.abs(x[Q]).min(1) < 1200 + .42 * y[Q].mean(1)); Q = Q[keep]; used = np.unique(Q); re = np.full(n * n, -1); re[used] = np.arange(len(used))      # only the wedge the lens can see
    m = mineral('Horizon_WadiRum', 'cliff_side', (.235, .128, .072), 420, coords='world', hue=.25, detail=('Rock029', 160, .4), macro=(.0011, .30), strata=(.50, 60.0), dust=(.45, .78, .96, .0035), bump=14.0)
    return mesh_obj('Horizon_WadiRum', P[used], re[Q], [m], col, None, True)
