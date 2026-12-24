#!/usr/bin/env python3
"""Faini Orbit specimen: real HarfBuzz shaping, actual variable glyph vectors.
Requires reportlab, fonttools, uharfbuzz. No browser or font installation needed.
Usage: python build_catalog.py [--dist ../dist] [--output ...] [--version 1.0]
Specimen text is converted to vector paths; editorial copy is searchable PDF text.
"""
import argparse, json, math, os, hashlib
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont

P=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--dist',type=Path,default=P.parent/'dist')
parser.add_argument('--output',type=Path,default=P/'Faini Orbit - Type Specimen 1.0.pdf')
parser.add_argument('--version',default='1.0')
args=parser.parse_args()
DIST=args.dist.resolve(); W,H=720,960
C=Canvas(str(args.output),pagesize=(W,H), pageCompression=1)
C.setCreator('Faini Orbit specimen generator')
C.setAuthor('Faini Orbit')
C.setTitle(f'Faini Orbit / Type specimen {args.version}')
C.setSubject('Display family type specimen; HarfBuzz-shaped vector outlines')
BG='#111612'; CREAM='#EBEADA'; DIM='#9EA99D'; HAIR='#465249'
AC='#D6A56C'; PALE='#F1EEDE'; INK='#19211D'; SOFT='#DDDBCB'; MOSS='#B2C1A4'; RUST='#8B502C'
BODY='/usr/share/fonts/truetype/artifacts/manrope/Manrope_400Regular.ttf'
BOLD='/usr/share/fonts/truetype/artifacts/manrope/Manrope_700Bold.ttf'
if not Path(BODY).is_file():
    BODY='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(RLFont('Editorial',BODY)); pdfmetrics.registerFont(RLFont('EditorialBold',BOLD))
FILES=[DIST/'FainiOrbit-VF.ttf', DIST/'FainiOrbit-Italic-VF.ttf']
TT=[TTFont(p) for p in FILES]; HB=[hb.Face(p.read_bytes()) for p in FILES]
CPS=[set(f.getBestCmap()) for f in TT]
assert CPS[0]==CPS[1], "Family coverage differs"
for f in TT:
    axes={v.axisTag:(v.minValue,v.maxValue) for v in f['fvar'].axes}
    assert axes=={'wght':(300,700),'wdth':(85,115)},axes

class CVPen(BasePen):
    def __init__(self,gs,path): super().__init__(gs); self.p=path
    def _moveTo(self,p): self.p.moveTo(*p)
    def _lineTo(self,p): self.p.lineTo(*p)
    def _curveToOne(self,p1,p2,p3): self.p.curveTo(*p1,*p2,*p3)
    def _closePath(self): self.p.close()

def color(h): return HexColor(h)
def rect(x,y,w,h,fill=None,stroke=None,sw=1):
    if fill:C.setFillColor(color(fill))
    if stroke:C.setStrokeColor(color(stroke)); C.setLineWidth(sw)
    C.rect(x,H-y-h,w,h,fill=int(bool(fill)),stroke=int(bool(stroke)))
def line(x1,y1,x2,y2,c=HAIR,sw=1):
    C.setStrokeColor(color(c)); C.setLineWidth(sw); C.line(x1,H-y1,x2,H-y2)
def circle(x,y,r,fill=None,stroke=None,sw=1):
    if fill:C.setFillColor(color(fill))
    if stroke:C.setStrokeColor(color(stroke)); C.setLineWidth(sw)
    C.circle(x,H-y,r,fill=int(bool(fill)),stroke=int(bool(stroke)))
def arc(x,y,r,start,extent,c=HAIR,sw=1):
    C.setStrokeColor(color(c));C.setLineWidth(sw);C.arc(x-r,H-y-r,x+r,H-y+r,start,extent)
def copy(text,x,y,size=16,c=CREAM,bold=False,align='left'):
    f='EditorialBold' if bold else 'Editorial'
    C.setFillColor(color(c)); C.setFont(f,size)
    assert pdfmetrics.stringWidth(text,f,size) <= (W-x+1 if align=='left' else x+1), (text,x)
    if align=='right': C.drawRightString(x,H-y-size*.82,text)
    else:C.drawString(x,H-y-size*.82,text)
