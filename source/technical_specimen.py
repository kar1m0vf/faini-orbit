"""Preview the actual full font and its OpenType numeric forms."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
from currencies import BLOCK,OTHER,EXISTING,NEW
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'dist/FainiOrbit-VF.ttf'
f=TTFont(P);count=len(f.getBestCmap());g_count=len(f.getGlyphOrder())
W,H=1660,1700
im=Image.new('RGB',(W,H),'#141816');d=ImageDraw.Draw(im)
FG='#efe8d7';ACC='#d8b37d';MUT='#aab1a4';LINE='#39413a'
def label(s,x,y,sz=22,c=MUT,bold=False):
 ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
 d.text((x,y),s,font=ft,fill=c,anchor='lt')
def ff(sz,w=400,wd=100):
 ft=ImageFont.truetype(str(P),sz);ft.set_variation_by_axes([w,wd]);return ft
def txt(s,x,y,sz,w=400,wd=100,c=FG,maxw=1544,features=None):
 ft=ff(sz,w,wd)
 while d.textlength(s,font=ft,features=features)>maxw:
  sz-=1;ft=ff(sz,w,wd)
 d.text((x,y),s,font=ft,fill=c,anchor='lt',features=features)
def rule(y):d.line((56,y,W-56,y),fill=LINE,width=2)
label('FAINI TECH  /  NUMERIC TYPE SYSTEM',58,34,23,ACC,True);label('PRIVATE PREVIEW 0.7',1290,34,22,MUT,True);rule(78)
txt('Faini Orbit',54,111,142,500,105)
rule(270);label('01 / CURRENCY  ·  44 ENCODED SIGNS',58,305,23,ACC,True)
txt('₼ 125.00     € 99.00     ₺ 349.00     ₽ 1200',58,355,66,480,100)
allc=''.join(dict.fromkeys(EXISTING+NEW))
for i in range(4):
 txt('  '.join(allc[i*11:(i+1)*11]),58,465+i*73,61,400,100)
rule(772);label('02 / OPTICAL NUMERAL FORMS',58,807,23,ACC,True)
txt('x² + y³     H₂O     ⅝ + ⅜ = 1',58,853,76,500,100)
label('ORDINARY SLASH',60,965,19,MUT);label('CONTEXTUAL FRACTIONS / FRAC',820,965,19,MUT)
txt('12/345  123/456',60,1000,63,400,100,maxw=722)
txt('12/345  123/456',820,1000,63,400,100,maxw=755,features=['frac'])
txt('⁰¹²³⁴⁵⁶⁷⁸⁹   ₀₁₂₃₄₅₆₇₈₉   ¼  ½  ¾  ⅓  ⅔',60,1115,60,400,100)
rule(1230);label('03 / TECHNICAL SYMBOLS',58,1265,23,ACC,True)
txt('∑ ∏ ∫ √ ∂ ∇ ≈ ≡ ∝ ∧ ∨ ∀ ∃ ∈ ∉',58,1310,68,400,100)
txt('∅ ∩ ∪ ⊂ ⊃ ⊆ ⊇ ⊕ ⊗ ≠ ↗ ↘ ⇔',58,1400,68,400,100)
txt('□ ■ ○ ● △ ▲ ▽ ▼ ◇ ◆   28℃ · 50′ 20″',58,1490,56,400,100)
label(f'{count} ENCODED CHARACTERS  /  {g_count} GLYPHS  /  TWO VARIABLE AXES',58,1642,22,ACC,True)
im.save(ROOT/'preview'/'Faini Orbit - Technical Specimen 0.7.png')
