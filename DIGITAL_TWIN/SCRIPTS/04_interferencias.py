"""Deteção preliminar de interferências: redes documentadas × estrutura, redes × redes e chaminés/ventilações × fotovoltaico.
Uso: SCRIPTS/.venv/Scripts/python -X utf8 SCRIPTS/04_interferencias.py -> APPLICATION/public/dados/interferencias.json + REPORTS/interferencias.csv"""
import json, os, pickle, csv, itertools, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); E = pickle.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/modelo.pkl'), 'rb'))['E']; O = []
def amostra(p, passo=.02):
    P = []; 
    for a, b in zip(p, p[1:]): a, b = np.array(a), np.array(b); n = max(1, int(np.linalg.norm(b-a)/passo)); P.append(a+(b-a)*np.linspace(0, 1, n+1)[:, None])
    return np.vstack(P)
def segdist(P, a, b): d = b-a; t = np.clip(((P-a)@d)/max(d@d, 1e-9), 0, 1); return np.linalg.norm(P-(a+t[:, None]*d), axis=1)
def grupos(P, gap=.35):
    if not len(P): return []
    G = [[P[0]]]
    for p in P[1:]: G.append([p]) if np.linalg.norm(p-G[-1][-1]) > gap else G[-1].append(p)
    return [np.mean(g, 0) for g in G]
RT = [e for e in E if e.get('eixo')]
for e in RT: e['S'] = amostra(e['eixo'])
for e in E:                                                          # prumadas verticais (tubos de queda e ventilações) também são redes
    if e['cat'] in ('Esgotos', 'Pluviais') and ('Tubo de queda' in e['nome'] or 'Ventilação' in e['nome']): v = e['v']; c = (v.min(0)+v.max(0))/2; e['S'] = amostra([(c[0], c[1], v[:, 2].min()), (c[0], c[1], v[:, 2].max())]); e['raio'] = .055; RT.append(e)
def junta(tipo, a, b, p, grav, rec): O.append(dict(id=f'INT-{len(O)+1:03d}', tipo=tipo, a=a['id'], b=b['id'], na=a['nome'], nb=b['nome'], da=a['disc'], db=b['disc'], piso=a['piso'], div=a['div'] or b['div'], p=[round(float(x), 3) for x in p], grav=grav, rec=rec, estA=a['est'], estB=b['est']))
EST = [e for e in E if e['disc'] == 'EST' and (e['cx'] or e['bar']) and e['cam'] not in ('fuste', 'sapata', 'sob a laje', 'laje')]
for e in RT:
    S, r = e['S'], e['raio']; mn, mx = S.min(0)-r, S.max(0)+r
    for s in EST:
        v = s['v']
        if (v.max(0) < mn).any() or (v.min(0) > mx).any(): continue
        h = np.zeros(len(S), bool)
        for c in s['cx']: c = np.array(c); d = np.maximum(np.maximum(c[:3]-S, S-c[3:]), 0); h |= (d*d).sum(1) < (r*.95)**2
        for b in s['bar']: b = np.array(b); h |= segdist(S, b[:3], b[3:6]) < r+b[6]*.8
        for p in grupos(S[h]):
            aco = s['cat'] == 'Aço laminado'; vg = 'Vigota' in s['nome']; D = 2*r*1000
            if aco: junta('Rede × aço laminado', e, s, p, 'Alta', 'Desviar a rede: o projeto proíbe furar perfis laminados. Confirmar a cota real na especialidade.')
            elif vg: junta('Rede × vigota LSF', e, s, p, 'Alta' if D > 90 else 'Média', f'Furo na alma com Ø {D:.0f} mm. Limite do projeto: Ø ≤ 90 mm, a meio da alma e a ≥ 0,375 m do apoio.' if D <= 90 else f'Ø {D:.0f} mm excede o furo máximo de 90 mm; correr entre vigotas ou prever cabeceira.')
            elif 'Asna' in s['nome'] or 'Madre' in s['nome']: junta('Rede × asna', e, s, p, 'Média' if D > 60 else 'Baixa', 'Ajustar a passagem entre diagonais da asna; não cortar banzos.')
            elif s['cat'] == 'Fundações': junta('Rede × fundação', e, s, p, 'Alta' if D > 100 else 'Média', 'Deixar manga ou negativo antes da betonagem e reforçar a armadura à volta.')
            elif s['mat'] == 'lsf': junta('Rede × montante LSF', e, s, p, 'Baixa' if D <= 60 else 'Média', 'Usar os furos de serviço dos montantes ou a caixa técnica de 40 mm; não furar montantes das paredes de corte.')
