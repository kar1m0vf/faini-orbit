"""Proof rendered from the actual packaged fonts, not a mockup."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[1]
P=[ROOT/'dist/FainiOrbit-VF.ttf',ROOT/'dist/FainiOrbit-Italic-VF.ttf']
W,H=1500,1600
im=Image.new('RGB',(W,H),'#141816');d=ImageDraw.Draw(im)
FG='#efe8d7';ACC='#d8b37d';MUT='#aab1a4';LINE='#39413a'
def lab(s,x,y,z=22,c=MUT):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',z)
 d.text((x,y),s,font=f,fill=c,anchor='lt')
def ft(z,italic=False,w=400,wd=100):
 f=ImageFont.truetype(str(P[int(italic)]),z);f.set_variation_by_axes([w,wd]);return f
def txt(s,x,y,z,italic=False,w=400,wd=100,c=FG,width=1380,lang=None,features=None):
 f=ft(z,italic,w,wd)
 while d.textlength(s,font=f,language=lang,features=features)>width:z-=1;f=ft(z,italic,w,wd)
 d.text((x,y),s,font=f,fill=c,anchor='lt',language=lang,features=features)
def rule(y):d.line((55,y,W-55,y),fill=LINE,width=2)
lab('FAINI ORBIT / FAMILY PROOF',55,38,22,ACC);lab('PRIVATE PREVIEW 0.9',1190,38,20);rule(80)
txt('Faini Orbit',50,107,130,w=600)
rule(258)
lab('01  /  UPRIGHT',55,286,22,ACC);lab('02  /  DESIGNED ITALIC',765,286,22,ACC)
txt('Signal received.',55,333,72,w=500,width=665)
txt('Signal received.',765,333,72,True,500,width=665)
txt('a f g r t',55,433,106,w=400,width=665)
txt('a f g r t',765,433,106,True,400,width=665)
txt('б г д и п т',55,555,76,w=400,width=665,lang='ru')
txt('б г д и п т',765,555,76,True,400,width=665,lang='ru')
rule(661)
lab('03 / LANGUAGE-SENSITIVE FORMS',55,688,22,ACC)
lab('RUSSIAN',55,733,18);lab('SERBIAN / SR-CYRL',765,733,18)
txt('бгдпт',55,765,105,True,500,lang='ru',width=665)
txt('бгдпт',765,765,105,True,500,lang='sr',width=665)
txt('İşıq sönməsin · Tiếng Việt',55,918,60,True,450,100,lang='az')
txt('თბილისი · ᲗᲑᲘᲚᲘᲡᲘ',55,1000,67,True,400,100,lang='ka')
rule(1110)
lab('04 / READABLE IDS  ·  OPTIONAL SS04',55,1139,22,ACC)
s='I l 1  a o  а о  0012'
for i,features in enumerate([None,['ss04']]):
 x=55+i*710
 lab('DEFAULT' if i==0 else 'READABLE IDS',x,1188,18)
 f=ft(12)
 box=f.getbbox(s,features=features);a=Image.new('RGB',(max(1,box[2]+8),28),'#141816')
 ImageDraw.Draw(a).text((4,4),s,font=f,fill=FG,features=features)
 im.paste(a.resize((a.width*4,a.height*4),Image.Resampling.NEAREST),(x,1225))
 txt(s,x,1365,43,width=665,features=features)
lab('4× magnification of actual 12 px raster above; larger specimen below.',55,1435,19)
rule(1484)
lab('840 CHARACTERS PER STYLE  /  WEIGHT 300–700  /  WIDTH 85–115',55,1518,23,ACC)
im.save(ROOT/'preview'/'Faini Orbit - Family Specimen 0.9.png')