def block(text,x,y,width,size=16,c=DIM,bold=False,lead=1.42):
    f='EditorialBold' if bold else 'Editorial'
    yy=y
    for para in text.split('\n'):
        cur=''
        for wd in para.split():
            attempt=(cur+' '+wd).strip()
            if pdfmetrics.stringWidth(attempt,f,size)>width and cur:
                copy(cur,x,yy,size,c,bold);yy+=size*lead;cur=wd
            else:cur=attempt
        if cur:copy(cur,x,yy,size,c,bold);yy+=size*lead
        else:yy+=size*.6
    return yy
def label(s,x,y,c=AC):copy(s,x,y,13,c,True)
def meta(page,section,dark=True):
    fg=CREAM if dark else INK; d=DIM if dark else RUST; r=HAIR if dark else '#B9B9A8'
    label('FAINI ORBIT',46,34,d); copy('TYPE SPECIMEN  /  '+args.version,674,34,13,d,True,'right')
    line(46,62,674,62,r,.8)
    line(46,912,674,912,r,.8)
    copy(section.upper(),46,929,11,d,True);copy(f'{page:02d} / 08',674,929,11,d,True,'right')

events=[]
@lru_cache(maxsize=64)
def glyphs(italic,w,wd):
    return TT[int(italic)].getGlyphSet(location={'wght':w,'wdth':wd})
def shape(text,italic=False,w=400,wd=100,lang=None,features=None):
    i=int(italic); f=hb.Font(HB[i]);up=HB[i].upem; f.scale=(up,up); f.set_variations({'wght':w,'wdth':wd})
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    if lang:b.language=lang
    hb.shape(f,b,features or {})
    order=TT[i].getGlyphOrder(); gs=glyphs(italic,w,wd)
    xx=yy=0; items=[]; ink=None
    for inf,pos in zip(b.glyph_infos,b.glyph_positions):
        assert inf.codepoint, (text,inf.cluster,lang,features)
        name=order[inf.codepoint];g=gs[name]; ox=xx+pos.x_offset;oy=yy+pos.y_offset
        pen=BoundsPen(gs);g.draw(pen)
        if pen.bounds:
            x0,y0,x1,y1=pen.bounds
            bounds=(x0+ox,y0+oy,x1+ox,y1+oy)
            ink=bounds if ink is None else (min(ink[0],bounds[0]),min(ink[1],bounds[1]),max(ink[2],bounds[2]),max(ink[3],bounds[3]))
        items.append((name,ox,oy));xx+=pos.x_advance;yy+=pos.y_advance
    return gs,items,xx,ink or (0,0,xx,0),up

def sample(text,x,y,size=48,w=400,wd=100,italic=False,lang=None,features=None,c=CREAM,maxw=None,align='left',limit_y=None):
    missing=[a for a in text if ord(a) not in CPS[int(italic)]]
    assert not missing,(text,missing)
    gs,items,adv,ink,up=shape(text,italic,w,wd,lang,features)
    # Use bounding extent, not only advance. Top coordinate refers to visible ink.
    unit=size/up
    x0,y0,x1,y1=ink; width=(x1-x0)*unit
    if maxw is not None and width>maxw:
        requested=size
        size=maxw*up/(x1-x0);unit=size/up;width=maxw
        assert size/requested>.7, (text,requested,size)
    xx=x-width if align=='right' else x
    baseline=H-y-y1*unit
    visual_height=(y1-y0)*unit
    assert xx>=0 and xx+width<=W+.4 and y>=0 and y+visual_height<=H+.4,(text,xx,width,y,visual_height)
    if limit_y:assert y+visual_height<=limit_y,(text,y,visual_height,limit_y)
    C.saveState();C.translate(xx-x0*unit,baseline);C.scale(unit,unit);C.setFillColor(color(c))
    for gname,ox,oy in items:
        C.saveState();C.translate(ox,oy)
        path=C.beginPath();pen=CVPen(gs,path);gs[gname].draw(pen)
        C.drawPath(path,fill=1,stroke=0,fillMode=1);C.restoreState()
    C.restoreState()
    events.append({'page':C.getPageNumber(),'text':text,'italic':italic,'wght':w,'wdth':wd,'pt':round(size,3),'lang':lang,'features':features or {},'left':round(xx,2),'top':y,'width':round(width,2),'ink_height':round(visual_height,2),'glyph_count':len(items)})
    return y+visual_height

