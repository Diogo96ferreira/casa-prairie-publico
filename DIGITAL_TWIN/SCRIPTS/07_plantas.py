"""Linhas vetoriais das plantas DXF em vigor (01 r/c, 02 piso 1) para sobreposição no visualizador. Coordenadas da planta (y Sul)."""
import ezdxf, json, os; from ezdxf import path; from collections import Counter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CAD = os.path.join(R, '..', 'documentos_tecnicos', 'v2', 'cad'); out = {}
for k, f in (('RC', '01_Planta_RC.dxf'), ('P1', '02_Planta_Piso1.dxf')):
    fn = os.path.join(CAD, f)
    if not os.path.exists(fn): fn = next(os.path.join(CAD, x) for x in sorted(os.listdir(CAD)) if x.startswith(f[:2]) and x.endswith('.dxf'))
    d = ezdxf.readfile(fn); L = {}; c = Counter()
    for e in d.modelspace():
        if e.dxftype() not in ('LINE', 'LWPOLYLINE', 'POLYLINE', 'ARC', 'CIRCLE', 'SPLINE'): continue
        try: P = [(p.x, -p.y) for p in path.make_path(e).flattening(.03)]
        except Exception: continue
        c[e.dxf.layer] += 1; s = L.setdefault(e.dxf.layer, []); [s.extend([round(v, 3) for v in (*a, *b)]) for a, b in zip(P, P[1:]) if all(-4 < q[0] < 21 and -10 < q[1] < 16 for q in (a, b))]
    out[k] = dict(ficheiro=os.path.basename(fn), camadas={a: b for a, b in L.items() if b}); print(k, os.path.basename(fn), dict(c))
json.dump(out, open(os.path.join(R, 'APPLICATION', 'public', 'dados', 'plantas.json'), 'w'), separators=(',', ':')); print(os.path.getsize(os.path.join(R, 'APPLICATION', 'public', 'dados', 'plantas.json'))//1024, 'kB')
