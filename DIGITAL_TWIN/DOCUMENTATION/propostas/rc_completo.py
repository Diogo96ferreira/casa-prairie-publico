"""Rés do chão completo: atual, proposta 1 e proposta 2. Paredes, portas, vãos e escada do desenho técnico; móveis do modelo."""
import json, os, sys
sys.dont_write_bytecode=True; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from cozinha_jantar import D,R,Circle,Arc,box,Point,plt,PAR,NOVA,MAD,BRA,TEC
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as Pg
from shapely.ops import polygonize,unary_union
from shapely.geometry import LineString
A=os.path.join(H,'../../APPLICATION/public/dados/')
C=json.load(open(A+'plantas.json',encoding='utf8'))['RC']['camadas']; E={e['id']:e for e in json.load(open(A+'elementos.json',encoding='utf8'))}
seg=lambda k:[((v[i],v[i+1]),(v[i+2],v[i+3])) for v in[C[k]] for i in range(0,len(v),4)]
PW=unary_union([g for k in('A-PAREDE-EXT','A-PAREDE-INT') for g in polygonize(unary_union([LineString(s) for s in seg(k)])) if g.buffer(-.2).is_empty]+[box(-1.15,-.15,0,.15),box(.9,-.15,5.4,.15)])   # parede casa-garagem com 0,30 m, como no modelo
bb=lambda i:(lambda b:(b[0],b[1],b[3],b[4]))(E['PRA-'+i]['bb'])
M=[('MOB-MOB-0005','sofá',MAD),('MOB-MOB-0006','',MAD),('MOB-MOB-0009','poltrona',MAD),('MOB-MOB-0011','sofá TV',MAD),('MOB-MOB-0012','',MAD),('MOB-MOB-0014','TV',MAD),
 ('ARQ-CAR-0006','banco e casacos',MAD),('MOB-MOB-0035','secretária',MAD),('MOB-MOB-0036','',MAD),('MOB-MOB-0040','sofá-cama',MAD),('ARQ-AQU-0001','AQUÁRIO','#9fd3e6'),
 ('ARQ-LOI-0005','',BRA),('ARQ-LOI-0006','',BRA),('ARQ-LOI-0008','lavar e secar',BRA)]
V={'sofá TV','TV','banco e casacos','secretária','sofá-cama'}
SALAS=[(2,-3.6,'GARAGEM\n44,6 m²'),(7.9,-.95,'ENTRADA\n14,7 m²'),(8.6,1.7,'HALL\n22,6 m²'),(11.25,8.0,'SALA · 33,6 m²'),(13.5,2.6,'CORR.'),(15.3,1.45,'I.S.\n6,2 m²'),(15.75,3.25,'LAVANDARIA\n4,7 m²'),(14.85,7.35,'ESCRITÓRIO\n15,8 m²')]
def folha(d):
    f,a=plt.subplots(figsize=(19,18.8)); f.patch.set_facecolor('#fbfaf7'); tx=lambda x,y,t,s=10,**k:a.text(x,y,t,fontsize=s,ha='center',va='center',zorder=9,**k)
    p2='2' in d['t'].split('·')[0]; w=PW
    if p2: w=PW.difference(box(-.849,3.3,3.10,3.5)).difference(box(2.1,.151,2.3,3.5))
    for g in getattr(w,'geoms',[w]):
        a.add_patch(Pg(list(g.exterior.coords),fc=PAR,ec=PAR,lw=.4,zorder=3)); assert not g.interiors
    for n in d['nova']: a.add_patch(R(n[:2],n[2]-n[0],n[3]-n[1],fc=NOVA,ec='none',zorder=4))
    for k,c,l in(('A-VAOS','#5aa9c9',1.2),('A-ESCADA','#8a6a48',1),('A-PORTAS','#3f9a6c',1.1)):
        for p,q in seg(k):
            if p2 and k=='A-PORTAS' and all(2.1<t[0]<3.05 and .7<t[1]<1.7 for t in(p,q)): continue   # porta mudroom–despensa sai
            a.plot([p[0],q[0]],[p[1],q[1]],color=c,lw=l,zorder=5)
    for x in(-.45,2.75): a.add_patch(R((x,-5.9),2.0,4.9,fc='none',ec='#999',ls='--')); tx(x+1,-1.4,'carro',9,color='#888')
    itens=[dict(r=bb(i),t=t,cor=c,v=t in V) for i,t,c in M]+d['f']+[dict(r=t[:4],t=t[4],cor='#dcdcdc') for t in TEC]
    for m in itens:
        if 'c' in m: x,y,r=m['c']; a.add_patch(Circle((x,y),r,fc=m['cor'],ec='#7a6a52',zorder=7))
        else:
            r=m['r']; a.add_patch(R(r[:2],r[2]-r[0],r[3]-r[1],fc=m['cor'],ec='#7a6a52',lw=.9,zorder=6)); x,y=(r[0]+r[2])/2,(r[1]+r[3])/2
        tx(x,y,m['t'],7 if m['cor']=='#dcdcdc' else 9,rotation=90 if m.get('v') else 0)
    a.add_patch(R((8.4,3.1),2.1,.4,fc='#d9cfbe',ec='#7a6a52',zorder=6)); a.add_patch(R((8.4,3.5),2.1,.9,fc='#a5533a',ec='#5b2a1b',zorder=6)); tx(9.45,3.95,'LAREIRA 4 LADOS',9,color='w',weight='bold')
    if 'vig' in d: x0,y,x1=d['vig']; a.plot([x0,x1],[y,y],color=NOVA,lw=1.8,ls=(0,(5,3)),zorder=5); a.text(-.8,3.6,'viga nova no teto',fontsize=9,color=NOVA,va='top',zorder=9)
    k={q:f"{d[q].area:.1f}".replace('.',',') for q in 'kj' if q in d}
    for x,y,t in SALAS+d['n']: tx(x,y,t.format(**k) if k else t,12,weight='bold')
    tx(8,10.5,'TERRAÇO COBERTO',12,color='#777'); a.plot([-1,17,17,-1,-1],[8.6,8.6,12.4,12.4,8.6],color='#aaa',ls='--',lw=1)
    a.annotate('',(15.9,-5.9),(15.9,-4.7),arrowprops=dict(arrowstyle='-|>',color='#333',lw=2)); tx(15.9,-6.15,'N',15,weight='bold')
    a.plot([11,16],[-3.3,-3.3],color='#333',lw=3); [tx(11+i,-3.05,f'{i}',9) for i in(0,1,2,5)]; tx(16.45,-3.05,'m',9)
    a.set_xlim(-2.3,17.6); a.set_ylim(12.7,-7.3); a.set_aspect('equal'); a.axis('off')
    f.text(.03,.965,'RÉS DO CHÃO · '+d['t'],fontsize=22,weight='bold'); f.text(.03,.943,d['s'],fontsize=14,color='#555')
    f.text(.03,.02,'Paredes existentes a preto · paredes novas a laranja · estudo prévio, sem cálculo estrutural nem projeto de instalações',fontsize=12,color='#555')
    plt.subplots_adjust(.01,.04,.99,.935); return f
with PdfPages(os.path.join(H,'rc_completo.pdf')) as pdf:
    for d,n in zip(D,('atual','proposta_1','proposta_2')):
        f=folha(d); f.savefig(os.path.join(H,f'rc_{n}.png'),dpi=100); pdf.savefig(f); plt.close(f)
