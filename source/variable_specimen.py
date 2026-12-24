"""Visual proof drawn using actual variable-font instances."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'dist'/'FainiOrbit-VF.ttf'
W,H=1650,1820
im=Image.new('RGB',(W,H),'#141816');d=ImageDraw.Draw(im)
FG='#efeadc';ACC='#d9b37c';MUT='#adafa5';LINE='#383f38'
def plain(s,x,y,sz=23,fg=MUT,bold=False):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
 d.text((x,y),s,font=f,fill=fg,anchor='lt')
def ff(size,w=400,wd=100):
 f=ImageFont.truetype(str(P),size);f.set_variation_by_axes([w,wd]);return f
def txt(s,x,y,size=65,w=400,wd=100,fg=FG,maxw=1500,features=None,language='en'):
 f=ff(size,w,wd)
 while d.textlength(s,font=f,features=features,language=language)>maxw:
  size-=1;f=ff(size,w,wd)
 d.text((x,y),s,font=f,fill=fg,anchor='lt',features=features,language=language)
def line(y):d.line((55,y,W-55,y),fill=LINE,width=2)
plain('FAINI TECH  /  TYPE SYSTEM',58,32,24,ACC,True);plain('VARIABLE PREVIEW 0.3',1235,34,22,MUT,True);line(78)
txt('Faini Orbit',55,115,185,500,109,maxw=1540)
plain('THE NEXT EVOLUTION OF RIVEN DISPLAY / WORKING NAME',60,290,22,ACC,True)
txt('A signal, shaped by motion.',62,335,63,300,100)
line(435)
plain('01 / TWO CONTINUOUS AXES',60,470,23,ACC,True)
for j,wd in enumerate([85,100,115]):
 x=60+j*520
 plain(f'{wd}% WIDTH',x,520,21,MUT,True)
 for i,w in enumerate([300,500,700]):
  y=560+i*150
  plain(str(w),x,y,17,MUT)
  txt('Orbit 03',x,y+30,82,w,wd,maxw=482)
  d.line((x,y+124,x+480,y+124),fill=LINE,width=1)
line(1030)
plain('02 / OPTICAL PAIR SPACING',60,1064,23,ACC,True)
plain('KERNING OFF',60,1114,18,MUT,True);txt('AVATAR  •  TAVA  •  ТУРА',60,1146,64,400,100,features=['-kern'],maxw=1465)
plain('KERNING ON / VARIABLE GPOS',60,1230,18,MUT,True);txt('AVATAR  •  TAVA  •  ТУРА',60,1260,64,400,100,maxw=1465)
line(1358)
plain('03 / SMALL SIZE PROOF',60,1392,23,ACC,True)
for i,(size,w,wd) in enumerate([(18,400,100),(24,400,100),(32,500,100),(44,500,115)]):
 y=1443+i*67
 plain(f'{size}px / {w}',60,y+2,18,MUT)
 txt('Status: 0123  /  Azərbaycan  /  Орбита',220,y,size,w,wd,maxw=1310)
line(1730)
plain('466 CHARACTERS  /  666 GLYPHS  /  15 NAMED INSTANCES',60,1761,22,FG,True);plain('Private development build. Font name is provisional; no public distribution.',60,1795,17,MUT)
im.save(ROOT/'preview'/'Faini Orbit - Variable Specimen.png')
