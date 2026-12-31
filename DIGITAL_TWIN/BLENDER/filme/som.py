"""Banda sonora original, sintetizada de raiz (sem amostras de terceiros). Sai em WAV separado do filme.
uso: python som.py  ->  VIDEOS/som/musica.wav, ambiente.wav, mistura.wav"""
import os, sys, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import guiao as G
SR, D = 48000, G.TOTAL/G.FPS; N = int(SR*D); rng = np.random.default_rng(7); V = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'VIDEOS', 'som'); os.makedirs(V, exist_ok=True)
hz = lambda m: 440*2**((m-69)/12)
def nota(b, t0, m, dur, vol, pan, pad=False):
    i = int(t0*SR); n = min(int(dur*SR), N-i)
    if n <= 0: return
    t = np.arange(n)/SR; f = hz(m)
    if pad: env = np.clip(t/2.2, 0, 1)*np.clip((dur-t)/2.8, 0, 1); env = env*env*(3-2*env); s = sum(a*np.sin(2*np.pi*f*k*(1+d)*t+k) for k, a, d in ((1, 1, 0), (1, .7, .0015), (2, .28, -.001), (3, .1, .0008)))
    else: env = np.minimum(t/.006, 1)*np.exp(-t*(.55+f/900)); s = sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*k*.8) for k, a in ((1, 1), (2, .42), (3, .2), (4, .09), (5, .04))); env *= np.clip((dur-t)/.3, 0, 1)
    s = s*env*vol; b[i:i+n, 0] += s*np.cos(pan*np.pi/2); b[i:i+n, 1] += s*np.sin(pan*np.pi/2)
def eco(b, seg, mist):
    k = int(seg*SR); h = rng.standard_normal((k, 2))*np.exp(-np.arange(k)/SR*4.2/seg)[:, None]; M = 1 << int(np.ceil(np.log2(N+k))); h[1:] = .5*h[1:]+.5*h[:-1]; h /= np.sqrt((h**2).sum(0))
    return b+mist*np.stack([np.fft.irfft(np.fft.rfft(b[:, c], M)*np.fft.rfft(h[:, c], M), M)[:N] for c in (0, 1)], 1)
mus = np.zeros((N, 2)); C = 60/66*4; ACD = [(50, 57, 62, 66), (47, 54, 62, 69), (43, 50, 59, 66), (45, 52, 61, 64), (50, 57, 64, 66), (42, 50, 57, 66), (43, 55, 59, 62), (45, 52, 57, 62)]
MEL = [(0, 78), (1.5, 76), (2.5, 74), (0, 73), (2, 74), (0, 71), (1, 74), (2.5, 78), (0, 76), (2, 73)]; q = 0
for c in range(int(D/C)+1):
    t0 = c*C; a = ACD[c % 8]; cresce = np.interp(t0/D, [0, .12, .45, .7, .88, 1], [.35, .6, .9, 1, .7, .3])
    for i, m in enumerate(a): nota(mus, t0-.4 if c else 0, m, C+2.6, .045*cresce, .25+.17*i, True)
    nota(mus, t0, a[0]-12, C, .13*cresce, .5)
    if c >= 2:
        for i, k in enumerate((1, 2, 3, 2) if c % 4 < 2 else (2, 1, 3, 2)): nota(mus, t0+i*C/4+rng.normal(0, .008), a[k]+(12 if i == 2 and c % 3 == 0 else 0), 3.4, .062*cresce*rng.uniform(.8, 1.1), .35+.1*k)
    if c >= 6 and c % 2 == 0:
        for _ in range(2): b, m = MEL[q % len(MEL)]; q += 1; nota(mus, t0+b*C/4+(C/8 if _ else 0), m, 4, .06*cresce, .58)
mus = eco(mus, 2.8, .32)
def ruido(lo, hi):
    F = np.fft.rfft(rng.standard_normal((N, 2)), axis=0); f = np.fft.rfftfreq(N, 1/SR)[:, None]; F *= 1/np.sqrt(1+(lo/np.maximum(f, 1))**4)/np.sqrt(1+(f/hi)**4); s = np.fft.irfft(F, N, axis=0); return s/s.std()
t = np.arange(N)/SR; ini = np.cumsum([0]+[p['n'] for p in G.P])/G.FPS; cont = lambda f: np.interp(t, np.repeat(ini, 2)[1:-1]+np.tile([.35, -.35], len(G.P)), np.repeat([f(p) for p in G.P], 2))
ext = cont(lambda p: 1. if p['wb'] > 5000 and p['id'] not in ('27',) else .16); noite = cont(lambda p: 1. if p['luz'] in ('azul', 'noite') and p['wb'] > 5000 else 0.); fogo = cont(lambda p: 1. if p['id'] in ('06', '30') else 0.); agua = cont(lambda p: 1. if p['id'] in ('02', '26', '28') else 0.)
raj = .6+.4*np.interp(t, np.arange(0, D+4, 4), rng.uniform(0, 1, int(D/4)+2)); amb = ruido(120, 700)*(.012*ext*raj)[:, None]+ruido(400, 1800)*(.004*agua*(1+.4*np.sin(2*np.pi*.35*t)))[:, None]
ave = np.zeros((N, 2)); u = 1.
while u < D-1:
    i = int(u*SR); dia = ext[i]*(1-noite[i])
    if dia > .5:
        f0, pan = rng.uniform(2600, 4300), rng.uniform(.1, .9)
        for k in range(rng.integers(2, 6)):
            j = i+int(k*rng.uniform(.11, .19)*SR); n = int(rng.uniform(.05, .11)*SR)
            if j+n < N: x = np.arange(n)/n; s = np.sin(2*np.pi*np.cumsum(f0*(1+.12*np.sin(np.pi*x*rng.uniform(1, 2))))/SR)*np.sin(np.pi*x)**2*.009; ave[j:j+n, 0] += s*(1-pan); ave[j:j+n, 1] += s*pan
    u += rng.uniform(1.2, 4.5)
amb += eco(ave, 1.4, .5); amb += (np.sin(2*np.pi*4300*t)*np.clip(np.sin(2*np.pi*27*t), 0, 1)*np.clip(np.sin(2*np.pi*1.7*t)*3, 0, 1)*.0028*noite)[:, None]
est = np.zeros(N); z = rng.integers(0, N-900, int(D*14)); 
for i in z: n = rng.integers(60, 700); est[i:i+n] += rng.standard_normal(n)*np.exp(-np.arange(n)/n*6)*rng.exponential(.03)
amb += ((est+.004*ruido(80, 500)[:, 0])*fogo)[:, None]
fd = (np.clip(t/2.5, 0, 1)*np.clip((D-t)/4.5, 0, 1))[:, None]
def grava(n, s):
    s = np.clip(s*fd, -1, 1); w = wave.open(os.path.join(V, n), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s*32767).astype('<i2').tobytes()); w.close(); print(n, 'pico', round(float(abs(s).max()), 3), 'rms', round(float(s.std()), 4))
mus *= .55/abs(mus).max(); grava('musica.wav', mus); grava('ambiente.wav', amb); grava('mistura.wav', mus+amb)