def start(dark=True):rect(0,0,W,H,BG if dark else PALE)
def done():C.showPage()

# 01 / Cover
start()
# Orbit diagram behind hero: cropped arcs within portrait page.
for rr in [180,220,260,300,340]:
    arc(500,560,rr,18,313,'#28372B',.8)
line(46,62,674,62,HAIR,.8)
label('FAINI ORBIT',46,34)
copy('TYPE SPECIMEN  /  '+args.version,674,34,13,DIM,True,'right')
label('A VARIABLE DISPLAY FAMILY',46,113,MOSS)
sample('Faini',44,165,198,700,100,maxw=615,limit_y=351)
sample('Orbit',44,338,198,700,100,maxw=615,limit_y=522)
line(46,556,674,556,HAIR,1)
sample('Aa',46,600,186,500,85,italic=True,c=AC,maxw=320,limit_y=754)
label('UPRIGHT / ITALIC',430,625,CREAM)
copy('2 faces',430,656,19,MOSS)
copy('300-700 weight',430,684,19,MOSS)
copy('85-115 width',430,712,19,MOSS)
circle(650,559,7,AC);circle(650,559,12,None,AC,.8)
block('An angular, multi-script display family drawn for games, titles, navigation and technical interfaces.',46,794,580,19,CREAM,False,1.38)
line(46,912,674,912,HAIR,.8)
copy('RELEASE 1.0 · OFL 1.1',46,929,11,DIM,True)
copy('01 / 08',674,929,11,DIM,True,'right')
done()

# 02 / Drawn italic and family form
start(False);meta(2,'The drawing',False)
label('01 / DESIGN PERSONALITY',46,93,RUST)
sample('Geometry',46,129,86,600,100,c=INK,maxw=628,limit_y=214)
sample('in motion.',46,213,88,600,100,True,c=RUST,maxw=628,limit_y=295)
block('Hard chamfers and squared counters establish the visual tone. The italic is a separate drawn face with lowercase alternatives, not a browser-generated slant.',46,310,614,17,INK)
line(46,398,674,398,'#B9B9A8',.9)
label('UPRIGHT',46,425,RUST)
sample('Signal received.',46,457,58,500,c=INK,maxw=628,limit_y=520)
label('ITALIC  /  12°',46,537,RUST)
sample('Signal received.',46,569,58,500,italic=True,c=INK,maxw=628,limit_y=634)
line(46,656,674,656,'#B9B9A8',.9)
label('FORM STUDY / a f g r t',46,679,RUST)
sample('a f g r t',46,710,75,400,c=INK,maxw=300,limit_y=785)
line(356,708,356,838,'#B9B9A8',.9)
sample('a f g r t',382,710,75,400,italic=True,c=INK,maxw=280,limit_y=785)
copy('Upright',46,815,15,INK)
copy('Italic',382,815,15,INK)
copy('A paired family, built for deliberate contrast.',46,876,14,RUST,True)
done()

# 03 / Axis system
start();meta(3,'Variable axes')
label('02 / RANGE',46,92)
sample('Weight & width',46,126,66,650,maxw=628,limit_y=192)
block('Adjust the two axes independently in each face. The example below maps nine real instances, not horizontally scaled drawings.',46,218,610,17,CREAM)
cols=[(174,85),(344,100),(514,115)]
for x,wd in cols:label(str(wd)+'%',x,320,MOSS)
for row,wght in enumerate([300,500,700]):
    y=358+row*120
    copy(str(wght),46,y+19,20,AC,True)
    line(46,y-14,674,y-14,HAIR,.8)
    for col,wd in cols:
        sample('A0g',col,y,55,wght,wd,maxw=144,limit_y=y+69)
line(46,704,674,704,HAIR,.8)
label('PRACTICAL TYPE SIZES',46,733)
copy('14 pt',46,784,14,DIM,True);sample('Orbit 03 · 01:42',120,781,14,450,c=CREAM,limit_y=806)
copy('24 pt',46,815,14,DIM,True);sample('Orbit 03 · 01:42',120,811,24,450,c=CREAM,limit_y=844)
copy('42 pt',46,856,14,DIM,True);sample('Orbit 03 · 01:42',120,850,42,450,maxw=530,limit_y=904)
done()

