"""Stills through the scene's own film finish. blender -b scene.blend -P render_lookdev_v2.py -- --out x.png [--frame 120 --res 900x1600 --spp 64 --border x0,y0,x1,y1]"""
import argparse, os, sys, time, bpy
p = argparse.ArgumentParser(); p.add_argument('--out', required=True); p.add_argument('--frame', default='120'); p.add_argument('--res', default='900x1600'); p.add_argument('--spp', type=int, default=64); p.add_argument('--border', default=''); p.add_argument('--hide', default=''); p.add_argument('--build', type=float, default=None)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:]); s = bpy.context.scene; P = bpy.context.preferences.addons['cycles'].preferences
for backend in ('OPTIX', 'CUDA'):                                            # OptiX is missing under WSL; fall through instead of silently rendering on the CPU
    P.compute_device_type = backend; P.get_devices(); gpu = [d for d in P.devices if d.type == backend]
    if gpu:
        for d in P.devices: d.use = d.type == backend
        s.cycles.device = 'GPU'; break
else: s.cycles.device = 'CPU'
import ctypes
try: ctypes.CDLL('libEGL.so.1'); s.render.compositor_device = 'GPU'
except OSError: s.render.compositor_device = 'CPU'                              # Blender aborts (signal 6) on a GPU compositor without EGL
s.cycles.samples = a.spp; s.render.resolution_x, s.render.resolution_y = map(int, a.res.split('x')); s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = ',' in a.frame
if a.border: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = R = tuple(map(float, a.border.split(','))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import finish; finish.install(s, region=R)
for o in bpy.data.objects:
    if a.hide and any(o.name.startswith(h) for h in a.hide.split(',')): o.hide_render = True
if a.build is not None: s['city_build_override'] = a.build; s.update_tag()
for f in a.frame.split(','):
    s.frame_set(int(f)); s.render.filepath = a.out.replace('####', f'{int(f):04d}'); t = time.time(); bpy.ops.render.render(write_still=True); print(f'SHOT {s.render.filepath} {time.time() - t:.1f}s {P.compute_device_type}', flush=True)
