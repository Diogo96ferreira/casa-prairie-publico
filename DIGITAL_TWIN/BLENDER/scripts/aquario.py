"""Aquário de parede inteira no escritório (pedido do dono de obra, 26/12/2026): parede norte, da ombreira da porta ao canto nascente, do chão ao teto.
Medidas em coordenadas da planta. Atrás fica a lavandaria (água e esgoto). Proposta: carga, impermeabilização e equipamento por confirmar."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
X0, X1, Y0, Y1 = 13.93, 16.85, 4.66, 5.28; ZB, ZT, ZH = .70, 2.04, 2.60; E = .045; AGUA = 1.96
IX0, IX1, IY0, IY1 = X0+.03, X1-E, Y0+.03, Y1-.03
def faz(L, C):
    W = C.W; R = random.Random(11); mc = L.mat_cor
    mc('fundo_aquario', (16, 46, 56), .8); L.mat_tex('areia_aquario', 'gravel_floor_02', .30, normal=.6, tint=(.62, .52, .38)); L.mat_tex('pedra_aquario', 'brushed_concrete_03', .5, normal=1.0, tint=(.34, .33, .31))
    for n, c, r in (('peixe_prata', (196, 204, 206), .25), ('peixe_azul', (20, 120, 200), .25), ('peixe_vermelho', (206, 42, 26), .35), ('peixe_laranja', (240, 128, 28), .35), ('peixe_escuro', (28, 26, 30), .4)): mc(n, c, r, coat=.3)
    # móvel: base com rodapé recuado, ilhargas e armário superior (luz, filtro e acesso)
    n = 5; w = (X1-X0)/n; g = .002; F = Y1; portas = []
    for i in range(n): portas += [(X0+i*w+g, F-.022, .085, X0+(i+1)*w-g, F, ZB-.045), (X0+i*w+g, F-.022, ZT+.035, X0+(i+1)*w-g, F, ZH-.012)]
    C.cx('aquário móvel portas', 'carvalho', *portas, veio=2, bev=.002)
    C.cx('aquário móvel', 'carvalho', (X0, Y0, .08, X1, F-.024, ZB-.04), (X0, Y0, ZT+.03, X1, F-.024, ZH-.002), (X1-E, Y0, ZB-.04, X1, F, ZT+.03), veio=2, bev=.002)
    C.cx('aquário móvel rodapé', 'preto_mate', (X0+.01, Y0, 0, X1, F-.06, .08)); C.cx('aquário moldura', 'preto_mate', (X0+E, F-.05, ZB-.04, X1-E, F-.004, ZB+.012), (X0+E, F-.05, ZT-.05, X1-E, F-.004, ZT+.03), (X0+.004, Y0, ZB-.04, X0+.05, F-.004, ZB+.012), (X0+.004, Y0, ZT-.05, X0+.05, F-.004, ZT+.03), veio=0, bev=.002)
    C.cx('aquário fundo', 'fundo_aquario', (IX0, Y0, ZB-.03, IX1, IY0, ZT+.02), (IX0, IY0, ZB-.03, IX1, IY1, ZB), (IX0, IY0, ZT+.01, IX1, IY1, ZT+.03), (IX1-.004, IY0, ZB, IX1+.01, IY1, ZT+.02))
    def plano(nome, P, mat):
        bm = bmesh.new(); bm.faces.new([bm.verts.new(W(*p)) for p in P]); L.uv_box(bm, mat); o = L.obj(nome, bm, mat); o['vidro'] = 1; return o
    plano('aquário vidro', ((X0+.028, F-.028, ZB+.01), (IX1, F-.028, ZB+.01), (IX1, F-.028, ZT-.04), (X0+.028, F-.028, ZT-.04)), 'vidro')
    plano('aquário vidro topo', ((X0+.028, Y0+.03, ZB+.01), (X0+.028, F-.028, ZB+.01), (X0+.028, F-.028, ZT-.04), (X0+.028, Y0+.03, ZT-.04)), 'vidro')
    # areia em declive: mais alta atrás
    alt = lambda x, y: ZB+.045+.11*((IY1-y)/(IY1-IY0))+.022*math.sin(x*3.1)+.012*noise.noise(Vector((x*5, y*5, 0)))
    bm = bmesh.new(); nx, ny = 90, 14; V = [[bm.verts.new(W(IX0+(IX1-IX0)*i/nx, IY0+(IY1-IY0)*j/ny, alt(IX0+(IX1-IX0)*i/nx, IY0+(IY1-IY0)*j/ny))) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((V[i][j], V[i][j+1], V[i+1][j+1], V[i+1][j]))
    L.uv_box(bm, 'areia_aquario'); L.obj('aquário areia', bm, 'areia_aquario', smooth=True)
    # rochas: dois grupos assimétricos
    bm = bmesh.new()
    for x, y, s, h in ((14.62, 4.90, .20, .30), (14.86, 4.99, .13, .16), (14.42, 5.03, .11, .13), (15.02, 5.08, .07, .07), (16.22, 4.88, .15, .20), (16.42, 5.01, .10, .11), (16.02, 5.06, .06, .06)):
        t = bmesh.new(); bmesh.ops.create_icosphere(t, subdivisions=4, radius=1); d = Vector((R.uniform(0, 50), R.uniform(0, 50), 0)); a = R.uniform(0, 3)
        for v in t.verts:
            p = v.co.copy(); q = 1+.32*noise.noise(p*1.1+d)+.12*noise.noise(p*3.2+d); f = 1+.10*abs(noise.noise(Vector((p.x, p.y, p.z*5))*1.4+d)); v.co = Vector((p.x*s*1.15*q*f, p.y*min(s, .16)*q*f, p.z*h*q))
        t.transform(Matrix.Translation(W(x, y, alt(x, y)+h*.35)) @ Matrix.Rotation(a*.25, 4, 'Z') @ Matrix.Rotation(R.uniform(-.25, .25), 4, 'Y')); m = bpy.data.meshes.new('t'); t.to_mesh(m); t.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)
    for v in bm.verts: v.co.y = max(-(IY1-.02), min(-(IY0+.005), v.co.y))
    L.uv_box(bm, 'pedra_aquario'); L.obj('aquário pedras', bm, 'pedra_aquario', smooth=True, ang=50)
    # raízes: tubos afilados e ondulados
    def fita_tubo(bm, P, r0, r1, k=9):
        A = []
        for i, p in enumerate(P):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); u = d.cross(Vector((0, 1, .2))).normalized(); v = d.cross(u); r = r0+(r1-r0)*i/(len(P)-1)
            A.append([bm.verts.new(p+(u*math.cos(2*math.pi*j/k)+v*math.sin(2*math.pi*j/k))*r*(1+.25*noise.noise(p*14+Vector((j, 0, 0))))) for j in range(k)])
        for a, b in zip(A, A[1:]):
            for j in range(k): bm.faces.new((a[j], a[(j+1) % k], b[(j+1) % k], b[j]))
        bm.faces.new(A[-1])
    bm = bmesh.new()
    for a, b, c, r0, r1 in (((14.70, 4.92, .95), (15.05, 4.95, 1.28), (15.55, 5.05, 1.50), .042, .010), ((14.80, 4.92, 1.02), (14.72, 5.00, 1.38), (14.42, 5.04, 1.66), .034, .008), ((15.12, 4.95, 1.30), (15.30, 4.90, 1.52), (15.34, 4.86, 1.76), .020, .006), ((15.0, 4.95, 1.22), (15.25, 5.08, 1.20), (15.62, 5.12, 1.02), .024, .007), ((14.64, 5.0, 1.45), (14.50, 4.93, 1.62), (14.52, 4.88, 1.80), .014, .005), ((16.25, 4.90, .92), (16.05, 4.98, 1.18), (15.86, 5.05, 1.28), .028, .007)):
        a, b, c = W(*a), W(*b), W(*c); P = []
        for i in range(19): t = i/18; p = a*(1-t)**2+b*2*t*(1-t)+c*t*t; P.append(p+Vector([noise.noise(p*6+Vector((k*9, 0, 0)))*.035*min(1, t*4) for k in range(3)]))
        fita_tubo(bm, P, r0, r1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); L.uv_box(bm, 'casca'); L.obj('aquário raízes', bm, 'casca', smooth=True)
    # plantas: fitas altas atrás, folhas largas a meio, tapete à frente
    B = {k: bmesh.new() for k in ('folha', 'folha_c', 'folha_f')}
    def folha(bm, x, y, z, h, w, ang, cai, on=0, k=9, oval=False):
        d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0)); p0 = W(x, y, z); A = []
        for i in range(k+1):
            t = i/k; c = p0+Vector((0, 0, h*(t-.35*cai*t*t)))+d*(h*cai*t*t+on*math.sin(t*7+x*40)*t); ww = w*(max(.12, math.sin(math.pi*min(1, max(0, (t-.28)/.72)))) if oval else (1-t**4*.85)); A.append([bm.verts.new(c+s*q*ww/2-d*(0 if q else .08*ww)) for q in (-1, 0, 1)])
        for v in (v for a in A for v in a): v.co.x = max(IX0+.01, min(IX1-.01, v.co.x)); v.co.y = max(-(IY1-.03), min(-(IY0+.004), v.co.y)); v.co.z = min(v.co.z, AGUA-.01)
        for a, b in zip(A, A[1:]):
            for j in (0, 1): bm.faces.new((a[j], a[j+1], b[j+1], b[j]))
    for cx, m, h0, dx in ((14.12, 48, 1.10, .13), (15.86, 72, .98, .26), (16.60, 66, 1.18, .17), (15.25, 34, .62, .20)):
        for _ in range(m): x = cx+R.gauss(0, dx*.7); x = max(IX0+.03, min(IX1-.03, x)); y = R.uniform(IY0+.03, IY0+.20); folha(B[R.choice(['folha', 'folha_f'])], x, y, alt(x, y)-.02, h0*R.uniform(.6, 1.05), R.uniform(.011, .019), R.uniform(0, 6.3), R.uniform(.02, .16), .014, 16)
    for cx, cy, m, h in ((14.22, 5.02, 15, .30), (15.42, 4.98, 17, .36), (15.74, 5.06, 13, .25), (16.58, 5.04, 15, .30), (15.14, 5.10, 12, .18), (15.30, 5.13, 10, .13), (15.92, 5.12, 11, .15), (14.98, 4.86, 12, .26), (16.24, 5.12, 9, .12)):
        for i in range(m): folha(B[R.choice(['folha_c', 'folha'])], cx+R.uniform(-.02, .02), cy+R.uniform(-.02, .02), alt(cx, cy)-.01, h*R.uniform(.7, 1.1), h*R.uniform(.20, .28), i*2.4+R.uniform(-.3, .3), R.uniform(.25, .75), 0, 9, True)
    for _ in range(5200):
        x = R.uniform(IX0+.03, IX1-.03); y = R.uniform(4.98, IY1-.04)
        if noise.noise(Vector((x*2.3, y*3, 4))) > -.05: folha(B['folha_f'], x, y, alt(x, y)-.005, R.uniform(.025, .065), R.uniform(.004, .008), R.uniform(0, 6.3), R.uniform(.1, .6), 0, 3)
    for k, bm in B.items(): L.uv_box(bm, k); L.obj('aquário plantas '+k, bm, k, smooth=True)
    # peixes: corpo por secções, cauda e barbatanas; cada um com movimento próprio (condutores no tempo)
    def malha(nome, alto, larg, mats, cor, cauda=.24, dorso=.10, bico=.62, ex=.8, tras=.26):
        bm = bmesh.new(); N = 14; k = 12; A = []
        for i in range(N+1):
            t = i/N; e = (math.sin(math.pi*min(1, t**bico*.985))**ex); hh = max(.035*(1 if t > .5 else .4), e*alto/2); ww = max(.008, e*larg/2)*(1 if t < .5 else 1-.6*(t-.5)); A.append([bm.verts.new((.5-t*.80, ww*math.cos(2*math.pi*j/k), hh*math.sin(2*math.pi*j/k))) for j in range(k)])
        for i, (a, b) in enumerate(zip(A, A[1:])):
            for j in range(k): f = bm.faces.new((a[j], a[(j+1) % k], b[(j+1) % k], b[j])); f.material_index = cor(i/N, math.sin(2*math.pi*(j+.5)/k))
        bm.faces.new(A[0][::-1]); bm.faces.new(A[-1]); fin = len(mats)-1
        def bar(P): f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in P]); f.material_index = fin
        q = max(.03, alto*.12); bar(((-.28, q*.6), (-.5, cauda/2), (-.43, 0), (-.5, -cauda/2), (-.28, -q*.6))); h = alto/2*.86
        bar(((.10, h), (-tras*.75, h+dorso), (-tras, h*.6+dorso*.75), (-.20, h*.55))); bar(((.02, -h), (-tras*.9, -h-dorso), (-tras, -h*.6-dorso*.6), (-.20, -h*.55)))
        for s in (-1, 1): bm.faces.new([bm.verts.new(p) for p in ((.16, s*larg*.46, -.02), (.02, s*(larg*.5+.07), -.07), (.03, s*larg*.5, .0))]).material_index = fin; t = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=.022, matrix=Matrix.Translation((.385, s*larg*.27, alto*.05))); [setattr(f, 'material_index', mats.index('peixe_escuro')) for v in t['verts'] for f in v.link_faces]
        L.uv_box(bm, mats[0]); o = L.obj(nome, bm, mats, smooth=True); me = o.data; bpy.data.objects.remove(o); return me
    neon = malha('peixe neon', .27, .13, ['peixe_prata', 'peixe_azul', 'peixe_vermelho', 'peixe_escuro', 'peixe_prata'], lambda t, s: 1 if .0 < s < .75 else 2 if s <= 0 and t > .42 else 0)
    arco = malha('peixe laranja', .36, .14, ['peixe_laranja', 'peixe_escuro', 'peixe_laranja'], lambda t, s: 0)
    esc = malha('peixe escalar', .72, .11, ['peixe_prata', 'peixe_escuro', 'peixe_prata'], lambda t, s: 1 if .14 < t < .22 or .42 < t < .52 or .84 < t < .92 else 0, .30, .40, .80, 1.25, .46)
    P = [(neon, .055, 15.70+R.gauss(0, .26), R.uniform(4.88, 5.16), 1.48+R.gauss(0, .10), 1) for _ in range(28)]+[(arco, .085, x, y, z, s) for x, y, z, s in ((14.25, 5.10, 1.22, 1), (14.95, 5.13, 1.72, -1), (15.12, 5.09, 1.80, -1), (16.30, 5.10, 1.32, -1), (16.10, 5.13, 1.12, -1), (14.55, 5.14, 1.12, 1))]+[(esc, .15, x, y, z, s) for x, y, z, s in ((16.35, 5.06, 1.62, -1), (14.62, 5.12, 1.42, 1), (15.02, 5.10, 1.50, 1), (16.05, 5.12, 1.76, -1))]
    for i, (me, c, x, y, z, s) in enumerate(P):
        x = max(IX0+.22, min(IX1-.22, x)); o = bpy.data.objects.new(f'aquário peixe {i:02d}', me); bpy.context.scene.collection.objects.link(o); c *= R.uniform(.88, 1.12); o.scale = (c, c, c); o.location = W(x, y, z); b = (0 if s > 0 else math.pi)+R.uniform(-.25, .25); o.rotation_euler.z = b; f = R.uniform(0, 6.28); w = R.uniform(.010, .014)
        for ix, e in ((0, f'{o.location.x:.4f}+{s*.13:.3f}*sin((frame-84)*{w:.4f})'), (2, f'{z:.4f}+.012*sin(frame*{w*1.7:.4f}+{f:.2f})')): o.driver_add('location', ix).driver.expression = e
        o.driver_add('rotation_euler', 2).driver.expression = f'{b:.4f}+.10*sin(frame*{R.uniform(.35, .6) if c < .1 else .22:.3f}+{f:.2f})'
    L.luz('AREA', (IX0+IX1)/2, 5.02, ZT-.005, 70, 6200, tam=(IX1-IX0-.1, .26), nome='luz do aquário')
def mobiliario(perto, tira):
    """revisão de interiores: sofá-cama passa para a parede poente (0,36 m livres depois da folha da porta), secretária para debaixo da janela nascente, vidraça sul toda livre; sai o quadro"""
    def roda(os_, de, para, g=90):
        M = Matrix.Translation(Vector((para[0], -para[1], 0))) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Translation(Vector((-de[0], de[1], 0)))
        for o in os_: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    sec = [perto('secretária', 14.0, 7.93), perto('cadeira do escritório', 14.0, 7.34)]+[o for o in bpy.data.objects if o.type in ('MESH', 'LIGHT') and 13.1 < o.matrix_world.translation.x < 14.9 and -8.2 < o.matrix_world.translation.y < -7.65 and .70 < o.matrix_world.translation.z < 1.1]; print('SECRETÁRIA', [o.name for o in sec])
    roda([perto('sofá-cama', 15.9, 5.12)], (15.90, 5.12), (13.12, 6.76)); roda([perto('tapete', 15.75, 5.97)], (15.75, 5.975), (14.35, 6.76)); roda(list(dict.fromkeys(sec)), (14.0, 7.93), (16.47, 6.62))
    q = perto('quadro', 15.9, 4.68); bpy.data.objects.remove(q); bpy.context.view_layer.update()
