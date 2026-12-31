"""lightmaps do Cycles -> .hdr (RGBE) prontos a comprimir em KTX2 HDR"""
import sys, os, json, numpy as np
from PIL import Image
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = P+'/cozido/'
MOS = 2048
def hdr(fn, a):
    h, w = a.shape[:2]; a = np.maximum(a.astype('f4'), 0); m = a.max(2); f, e = np.frexp(m); k = np.where(m > 1e-9, f*256/np.maximum(m, 1e-9), 0); o = np.zeros((h, w, 4), 'u1'); o[..., :3] = np.clip(a*k[..., None], 0, 255); o[..., 3] = np.where(m > 1e-9, e+128, 0)
    open(fn, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (h, w)+o.tobytes())
def red(a, w, h=None): return np.stack([np.asarray(Image.fromarray(a[..., i].astype('f4'), 'F').resize((w, h or w), Image.BOX if a.shape[1] % w == 0 else Image.BILINEAR)) for i in range(3)], 2)
if __name__ == '__main__':
    for c in sys.argv[1:]:
        a = np.minimum(np.load(C+'luz_%s.npy' % c).astype('f4'), 30); [hdr(C+'%s_%d%d.hdr' % (c, i, j), a[i*MOS:(i+1)*MOS, j*MOS:(j+1)*MOS]) for i in range(len(a)//MOS) for j in range(len(a)//MOS)];   # em mosaicos: o codificador não aguenta mais de 3456 de uma vez; a aplicação volta a juntá-los
        hdr(C+'%s_p.hdr' % c, red(a, 1536)); print(c)
