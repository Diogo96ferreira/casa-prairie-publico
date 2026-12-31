# -*- coding: utf-8 -*-
"""Extrai os dados de projeto (Prairie v2) do instantâneo das fontes para JSON.
Corre os geradores originais numa CÓPIA (PROJECT_DATABASE/fonte): os originais nunca são tocados.
Uso: python -X utf8 SCRIPTS/01_extrair.py [base|estrutura|instalacoes|medicoes|calendario]   (sem argumento: tudo, em paralelo)"""
import sys, os, json, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); DT = os.path.dirname(H); F = os.path.join(DT, 'PROJECT_DATABASE', 'fonte'); O = os.path.join(DT, 'PROJECT_DATABASE', 'saida', 'bruto')
os.makedirs(O, exist_ok=True); sys.path[:0] = [os.path.join(F, '_src', 'v2'), os.path.join(F, '_src')]
def limpa(o):
    if isinstance(o, dict): return {str(k): limpa(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)): return [limpa(v) for v in o]
    if hasattr(o, 'item'): return o.item()
    return o if isinstance(o, (int, float, str, bool)) or o is None else str(o)
def grava(n, d): json.dump(limpa(d), open(os.path.join(O, n + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('OK', n)
def base():
    import base as B, lote as L
    grava('base', dict(V2=B.V2, vaos=B.vaos(), PILARES=B.PILARES, CORE=B.CORE, GAR=B.GAR, GARS=B.GARS, COZN=B.COZN, YG=B.YG, ENT=B.ENT, ALP=B.ALP, PERG=B.PERG, VAZIO=B.VAZIO, ESC=B.ESC, PISCINA=B.PISCINA, ESC1=B.ESC1, ESCP=B.ESCP, ESC2=B.ESC2,
        LAR=B.LAREIRA, LARP=B.LAR_PLANTA, PAREDE=B.PAREDE, COBERTURA=B.COBERTURA, PAVIMENTO=B.PAVIMENTO, PISO1=B.PISO1, VIDRO=B.VIDRO, ESTRUTURA=B.ESTRUTURA, TERRENO=B.TERRENO, INST=B.INST, SHAFTS=B.SHAFTS, DECISOES=B.DECISOES,
        cotas=dict(FFL=B.FFL, Z_P1=B.Z_P1, CEIL_RC=B.CEIL_RC, CEIL_TEC=B.CEIL_TEC, CEIL_P1=B.CEIL_P1, EAVE=B.EAVE, PITCH=B.PITCH, OVH=B.OVH, RIDGE=B.RIDGE, GAR_EAVE=B.GAR_EAVE, GAR_RIDGE=B.GAR_RIDGE, GAR_OVH=B.GAR_OVH, Z_TERR=B.Z_TERR, ENT_Z0=B.ENT_Z0, ENT_Z1=B.ENT_Z1, ENT_BEIR=B.ENT_BEIR, SALA_GLASS_TOP=B.SALA_GLASS_TOP, DOOR_H=B.DOOR_H, GD_H=B.GD_H, HEAD_W=B.HEAD_W, SILL_W=B.SILL_W, TE=B.TE, TI=B.TI),
        rooms=[dict(piso=p, n=n, r=r, t=t, area=B.net(r), label=next(q['label'] for q in B.V2['gf' if p == 'r/c' else 'ff'] if q['n'] == n and q['r'] == r)) for p, n, r, t in B.ROOMS],
        lote=dict(PT=L.PT, Z0=L.Z0, GX=L.GX, GY=L.GY, LOT=L.LOT, ROAD=L.ROAD, PADS=L.PADS, WALLS=L.WALLS, latlon=[40.174952, -8.457829])))
def estrutura():
    import calc_estrutura as E
    q = lambda s: re.sub(r'<[^>]+>', '', s)
    grava('estrutura', dict(walls_rc=E.walls_rc, walls_p1=E.walls_p1, vigotas=E.jo, asnas=E.tr, vigas=[dict(n=n, a=a, b=b, perfil=v['c'].nome, qn=v['n'], dim=getattr(v['c'],'dims',None) or {k:x for k,x in vars(v['c']).items() if isinstance(x,(int,float))}) for n, a, b, v in E.beams], vigasC=[dict(n=n, a=a, b=b, perfil=v['c'].nome, qn=v['n'], dim=getattr(v['c'],'dims',None) or {k:x for k,x in vars(v['c']).items() if isinstance(x,(int,float))}) for n, a, b, v in E.beamsC],
        pilares=E.pil, quadro=[[q(str(c)) for c in r] for r in E.SUMMARY], ligacoes=[[q(str(c)) for c in r] for r in E.LIGS], TP={'|'.join(k): v for k, v in E.TP.items()}, macicos=E.mc, torre=E.TORRE))
def instalacoes():
    import gerar_instalacoes as I
    grava('instalacoes', dict(POS=I.POS, ROUTES=I.ROUTES, CIRC=I.CIRC, CV=I.CV, ZCV=I.ZCV, TP=I.TP, CT=I.CT, LAY=I.LAY, ARM=I.ARM, PAIN=I.PAIN, FV0=I.FV0, FVBOX=I.FV_BOX))
def medicoes():
    import medicoes as M
    grava('medicoes', dict(CAPS=M.CAPS, F2=M.F2))
def calendario():
    t = open(os.path.join(F, '_src', 'v2', 'caderno.py'), encoding='utf-8').read(); i = t.index('TK = ['); g = {}; exec(t[i:t.index('ES, EF, D')], g); grava('calendario', g['TK'])
T = dict(base=base, estrutura=estrutura, instalacoes=instalacoes, medicoes=medicoes, calendario=calendario)
if len(sys.argv) > 1: T[sys.argv[1]]()
else:
    P = [(n, subprocess.Popen([sys.executable, '-X', 'utf8', __file__, n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')) for n in T]; mau = 0
    for n, p in P: s = p.communicate()[0]; mau |= p.returncode; print(f'[{n}]', s[-1500:] if p.returncode else s.strip().splitlines()[-1])
    sys.exit(mau)
