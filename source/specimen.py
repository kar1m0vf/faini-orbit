"""Generate a visual proof with the actual font files and HarfBuzz-enabled Pillow."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
W,H=1640,1860
img=Image.new('RGB',(W,H),'#141715')
d=ImageDraw.Draw(img)
FG='#ece6d7'; MUT='#a6a69f'; ACC='#d6b179';LINE='#393c35'
def plain(txt,x,y,sz=23,col=MUT,bold=False):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
 d.text((x,y),txt,font=f,fill=col,anchor='lt')
def sample(txt,x,y,sz,weight='Regular',col=FG,ft=None,lang='en',maxw=1510):
 f=ImageFont.truetype(str(ROOT/'dist'/f'RivenDisplayPreview-{weight}.ttf'),sz)
 while d.textlength(txt,font=f,features=ft,language=lang)>maxw:
  sz-=1;f=ImageFont.truetype(str(ROOT/'dist'/f'RivenDisplayPreview-{weight}.ttf'),sz)
 d.text((x,y),txt,font=f,fill=col,anchor='lt',features=ft,language=lang)
def rule(y):d.line((62,y,W-62,y),fill=LINE,width=2)
plain('FAINI TECH / TYPE DESIGN',65,36,23,ACC,True);plain('DEVELOPMENT BUILD 0.2',1190,36,20,MUT,True);rule(78)
sample('Riven Display',62,112,164,maxw=1512)
plain('FROM A GAME TYPEFACE TO A MULTILINGUAL FAMILY',68,286,23,ACC,True)
sample('Leave a light on.',66,332,76,'Light')
plain('01 / WEIGHT SYSTEM',66,448,23,ACC,True);rule(486)
for i,(n,w) in enumerate([('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]):
 y=510+88*i
 plain(f'{w}  /  {n}',68,y+22,22,MUT)
 sample('Orbital descent 03',314,y,66,n,maxw=1240)
 rule(y+78)
plain('02 / LANGUAGE SUPPORT',66,985,23,ACC,True)
sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ',66,1030,61)
sample('abcdefghijklmnopqrstuvwxyz',66,1103,60)
sample('Azərbaycan · Bakı · Gələcək · ₼',66,1181,57,lang='az')
sample('Съешь ещё этих мягких булок',66,1257,56,lang='ru')
sample('Élévation · Überflug · Señal · İstanbul',66,1333,55)
plain('03 / OPENTYPE OPTIONS',66,1436,23,ACC,True);rule(1477)
plain('DEFAULT',68,1504,19,MUT,True);sample('Navigation 0123',68,1535,54,maxw=700)
plain('LEGACY CAPS / OPEN ZERO',850,1504,19,MUT,True);sample('Navigation 0123',850,1535,54,ft=['ss01','ss02'],maxw=715)
plain('SMALL CAPS / PROPORTIONAL NUMERALS',68,1615,19,MUT,True);sample('Navigation 0123',68,1646,54,ft=['smcp','pnum'],maxw=705)
plain('DOUBLE-STOREY A / SYMBOL LIGATURES',850,1615,19,MUT,True);sample('data -> 1 != 0',850,1646,54,ft=['ss03','dlig'],maxw=710)
rule(1752)
plain('466 UNICODE CHARACTERS   /   666 GLYPHS PER STYLE   /   TTF · OTF · WOFF2',68,1780,23,FG,True)
plain('Private review copy. No public font release or licensing decision yet.',68,1820,19,MUT)
img.save(ROOT/'preview'/'Riven Display - Specimen.png')