# 04 / Latin and Cyrillic, Georgian
start();meta(4,'Language specimens')
label('03 / MULTILINGUAL',46,92)
sample('Across scripts',46,125,72,600,maxw=628,limit_y=200)
block('One consistent design language across Latin, Cyrillic and modern Georgian. Natural case and diacritic handling matters as much as the silhouette.',46,228,615,17,CREAM)
rows=[
    ('ENGLISH / LATIN','Light on the horizon.','en',False),
    ('AZERBAIJANI / LATIN','İşıq sönməsin.','az',False),
    ('RUSSIAN / CYRILLIC','Время в движении.','ru',False),
    ('GEORGIAN / MKHEDRULI','თბილისი ღამით','ka',False),
    ('GEORGIAN / MTAVRULI','ᲗᲑᲘᲚᲘᲡᲘ','ka',False),
]
for ix,(title,text,lang,italic) in enumerate(rows):
    y=314+ix*112
    line(46,y-12,674,y-12,HAIR,.8);label(title,46,y,MOSS)
    sample(text,46,y+28,52,470,italic=italic,lang=lang,maxw=628,limit_y=y+96)
copy('Samples are drawn directly from the font.',46,886,13,DIM)
done()

# 05 / Extended and local typography
start(False);meta(5,'Language-aware forms',False)
label('04 / DIACRITICS & LOCAL FORMS',46,92,RUST)
sample('Local character.',46,126,77,600,c=INK,maxw=628,limit_y=203)
block('Language tagging guides context-sensitive letter forms. These samples use the actual language settings when shaped.',46,224,618,17,INK)
label('VIETNAMESE / LATIN',46,316,RUST)
sample('Tiếng Việt · Nguyễn',46,345,54,450,lang='vi',c=INK,maxw=628,limit_y=410)
label('KAZAKH / CYRILLIC',46,438,RUST)
sample('Қазақ тілі.',46,467,58,450,lang='kk',c=INK,maxw=628,limit_y=532)
label('SERBIAN / CYRILLIC',46,560,RUST)
sample('Београд ноћу.',46,589,52,450,italic=True,lang='sr',c=INK,maxw=628,limit_y=651)
line(46,670,674,670,'#B9B9A8',.9)
label('RUSSIAN ITALIC',46,693,RUST);label('SERBIAN ITALIC / locl',370,693,RUST)
sample('бгдпт',46,725,72,500,italic=True,lang='ru',c=INK,maxw=290,limit_y=814)
sample('бгдпт',370,725,72,500,italic=True,lang='sr',c=INK,maxw=304,limit_y=814)
block('The five illustrated forms switch with the language tag; no separate encoded alphabet is required.',46,833,617,15,INK)
done()

# 06 / Data typography
start();meta(6,'Numbers & features')
label('05 / OPENTYPE',46,92)
sample('Signals & data',46,126,73,600,maxw=628,limit_y=200)
label('TABULAR FIGURES / tnum',46,233,MOSS)
sample('0123456789',46,265,62,500,features={'tnum':1},maxw=628,limit_y=338)
line(46,358,674,358,HAIR,.8)
label('PROPORTIONAL / pnum',46,380,MOSS)
sample('0123456789',46,411,62,500,features={'pnum':1},maxw=600,limit_y=476)
line(46,494,674,494,HAIR,.8)
label('FRACTIONS / frac',46,514,MOSS);label('SCRIPTED FIGURES',390,514,MOSS)
sample('12/345 7/16',46,544,58,400,features={'frac':1},maxw=310,limit_y=605)
sample('x² + y³',390,544,57,400,maxw=282,limit_y=605)
line(46,630,674,630,HAIR,.8)
label('CURRENCIES',46,650,MOSS)
sample('₼ € $ ₾ ₴ ₽ ¥ ₺ ₫',46,681,51,500,maxw=628,limit_y=741)
label('MATHEMATICS',46,770,MOSS)
sample('∑ ∏ ∫ √ ∂ ∇ ≈ ≠ ≤ ≥',46,801,52,400,maxw=628,limit_y=873)
copy('44 currency signs, 19 encoded fractions and technical symbols.',46,886,13,DIM)
done()

