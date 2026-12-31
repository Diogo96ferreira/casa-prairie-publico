"""Proposta: garagem recua 2,0 m para norte, cozinha cresce, despensa abre para a cozinha, janela em vez de porta. Só desenha; não altera o modelo.
Coordenadas da planta: x nascente, y sul (m). Paredes e vãos existentes lidos da planta em vigor."""
import json, os, math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Circle, Polygon as Pg
from matplotlib.backends.backend_pdf import PdfPages
from shapely.geometry import box, LineString
from shapely.ops import polygonize, unary_union
H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(os.path.join(H,'../../APPLICATION/public/dados/plantas.json'),encoding='utf8'))['RC']['camadas']
seg=lambda k:[((v[i],v[i+1]),(v[i+2],v[i+3])) for v in[C[k]] for i in range(0,len(v),4)]
PAR,NOVA,MAD,BRA,VID,TEC='#2b2b2b','#c0532b','#ead8bd','#f7f5f0','#2f93bd','#dcdcdc'
W=unary_union([g for k in('A-PAREDE-EXT','A-PAREDE-INT') for g in polygonize(unary_union([LineString(s) for s in seg(k)])) if g.buffer(-.2).is_empty]+[box(-1.15,-.15,0,.15),box(.9,-.15,5.4,.15)])
REC=2.0
# parede nova: cozinha até y=-1,85; garagem 2 m mais a norte, com recanto para o duche e os casacos
fica=W.difference(box(-1.7,-7.3,5.25,-.151)).difference(box(5.2,-7.3,5.7,-2.35)).difference(box(-.849,-.16,2.98,.16)).difference(box(-1.16,1.5,-.84,2.6)).difference(box(-1.7,-.16,-1.151,.16)).difference(box(2.97,1.2,3.11,2.1))
novas=[(-1.15,-1.85,-.85,.15),(-1.15,1.6-.6,-.85,1.0),(2.98,-1.85,3.28,-.15),(-1.55,-2.15,1.30,-1.85),(2.20,-2.15,3.28,-1.85),(-1.55,-8.95,-1.25,-6.3),(-1.55,-3.3,-1.25,-2.15),(-1.55,-8.95,-.6,-8.65),(4.6,-8.95,5.55,-8.65),(5.25,-8.95,5.55,-2.35),(4.0,3.34,4.8,3.46),(-1.15,3.4,-.85,4.4)]
fica=unary_union([fica,box(-1.15,.15,-.85,1.0)]).difference(box(-1.16,1.0,-.84,3.4))
def b(a,c,d,e,t='',cor=BRA,v=0): return (a,c,d,e,t,cor,v)
COM=[b(8.4,3.5,10.5,4.4,'LAREIRA','#a5533a')]
NOVO=[b(-.85,-1.85,-.25,4.26,'bancada corrida · 6,1 m',BRA,1),b(-.25,-1.85,1.15,-1.25,'bancada'),b(-.75,1.85,-.35,2.55,'lava-\nloiça','#cfdde3'),b(2.33,-1.85,2.98,-1.23,'frio'),b(2.33,-1.23,2.98,-.61,'fornos'),b(2.33,-.61,2.98,.01,'armário'),b(.80,.25,1.75,3.05,'ILHA E PLACA\n0,95 × 2,80 m',BRA,1),
 b(4.35,-1.05,5.25,-.15,'duche\ncães'),b(3.33,-2.0,3.73,-.3,'banco e casacos',MAD,1),b(5.2,1.15,5.54,3.25,'prateleiras',MAD,1),b(3.2,3.0,5.15,3.34,'prateleiras',MAD),b(3.2,.22,3.8,.82,'água\nquente',TEC),b(3.88,.24,4.62,.8,'ventil.',TEC),b(4.67,.38,5.5,.52,'',TEC),b(3.2,3.50,5.0,3.92,'louceiro',MAD)]
