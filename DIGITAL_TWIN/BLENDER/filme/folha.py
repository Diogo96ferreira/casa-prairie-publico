import sys,glob,os; from PIL import Image,ImageDraw
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=sorted(glob.glob(d)); h=w*9//16; n=-(-len(F)//cols); S=Image.new('RGB',(cols*w,n*(h)),'black'); D=ImageDraw.Draw(S)
for i,f in enumerate(F): x,y=i%cols*w,i//cols*h; S.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y)); D.text((x+6,y+4),os.path.basename(f)[:-4],fill='yellow',stroke_width=2,stroke_fill='black')
S.save(out,quality=88)
