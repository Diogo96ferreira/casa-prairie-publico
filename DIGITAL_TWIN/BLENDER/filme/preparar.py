"""Cria BLENDER/CASA_MASTER.blend a partir de uma cópia em memória do modelo mestre original (só leitura): correções, coleções, luz exterior proposta e uma câmara animada por plano."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cena import *; import correcoes
correcoes.aplicar(); afina()
for q in O:
    if q.get('abre') is not None: q['base'] = q.rotation_euler.z
sc = bpy.context.scene; motor(3840, 2160, 96, .02)
GR = [('Estrutura e paredes', r'^(casa |embasamento|telhado|chaminé|escada|guarda|soleira|peitoril|calha)'), ('Vãos', r'^(vidro|caixilho|porta|aro|tela|portão|cortina)'), ('Exterior', r'^(acesso|árvore|sebe|alfazema|hort|latada|relva|prado|longe|rua|muro|pátio|terra|canteiros|caminhos|canil|estufa|piscina|água|capeamento|deck|pérgola|espreg|compostor|arrumos|bordadura|pequenos|gravilha)'), ('Mobiliário e equipamento', r'.')]
C = {n: bpy.data.collections.new(n) for n, _ in GR}; C['Luzes'] = bpy.data.collections.new('Luzes'); C['Câmaras do filme'] = bpy.data.collections.new('Câmaras do filme'); C['Fontes das instâncias'] = bpy.data.collections.new('Fontes das instâncias')
for c in C.values(): sc.collection.children.link(c)
for o in list(O):
    if not o.users_collection: continue
    k = 'Luzes' if o.type == 'LIGHT' else 'Fontes das instâncias' if o.location.z < -50 else next(n for n, r in GR if re.match(r, o.name))
    for c in list(o.users_collection): c.objects.unlink(o)
    C[k].objects.link(o)
luz_noite(False); d0 = 1
for p in G.P:
    d = bpy.data.cameras.new('Plano '+p['id']); o = O.new(f"Plano {p['id']} · {p['nome']}", d); C['Câmaras do filme'].objects.link(o); d.sensor_width = 36; d.clip_start = .06; d.clip_end = 3000
    for f in range(0, p['n'], 6): poe(o, p, f); [o.keyframe_insert(k, frame=d0+f) for k in ('location', 'rotation_quaternion')]; d.keyframe_insert('lens', frame=d0+f); d.keyframe_insert('shift_y', frame=d0+f)
    m = sc.timeline_markers.new(p['id'], frame=d0); m.camera = o; d0 += p['n']
sc.frame_start = 1; sc.frame_end = d0-1; ceu('tarde'); sc.view_settings.exposure = .3; sc.view_settings.white_balance_temperature = 5600; bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DT, 'BLENDER', 'CASA_MASTER.blend'), compress=True, relative_remap=True); print('GRAVADO', len(O))
