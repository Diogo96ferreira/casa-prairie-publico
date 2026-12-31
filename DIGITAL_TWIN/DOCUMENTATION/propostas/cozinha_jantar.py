"""Estudo da cozinha e jantar inspirado na Mainça, versão B. Só desenha; não altera o modelo.
Coordenadas da planta: x nascente, y sul (metros)."""
import json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Circle, Arc
from shapely.geometry import box, Point
H=os.path.dirname(os.path.abspath(__file__))
PAR='#2b2b2b'; NOVA='#c0532b'; MAD='#ead8bd'; BRA='#f7f5f0'; VID='#5aa9c9'
EXT=[(-1.15,-.15,0,.15),(.9,-.15,5.4,.15),(-1.15,-.15,-.85,1.6),(-1.15,2.5,-.85,4.4),(-1.15,7.4,-.85,8.55),(-1.15,8.25,-.4,8.55),(5,8.25,6,8.55)]
E56=[(5.54,.06,5.66,4.0),(5.54,7.6,5.66,8.25)]
P34=[(-.85,3.34,4,3.46),(4.8,3.34,5.8,3.46)]
P22=[(2.14,.15,2.26,.8),(2.14,1.6,2.26,3.34)]
TEC=[(3.2,.22,3.8,.82,'água\nquente'),(3.88,.24,4.62,.8,'ventil.'),(4.67,.38,5.5,.52,'')]
def ret(a,b,c,d,cor,t='',**k): return dict(r=(a,b,c,d),cor=cor,t=t,**k)
def cad(x,y): return ret(x-.23,y-.23,x+.23,y+.23,MAD,cad=1)
def redonda(x,y,d):
    import math
    return [dict(c=(x,y,d/2),cor=MAD,t=f'mesa Ø{d:.2f}'.replace('.',','))]+[cad(x+(d/2+.12)*math.sin(math.radians(a)),y+(d/2+.12)*math.cos(math.radians(a))) for a in range(0,360,60)]
MUD=[ret(-.75,2.95,.95,3.33,MAD,'banco'),ret(1.2,2.4,2.14,3.34,BRA,'duche\ndo cão')]
PRAT=[ret(5.2,1.15,5.54,3.25,MAD)]
D=[]
D.append(dict(t='ATUAL',s='Cozinha e jantar na mesma divisão (31 m²)',w=EXT+E56+P34+P22,nova=[],
 f=[ret(-.85,3.7,-.25,8.1,BRA,'bancada',v=1),ret(.45,3.46,2.75,4.11,BRA,'frio e fornos'),ret(.8,4.6,1.9,7.2,BRA,'ilha'),ret(3.2,4.8,4.2,7.2,MAD,'mesa\n6 lug.')]+[cad(x,y) for x in(2.97,4.43) for y in(5.25,6,6.75)]+MUD+PRAT,
 n=[(.6,1.5,'MUDROOM'),(4,2,'DESPENSA'),(2.4,7.75,'COZINHA E JANTAR')],p=[(4,3.4,.8,'h')],p2=1,cot=[]))
D.append(dict(t='PROPOSTA 1 · parede nova',s='Mudroom, despensa e estrutura ficam iguais',w=EXT+E56+P34+P22,nova=[(2.30,3.46,2.42,6.55),(2.30,8.05,2.42,8.25)],
 f=[ret(-.85,3.46,-.25,8.1,BRA,'bancada',v=1),ret(-.25,3.46,.45,4.06,BRA),ret(.45,3.46,2.30,4.11,BRA,'frio e fornos'),ret(.75,5.11,1.6,6.75,BRA,'ilha')]+redonda(3.98,6.1,1.30)+MUD+PRAT,
 n=[(.6,1.5,'MUDROOM'),(4,2,'DESPENSA'),(.85,7.55,'COZINHA\n{k} m²'),(3.98,7.75,'JANTAR\n{j} m²')],p=[(4,3.4,.8,'h')],p2=1,
 k=box(-.85,3.46,2.30,8.25),j=box(2.42,3.46,5.54,8.25),
 cot=[(-.25,5.9,.75,5.9),(1.6,5.9,2.30,5.9),(.6,4.11,.6+.6,5.11)][:2]))
D.append(dict(t='PROPOSTA 2 · como a versão B',s='Cozinha a norte, jantar a sul em toda a largura',w=EXT+E56+[(3.10,3.34,4,3.46),(4.8,3.34,5.8,3.46)],nova=[(2.98,.15,3.10,4.40),(-.85,4.28,.4,4.40),(2.2,4.28,2.98,4.40)],
 f=[ret(.98,.15,2.98,.75,BRA,'bancada'),ret(2.38,.75,2.98,2.35,BRA,'bancada',v=1),ret(2.33,2.35,2.98,4.26,BRA,'frio e fornos',v=1),ret(.45,1.75,1.38,3.45,BRA,'ilha'),
    dict(c=(.24,2.2,.19),cor='#555',t=''),dict(c=(.24,2.95,.19),cor='#555',t='')]+redonda(2.0,6.35,1.50)+PRAT+[ret(3.4,3.46+.0,3.95,3.46+.0,MAD)][:0],
 n=[(-.2,.95,'COZINHA\n{k} m²'),(4.3,2,'DESPENSA'),(4.1,7.6,'JANTAR\n{j} m²')],p=[(4,3.4,.8,'h')],p2=0,
 k=box(-.85,.15,2.98,4.28),j=box(-.85,4.40,5.54,8.25).union(box(3.10,3.46,5.54,4.40)),
 cot=[(-.85,3.3,.45,3.3),(1.38,2.0,2.38,2.0),(1.38,3.2,2.33,3.2)],vig=(-.85,3.4,2.98)))
