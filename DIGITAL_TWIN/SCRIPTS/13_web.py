"""Versões WebP (2560 px) das imagens finais, para a aplicação."""
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent; O = R/'RENDERS/web'; O.mkdir(exist_ok=True)
for f in sorted((R/'RENDERS/fotos').glob('*.png')):
    o = O/(f.stem+'.webp')
    if o.exists() and o.stat().st_mtime > f.stat().st_mtime: continue
    i = Image.open(f).convert('RGB'); assert i.size >= (3840, 2160), f; i.resize((2560, 1440), Image.LANCZOS).save(o, quality=86, method=6); print(o.name)
