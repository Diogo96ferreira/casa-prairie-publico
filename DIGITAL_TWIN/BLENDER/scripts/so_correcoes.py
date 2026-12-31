import sys, os, json, bpy; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import correcoes; correcoes.aplicar()
# materiais separados por peça, para o configurador da visita poder mudar cada um (só na visita; a cena principal fica igual)
S = json.load(open(os.path.join(H, 'separa.json'), encoding='utf8')); N = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    b = o.name.split('.')[0]
    for s in o.material_slots:
        if not s.material: continue
        m = s.material.name.split('.')[0]; novo = next((n for n, (de, L) in S.items() if de == m and b in L), None)
        if novo:
            if novo not in N: N[novo] = s.material.copy(); N[novo].name = novo
            s.link = 'OBJECT'; s.material = N[novo]
print('SEPARA', sorted(N), 'sem peças:', sorted(set(S)-set(N)))
