"""Shot 01 V2 "Arrakeen: City of 20 Million", hyperreal rebuild.
blender -b --factory-startup -P hero_v2/build_hero_arrakeen_v2.py -- --quality local|ultra --out scene.blend --camera cam_a3_hold_figure
Assets resolve from ARK_SHOT_DIR when set (Colab), otherwise from this file's own shot folder.
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from config import *
import assets, atmos, camera, citadel, city, cliffs, figure, finish, terrace
from mats import mineral

LAYERS = ['00_Cameras_Lights', '01_Rampart_Figure', '02_Canyon_Cliffs', '03_City_Prototypes', '03_City_Instances', '04_Citadel_Ships', '05_Materials_4K_PBR', '06_Atmosphere_Volumes_Clouds', '07_Film_Compositor']

def parse():
    p = argparse.ArgumentParser(); p.add_argument('--quality', choices=list(QUALITY), default='local'); p.add_argument('--out', default=str(SHOT / 'renders' / 'v2_lookdev' / 'shot_01_arrakeen_v2.blend')); p.add_argument('--camera', default='cam_a3_hold_figure'); p.add_argument('--fig-cache', default=str(FIG_CACHE)); p.add_argument('--no-vol', action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])

def render_defaults(s, q):
    c = s.cycles; s.render.engine = 'CYCLES'; c.samples = 96; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = 24; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.use_light_tree = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces, c.transparent_max_bounces = 6, 3, 2, 3, 2, 12; c.sample_clamp_indirect = 8.0; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = .75
    s.render.use_simplify = True; c.texture_limit_render = q['tex_limit']; s.render.use_texture_cache = True; s.render.use_auto_generate_texture_cache = True      # 4K EXRs stream as tiles instead of sitting in 8 GB of VRAM
    s.render.resolution_x, s.render.resolution_y, s.render.fps, s.frame_start, s.frame_end = 1440, 2560, 24, 1, 240; s.render.compositor_device = 'CPU'; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = EXPOSURE

def main():
    a = parse(); q = QUALITY[a.quality]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s['city_build_override'] = -1000.0; s['v2_quality'] = a.quality; C = {}
    for n in LAYERS: C[n] = bpy.data.collections.new(n); s.collection.children.link(C[n])
    step = lambda n: print(f'T {n:<10} {time.time() - t0:6.1f}s', flush=True); render_defaults(s, q)
    sun, ray = atmos.light_rig(s, C[LAYERS[0]], sky=SKY_FILL); cams = {'cam_a3_hold_figure': camera.add(s, C[LAYERS[0]])}
    figure.place(a.fig_cache, C[LAYERS[1]], FIG_LOC, FIG_ROT, a.quality); step('figure')
    terrace.build(C[LAYERS[1]], a.quality); step('terrace')
    P = city.prototypes(C[LAYERS[3]], a.quality); pts = city.layout(P); city.instancer(pts, C[LAYERS[3]], C[LAYERS[4]]); s['city_count'] = len(pts); step(f'city {len(pts)}')
    for i, o in enumerate(P): o.location = (i * 90, -4000, -900)                                       # originals stay renderable for the wireframe pass but far outside every lens
    cliffs.walls(C[LAYERS[2]], a.quality); cliffs.basin(C[LAYERS[2]], mineral('Basin_Ground', 'coast_sand_02', (.37, .262, .165), 26, coords='world', hue=.3, detail=('Ground096B', 190, .5), macro=(.004, .3), bump=.2)); cliffs.horizon(C[LAYERS[2]], a.quality); step('canyon')
    citadel.citadel(C[LAYERS[5]], a.quality); citadel.ships(C[LAYERS[5]]); step('citadel')
    if not a.no_vol: A = C[LAYERS[7]]; atmos.height_fog(A); atmos.strata(A); atmos.smog(A); atmos.blowing_sand(A); atmos.sand_motes(A); atmos.cloud_shadow(A, ray); step('air')
    for n in ('LG_Sun', 'LG_Sky', 'LG_Interiors', 'LG_Air'): s.view_layers[0].lightgroups.add(name=n)
    sun.lightgroup = 'LG_Sun'; s.world.lightgroup = 'LG_Sky'
    for k in (3, 4, 5):
        for o in C[LAYERS[k]].all_objects: o.lightgroup = 'LG_Interiors'
    for o in C[LAYERS[7]].all_objects: o.lightgroup = 'LG_Air'
    if a.camera not in cams: raise SystemExit(f'unknown camera {a.camera}; have {list(cams)}')
    s.camera = cams[a.camera]; camera.dicing(s, C[LAYERS[0]], s.camera); s.camera = cams[a.camera]; finish.install(s)
    for m in list(bpy.data.materials):                                                                 # appended scans leave their stock materials (and 2K images) behind
        if m.users == 0: bpy.data.materials.remove(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out)); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()          # relative paths: the .blend opens anywhere the shot folder is copied whole
    dg = bpy.context.evaluated_depsgraph_get(); uniq = sum(len(m.polygons) for m in bpy.data.meshes); inst = sum(len(i.object.data.polygons) for i in dg.object_instances if i.object.type == 'MESH')
    miss = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not os.path.exists(bpy.path.abspath(i.filepath))]; print(f'T unique polys {uniq:,} | instanced polys {inst:,} | images {len(bpy.data.images)} | missing {miss}'); step('saved')

if __name__ == '__main__': main()
