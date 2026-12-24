from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import functools
root=Path(__file__).resolve().parents[2]
fdir=root/'dist';out=Path(__file__).parent
BG='#ff672e';INK='#211c26';CREAM='#faeddf'
@functools.lru_cache(maxsize=160)
def font(px,w=400,wd=100,it=False):
 f=ImageFont.truetype(str(fdir/('FainiOrbit-Italic-VF.ttf' if it else 'FainiOrbit-VF.ttf')),px);f.set_variation_by_axes([w,wd]);return f
plain='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def label(d,xy,t,size,c,b=True):
 f=ImageFont.truetype(bold if b else plain,size);d.text(xy,t,font=f,fill=c,anchor='lt')
def typed(d,xy,t,size,c,w=400,wd=100,it=False,maxw=None):
 f=font(size,w,wd,it)
 if maxw:
  while f.getbbox(t)[2]-f.getbbox(t)[0]>maxw and size>12:size-=1;f=font(size,w,wd,it)
 b=f.getbbox(t);d.text((xy[0]-b[0],xy[1]-b[1]),t,font=f,fill=c)
def divider(d,y,c):d.line((65,y,1535,y),fill=c,width=2)
def canvas(bg):im=Image.new('RGB',(1600,900),bg);return im,ImageDraw.Draw(im)
# Banner, actual Faini Orbit glyphs.
im,d=canvas(BG);label(d,(65,52),'FAINI TECH / 001',25,INK);label(d,(1245,52),'VERSION 1.0 / OFL',23,INK);divider(d,108,INK)
typed(d,(58,152),'Faini Orbit',244,INK,700,100,maxw=1480);typed(d,(60,440),'Free to move.',164,INK,650,115,True,maxw=1480)
divider(d,747,INK);label(d,(65,775),'AN ANGULAR VARIABLE DISPLAY FAMILY',28,INK);label(d,(65,823),'DESIGNED BY KAMIL KERIMOV',23,INK);label(d,(1095,800),'300–700 / 85–115%',25,INK)
im.save(out/'hero.png')
# Multiple axes at actual instances.
im,d=canvas(INK);label(d,(65,52),'THE VARIABLE SYSTEM',27,CREAM);label(d,(1255,52),'03 / 15 PER FACE',21,CREAM);divider(d,108,CREAM)
for n,(s,w,wd,it) in enumerate([('Move',300,85,False),('Move',500,100,False),('Move',700,115,True)]):
 y=155+n*231
 label(d,(65,y+25),f'{w} / {wd}%'+(' / ITALIC' if it else ''),23,CREAM)
 typed(d,(380,y),s,200,CREAM,w,wd,it,maxw=1100);divider(d,y+194,'#62595f')
im.save(out/'variation.png')
# Three scripts and special characters. Use real glyphs and legible labels.
im,d=canvas(CREAM);label(d,(65,52),'ONE FAMILY. MANY VOICES.',27,INK);label(d,(1240,52),'840 CODEPOINTS',21,INK);divider(d,108,INK)
for n,(t,lang) in enumerate([('Signal received.','EN / LATIN'),('İşıq sönməsin.','AZ / LATIN'),('Время в движении.','RU / CYRILLIC'),('მოძრაობა გრძელდება.','KA / GEORGIAN')]):
 y=146+n*148; label(d,(65,y),lang,21,INK);typed(d,(65,y+34),t,97,INK,600,95,maxw=1450)
divider(d,770,INK);typed(d,(65,793),'0123456789   ₼ € ₽ ₺ ₾ ¥',64,INK,500,100,maxw=1480)
im.save(out/'multilingual.png')
