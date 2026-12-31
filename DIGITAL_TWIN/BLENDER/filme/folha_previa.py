"""Folha de contacto da prévia: início, meio e fim de cada plano. uso: python folha_previa.py <1.º plano> <último> <saída>"""
import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import guiao as G; from PIL import Image, ImageDraw
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../RENDERS/filme/previa'); base = 0; L = []
for i, p in enumerate(G.P):
    if a <= i+1 <= b: L += [(p['id'], base+f) for f in (4, p['n']//2, p['n']-5)]
    base += p['n']
c = Image.new('RGB', (6*400, -(-len(L)//6)*225))
for i, (n, f) in enumerate(L):
    fn = f'{D}/{f:05d}.jpg'
    if os.path.exists(fn): m = Image.open(fn).resize((398, 223)); ImageDraw.Draw(m).text((6, 4), f'{n} {f}', fill='yellow'); c.paste(m, (i % 6*400, i//6*225))
c.save(out, quality=88)
