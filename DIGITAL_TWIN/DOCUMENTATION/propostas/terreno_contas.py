import sys; sys.dont_write_bytecode=True; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../../_src')]
import numpy as np, lote as L
xs=np.arange(-13.75,36,.5); ys=np.arange(-18.75,31,.5); X,Y=np.meshgrid(xs,ys)
def res(ffl,Z):
    N=L.nat(X,Y)-ffl; d=N-Z; e=d[d>0].sum()*.25; a=-d[d<0].sum()*.25; F=[]
    for b in (d[0],d[-1],d[:,0],d[:,-1]): F+=[np.abs(b)]
    F=np.concatenate(F); dx=np.abs(np.diff(Z,axis=1)).ravel(); dy=np.abs(np.diff(Z,axis=0)).ravel(); inte=np.concatenate([dx[dx>0],dy[dy>0]])
    todos=np.concatenate([F[F>.4],inte]); custo=lambda h: 292*np.maximum(1,h/2.8)      # €/m² de face: preço do mapa até 2,8 m; acima cresce com a altura (hipótese)
    M=(todos*.5*custo(todos)).sum(); T=e*9.5+a*10.5+max(0,a-e)*12+max(0,e-a)*8
    alto=np.array([F.max(),inte.max() if len(inte) else 0])
    return dict(esc=round(e),ate=round(a),muro_m2=round(todos.sum()*.5),alt=alto.round(1).tolist(),muros=round(M,-3),terras=round(T,-3),total=round(M+T,-3), m_alto=round((F>3).sum()*.5))
if __name__=='__main__':
    print('um nível',res(171.49,np.zeros_like(X)))
    for f in(172.5,172.2,172.0):
        for lo in(-1.8,-2.4,-3.0):
            print(f,lo,'2L',res(f,np.where((Y>19.5)|((X>19.6)&(Y>-4)),lo,0)))
    for f in(172.5,172.2):
        for a,b in((-1.5,-3.0),(-1.8,-3.6)): 
            Z=np.where((X>19.6)&(Y>-4),a,0.); Z[Y>19.5]=a; Z[(Y>19.5)&(X>19.6)]=b; print(f,a,b,'3 níveis',res(f,Z))
