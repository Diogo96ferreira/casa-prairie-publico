import numpy as np, json, os, sys; from luzes_ktx import hdr, red, C, P
os.makedirs(P+'/web/pano', exist_ok=True); L = json.load(open(C+'panos.json')); G = {'hall', 'sala', 'ism', 'iss', 'isp', 'coz', 'jan', 'mst'}
for n in L: a = np.load(C+'pano_%s.npy' % n); hdr(P+'/web/pano/%s.hdr' % n, np.minimum(red(a, 1024 if n in G else 512, 512 if n in G else 256), 40))
s = np.load(C+'pano_ceu.npy').astype('f8'); h, w = s.shape[:2]; th = (np.arange(h)+.5)/h*np.pi; ph = ((np.arange(w)+.5)/w-.5)*2*np.pi; d = np.stack([np.sin(th)[:, None]*np.cos(ph)[None], np.repeat(np.cos(th)[:, None], w, 1), np.sin(th)[:, None]*np.sin(ph)[None]], 2)
lum = s@[.3, .6, .1]; i = np.unravel_index(lum.argmax(), lum.shape); D = d[i]; om = np.sin(th)[:, None]*(np.pi/h)*(2*np.pi/w); m = (d@D) > np.cos(np.radians(4)); bg = np.median(s[m], 0); E = ((s-bg)*om[..., None])[m].sum(0); D = (d*((lum*m)[..., None])*om[..., None]).sum((0, 1)); D /= np.linalg.norm(D)
print('sol dir', D.round(4), 'max', lum.max(), 'E', E.round(3), 'alt', np.degrees(np.arcsin(D[1])).round(1)); hdr(C+'ceu.hdr', np.minimum(s, 60)); hdr(P+'/web/pano/ceu.hdr', np.minimum(red(s, 512, 256), 40))
json.dump(dict(dir=D.tolist(), E=E.tolist(), panos=L), open(P+'/web/pano/sol.json', 'w'))