def pares(a, b):
    A, B = a['S'], b['S']
    if (A.max(0)+.2 < B.min(0)).any() or (B.max(0)+.2 < A.min(0)).any(): return []
    r = (a['raio']+b['raio'])*.95; H = [p for p in A if np.min(((B-p)**2).sum(1)) < r*r]; return grupos(np.array(H)) if H else []
for a, b in itertools.combinations(RT, 2):
    if a['mat'] == b['mat'] or {a['mat'], b['mat']} in ({'agua_fria', 'agua_quente'}, {'agua_quente', 'retorno'}, {'agua_fria', 'retorno'}, {'quadros', 'dorsal'}): continue
    for p in pares(a, b): g = max(a['raio'], b['raio'])*2000; junta('Rede × rede', a, b, p, 'Média' if g >= 75 else 'Baixa', 'Desencontrar as cotas no teto técnico (faixa de 0,14 m entre +2,42 e +2,56) ou inverter a ordem das redes.' if a['piso'] == 'RC' else 'Desencontrar cotas; em vala, manter 0,20 m entre redes.')
# equipamentos × carpintarias, mobiliário e outros equipamentos (caixas envolventes, sobreposição real > 2 cm nos três eixos)
EQP = [e for e in E if e['cam'] == 'equipamentos' and len(e['v']) or e['nome'].startswith('Depósito AQS')]; FX = [e for e in E if e['cat'] in ('Carpintarias', 'Mobiliário', 'Cozinha', 'Loiças e torneiras') and len(e['v']) and 'Rodapés' not in e['nome'] and 'Armário técnico' not in e['nome']]  # rodapés: uma só malha da casa inteira
def sobre(a, b, f=.02): A, B = a['v'], b['v']; lo, hi = np.maximum(A.min(0), B.min(0)), np.minimum(A.max(0), B.max(0)); return (lo+hi)/2 if (hi-lo > f).all() else None
for a, b in [*itertools.product(EQP, FX), *itertools.combinations(EQP, 2)]:
    p = sobre(a, b)
    if p is not None: junta('Equipamento × equipamento' if b in EQP else 'Equipamento × mobiliário', a, b, p, 'Média', 'Os dois ocupam o mesmo espaço: mudar um deles de sítio e manter o acesso para manutenção.')
pv = next(e for e in E if e['cat'] == 'Fotovoltaico'); v = pv['v']; lo, hi = v.min(0), v.max(0)
for e in RT+[x for x in E if x['nome'].startswith('Chaminé')]:
    w = e['v']; c = (w.min(0)+w.max(0))/2
    if w[:, 2].max() > lo[2] and e['nome'].startswith(('Ventilação', 'Chaminé')) and lo[0] < c[0] < hi[0] and lo[1] < c[1] < hi[1]: junta('Prumada × fotovoltaico', e, pv, (c[0], c[1], w[:, 2].max()), 'Alta', 'A saída na cobertura cai dentro do campo de módulos: deslocar a saída ou redistribuir as filas.')
od = dict(Alta=0, Média=1, Baixa=2); O.sort(key=lambda o: od[o['grav']]); [o.update(id=f'INT-{i+1:03d}') for i, o in enumerate(O)]
json.dump(O, open(os.path.join(R, 'APPLICATION/public/dados/interferencias.json'), 'w', encoding='utf8'), ensure_ascii=False)
with open(os.path.join(R, 'REPORTS/interferencias.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['ID', 'Tipo', 'Gravidade', 'Elemento A', 'Designação A', 'Elemento B', 'Designação B', 'Piso', 'x', 'y', 'z', 'Revisão recomendada']); [w.writerow([o['id'], o['tipo'], o['grav'], o['a'], o['na'], o['b'], o['nb'], o['piso'], *[str(k).replace('.', ',') for k in o['p']], o['rec']]) for o in O]
import collections; print('interferências', len(O), collections.Counter((o['tipo'], o['grav']) for o in O)); [print(o['id'], o['tipo'], '|', o['na'][:60], '×', o['nb'][:50], o['p']) for o in O if o['grav'] == 'Alta'][:40]
