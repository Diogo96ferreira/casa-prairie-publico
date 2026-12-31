"""Exporta o modelo: base de dados SQLite + JSON, geometria compacta para a aplicação (bim.bin), GLB por elemento e IFC4.
Uso: SCRIPTS/.venv/Scripts/python -X utf8 SCRIPTS/03_exportar.py [dados|glb|ifc]  (sem argumento: tudo em paralelo)"""
import json, os, pickle, sqlite3, struct, subprocess, sys, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..'); APP = os.path.join(R, 'APPLICATION/public/dados'); D = pickle.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/modelo.pkl'), 'rb')); E, ART, SALAS = D['E'], D['ART'], D['SALAS']; py = lambda o: o.item() if isinstance(o, np.generic) else [py(x) for x in o] if isinstance(o, list) else o; [e.update({k: py(x) for k, x in e.items() if k not in ('v', 't')}) for e in E]
ARQ, TERM = (json.load(open(os.path.join(R, f'PROJECT_DATABASE/fonte/_src/v2/{n}_resumo.json'), encoding='utf8')) for n in ('arquitetura', 'termica'))
COR = json.load(open(os.path.join(R, 'PROJECT_DATABASE/materiais.json'), encoding='utf8'))
def normais(v, t, suave, ang=38):
    """vértices separados nas arestas vivas; devolve pos, normal, índice"""
    if not len(t): return np.zeros((0, 3), 'f4'), np.zeros((0, 3), 'f4'), np.zeros(0, 'u4')
    P = v[t]; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 1e-12; P, n, a, t = P[ok], n[ok], a[ok], t[ok]; u = n/a[:, None]; N = np.repeat(u, 3, 0)
    if suave:
        _, w = np.unique(np.round(P.reshape(-1, 3), 4), axis=0, return_inverse=True); w = w.ravel(); o = np.argsort(w, kind='stable'); ws = w[o]; ini = np.flatnonzero(np.r_[True, ws[1:] != ws[:-1]]); cnt = np.diff(np.r_[ini, len(ws)]); f = np.arange(len(w))//3; c = np.cos(np.radians(ang)); S = np.zeros((len(w), 3)); mx = cnt.max()
        for k in range(min(mx, 40)):
            pos = np.arange(len(ws))-np.repeat(ini, cnt); alvo = np.repeat(ini, cnt)+(pos+k) % np.repeat(cnt, cnt); val = np.repeat(cnt, cnt) > k; i, j = o[val], o[alvo[val]]; g = (u[f[i]]*u[f[j]]).sum(1) > c; np.add.at(S, i[g], n[f[j[g]]])
        l = np.linalg.norm(S, axis=1, keepdims=True); N = np.where(l > 1e-12, S/np.maximum(l, 1e-12), N)
    Q = np.c_[np.round(P.reshape(-1, 3), 4), np.round(N*127)]; q, inv = np.unique(Q, axis=0, return_inverse=True); return q[:, :3].astype('f4'), (q[:, 3:]/127).astype('f4'), inv.ravel().astype('u4')
