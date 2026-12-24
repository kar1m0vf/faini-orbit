"""Render an actual-font alphabet proof, not a mockup."""
from pathlib import Path
from PIL import Image, ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'dist/FainiOrbit-VF.ttf'
W,H=1660,1540
im=Image.new('RGB',(W,H),'#141816');d=ImageDraw.Draw(im)
FG='#efe8d7';ACC='#d8b37d';MUT='#aab1a4';LINE='#39413a'
def label(s,x,y,sz=22,c=MUT,bold=False):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
 d.text((x,y),s,font=f,fill=c,anchor='lt')
def ff(sz,w=400,wd=100):
 f=ImageFont.truetype(str(P),sz);f.set_variation_by_axes([w,wd]);return f
def txt(s,x,y,sz,w=400,wd=100,c=FG,maxw=1544,lang='en'):
 f=ff(sz,w,wd)
 while d.textlength(s,font=f,language=lang)>maxw:
  sz-=1;f=ff(sz,w,wd)
 d.text((x,y),s,font=f,fill=c,anchor='lt',language=lang)
def rule(y):d.line((56,y,W-56,y),fill=LINE,width=2)
label('FAINI TECH  /  TYPE SYSTEM',58,34,23,ACC,True);label('PRIVATE PREVIEW 0.6',1290,34,22,MUT,True);rule(78)
txt('Faini Orbit',54,112,146,500,105)
label('01 / EXTENDED CYRILLIC',58,290,23,ACC,True)
for i,(lang,s,tag) in enumerate([
 ('sr','Ђорђе · Љубљана · Његош','SERBIAN'),('kk','Қазақ тілі · Қазақстан','KAZAKH'),
 ('ba','Башҡорт теле · Өфө','BASHKIR'),('sah','Саха тыла · Якутия','SAKHA')]):
 y=345+i*96;label(tag,60,y+18,19,MUT);txt(s,238,y,63,450,100,lang=lang,maxw=1360)
rule(745)
label('02 / VIETNAMESE',58,783,23,ACC,True)
txt('Nguyễn · Trường · Phở',58,835,92,550,100,lang='vi')
txt('Tiếng Việt ở Hà Nội · 125.000 ₫',58,961,61,400,100,lang='vi')
for i,s in enumerate(['Ă Ắ Ằ Ẳ Ẵ Ặ  ·  Â Ấ Ầ Ẩ Ẫ Ậ','Ơ Ớ Ờ Ở Ỡ Ợ  ·  Ư Ứ Ừ Ử Ữ Ự']):
 txt(s,60,1074+i*95,65,400,100,c=FG,lang='vi')
rule(1292)
label('03 / ALREADY PART OF THE FAMILY',58,1325,22,ACC,True)
txt('Azərbaycan · España · Україна · საქართველო',58,1370,61,400,100)
label('713 UNICODE CHARACTERS  /  1014 GLYPHS  /  TWO VARIABLE AXES',58,1484,22,ACC,True)
im.save(ROOT/'preview'/'Faini Orbit - Multilingual Specimen 0.6.png')
