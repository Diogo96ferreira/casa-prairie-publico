"""Junta todo o contexto do projeto em ../CONTEXTO_CASA.md. Correr: python -X utf8 SCRIPTS/22_contexto.py
Parte 1 = DOCUMENTATION/contexto_resumo.md (editar aí); o resto sai dos dados e documentos em vigor."""
import sys, os, re, json, html
from html.parser import HTMLParser
from collections import OrderedDict
sys.dont_write_bytecode = True
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = os.path.dirname(T)
sys.path[:0] = [C+'/_src/v2', C+'/_src']
import base as B, lote as L, eletrica as E, medicoes as M
ler = lambda p: open(p, encoding='utf8').read()
J = lambda p: json.loads(ler(p))
D = T+'/APPLICATION/public/dados/'
O = []
def w(*a): O.extend(a)
def lim(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', str(s)))).strip().replace('|', '/')
def n(v):
    if isinstance(v, bool): return 'sim' if v else 'não'
    if isinstance(v, float): return f'{v:.3f}'.rstrip('0').rstrip('.').replace('.', ',')
    if isinstance(v, (list, tuple)): return '; '.join(n(x) for x in v)
    if isinstance(v, dict): return '; '.join(f'{k}: {n(x)}' for k, x in v.items())
    return lim('' if v is None else v)
def tab(cab, linhas):
    w('', '| '+' | '.join(cab)+' |', '|'+'---|'*len(cab)); [w('| '+' | '.join(n(c) for c in l)+' |') for l in linhas]; w('')
def eur(v): return f'{v:,.2f}'.replace(',', ' ').replace('.', ',').replace(',00', '')
def dic(d, nivel=0):
    for k, v in d.items():
        if isinstance(v, dict) and len(n(v)) > 160: w('  '*nivel+f'- **{k}**'); dic(v, nivel+1)
        elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            w('  '*nivel+f'- **{k}**'); [w('  '*(nivel+1)+'- '+n(x)) for x in v]
        else: w('  '*nivel+f'- **{k}**: {n(v)}')
def baixa(t, k, fora=()):
    """Markdown existente, com os títulos k níveis abaixo e sem o primeiro título."""
    t = re.sub(r'\A# .*\n', '', t); return re.sub(r'^(#+) ', lambda m: '#'*min(6, len(m[1])+k)+' ', t, flags=re.M).strip()

class H(HTMLParser):
    """HTML dos documentos -> Markdown (títulos, texto, listas, tabelas)."""
    FORA = {'style', 'script', 'svg', 'head', 'nav', 'button'}; VAZ = {'br', 'img', 'hr', 'meta', 'link', 'input', 'col'}
    BLOCO = {'p', 'div', 'section', 'li', 'figcaption', 'header', 'footer', 'ul', 'ol', 'dt', 'dd', 'figure', 'summary', 'details', 'blockquote', 'article', 'main', 'aside', 'pre'}
    def __init__(s): super().__init__(); s.o=[]; s.b=''; s.fora=0; s.tb=None; s.pre=''
    def fecha(s):
        t = re.sub(r'\s+', ' ', s.b).strip(); s.b = ''
        if t: s.o.append(s.pre+t)
        s.pre = ''
    def handle_starttag(s, t, a):
        if s.fora: s.fora += t in s.FORA; return
        if t in s.FORA: s.fora = 1; return
        if s.tb is not None:
            if t == 'tr': s.tb.append([])
            elif t in ('td', 'th'):
                if not s.tb: s.tb.append([])
                s.tb[-1].append(''); s.span = int(dict(a).get('colspan') or 1)
            elif t in ('br', 'p', 'div', 'li') and s.tb and s.tb[-1]: s.tb[-1][-1] += ' '
            return
        if t == 'table': s.fecha(); s.tb = []
        elif re.fullmatch('h[1-6]', t): s.fecha(); s.pre = '#'*min(6, int(t[1])+2)+' '
        elif t in s.BLOCO:
            s.fecha()
            if t == 'li': s.pre = '- '
        elif t == 'br': s.b += ' '
        elif t in ('b', 'strong') : s.b += '**'
    def handle_endtag(s, t):
        if s.fora: s.fora -= t in s.FORA; return
        if t == 'table' and s.tb is not None:
            R = [[re.sub(r'\s+', ' ', c).strip().replace('|', '/') for c in r] for r in s.tb if any(c.strip() for c in r)]
            if R:
                k = max(map(len, R)); R = [r+['']*(k-len(r)) for r in R]
                s.o.append('\n'.join(['| '+' | '.join(R[0])+' |', '|'+'---|'*k]+['| '+' | '.join(r)+' |' for r in R[1:]]))
            s.tb = None; return
        if s.tb is not None:
            if t in ('td', 'th') and s.tb and s.tb[-1]: s.tb[-1] += ['']*(s.span-1)
            return
        if re.fullmatch('h[1-6]', t) or t in s.BLOCO: s.fecha()
        elif t in ('b', 'strong'): s.b += '**'
    def handle_data(s, d):
        if s.fora: return
        if s.tb is not None:
            if s.tb and s.tb[-1]: s.tb[-1][-1] += d
        else: s.b += d
def doc(f):
    h = H(); h.feed(ler(C+'/documentos_tecnicos/v2/'+f)); h.fecha(); out = []
    for x in h.o:
        x = x.replace('****', '')
        if x.startswith('#'): x = x.replace('**', '')
        if x.count('**') % 2: x = x.replace('**', '')
        if out and x == out[-1]: continue
        out.append(x)
    r = ''
    for a, b in zip(out, out[1:]+['']): r += a+('\n' if a.startswith('- ') and b.startswith('- ') else '\n\n')
    return r.strip()

# ---------------------------------------------------------------- nomes
NOME = {('r/c' if p == 'gf' else 'piso 1', s['n']): s['label'] for p in ('gf', 'ff') for s in B.V2[p]}
sala = lambda p, k: NOME.get(({'rc': 'r/c', 'p1': 'piso 1'}.get(p, p), k), {'gar': 'Garagem', 'ent': 'Entrada', 'janr': 'Recanto do jantar', 'garr': 'Recanto da garagem', 'pas': 'Passadiço'}.get(k, k))
MOB = {**E.MOBN}
LADO = {'N': 'norte', 'S': 'sul', 'E': 'nascente', 'O': 'poente', 'W': 'poente'}

CAB = {'piso': 'Piso', 'n': 'Código', 'r': 'Retângulo', 't': 'Tipo', 'area': 'Área (m²)', 'label': 'Nome', 'fl': 'Piso (código)', 'nome': 'Nome', 'pts': 'Pontos', 'kw': 'kW', 'fase': 'Fase', 'sec': 'Secção (mm²)', 'prot': 'Disjuntor', 'sim': 'Simultaneidade', 'dr': 'Diferencial', 'L': 'Comprimento (m)', 'I': 'Corrente (A)', 'dU': 'Queda de tensão (%)', 'luz': 'Luz', 'obs': 'Notas', 'cabo': 'Cabo total (m)', 'dUt': 'Queda total (%)', 'div': 'Divisão', 'tomadas': 'Tomadas', 'rj45': 'Rede (RJ45)'}
def salta(t, a, b, aviso):
    i = t.index(a); j = t.index(b, i+5); return t[:i]+a+'\n\n'+aviso+'\n\n'+t[j:]
# ================================================================ PARTE 1
w(ler(T+'/DOCUMENTATION/contexto_resumo.md').strip(), '', '---', '')
w('# Parte 2. Pedidos e decisões do dono', '', baixa(ler(T+'/DOCUMENTATION/contexto_pedidos.md'), 1), '')

w('# Parte 3. Geometria da casa', '', 'Metros. x para nascente, y para **sul**, z para cima. Origem no canto noroeste do corpo principal, cota 0 = +172,50. Retângulos: x inicial; y inicial; x final; y final.', '')
w('## 3.1 Divisões e áreas (fonte: projeto de arquitetura, dados da app)')
S = J(D+'salas.json'); S = S if isinstance(S, list) else list(S.values())
ks = [k for k in S[0] if k not in ('poly', 'cam', 'eq')]
tab([CAB.get(c, c) for c in ks], [[s.get(k) for k in ks] for s in S])
w('## 3.2 Retângulos usados nos cálculos'); tab(['Piso', 'Divisão', 'Retângulo', 'Lados'], [(p, sala(p, k), r, f'{n(round(r[2]-r[0],2))} × {n(round(r[3]-r[1],2))}') for p, k, r, _ in B.ROOMS])
w('## 3.3 Vãos exteriores'); tab(['Vão', 'Piso', 'Fachada', 'De', 'Até', 'Plano da parede', 'Peitoril', 'Padieira', 'Tipo'], [(v[0], 'r/c' if v[1] == 0 else 'piso 1', LADO.get(v[2], v[2]), *v[3:]) for v in B.vaos()])
w('## 3.4 Portas e passagens da planta', '', 'Eixo h = parede este-oeste (linha y); v = parede norte-sul (linha x). Tipo d = porta, o = passagem aberta, w = janela, g = vidraça; outros conforme o desenho.')
for p, t in (('gfo', 'r/c'), ('ffo', 'piso 1')): w('', f'**{t}**'); tab(['Tipo', 'Eixo', 'Linha', 'De', 'Até', 'Largura'], [(o['k'], o['ax'], o['c'], o['a'], o['b'], round(o['b']-o['a'], 2)) for o in B.V2[p]])
w('## 3.5 Mobiliário na planta')
for p, t in (('gfm', 'r/c'), ('ffm', 'piso 1')): w('', f'**{t}**'); tab(['Peça', 'Retângulo', 'Medidas'], [(MOB.get(m['k'], m['k']), m['r'], f"{n(round(m['r'][2]-m['r'][0],2))} × {n(round(m['r'][3]-m['r'][1],2))}") for m in B.V2[p]])
w('## 3.6 Paredes, pavimentos e coberturas')
for t, c in (('Parede exterior (de dentro para fora)', B.PAREDE), ('Cobertura', B.COBERTURA), ('Pavimento térreo', B.PAVIMENTO)):
    w('', f'**{t}**'); tab(['Camada', 'Espessura (m)', 'Condutibilidade (W/m·K)', 'Resistência ao vapor (µ)'], [(c0, f'{e:g}'.replace('.', ','), l, m) for c0, e, l, m in c])
w('**Laje do piso 1:** '+n(B.PISO1)+'.', '', '**Vidro:** '+n(B.VIDRO)+'.', '')
w('## 3.7 Cotas e elementos principais', '')
dic(OrderedDict([('Escada', B.ESCADA_TXT), ('Teto do r/c', B.CEIL_RC), ('Teto técnico', B.CEIL_TEC), ('Piso 1', B.Z_P1), ('Teto do piso 1 (cota)', B.CEIL_P1), ('Beirado', B.EAVE), ('Cumeeira', B.RIDGE), ('Inclinação (graus)', B.PITCH), ('Avanço do beirado', B.OVH), ('Garagem: retângulos', B.GARS), ('Garagem: beirado e cumeeira', (B.GAR_EAVE, B.GAR_RIDGE)), ('Entrada', B.ENT), ('Corpo principal', B.CORE), ('Alargamento norte da cozinha', B.COZN), ('Vazio da sala', B.VAZIO), ('Pérgola', B.PERG), ('Deck', B.DECK), ('Telas do deck (lado; de; até)', B.TELAS), ('Pilares da fachada sul', B.PILARES), ('Couretes', B.SHAFTS), ('Arrumo sob a escada', B.ARRUMO)]))
for t, d in (('Lareira', B.LAREIRA), ('Churrasco', B.CHURR), ('Cobertura do churrasco', B.COBC), ('Estrutura (critérios)', B.ESTRUTURA), ('Instalações (critérios)', B.INST), ('Decisões técnicas', B.DECISOES), ('Terreno (hipóteses de cálculo)', B.TERRENO)): w('', f'### {t}', ''); dic(d)

w('', '# Parte 4. Lote e jardim', '', 'Mesmas coordenadas da casa.', '')
dic(OrderedDict([('Limites do lote (cantos)', L.LOT), ('Rua', L.ROAD), ('Cota do terreno aplanado', L.NIVEL), ('Piscina', L.PISCINA), ('Vedação da piscina', L.VEDACAO), ('Portão da piscina', L.PORTAO_PISC), ('Relvado', L.RELVADO), ('Canil', L.CANIL), ('Galinheiro', L.GALINHEIRO), ('Estufa', L.ESTUFA), ('Horta', L.HORTA), ('Latada', L.LATADA), ('Arrumos de jardim', L.ARRUMOS), ('Compostores', L.COMPOST), ('Muros', L.WALLS), ('Plataformas', L.PADS), ('Zonas de árvores', L.ZONES), ('Plano do terreno natural (dados EU-DEM, imprecisos)', L.EUDEM)]))
w('', '## Árvores de fruto'); tab(['N.º', 'Árvore', 'Variedade', 'x', 'y', 'Grupo', 'Colheita (mês inicial; final)'], [o[:7] for o in L.ORCHARD])
w('## Frutos pequenos'); tab(['Fruto', 'Variedade', 'Colheita (mês inicial; final)'], L.PEQUENOS_FRUTOS)

w('# Parte 5. Eletricidade, rede e pontos de instalação', '', '## 5.1 Níveis de luz pretendidos (lux)')
tab(['Divisão', 'Lux'], [(sala('rc', k) if ('r/c', k) in NOME else sala('p1', k), v) for k, v in E.LUX.items()])
R = J(C+'/_src/v2/instalacoes_resumo.json')
w('## 5.2 Circuitos'); X = R['circuitos']
if isinstance(X[0], dict): k = list(X[0]); tab([CAB.get(c, c) for c in k], [[x.get(c) for c in k] for x in X])
else: tab([str(i+1) for i in range(max(map(len, X)))], X)
w('## 5.3 Pontos por divisão'); X = R['pontos_por_divisao']
if isinstance(X[0], dict): k = list(X[0]); tab([CAB.get(c, c) for c in k], [[x.get(c) for c in k] for x in X])
else: tab([str(i+1) for i in range(max(map(len, X)))], X)
w(f"## 5.4 Todos os {len(R['posicoes'])} pontos, com posição", '', 'z = altura ao chão do piso, em metros.')
tab(['Tipo', 'Piso', 'Divisão', 'Etiqueta', 'Elemento', 'x', 'y', 'z', 'Especificação', 'Observações'], [[q.get(k) for k in ('sp', 'piso', 'div', 'tag', 'elem', 'x', 'y', 'z', 'espec', 'obs')] for q in R['posicoes']])
w('## 5.5 Restantes resultados das instalações', ''); dic({k: v for k, v in R.items() if k not in ('circuitos', 'pontos_por_divisao', 'posicoes')})

w('', '# Parte 6. Resultados dos cálculos', '', 'Pré-dimensionamento. Não substitui projeto assinado.', '')
for t, f in (('Estrutura', 'estrutura'), ('Térmica', 'termica'), ('Arquitetura', 'arquitetura'), ('Aquário', 'aquario')): w('', f'## {t}', ''); dic(J(f'{C}/_src/v2/{f}_resumo.json'))

TODOS = J(D+'artigos.json'); f2 = {lim(x[0]) for x in M.F2}; A = {k: a for k, a in TODOS.items() if lim(a['des']) not in f2}; tot = sum(a['tot'] for a in A.values())
w('', '# Parte 7. Medições e orçamento', '', f'{len(A)} artigos, sem a fase 2, **{eur(tot)} € sem IVA**. São estimativas, sem orçamentos de construtores.')
CP = OrderedDict()
for a in A.values(): CP.setdefault((a['cap'], a['capn']), []).append(a['tot'])
w('', '## 7.1 Resumo por capítulo'); tab(['Capítulo', 'Descrição', 'Total (€)', '%'], [(c, d, eur(sum(v)), f'{100*sum(v)/tot:.1f}'.replace('.', ',')) for (c, d), v in CP.items()])
w('## 7.2 Artigos')
for (c, d) in CP: w('', f'### {c}. {d}'); tab(['Art.', 'Descrição', 'Un.', 'Quant.', 'Preço unit. (€)', 'Total (€)', 'Origem do preço ou da medida'], [(k, a['des'], a['un'], a['qty'], eur(a['pu']), eur(a['tot']), a['org']) for k, a in A.items() if a['cap'] == c])
w('## 7.3 Fase 2 (fora do total)', '', 'Trabalhos de jardim que se propôs adiar. É proposta de orçamento, não decisão do dono.'); tab(['Descrição', 'Un.', 'Quant.', 'Preço unit. (€)', 'Total (€)'], [(x[0], x[1], x[2], eur(x[3]), eur(x[2]*x[3])) for x in M.F2]); w(f'**Total: {eur(sum(x[2]*x[3] for x in M.F2))} € sem IVA.**', '')

K = J(D+'calendario.json'); nm = {k[0]: k[1] for k in K}; ini = {}
def fim(i):
    a = next(k for k in K if k[0] == i); ini[i] = max([fim(d if isinstance(d, str) else d[0]) for d in a[3]] or [0]); return ini[i]+a[2]
F = {k[0]: fim(k[0]) for k in K}
w('# Parte 8. Calendário preliminar da obra', '', f'Caminho mais longo: {n(max(F.values()))} semanas, só com dependências fim-início e sem paragens. Durações assumidas, por validar com construtor.'); tab(['Atividade', 'Semanas', 'Começa após a semana', 'Acaba na semana', 'Depende de'], [(k[1], k[2], ini[k[0]], F[k[0]], ', '.join(nm[d if isinstance(d, str) else d[0]] for d in k[3])) for k in K])

w('# Parte 9. Acabamentos', '', 'Preços estimados. A diferença de preço das escolhas **não** está no total da obra.')
Q = J(D+'acabamentos.json'); esc = J(T+'/PROJECT_DATABASE/escolhas.json'); esc = next((esc[k] for k in ('esc', 'atual', 'escolhas') if isinstance(esc.get(k), dict)), esc)
def op(g, i): return next((o for o in g['ops'] if o['id'] == i), None)
w('', '## 9.1 Escolhas atuais'); tab(['Zona', 'Elemento', 'Escolha'], [(g['grupo'], g['nome'], (op(g, esc.get(g['id'], 'p')) or {}).get('nome', esc.get(g['id'], 'p'))) for g in Q['grupos']])
w('## 9.2 Todas as opções')
w('', 'Diferença = preço a mais ou a menos por unidade em relação ao acabamento do projeto (€, estimativa).')
for g in Q['grupos']:
    a = g.get('art'); u = g.get('un') or (TODOS.get(a) or {}).get('un', '')
    w('', f"### {g['grupo']}: {g['nome']}", '', ' '.join(x for x in ((f'Artigo do orçamento: {a}.' if a else ''), n(g.get('nota'))) if x))
    tab(['Opção', 'Família', f'Diferença (€/{u or "un"})'], [(o['nome'], o.get('cat', 'do projeto'), o.get('dif', 0)) for o in g['ops']])

w('# Parte 10. Estado, conflitos e pendentes', '')
for f, t in (('SOURCE_OF_TRUTH', 'Fontes e prioridade'), ('ASSUMPTIONS', 'Pressupostos'), ('CONFLICTS', 'Conflitos encontrados'), ('TODO', 'Por fazer'), ('PROGRESS', 'Progresso'), ('CHANGELOG', 'Histórico de alterações'), ('GEOMETRY_VALIDATION', 'Validação da geometria'), ('CLAUDE', 'Notas técnicas para retomar o trabalho')): w('', f'## {t} ({f}.md)', '', baixa(ler(f'{T}/{f}.md'), 1))

def TX(f):
    x = doc(f'Prairie_{f}.html')
    if f == 'instalacoes': x = salta(x, '#### 11. Posições de todos os pontos', '#### 12. ', 'Ver a secção 5.4 deste ficheiro.')
    if f == 'caderno_construtor': x = salta(x, '#### 2. Medições', '\n#### 3', 'Ver a secção 7.2 deste ficheiro.')
    return x
w('', '# Parte 11. Documentos técnicos em vigor (texto integral, sem desenhos)', '', 'Os desenhos estão nos PDF e DXF em `documentos_tecnicos/v2`. As imagens não cabem num ficheiro de texto.')
for f, t in (('RELATORIO_FINAL_v2', 'Relatório final'), ('arquitetura', 'Arquitetura'), ('estudo_estabilidade', 'Estudo de estabilidade'), ('aquario_dimensionamento', 'Aquário: dimensionamento'), ('termica', 'Térmica'), ('instalacoes', 'Instalações'), ('complementares', 'Complementares'), ('caderno_construtor', 'Caderno do construtor'), ('custos_financiamento', 'Custos e financiamento')): w('', f'## {t}', '', TX(f))

t = re.sub(r'\n{3,}', '\n\n', '\n'.join(O))+'\n'
t = re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+', '[email]', t); t = re.sub(r'[A-Z]:[\\/]Users[\\/][^\\/\s]+', '~', t)
partes = re.findall(r'^# (Parte .*)$', t, re.M)
i = t.index('\n## 1. '); t = t[:i]+'\n**Este ficheiro tem o projeto todo.** A parte 1 é o resumo; o detalhe vem a seguir:\n\n'+'\n'.join('- '+p for p in partes)+'\n'+t[i:]
t = t.replace(' É um resumo: em caso', ' Em caso', 1)
open(C+'/CONTEXTO_CASA.md', 'w', encoding='utf8', newline='\n').write(t)
print(t.count('\n'), 'linhas', len(t), 'caracteres'); L_ = t.split('\n')
P = [i for i, l in enumerate(L_) if l.startswith('# ')]+[len(L_)]
for a, b in zip(P, P[1:]): print(b-a, len('\n'.join(L_[a:b])), L_[a][:70])