VELHO=[b(.98,.15,2.98,.75,'bancada'),b(2.38,.75,2.98,3.64,'bancada · 2,9 m',BRA,1),b(2.33,3.64,2.98,4.26,'fornos'),b(-.83,.15,-.21,.77,'frio'),b(.45,1.68,1.38,3.38,'ILHA',BRA,1),b(4.35,-1.05,5.25,-.15,'duche\ncães'),b(1.2,-.55,2.9,-.15,'banco e casacos',MAD),b(5.2,1.15,5.54,3.25,'',MAD),b(3.2,.22,3.8,.82,'água\nquente',TEC),b(3.88,.24,4.62,.8,'ventil.',TEC),b(4.67,.38,5.5,.52,'',TEC)]
ESQ=unary_union([box(*q[:4]) for q in NOVO])
def porta(a,x,y,r,a0,a1):
    t=[math.radians(a0+(a1-a0)*i/20) for i in range(21)]; a.plot([x]+[x+r*math.cos(k) for k in t],[y]+[y+r*math.sin(k) for k in t],color='#3f9a6c',lw=1.3,zorder=8)
def cota(a,p,q,t,dx=0,dy=0):
    a.annotate('',p,q,arrowprops=dict(arrowstyle='<->',color='#b00020',lw=1.1,shrinkA=0,shrinkB=0),zorder=12); a.text((p[0]+q[0])/2+dx,(p[1]+q[1])/2+dy,t,color='#b00020',fontsize=a.f,ha='center',va='center',zorder=13,bbox=dict(fc='#fbfaf7',ec='none',pad=.8,alpha=.85))
def planta(a,novo,f):
    a.f=f
    for g in getattr(fica if novo else W,'geoms',[W]): a.add_patch(Pg(list(g.exterior.coords),fc=PAR,ec='none',zorder=3))
    if novo:
        for n in novas:
            if n[3]>n[1]: a.add_patch(R(n[:2],n[2]-n[0],n[3]-n[1],fc=NOVA,ec='none',zorder=4))
    for k,c in(('A-VAOS',VID),('A-ESCADA','#8a6a48'),('A-PORTAS','#3f9a6c'),('A-MOBILIARIO','#a08a6a')):
        for p,q in seg(k):
            T=(p,q)
            if k=='A-MOBILIARIO' and all(t[1]<4.3 and t[0]<5.6 for t in T): continue
            if novo and k!='A-MOBILIARIO' and (all(t[0]<5.7 and t[1]<.2 for t in T) or all(t[0]<-.8 and 1.5<t[1]<2.6 for t in T) or (k=='A-PORTAS' and all(-2.2<t[0]<-.8 and 1<t[1]<3 for t in T)) or (k=='A-PORTAS' and all(3.9<t[0]<4.9 and 3.2<t[1]<4.4 for t in T))): continue
            a.plot([p[0],q[0]],[p[1],q[1]],color=c,lw=1.1,zorder=5)
    if novo:
        for x in(-1.15,-1.03,-.97,-.85): a.plot([x,x],[1.0,3.4],color=VID,lw=1.8,zorder=6)
        for x in(-1.55,-1.25): a.plot([x,x],[-6.3,-3.3],color=VID,lw=1.5,zorder=6)
        a.plot([-.6,4.6],[-8.8,-8.8],color='#3f9a6c',lw=1.6,ls='--'); porta(a,2.2,-2.0,.9,180,270); porta(a,3.04,1.2,.9,90,0)
        a.plot([-.85,2.98],[0,0],color=NOVA,lw=1.8,ls=(0,(6,4)),zorder=9)
        for y in(2.35,2.8): a.add_patch(Circle((1.98,y),.18,fc='#555',zorder=7))
    else:
        for y in(2.1,2.9): a.add_patch(Circle((.24,y),.18,fc='#555',zorder=7))
    d=-REC if novo else 0
    for x in(-.6,2.55): a.add_patch(R((x,-6.35+d),2.0,5.0,fc='none',ec='#999',ls='--')); a.text(x+1,-5.6+d,'carro',fontsize=f,ha='center',color='#888')
    for x0,y0,x1,y1,t,c,v in COM+(NOVO if novo else VELHO):
        a.add_patch(R((x0,y0),x1-x0,y1-y0,fc=c,ec='#7a6a52',lw=.9,zorder=6)); pq=min(x1-x0,y1-y0)<.75; a.text((x0+x1)/2,(y0+y1)/2,t,fontsize=f*(.8 if pq else 1),ha='center',va='center',rotation=90 if v else 0,zorder=9,color='w' if t=='LAREIRA' else 'k')
    a.set_aspect('equal'); a.axis('off')
