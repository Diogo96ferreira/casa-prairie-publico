"""Pares lado a lado: imagem de referência (esquerda) e modelo calculado (direita)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent; T = R/'RENDERS/teste'; O = R/'RENDERS/comparacoes'; O.mkdir(exist_ok=True)
F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 26)
for f in sorted(T.glob('ref_*')):
    k = f.stem.split('ref_', 1)[1]
    c = [p for p in (R.parent/'render/referencia').glob('*.png') if p.stem.startswith(k)]
    if not c: print('sem referência', f.name); continue
    a, b = Image.open(c[0]).convert('RGB'), Image.open(f).convert('RGB'); h = 720
    a, b = (i.resize((round(i.width*h/i.height), h), Image.LANCZOS) for i in (a, b))
    m = Image.new('RGB', (a.width+b.width+12, h+52), (24, 22, 20)); m.paste(a, (0, 52)); m.paste(b, (a.width+12, 52)); d = ImageDraw.Draw(m)
    d.text((16, 9), 'Referência', (232, 226, 216), F); d.text((a.width+28, 9), 'Modelo', (232, 226, 216), F)
    m.save(O/f'{k}.jpg', quality=92); print(k, c[0].name)
