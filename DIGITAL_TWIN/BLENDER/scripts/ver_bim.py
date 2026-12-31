import bpy, sys, math, json
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A[0]); s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.color_type = 'MATERIAL'; s.display.shading.show_cavity = True; s.display.shading.show_shadows = True; s.render.resolution_x, s.render.resolution_y = 1280, 720
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; c.lens = 32; O = [x for x in s.objects if x.type == 'MESH']; info = {e['id']: e for e in json.load(open(A[1], encoding='utf8'))}
def tiro(n, p, t, f): 
    for x in O: e = info.get(x.name); x.hide_render = not (e and f(e))
    o.location = p; o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{A[2]}/{n}.png'; bpy.ops.render.render(write_still=True)
c.clip_end = 500
tiro('bim_1', (28, -30, 16), (8, -4, 2), lambda e: e['disc'] != 'MOB')
tiro('bim_2', (28, -30, 16), (8, -4, 2), lambda e: e['disc'] == 'EST' and e['mat'] not in ('osb',))
tiro('bim_3', (-14, 26, 16), (8, -4, 2), lambda e: e['disc'] in ('ELE', 'ITE', 'AGU', 'ESG', 'PLU', 'AVC') )
tiro('bim_4', (8, -4, 34), (8, -3.9, 0), lambda e: e['piso'] == 'RC' and e['cat'] not in ('Tetos',) and e['cam'] not in ('vigotas do piso 1', 'diafragma do piso 1', 'isolamento', 'vigas') and e['disc'] in ('ARQ', 'EST', 'MOB'))