def dados():
    os.makedirs(APP, exist_ok=True); pos, nor, idx, L = [], [], [], []; nv = ni = 0
    for e in E:
        p, n, i = normais(e['v'], e['t'], e['suave']); p = p[:, [0, 2, 1]]; n = n[:, [0, 2, 1]]; i = i.reshape(-1, 3)[:, ::-1].ravel()                # Three.js: (x, z, y); a troca inverte a orientação
        # orientação original: para fora em coordenadas da planta (mão esquerda) -> confirma pelo sinal da normal
        if len(i): A = p[i.reshape(-1, 3)]; g = np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]); m = n[i.reshape(-1, 3)[:, 0]]; i = i if (g*m).sum() > 0 else i.reshape(-1, 3)[:, ::-1].ravel()
        pos.append(p); nor.append(n); idx.append(i); L.append([nv, len(p), ni, len(i)]); nv += len(p); ni += len(i)
    P = np.vstack(pos).astype('<f4'); N = np.clip(np.round(np.vstack(nor)*127), -127, 127).astype('i1'); N = np.c_[N, np.zeros(len(N), 'i1')]; I = np.concatenate(idx).astype('<u4')
    with open(os.path.join(APP, 'bim.bin'), 'wb') as f: f.write(struct.pack('<II', len(P), len(I))); f.write(P.tobytes()); f.write(N.tobytes()); f.write(I.tobytes())
    K = ['id', 'nome', 'ifc', 'disc', 'cat', 'cam', 'mat', 'piso', 'div', 'dim', 'vol', 'un', 'qty', 'custo', 'arts', 'act', 'j', 'fonte', 'est', 'obs']; J = []
    for e, l in zip(E, L): d = {k: e[k] for k in K if e[k] not in ('', [], None)}; d['g'] = l; d['bb'] = [round(float(x), 3) for x in (*e['v'].min(0), *e['v'].max(0))] if len(e['v']) else None; J.append(d)
    w = lambda n, o: json.dump(o, open(os.path.join(APP, n), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    w('elementos.json', J); w('artigos.json', ART); w('salas.json', [{k: v for k, v in r.items()} for r in SALAS]); w('materiais_bim.json', COR)
    B = json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto/base.json'), encoding='utf8')); I_ = json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto/instalacoes.json'), encoding='utf8')); C = json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto/calendario.json'), encoding='utf8')); ES = json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto/estrutura.json'), encoding='utf8'))
    w('calendario.json', C); w('circuitos.json', I_['CIRC']); w('camadas.json', {k: v for k, v in I_['LAY'].items()}); w('projeto.json', dict(nome='Prairie v2', local='Adro Velho, Assafarge/Antanhol, Coimbra', cotas=B['cotas'], vaos=B['vaos'], gfo=B['V2']['gfo'], ffo=B['V2']['ffo'], parede=B['PAREDE'], cobertura=B['COBERTURA'], pavimento=B['PAVIMENTO'], piso1=B['PISO1'], vidro=B['VIDRO'], estrutura=B['ESTRUTURA'], terreno=B['TERRENO'], inst=B['INST'], quadro=ES['quadro'], ligacoes=ES['ligacoes'], lote=B['lote'], core=B['CORE'], gar=B['GAR'], ent=B['ENT'], **{k: ARQ[k] for k in ('area_util', 'abc')}, terras=[ARQ[k] for k in ('escavacao', 'aterro', 'caixa_laje')], termica=dict(mensal=TERM['aquecimento_kWh_m2a']['mensal'], horario=TERM['aquecimento_kWh_m2a']['horario_reportar'], carga=TERM['carga_aquecimento_W'], pavimento=TERM['U']['pavimento_com_terreno'])))
    sys.path.insert(0, os.path.join(R, 'PROJECT_DATABASE/fonte/_src')); sys.dont_write_bytecode = True; import lote
    s = .5; xs = np.arange(-20, 44+1e-6, s); ys = np.arange(-25, 37+1e-6, s); nat = [[round(lote.nat(x, y)-lote.FFL, 3) for x in xs] for y in ys]; pr = [[round(lote.ground(x, y), 3) for x in xs] for y in ys]
    w('terreno.json', dict(x0=-20, y0=-25, s=s, nx=len(xs), ny=len(ys), nat=sum(nat, []), prop=sum(pr, []), curvas=lote.contours(), ffl=lote.FFL, estado='HIPÓTESE: plano ajustado ao EU-DEM 25 m; sem levantamento topográfico'))
    db = os.path.join(R, 'PROJECT_DATABASE/prairie.sqlite'); os.path.exists(db) and os.remove(db); q = sqlite3.connect(db); js = lambda o: json.dumps(o, ensure_ascii=False)
    q.execute('create table elemento(id text primary key, nome text, ifc text, disciplina text, categoria text, camada text, material text, piso text, divisao text, dimensoes text, volume real, unidade text, quantidade real, custo real, artigos text, atividade text, janela text, fonte text, estado text, obs text)')
    q.executemany('insert into elemento values('+','.join('?'*20)+')', [tuple(js(e[k]) if isinstance(e[k], (list, dict)) else e[k] for k in ('id', 'nome', 'ifc', 'disc', 'cat', 'cam', 'mat', 'piso', 'div', 'dim', 'vol', 'un', 'qty', 'custo', 'arts', 'act', 'j', 'fonte', 'est', 'obs')) for e in E])
    q.execute('create table artigo(codigo text primary key, capitulo text, designacao text, unidade text, quantidade real, preco_unitario real, total real, origem text, atividade text, quantidade_modelo real, elementos int)'); q.executemany('insert into artigo values(?,?,?,?,?,?,?,?,?,?,?)', [(k, a['capn'], a['des'], a['un'], a['qty'], a['pu'], a['tot'], a['org'], a['act'], a['qty_modelo'], a['n_el']) for k, a in ART.items()])
    q.execute('create table atividade(codigo text primary key, nome text, semanas real, precedencias text)'); q.executemany('insert into atividade values(?,?,?,?)', [(a[0], a[1], a[2], js(a[3])) for a in (C if isinstance(C, list) else C['list'])])
    q.execute('create table divisao(piso text, codigo text, nome text, retangulo text, area_util real, tipo text)'); q.executemany('insert into divisao values(?,?,?,?,?,?)', [(r['fl'], r['n'], r['label'], js(r['r']), r['area'], r['t']) for r in SALAS]); q.commit(); q.close()
    print('dados OK', len(P), 'vértices', len(I)//3, 'triângulos', round(os.path.getsize(os.path.join(APP, 'bim.bin'))/1e6, 1), 'MB')
def glb():
    import trimesh; from trimesh.visual.material import PBRMaterial; S = trimesh.Scene(); mt = {k: PBRMaterial(name=k, baseColorFactor=[round(255*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)) for c in (int(v['cor'][i:i+2], 16)/255 for i in (1, 3, 5))]+[int(255*v.get('a', 1))], roughnessFactor=v.get('r', .8), metallicFactor=v.get('m', 0), alphaMode='BLEND' if v.get('a', 1) < 1 else 'OPAQUE') for k, v in COR.items()}
    for e in E:
        p, n, i = normais(e['v'], e['t'], e['suave'])
        if not len(i): continue
        p = p[:, [0, 2, 1]]; n = n[:, [0, 2, 1]]; f = i.reshape(-1, 3); A = p[f]; f = f if (np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0])*n[f[:, 0]]).sum() > 0 else f[:, ::-1]
        m = trimesh.Trimesh(p, f, vertex_normals=n, process=False); m.visual = trimesh.visual.TextureVisuals(material=mt[e['mat']]); m.metadata = dict(nome=e['nome'], act=e['act'], j=e['j'], cat=e['cat'], cam=e['cam'], disc=e['disc'], piso=e['piso'], custo=e['custo']); S.add_geometry(m, node_name=e['id'], geom_name=e['id'])
    S.export(os.path.join(R, 'MODELS/prairie_bim.glb')); print('GLB OK', round(os.path.getsize(os.path.join(R, 'MODELS/prairie_bim.glb'))/1e6, 1), 'MB')