# 07 / Real interface arrangement
start();meta(7,'Interface system')
label('06 / TYPE IN USE',46,92)
sample('Read the signal.',46,126,67,600,maxw=628,limit_y=188)
block('Compact navigation, values and labels should feel like part of the same system, not a separate visual theme.',46,214,618,17,CREAM)
rect(46,300,628,358,'#1C241E','#677264',1)
line(46,353,674,353,HAIR,.8)
label('ORBIT / 03',66,320,MOSS)
sample('SYSTEM ONLINE',650,319,18,600,features={'ss04':1},c=MOSS,align='right',maxw=260)
label('LINK LATENCY',66,381,MOSS)
sample('48.62',66,415,102,500,features={'tnum':1,'ss04':1},maxw=360,limit_y=514)
sample('MS',648,481,29,400,align='right')
line(66,528,654,528,HAIR,1)
for i,val in enumerate(['A07','12:48','96%']):
    xx=66+i*197
    label(['SECTOR','TIME','SIGNAL'][i],xx,552,MOSS)
    sample(val,xx,583,33,500,features={'tnum':1,'ss04':1},maxw=180,limit_y=625)
label('READABLE IDS / ss04',46,691)
copy('Optional forms distinguish I, l, 1 and a, o.',46,716,16,CREAM)
label('DEFAULT',46,759,MOSS);label('READABLE IDS',370,759,MOSS)
sample('I l 1 a o',46,786,48,450,maxw=285,limit_y=832)
sample('I l 1 a o',370,786,48,450,features={'ss04':1},maxw=304,limit_y=832)
label('14 PT',46,852,MOSS);sample('I l 1 a o · 012',116,851,14,450,maxw=210)
label('14 PT',370,852,MOSS);sample('I l 1 a o · 012',440,851,14,450,features={'ss04':1},maxw=210)
copy('Vector proof; pixel-level hinting is evaluated separately.',46,884,13,DIM)
done()

# 08 / Pack overview and technical use
start(False);meta(8,'The kit',False)
label('07 / DISTRIBUTION',46,92,RUST)
sample('One family.',46,126,84,650,c=INK,maxw=628,limit_y=211)
sample('Many uses.',46,211,81,600,italic=True,c=RUST,maxw=628,limit_y=290)
label('COVERAGE / PER FACE',46,323,RUST)
sample(str(len(CPS[0])),46,351,94,500,c=INK,maxw=260,limit_y=431)
block('encoded characters\nLatin, Cyrillic, Georgian. Select extended Latin and modern Cyrillic coverage; not a universal Unicode font.',326,343,348,16,INK)
line(46,474,674,474,'#B9B9A8',1)
label('FULL VARIABLE PAIR',46,500,RUST)
block('Two TrueType fonts; variable weight and width. Companion WOFF2 files for use on the web.',46,528,290,16,INK)
label('OFFICE PAIR',370,500,RUST)
block('Two normal-width variable fonts. Useful where applications do not expose width reliably.',370,528,304,16,INK)
label('STATIC SET',46,641,RUST)
block('Five weights per style: Light, Regular, Medium, SemiBold and Bold. Ten individual TTF files.',46,668,290,16,INK)
label('WEB OPTIONS',370,641,RUST)
block('Full web pair, script subsets, weight-only and Regular-only options. Choose according to coverage and loading needs.',370,668,304,16,INK)
line(46,788,674,788,'#B9B9A8',1)
block('Install only one desktop set at a time. Licensed under SIL OFL 1.1. Not a claim of verified compatibility on every operating system.',46,811,628,16,INK,True,1.36)
copy('Vector specimens shaped from the distributed font files.',46,884,13,RUST)
done()
C.save()
report={'version_label':args.version,'files':[{ 'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'glyphs':len(f.getGlyphOrder()),'characters':len(f.getBestCmap()),'font_revision':f['head'].fontRevision} for p,f in zip(FILES,TT)],'specimen_samples':events,'pages':8}
(args.output.with_suffix('.proof.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(f'{args.output} / {len(events)} real shaped samples / {args.output.stat().st_size} bytes')
