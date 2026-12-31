"""Inventário documental: percorre o espaço de trabalho (sem DIGITAL_TWIN), classifica e escreve documentos.json, PROJECT_INVENTORY.md e a tabela 'documento'."""
import os, re, json, itertools, sqlite3, datetime, collections, fitz
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); W = os.path.abspath(os.path.join(R, '..')); EXT = {'.pdf', '.dxf', '.dwg', '.ifc', '.xlsx', '.csv', '.docx', '.pptx', '.html', '.md', '.png', '.jpg', '.webp', '.blend', '.glb', '.mp4'}
FORA = re.compile(r'(DIGITAL_TWIN|arquivo_v2_antes_cozinha|node_modules|_build|__pycache__|/tex|/ativos|/luz|/pano|/unreal/|/cache|/cozido|/foto|_assets|Percurso|/Visita/Imagens|Visita_3D|Prairie_Visita|/planos|/prev|\.git)')
DISC = [(r'cad/.*(Planta|Alcados|Cortes|Implantacao|Lareira|Pormenores)|arquitetura|Arquitetura', 'Arquitetura'), (r'[Ee]stabilidade|estrutura|aquario', 'Estrutura'), (r'instalacoes|eletric|Eletric|ITED|AVAC|Aguas|Eletromec|eletrica', 'Especialidades'), (r'termic|Termic|Acustic', 'Térmica e acústica'), (r'Quantidades|Orcamento|custos|financiamento', 'Custos'), (r'caderno|Construtor|Incendio|Gas|Indice|Pacote', 'Gestão e condições técnicas'), (r'Exteriores|lote', 'Implantação'), (r'render|Render|preview3d|video|testes', 'Imagem e 3D')]
V21 = 'DIGITAL_TWIN/DOCUMENTATION/tecnicos_v2.1'; REVISTOS = {'Prairie_estudo_estabilidade.html', 'Prairie_estrutura.dxf', 'Prairie_caderno_construtor.html', 'Prairie_Mapa_para_Orcamento.xlsx', 'Prairie_Mapa_de_Quantidades_v2.xlsx', 'Prairie_RELATORIO_FINAL_v2.html', 'Prairie_Pacote_Construtor_v2.pdf'}
IGUAIS = {'Prairie_arquitetura.html', 'Prairie_complementares.html', 'Prairie_instalacoes.html', 'Prairie_termica.html'}  # cópias da v2 com um aviso: não entram duas vezes
def classe(p):
    b = os.path.basename(p)
    if re.search(r'neutra|breuer|bawa|render_nb|07_15|07\+|15\+|_nb', p, re.I): return 'Outra casa (Neutra / Breuer / Bawa)', 'Não aplicável', 'Projeto diferente: excluído do gémeo digital.'
    if p.startswith('arquivo_v2'): return 'Prairie', 'Substituído', 'Revisão anterior da v2, guardada em arquivo.'
    if p.startswith('documentos_tecnicos/v2/opcoes'): return 'Prairie', 'Alternativa', 'Opção estudada.'
    if p.startswith(V21): return 'Prairie', 'Substituído', 'Revisão v2.1, 26/12/2026 (aquário); substituída pela v2.3 em documentos_tecnicos/v2.'
    if p.startswith('documentos_tecnicos/v2'): return 'Prairie', 'Em vigor', 'Prairie v2.3, 27/12/2026: cozinha alargada com a garagem 2,0 m a norte, jantar separado, aquário e janela do escritório. A lareira de quatro faces ainda não está calculada.' if '/opcoes' not in p else 'Prairie v2, 22/12/2026.'
    if p.startswith('documentos_tecnicos') or p.startswith('cad/'): return 'Prairie', 'Substituído', 'Projeto v1 (11/12/2026); substituído pela v2.'
    if p.startswith('render/referencia'): return 'Prairie', 'Referência visual', 'Imagem de referência; não altera a geometria.' if 'obrigatoria' not in b else 'Imagem aprovada da entrada: referência obrigatória.'
    if p.startswith('preview3d'): return 'Prairie', 'Em vigor', 'Modelo 3D da v2.'
    if p.startswith('video_imobiliario'): return 'Prairie (geometria divergente)', 'Só estética', 'V3 esquemática, com medidas diferentes; não usar para geometria.'
    return 'Prairie', 'Substituído', 'Versão anterior à v2 coordenada.'