K=box(-.85,-1.85,2.98,4.28).area; g=lambda v,n=1:f'{v:.{n}f}'.replace('.',',')
# verificações do desenho
P=[box(*q[:4]) for q in NOVO if q[4] not in('lava-\nloiça',)]; pares=[(NOVO[i][4],NOVO[j][4]) for i in range(len(P)) for j in range(i) if P[i].intersection(P[j]).area>1e-6]; print('sobreposições',pares,'área cozinha',g(K,2))
def nomes(a,novo,s,tudo=1):
    L=[(1.9,-4.6 if novo else -3.4,'GARAGEM · 2 CARROS'),(4.2,2.2 if novo else 2.0,'DESPENSA'),(4.0,7.6,'JANTAR\n25,5 m²')]+([(.55,-.55,f'COZINHA\n{g(K)} m²')] if novo else [(-.15,1.25,'COZINHA\n16,5 m²')])
    if tudo: L+=[(7.9,-.95,'ENTRADA'),(8.6,1.9,'HALL'),(11.6,7.9,'SALA'),(13.5,2.6,'CORR.'),(15.3,1.45,'I.S.'),(15.7,3.1,'LAVANDARIA'),(14.95,6.3,'ESCRITÓRIO'),(8,10.3,'TERRAÇO COBERTO')]
    for x,y,t in L: a.text(x,y,t,fontsize=s,weight='bold',ha='center',va='center',zorder=11,bbox=dict(fc='#fbfaf7',ec='none',pad=.6,alpha=.7))
NOTA='A preto: o que fica · a laranja: paredes novas · tracejado laranja: viga nova no teto · estudo prévio, sem cálculo estrutural nem projeto de instalações'
f1,ax=plt.subplots(1,2,figsize=(20,16)); 
for a,n in zip(ax,(0,1)):
    planta(a,n,10); nomes(a,n,13,0); a.set_xlim(-2.4,6.2); a.set_ylim(8.8,-9.3); a.set_title('AGORA' if not n else 'PROPOSTA · garagem 2,0 m para norte',fontsize=20,weight='bold',loc='left')
a=ax[1]; cota(a,(-.25,.8),(.8,.8),'1,05'); cota(a,(1.75,.8),(2.98,.8),'1,23'); cota(a,(1.0,-1.25),(1.0,.25),'1,50',dx=.32); cota(a,(1.3,3.05),(1.3,4.28),'1,23',dx=.32); cota(a,(5.95,-8.95),(5.95,-6.95),'2,00'); a.text(-1.35,2.2,'janela 2,40 m',rotation=90,fontsize=11,color=VID,ha='center',va='center'); a.text(3.3,-.0,'',)
f1.text(.03,.02,NOTA,fontsize=12,color='#555'); f1.subplots_adjust(.01,.045,.99,.95,.02)
f2,a=plt.subplots(figsize=(19,20)); planta(a,1,9); nomes(a,1,12); a.plot([-1,17,17,-1,-1],[8.6,8.6,12.4,12.4,8.6],color='#aaa',ls='--',lw=1); a.annotate('',(15.9,-7),(15.9,-5.6),arrowprops=dict(arrowstyle='-|>',color='#333',lw=2)); a.text(15.9,-7.3,'N',fontsize=16,weight='bold',ha='center')
a.plot([10,15],[-4.6,-4.6],color='#333',lw=3); [a.text(10+i,-4.3,f'{i}'+(' m' if i==5 else ''),fontsize=10,ha='center') for i in(0,1,2,5)]
a.set_xlim(-2.3,17.6); a.set_ylim(12.7,-9.3); f2.text(.03,.965,'RÉS DO CHÃO · proposta: cozinha maior',fontsize=22,weight='bold'); f2.text(.03,.02,NOTA,fontsize=12,color='#555'); f2.subplots_adjust(.01,.04,.99,.955)
with PdfPages(os.path.join(H,'cozinha_maior.pdf')) as p:
    for f,n in((f1,'cozinha_maior'),(f2,'rc_cozinha_maior')): f.patch.set_facecolor('#fbfaf7'); f.savefig(os.path.join(H,n+'.png'),dpi=95); p.savefig(f)