def ifc():
    import ifcopenshell, ifcopenshell.guid as G; f = ifcopenshell.file(schema='IFC4'); c = f.create_entity; g = lambda: G.new()
    p3 = lambda *a: c('IfcCartesianPoint', tuple(float(x) for x in a)); ax = c('IfcAxis2Placement3D', p3(0, 0, 0)); own = None
    un = c('IfcUnitAssignment', [c('IfcSIUnit', None, 'LENGTHUNIT', None, 'METRE'), c('IfcSIUnit', None, 'AREAUNIT', None, 'SQUARE_METRE'), c('IfcSIUnit', None, 'VOLUMEUNIT', None, 'CUBIC_METRE'), c('IfcSIUnit', None, 'PLANEANGLEUNIT', None, 'RADIAN'), c('IfcSIUnit', None, 'MASSUNIT', 'KILO', 'GRAM')])
    ctx = c('IfcGeometricRepresentationContext', None, 'Model', 3, 1e-5, ax, None); body = c('IfcGeometricRepresentationSubContext', 'Body', 'Model', ParentContext=ctx, TargetView='MODEL_VIEW'); pr = c('IfcProject', g(), own, 'Prairie v2', 'Gémeo digital; projeto preliminar, não validado por projetistas responsáveis', RepresentationContexts=[ctx], UnitsInContext=un)
    pl = lambda rel=None, z=0: c('IfcLocalPlacement', rel, c('IfcAxis2Placement3D', p3(0, 0, z)))
    gms = lambda d: (int(d), int((d-int(d))*60), int(((d-int(d))*60-int((d-int(d))*60))*60)); l0 = pl(); site = c('IfcSite', g(), own, 'Lote', ObjectPlacement=l0, CompositionType='ELEMENT', RefLatitude=gms(40.174952), RefLongitude=gms(-8.457829), RefElevation=172.5); l1 = pl(l0); bl = c('IfcBuilding', g(), own, 'Casa Prairie v2', ObjectPlacement=l1, CompositionType='ELEMENT', ElevationOfRefHeight=172.5)
    ST = {k: c('IfcBuildingStorey', g(), own, n, ObjectPlacement=l1, CompositionType='ELEMENT', Elevation=float(z)) for k, n, z in (('FUN', 'Fundações', -.8), ('RC', 'Rés do chão', 0), ('P1', 'Piso 1', 3), ('COB', 'Cobertura', 5.9), ('EXT', 'Exteriores', 0))}
    c('IfcRelAggregates', g(), own, None, None, pr, [site]); c('IfcRelAggregates', g(), own, None, None, site, [bl]); c('IfcRelAggregates', g(), own, None, None, bl, list(ST.values()))
    SY = {k: c('IfcPresentationStyleAssignment', [c('IfcSurfaceStyle', k, 'BOTH', [c('IfcSurfaceStyleRendering', c('IfcColourRgb', None, *[int(v['cor'][i:i+2], 16)/255 for i in (1, 3, 5)]), 1-v.get('a', 1.), ReflectanceMethod='NOTDEFINED')])]) for k, v in COR.items()} if False else {k: c('IfcSurfaceStyle', k, 'BOTH', [c('IfcSurfaceStyleRendering', c('IfcColourRgb', None, *[int(v['cor'][i:i+2], 16)/255 for i in (1, 3, 5)]), float(1-v.get('a', 1.)), ReflectanceMethod='NOTDEFINED')]) for k, v in COR.items()}
    MT = {k: c('IfcMaterial', v.get('n', k)) for k, v in COR.items()}; por = collections.defaultdict(list); pm = collections.defaultdict(list); pa = collections.defaultdict(list); T = lambda s: c('IfcText', str(s)); RR = lambda x: c('IfcReal', float(x)); sp = []
    for e in E:
        if not len(e['t']): continue
        v = e['v']*[1, -1, 1]; k = c('IfcTriangulatedFaceSet', c('IfcCartesianPointList3D', np.round(v, 4).tolist()), Closed=False, CoordIndex=(e['t'][:, ::-1]+1).tolist()); c('IfcStyledItem', k, [SY[e['mat']]]); rep = c('IfcProductDefinitionShape', Representations=[c('IfcShapeRepresentation', body, 'Body', 'Tessellation', [k])])
        cl = {'IfcPavement': 'IfcCivilElement', 'IfcSpace': 'IfcBuildingElementProxy'}.get(e['ifc'], e['ifc']); o = c(cl, g(), own, e['nome'][:250], Tag=e['id'], ObjectPlacement=l1, Representation=rep); por[e['piso']].append(o); pm[e['mat']].append(o); pa[e['act']].append(o)
        P = [c('IfcPropertySingleValue', n, None, val) for n, val in (('Disciplina', T(e['disc'])), ('Categoria', T(e['cat'])), ('Camada', T(e['cam'])), ('Divisao', T(e['div'])), ('Quantidade', RR(e['qty'])), ('Unidade', T(e['un'])), ('Atividade', T(e['act'])), ('Artigos', T(', '.join(e['arts']))), ('Fonte', T(e['fonte'])), ('Estado', T(e['est'])), ('Observacoes', T(e['obs'])))]
        c('IfcRelDefinesByProperties', g(), own, None, None, [o], c('IfcPropertySet', g(), own, 'PRA_GemeoDigital', None, P))
    for k, v in por.items(): c('IfcRelContainedInSpatialStructure', g(), own, None, None, v, ST[k])
    for k, v in pm.items(): c('IfcRelAssociatesMaterial', g(), own, None, None, v, MT[k])
    for r in SALAS:
        x0, y0, x1, y1 = r['r']; z = 3. if r['fl'] == 'p1' else 0.; pf = c('IfcArbitraryClosedProfileDef', 'AREA', None, c('IfcPolyline', [c('IfcCartesianPoint', (float(x), float(-y))) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))])); s = c('IfcExtrudedAreaSolid', pf, c('IfcAxis2Placement3D', p3(0, 0, z)), c('IfcDirection', (0., 0., 1.)), 2.6); sp.append((r['fl'], c('IfcSpace', g(), own, r['n'], ObjectPlacement=l1, Representation=c('IfcProductDefinitionShape', Representations=[c('IfcShapeRepresentation', body, 'Body', 'SweptSolid', [s])]), LongName=r['label'], CompositionType='ELEMENT')))
    for k, s in (('rc', 'RC'), ('p1', 'P1')): c('IfcRelAggregates', g(), own, None, None, ST[s], [o for q, o in sp if q == k])
    C = json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto/calendario.json'), encoding='utf8')); C = C if isinstance(C, list) else C['list']; TK = {a[0]: c('IfcTask', g(), own, a[1], Identification=a[0], IsMilestone=False, TaskTime=c('IfcTaskTime', DurationType='WORKTIME', ScheduleDuration=f'P{int(a[2])}W')) for a in C}
    for a in C:
        for d in a[3]: c('IfcRelSequence', g(), own, None, None, TK[d], TK[a[0]], None, 'FINISH_START')
        if pa[a[0]]: c('IfcRelAssignsToProcess', g(), own, None, None, pa[a[0]], None, TK[a[0]])
    f.write(os.path.join(R, 'BIM/prairie_v2.ifc')); h = ifcopenshell.open(os.path.join(R, 'BIM/prairie_v2.ifc')); print('IFC OK', len(h.by_type('IfcProduct')), 'produtos', round(os.path.getsize(os.path.join(R, 'BIM/prairie_v2.ifc'))/1e6, 1), 'MB')
if __name__ == '__main__':
    if len(sys.argv) > 1: globals()[sys.argv[1]]()
    else: P = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, k]) for k in ('dados', 'glb', 'ifc')]; sys.exit(max(p.wait() for p in P))
