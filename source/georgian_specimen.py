"""Georgian proof from the final variable font, not an external specimen."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'dist/FainiOrbit-VF.ttf'
W,H=1660,1850
im=Image.new('RGB',(W,H),'#141816');d=ImageDraw.Draw(im)
FG='#efe8d7';ACC='#d8b37d';MUT='#aab1a4';LINE='#39413a'
def plain(s,x,y,sz=22,c=MUT,bold=False):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz);d.text((x,y),s,font=f,fill=c,anchor='lt')
def ff(sz,w=400,wd=100):
 f=ImageFont.truetype(str(P),sz);f.set_variation_by_axes([w,wd]);return f
def txt(s,x,y,sz,w=400,wd=100,c=FG,maxw=1544,lang='ka'):
 f=ff(sz,w,wd)
 while d.textlength(s,font=f,language=lang)>maxw:
  sz-=1;f=ff(sz,w,wd)
 d.text((x,y),s,font=f,fill=c,anchor='lt',language=lang)
def rule(y):d.line((56,y,W-56,y),fill=LINE,width=2)
plain('FAINI TECH  /  MULTISCRIPT TYPE SYSTEM',58,35,23,ACC,True);plain('PRIVATE PREVIEW 0.5',1295,35,21,MUT,True);rule(78)
txt('Faini Orbit',55,110,154,500,107,lang='en')
txt('ᲥᲐᲠᲗᲣᲚᲘ ᲐᲜᲑᲐᲜᲘ',58,290,96,500,100)
txt('ქართული ანბანი · გამარჯობა!',60,410,61,400,105)
rule(510)
plain('01 / MKHEDRULI  +  MTAVRULI',58,548,23,ACC,True)
lo=''.join(chr(0x10D0+i) for i in range(33));hi=lo.upper()
for block in range(3):
 y=610+block*225
 for i in range(11):
  index=block*11+i;x=64+i*143
  plain(f'{index+1:02d}',x+3,y,18,MUT)
  txt(lo[index],x+20,y+36,68,400,100,maxw=121)
  txt(hi[index],x+20,y+130,68,400,100,c='#d4b782',maxw=121)
 rule(y+211)
plain('02 / SAME GLYPHS, CONTINUOUS AXES',58,1300,23,ACC,True)
for i,(w,wd) in enumerate([(300,85),(400,100),(700,115)]):
 y=1365+i*103;plain(f'{w} / {wd}%',61,y+18,21,MUT)
 txt('საქართველო · თბილისი',280,y,64,w,wd,maxw=1280)
rule(1680)
txt('₾ 12.50  ·  Azərbaycan  ·  Орбита  ·  თბილისი',60,1711,52,400,100,maxw=1540)
plain('533 UNICODE CHARACTERS  /  733 GLYPHS  /  33 MODERN LETTERS + 33 TITLE FORMS',58,1806,22,ACC,True)
im.save(ROOT/'preview'/'Faini Orbit - Georgian Specimen.png')