L = []
for d, ds, fs in itertools.chain(os.walk(W), [(os.path.join(W, V21), [], [f for f in os.listdir(os.path.join(W, V21)) if f not in IGUAIS])]):
    r = os.path.relpath(d, W).replace('\\', '/'); ds[:] = [x for x in ds if not FORA.search('/'+(r+'/' if r != '.' else '')+x)]
    for f in fs:
        e = os.path.splitext(f)[1].lower()
        if e not in EXT: continue
        p = (r+'/' if r != '.' else '')+f; a = os.path.join(d, f); s = os.stat(a); pj, es, nt = classe(p); o = dict(p=p, n=os.path.splitext(f)[0].replace('_', ' '), t=e[1:], kb=round(s.st_size/1024), data=datetime.datetime.fromtimestamp(s.st_mtime).strftime('%Y-%m-%d'), proj=pj, est=es, nota=nt, disc=next((k for x, k in DISC if re.search(x, p)), 'Geral'))
        if e == '.pdf':
            try: q = fitz.open(a); o['pag'] = len(q); o['leitura'] = 'texto' if any(len(g.get_text()) > 80 for g in list(q)[:3]) else 'só imagem'
            except Exception as x: o['leitura'] = f'erro: {x}'
        if 'custos_financiamento' in f: o['nota'] = 'CONFIDENCIAL: «Só para ti. Não entregar aos construtores».'; o['conf'] = 1
        L.append(o)
od = {'Em vigor': 0, 'Referência visual': 1, 'Alternativa': 2, 'Só estética': 3, 'Substituído': 4, 'Não aplicável': 5}; L.sort(key=lambda o: (od[o['est']], o['disc'], o['p'])); [o.update(id=f'DOC-{i+1:03d}') for i, o in enumerate(L)]
json.dump(L, open(os.path.join(R, 'APPLICATION/public/dados/documentos.json'), 'w', encoding='utf8'), ensure_ascii=False)
q = sqlite3.connect(os.path.join(R, 'PROJECT_DATABASE/prairie.sqlite')); q.execute('drop table if exists documento'); q.execute('create table documento(id text, caminho text, tipo text, disciplina text, projeto text, estado text, data text, paginas int, nota text)'); q.executemany('insert into documento values(?,?,?,?,?,?,?,?,?)', [(o['id'], o['p'], o['t'], o['disc'], o['proj'], o['est'], o['data'], o.get('pag'), o['nota']) for o in L]); q.commit()
C = collections.Counter(o['est'] for o in L); T = ['# Inventário do projeto', '', f'Gerado por `SCRIPTS/05_inventario.py` em {datetime.date.today():%d/%m/%Y}. {len(L)} documentos: '+', '.join(f'{v} {k.lower()}' for k, v in C.items())+'.', '', 'Caminhos relativos à pasta `Casa_americana/`. Texturas, malhas e ficheiros gerados não entram na lista.', '']
for k in od:
    M = [o for o in L if o['est'] == k]
    if M: T += [f'## {k} ({len(M)})', '', '| ID | Documento | Disciplina | Data | Pág. | Nota |', '|---|---|---|---|---|---|']+[f"| {o['id']} | `{o['p']}` | {o['disc']} | {o['data']} | {o.get('pag', '')} | {o['nota']} |" for o in M]+['']
open(os.path.join(R, 'PROJECT_INVENTORY.md'), 'w', encoding='utf8').write('\n'.join(T)); print(len(L), C, [o for o in L if 'erro' in o.get('leitura', '')])