fig,ax=plt.subplots(1,3,figsize=(21,11.6)); fig.patch.set_facecolor('#fbfaf7')
for a,d in zip(ax,D):
    for w in d['w']: a.add_patch(R((w[0],w[1]),w[2]-w[0],w[3]-w[1],fc=PAR,ec='none',zorder=3))
    for w in d['nova']: a.add_patch(R((w[0],w[1]),w[2]-w[0],w[3]-w[1],fc=NOVA,ec='none',zorder=4))
    for v in((-1.08,4.4,.16,3.0),(-.4,8.32,5.4,.16),(6,8.32,1,.16)): a.add_patch(R(v[:2],v[2],v[3],fc='#d6edf5',ec=VID,zorder=3))
    for x0,y0,x1,y1,t in TEC:
        a.add_patch(R((x0,y0),x1-x0,y1-y0,fc='#dcdcdc',ec='#777',lw=.8)); a.text((x0+x1)/2,(y0+y1)/2,t,fontsize=7,ha='center',va='center',color='#444')
    G=[]
    for m in d['f']:
        if 'c' in m:
            x,y,r=m['c']; a.add_patch(Circle((x,y),r,fc=m['cor'],ec='#7a6a52',zorder=6)); g=Point(x,y).buffer(r); cx,cy=x,y
        else:
            x0,y0,x1,y1=m['r']; a.add_patch(R((x0,y0),x1-x0,y1-y0,fc=m['cor'],ec='#7a6a52',lw=.9,zorder=5)); g=box(*m['r']); cx,cy=(x0+x1)/2,(y0+y1)/2
        G.append((m,g)); a.text(cx,cy,m['t'],fontsize=9,ha='center',va='center',rotation=90 if m.get('v') else 0,zorder=8)
    # colisões com paredes e entre móveis (cadeiras entram debaixo da mesa)
    for i,(m,g) in enumerate(G):
        for w in d['w']+d['nova']:
            if g.intersection(box(*w)).area>.002: print(d['t'],'PAREDE',m,w)
        for n,h in G[i+1:]:
            if not(m.get('cad') or n.get('cad')) and g.intersection(h).area>.002: print(d['t'],'MOVEL',m['t'],n['t'])
        for w in(box(4,3.46,4.8,4.2),box(0,.15,.9,1.05)):
            if g.intersection(w).area>.002: print(d['t'],'PORTA',m['t'])
    for x,y,l,_ in d['p']:
        a.plot([x,x],[y,y+l],color='#4a7',lw=1.4,zorder=6); a.add_patch(Arc((x,y),2*l,2*l,theta1=0,theta2=90,color='#4a7',lw=.9))
    if d['p2']: a.plot([2.2,3.0],[.8+.05,.8+.05],color='#4a7',lw=1.4); a.add_patch(Arc((2.2,.85),1.6,1.6,theta1=0,theta2=90,color='#4a7',lw=.9))
    a.plot([0,0],[0,-.9],color='#4a7',lw=1.4); a.add_patch(Arc((0,0),1.8,1.8,theta1=270,theta2=360,color='#4a7',lw=.9)); a.text(.95,-.55,'garagem',fontsize=9,color='#666')
    a.plot([-1,-1.9],[1.6,1.6],color='#4a7',lw=1.4); a.add_patch(Arc((-1,1.6),1.8,1.8,theta1=90,theta2=180,color='#4a7',lw=.9)); a.text(-1.95,1.4,'rua',fontsize=9,color='#666')
    a.text(6.05,5.9,'SALA\n(igual)',fontsize=11,ha='center',color='#777'); a.text(6.05,2.2,'HALL',fontsize=11,ha='center',color='#777'); a.text(2.3,8.95,'terraço',fontsize=10,ha='center',color='#777')
    for x0,y0,x1,y1 in d['cot']:
        a.annotate('',(x0,y0),(x1,y1),arrowprops=dict(arrowstyle='<->',color='#1f5fa8',lw=1),zorder=9); a.text((x0+x1)/2,y0-.07,f'{x1-x0:.2f}'.replace('.',','),fontsize=8.5,color='#1f5fa8',ha='center',va='bottom',zorder=9)
    if 'vig' in d:
        x0,y,x1=d['vig']; a.plot([x0,x1],[y,y],color=NOVA,lw=1.8,ls=(0,(5,3)),zorder=4); a.text(-.8,3.6,'viga nova no teto',fontsize=8.5,color=NOVA,va='top',zorder=9)
    k={q:f"{d[q].area:.1f}".replace('.',',') for q in 'kj' if q in d}; print(d['t'],k)
    for x,y,t in d['n']: a.text(x,y,t.format(**k) if k else t,fontsize=11.5,weight='bold',ha='center',va='center',zorder=9)
    a.set_title(d['t'],fontsize=17,weight='bold',loc='left',pad=26); a.text(0,1.012,d['s'],transform=a.transAxes,fontsize=11.5,color='#555')
    a.set_xlim(-2.1,6.7); a.set_ylim(9.2,-1.2); a.set_aspect('equal'); a.axis('off')
fig.text(.02,.02,'Paredes existentes a preto · paredes novas a laranja · medidas em metros · norte em cima · estudo prévio, sem cálculo estrutural nem projeto de instalações',fontsize=11.5,color='#555')
plt.subplots_adjust(.01,.05,.99,.91,.03); fig.savefig(os.path.join(H,'cozinha_jantar.png'),dpi=110); fig.savefig(os.path.join(H,'cozinha_jantar.pdf'))
