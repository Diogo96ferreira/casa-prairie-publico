"""Vistas de teste: blender -b CASA_MASTER.blend --python ver.py -- <pasta> nome,x,y,z,ax,ay,az,lente,exp ..."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'filme')); from cena import *
A = sys.argv[sys.argv.index('--')+1:]; motor(1280, 720, 64, .04, True); o = camara(); bpy.context.scene.camera = o; ceu('tarde'); bpy.context.scene.frame_set(1)
v = bpy.context.scene.view_settings; v.white_balance_temperature = 5000
for q in A[1:]:
    n, *k = q.split(','); k = list(map(float, k)); o.location = W(*k[:3]); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (W(*k[3:6])-o.location).to_track_quat('-Z', 'Y'); o.data.lens = k[6]; o.data.dof.use_dof = False; v.exposure = k[7]; bpy.context.scene.render.filepath = os.path.join(A[0], n+'.png'); bpy.ops.render.render(write_still=True)
