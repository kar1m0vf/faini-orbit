"""Riven Display pre-release lab. Original legacy contours plus newly drawn glyphs.
Coordinates use 1000 UPM, 720 cap height, 515 x-height. Internal preview name.
No third-party outlines are used.
"""
from pathlib import Path
import math, re, unicodedata as ud, json, collections
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import Polygon, MultiPolygon, GeometryCollection, box, LineString
from shapely import set_precision
from shapely.ops import unary_union
from shapely.affinity import scale, translate
from shapely.geometry.polygon import orient
ROOT=Path(__file__).resolve().parents[1]
LEG=TTFont(ROOT/'source/legacy.ttf')
OUT=ROOT/'dist'; OUT.mkdir(exist_ok=True)
G={}; A={}; cmap={}; base_pairs={}
def gn(c):return 'uni%04X'%ord(c)
def polygon(s):return Polygon([tuple(map(float,p.split(','))) for p in s.split()]).buffer(0)
def shape(*paths):
 return polygon(paths[0]).difference(unary_union([polygon(p) for p in paths[1:]])) if len(paths)>1 else polygon(paths[0])
def add(c,geom,adv=None):
 n=gn(c);G[n]=geom.buffer(0);A[n]=adv if adv is not None else round(geom.bounds[2]+41);cmap[ord(c)]=n
def put(n,geom,adv):G[n]=geom.buffer(0);A[n]=adv
def get(c):return G[cmap[ord(c)]]
def width(c):return A[cmap[ord(c)]]
def shifted(g,x=0,y=0):return translate(g,xoff=x,yoff=y)
def centered(g,adv,y=0):return shifted(g,x=adv/2-(g.bounds[0]+g.bounds[2])/2,y=y)
def poly(c,adv,*paths):add(c,shape(*paths),adv)
def stroke(points,w=85):
 return LineString(points).buffer(w/2,cap_style=2,join_style=2,mitre_limit=2)
def legacy_paths(glyph):
 coords,end,_=glyph.getCoordinates(LEG['glyf']); start=0;paths=[]
 for stop in end:
  pts=list(coords[start:stop+1]);start=stop+1
  if len(set(pts))>=3:
   p=Polygon(pts).buffer(0)
   if not p.is_empty:paths.append((pts,p))
 # glyph data use clockwise outer contours, counterclockwise holes.
 outer=[];holes=[]
 for pts,p in paths:
  signed=sum(x*yy-xx*y for (x,y),(xx,yy) in zip(pts,pts[1:]+pts[:1]))
  (outer if signed<0 else holes).append(p)
 return unary_union(outer).difference(unary_union(holes)).buffer(0)
for cp,n in LEG.getBestCmap().items():
 c=chr(cp)
 if c.islower():continue
 g=LEG['glyf'][n]
 add(c,legacy_paths(g),LEG['hmtx'][n][0])
# Explicit lower-case design: chamfered bowls and cut stem terminals,
# related to the original Riven capitals without simply shrinking them.
poly('a',565,'42,101 145,0 392,0 492,98 492,515 392,515 392,465 344,515 145,515 42,413','145,150 192,103 346,103 392,149 392,367 345,413 193,413 145,365')
poly('b',560,'42,720 145,720 145,465 194,515 415,515 518,412 518,103 415,0 42,0','145,103 370,103 415,149 415,366 369,412 145,412')
poly('c',515,'145,515 421,515 474,461 474,413 192,413 145,366 145,149 192,103 474,103 474,53 421,0 145,0 42,103 42,412')
poly('d',560,'42,412 145,515 367,515 415,465 415,720 518,720 518,0 145,0 42,103','145,149 192,103 415,103 415,412 192,412 145,365')
poly('e',560,'145,515 417,515 518,412 518,220 145,220 145,148 192,103 518,103 518,54 465,0 145,0 42,103 42,412','145,317 415,317 415,366 369,412 192,412 145,365')
poly('f',392,'118,0 118,412 15,412 15,515 118,515 118,620 218,720 350,720 350,617 264,617 220,573 220,515 350,515 350,412 220,412 220,50 170,0')
poly('g',560,'42,412 145,515 518,515 518,-92 415,-195 100,-195 42,-137 42,-92 369,-92 415,-46 415,43 367,0 145,0 42,103','145,149 192,103 415,103 415,412 192,412 145,365')
poly('h',560,'42,720 145,720 145,463 195,515 416,515 518,412 518,0 415,0 415,368 370,412 193,412 145,365 145,50 95,0 42,0')
poly('i',224,'60,515 164,515 164,50 114,0 60,0')
# dot separated, rather than the cap I's simple vertical stroke
add('i',unary_union([get('i'),polygon('60,720 164,720 164,616 60,616')]),224)
poly('j',266,'104,515 208,515 208,-90 104,-195 5,-195 5,-92 58,-92 104,-46')
add('j',unary_union([get('j'),polygon('104,720 208,720 208,616 104,616')]),266)
poly('k',530,'42,720 145,720 145,279 370,515 502,515 276,281 514,0 385,0 204,211 145,151 145,50 95,0 42,0')
poly('l',232,'54,720 158,720 158,50 108,0 54,0')
poly('m',827,'42,515 145,515 145,466 193,515 364,515 425,455 486,515 683,515 785,412 785,0 682,0 682,368 637,412 490,412 443,365 443,0 340,0 340,368 294,412 192,412 145,365 145,50 95,0 42,0')
poly('n',560,'42,515 145,515 145,466 193,515 416,515 518,412 518,0 415,0 415,368 370,412 193,412 145,365 145,50 95,0 42,0')
poly('o',560,'145,515 415,515 518,412 518,103 415,0 145,0 42,103 42,412','145,365 145,150 192,103 368,103 415,150 415,365 368,412 192,412')
poly('p',560,'42,515 415,515 518,412 518,103 415,0 145,0 145,-145 95,-195 42,-195','145,412 145,103 369,103 415,149 415,366 369,412')
poly('q',560,'42,412 145,515 518,515 518,-195 415,-195 415,0 145,0 42,103','145,365 145,150 192,103 415,103 415,412 192,412')
poly('r',414,'42,515 145,515 145,466 193,515 372,515 372,412 205,412 145,351 145,50 95,0 42,0')
poly('s',515,'144,515 421,515 473,462 473,412 190,412 145,367 145,316 191,270 372,270 473,170 473,102 372,0 94,0 42,52 42,103 326,103 370,147 370,157 324,169 144,169 42,270 42,412')
# optically balance the middle stroke and counters of s with an explicit revised contour
poly('s',515,'144,515 421,515 473,462 473,412 190,412 145,367 145,314 190,279 372,279 473,181 473,103 372,0 94,0 42,52 42,103 326,103 370,147 370,154 324,178 144,178 42,280 42,412')
poly('t',399,'130,665 233,665 233,515 357,515 357,412 233,412 233,150 280,103 357,103 357,0 230,0 130,101 130,412 27,412 27,515 130,515')
poly('u',560,'42,515 145,515 145,150 192,103 368,103 415,150 415,466 465,515 518,515 518,0 145,0 42,103')
poly('v',540,'25,515 135,515 270,109 405,515 515,515 332,0 208,0')
poly('w',774,'24,515 132,515 234,108 335,515 439,515 540,108 642,515 750,515 602,0 483,0 387,359 291,0 172,0')
poly('x',546,'24,515 150,515 273,338 396,515 522,515 337,261 522,0 396,0 273,180 150,0 24,0 209,261')
poly('y',540,'25,515 139,515 276,166 404,515 515,515 287,-92 184,-195 66,-195 66,-92 137,-92 180,-49 224,46')
poly('z',520,'42,515 478,515 478,420 179,103 478,103 478,52 426,0 42,0 42,94 341,412 42,412')
# Azeri schwa; deliberately drawn, not assembled from another foundry's letter.
poly('Ə',687,'42,616 94,720 540,720 645,615 645,105 540,0 146,0 42,105 42,410 540,410 540,570 494,616','147,305 540,305 540,150 493,105 194,105 147,151')
poly('ə',560,'42,412 95,515 415,515 518,412 518,103 415,0 145,0 42,103 42,295 415,295 415,366 369,412','145,198 415,198 415,150 368,103 192,103 145,150')
# Cyrillic lowercase: normal printed lowercase shapes, in shared proportions.
for ru,en in {'а':'a','е':'e','о':'o','р':'p','с':'c','х':'x','у':'y'}.items():
 add(ru,get(en),width(en))
def compact_cap(cap,target=515):
 g=get(cap); x0,y0,x1,y1=g.bounds
 # Keep x-height proportions while compensating stroke thickness.
 xfac=.88; yfac=target/(y1-y0)
 q=scale(g,xfact=xfac,yfact=yfac,origin=(x0,y0))
 q=shifted(q,y=-q.bounds[1]).buffer(8,join_style=2,mitre_limit=2)
 q=shifted(q,x=42-q.bounds[0],y=-q.bounds[1])
 q=scale(q,yfact=target/(q.bounds[3]-q.bounds[1]),origin=(42,0))
 return q,round(q.bounds[2]+42)
for c in 'вгджзиклмнптцчшщъыьэюя':
 q,adv=compact_cap(c.upper());add(c,q,adv)
# preserve descenders of д/ц/щ below the baseline instead of compressing them into x-height
for c in 'дцщ':
 g=get(c.upper()); q=scale(g,xfact=.88,yfact=.715,origin=(41,0)).buffer(7,join_style=2,mitre_limit=2)
 q=shifted(q,x=42-q.bounds[0]);add(c,q,round(q.bounds[2]+42))
poly('б',560,'42,416 145,567 415,670 460,720 518,720 518,617 468,568 202,470 415,470 518,367 518,103 415,0 145,0 42,103','145,149 192,103 368,103 415,150 415,320 368,367 192,367 145,320')
poly('ф',730,'309,720 412,720 412,515 585,515 688,412 688,103 585,0 412,0 412,-195 309,-195 309,0 145,0 42,103 42,412 145,515 309,515','145,150 191,103 309,103 309,412 191,412 145,366','412,103 538,103 585,150 585,366 538,412 412,412')
# Extra base Latin letters.
for c,b in [('ı','i'),('ȷ','j')]:
 g=get(b);add(c,g.intersection(box(-500,-500,2000,600)),width(b))
def bar(c,b,x0,y0,x1,y1,w=78):
 add(c,unary_union([get(b),stroke([(x0,y0),(x1,y1)],w)]),width(b))
bar('Ø','O',76,33,width('O')-76,687);bar('ø','o',60,28,width('o')-60,487,72)
bar('Đ','D',15,360,293,360);bar('đ','d',width('d')-240,607,width('d')-5,607)
bar('Ł','L',18,240,285,437);bar('ł','l',18,265,213,455,65)
bar('Ŧ','T',130,410,width('T')-130,410,75);bar('ŧ','t',55,292,330,292,68)
bar('Ħ','H',20,490,width('H')-20,490,72);bar('ħ','h',3,600,247,600,68)
# Additional Latin bases drawn from own letter structures.
poly('Æ',950,'15,0 267,720 908,720 908,616 572,616 572,409 856,409 856,306 572,306 572,104 908,104 908,0 468,0 468,210 181,210 115,0','215,313 468,313 468,616 314,616')
poly('æ',852,'42,515 398,515 451,463 505,515 708,515 810,413 810,220 453,220 453,150 500,103 810,103 810,52 757,0 505,0 451,53 398,0 145,0 42,103 42,205 145,308 350,308 350,412 42,412','145,150 192,103 350,103 350,205 192,205 145,159','453,317 707,317 707,366 662,412 500,412 453,365')
for c,a,b in [('Œ','O','E'),('œ','o','e')]:
 ga,gb=get(a),get(b); dx=width(a)-100
 add(c,unary_union([ga,shifted(gb,dx)]),width(a)+width(b)-100)
poly('Þ',660,'42,720 145,720 145,568 514,568 618,464 618,257 514,153 145,153 145,0 42,0','145,464 145,257 466,257 514,305 514,416 466,464')
poly('þ',560,'42,720 145,720 145,515 415,515 518,412 518,103 415,0 145,0 145,-195 42,-195','145,412 145,103 369,103 415,149 415,366 369,412')
add('Ð',get('Đ'),width('Đ'))
add('ð',unary_union([get('o'),stroke([(283,455),(505,690)],92),stroke([(305,643),(466,520)],65)]),width('o'))
poly('ß',561,'42,0 42,618 145,720 415,720 518,617 518,481 442,405 518,329 518,104 415,0 238,0 238,103 369,103 415,149 415,287 369,333 238,333 238,436 369,436 415,482 415,571 369,617 192,617 145,571 145,0')
add('ẞ',get('ß'),width('ß'))
add('Ŋ',unary_union([get('N'),stroke([(width('N')-94,55),(width('N')-94,-75),(width('N')-165,-142),(width('N')-254,-142)],103)]),width('N'))
add('ŋ',unary_union([get('n'),stroke([(width('n')-94,55),(width('n')-94,-75),(width('n')-165,-142),(width('n')-254,-142)],103)]),width('n'))
add('ĸ',get('k'),width('k'))
for c,b in [('Ĳ','I'),('ĳ','i')]:
 q=shifted(get('J' if c=='Ĳ' else 'j'),width(b)-20);add(c,unary_union([get(b),q]),width(b)+width('J' if c=='Ĳ' else 'j')-20)
# Common symbols & full printable ASCII.
poly('"',342,'42,720 145,720 145,500 75,500 42,540')
add('"',unary_union([get('"'),shifted(get('"'),174)]),361)
poly('*',521,'208,720 313,720 313,559 449,637 502,547 363,465 502,384 449,294 313,372 313,210 208,210 208,372 72,294 19,384 158,465 19,547 72,637 208,559')
poly('<',552,'510,570 510,450 160,281 510,112 510,-8 42,222 42,340')
add('>',scale(get('<'),xfact=-1,yfact=1,origin=(276,0)),552)
poly('^',558,'42,412 227,720 331,720 516,412 398,412 279,619 160,412')
poly('`',284,'42,720 148,720 244,615 158,615')
poly('~',619,'42,269 142,374 266,374 383,293 479,293 577,393 577,257 479,193 355,193 238,274 142,274 42,175')
poly('{',350,'308,720 308,617 240,617 196,573 196,431 144,360 196,289 196,149 240,103 308,103 308,0 192,0 93,103 93,282 42,317 42,403 93,437 93,617 192,720')
add('}',scale(get('{'),xfact=-1,yfact=1,origin=(175,0)),350)
# Dollar and other currencies belong to the same stem and cut language.
add('$',unary_union([get('S'),stroke([(width('S')*.5,-72),(width('S')*.5,792)],74)]),width('S'))
add('€',unary_union([get('C'),stroke([(22,300),(440,300)],72),stroke([(22,420),(440,420)],72)]),width('C'))
poly('£',626,'42,0 42,104 145,104 145,315 42,315 42,411 145,411 145,619 246,720 542,720 584,672 584,617 292,617 248,573 248,411 438,411 438,315 248,315 248,104 584,104 584,0')
add('¥',unary_union([get('Y'),stroke([(132,260),(width('Y')-132,260)],69),stroke([(132,146),(width('Y')-132,146)],69)]),width('Y'))
poly('₼',792,'42,0 42,413 144,515 345,515 345,720 449,720 449,515 648,515 750,413 750,0 646,0 646,367 601,412 449,412 449,0 345,0 345,412 191,412 146,367 146,0')
# Manat symbol uses upward central stroke and rounded/chamfered dome.
outer=shape('145,720 745,720 848,617 848,250 745,147 555,147 555,250 699,250 745,296 745,572 699,617 191,617 145,572 145,104 191,58 806,58 848,15 848,-45 145,-45 42,58 42,617')
inner=shape('287,456 390,559 642,559 642,250 555,147 390,147 287,250','390,411 435,456 539,456 539,250 435,250 390,295')
add('@',unary_union([outer,inner]),890)
# custom ampersand, single counter and diagonal crossing.
poly('&',690,'145,720 384,720 487,617 487,467 346,335 469,208 558,327 648,327 648,270 533,132 649,0 509,0 461,54 406,0 145,0 42,103 42,258 210,407 109,508 109,617','212,572 212,551 285,477 384,570 384,573 339,617 257,617','145,149 192,103 360,103 391,132 281,285 145,169')
left_chev=shape('41,337 191,507 261,507 261,471 149,337 261,204 261,166 191,166')
add('«',unary_union([left_chev,shifted(left_chev,186)]),489)
add('»',scale(get('«'),xfact=-1,yfact=1,origin=(244.5,0)),489)
# Typographic, math, and UI marks.
circ=shape('112,720 278,720 348,650 348,484 278,414 112,414 42,484 42,650','112,615 112,519 146,485 244,485 278,519 278,615 244,649 146,649')
add('°',circ,390)
poly('•',288,'88,430 200,430 248,382 248,270 200,222 88,222 40,270 40,382')
poly('·',194,'42,412 152,412 152,302 42,302')
add('÷',unary_union([get('-'),shifted(get('·'),48,188),shifted(get('·'),48,-188)]),width('-'))
add('±',unary_union([box(42,340,422,430),box(184,206,280,570),box(42,66,422,156)]),464)
add('≠',unary_union([get('='),stroke([(80,110),(width('=')-70,610)],68)]),width('='))
poly('→',815,'42,412 596,412 455,553 530,628 773,360 530,92 455,167 596,309 42,309')
add('←',scale(get('→'),xfact=-1,yfact=1,origin=(407,0)),815)
add('↑',__import__('shapely.affinity',fromlist=['rotate']).rotate(get('→'),90,origin=(407,360)),815)
add('↓',__import__('shapely.affinity',fromlist=['rotate']).rotate(get('→'),-90,origin=(407,360)),815)
poly('✓',684,'42,313 117,386 257,246 567,556 642,481 257,96')
poly('∞',880,'42,430 145,533 280,533 440,372 600,533 735,533 838,430 838,180 735,77 600,77 440,238 280,77 145,77 42,180','145,383 192,430 237,430 373,305 237,180 192,180 145,227','507,305 643,430 688,430 735,383 735,227 688,180 643,180')
add('–',box(42,325,490,416),532)
add('—',box(42,325,746,416),788)
add('−',box(42,325,490,416),532)
# accents drawn independently; placement at cap/x-height or below baseline.
MARKS={
 '\u0300':shape('0,116 85,116 177,0 97,0'),
 '\u0301':shape('0,0 80,0 177,116 92,116'),
 '\u0302':shape('0,0 106,116 190,116 296,0 202,0 148,67 94,0'),
 '\u0303':shape('0,22 58,94 131,94 201,47 252,47 303,110 303,21 252,0 185,0 115,47 69,47 0,0'),
 '\u0304':box(0,25,285,91),
 '\u0306':shape('0,111 77,111 109,77 184,77 217,111 294,111 224,0 70,0'),
 '\u0307':box(0,0,96,84),
 '\u0308':unary_union([box(0,0,90,78),box(180,0,270,78)]),
 '\u030a':shape('52,132 154,132 206,80 206,20 154,-32 52,-32 0,20 0,80','58,80 58,20 77,1 129,1 148,20 148,80 129,99 77,99'),
 '\u030b':unary_union([shape('0,0 72,0 161,116 83,116'),shape('190,0 262,0 351,116 273,116')]),
 '\u030c':shape('0,116 94,116 148,49 202,116 296,116 190,0 106,0'),
 '\u0327':shape('100,0 182,0 182,-57 240,-108 240,-167 184,-218 68,-218 68,-158 152,-158 172,-141 172,-127 100,-78'),
 '\u0328':shape('97,0 165,0 165,-67 96,-119 96,-150 124,-169 197,-169 197,-227 89,-227 28,-174 28,-103 97,-51'),
 '\u0326':shape('34,-30 121,-30 121,-113 63,-170 5,-170 34,-111'),
 '\u0323':box(0,-133,91,-49),
}
for mark,g in MARKS.items():
 # centered unspaced combining marks; anchors below.
 put(gn(mark),centered(g,0),0);cmap[ord(mark)]=gn(mark)
# Complete NFC Latin-1 + Extended-A, select essential Extended-B and Cyrillic with decompositions.
# Keep the separate dot on i/j out of precomposed accents.
def composed(c,b,marks):
 g=get(b);adv=width(b)
 if b in ('i','і') and any(ud.combining(m)==230 for m in marks):g=get('ı')
 if b in ('j','ј') and any(ud.combining(m)==230 for m in marks):g=get('ȷ')
 top=g.bounds[3] if not g.is_empty else 720
 for m in marks:
  z=MARKS[m]
  if not z.is_empty and z.bounds[2]-z.bounds[0]>adv-38:
   z=scale(z,xfact=(adv-38)/(z.bounds[2]-z.bounds[0]),yfact=1,origin=(0,0))
  if c in 'ĢģĶķĻļŅņŖŗ' and m=='\u0327' and c!='ģ':
   q=centered(MARKS['\u0326'],adv,g.bounds[1]-35);g=unary_union([g,q]);continue
  if c in 'Ľďľť' and m=='\u030c':
   # Czech and Slovak ascender caron: a deliberately cut, compact side glyph.
   z=shape('0,0 64,0 105,88 105,145 25,145 25,78')
   xpos={'Ľ':242,'ď':616,'ľ':252,'ť':289}[c]
   q=shifted(z,x=xpos,y=top-85 if c=='ť' else top-145)
   g=unary_union([g,q]);adv=max(adv,round(g.bounds[2]+35));continue
  if c=='ģ' and m=='\u0327':
   # Latvian lowercase g takes the inverted comma above its bowl.
   z=shape('0,0 86,0 86,70 142,125 83,125 0,68')
   g=unary_union([g,centered(z,adv,top+67)]);continue
  if ud.combining(m)==230:
   y=top+67-z.bounds[1]; q=centered(z,adv,y)
   top=q.bounds[3]
  else:
   q=centered(z,adv,g.bounds[1])
  g=unary_union([g,q])
 add(c,g,adv);base_pairs[c]=(b,marks)
for cp in list(range(0x00C0,0x0180))+[0x01CD,0x01CE,0x01CF,0x01D0,0x01D1,0x01D2,0x01D3,0x01D4,0x0218,0x0219,0x021A,0x021B,0x0400,0x0401,0x0403,0x0407,0x040C,0x040D,0x040E,0x0419,0x0439,0x0450,0x0451,0x0453,0x0457,0x045C,0x045D,0x045E,0x04D8,0x04D9]:
 c=chr(cp);ds=ud.normalize('NFD',c)
 if len(ds)>1 and ord(ds[0]) in cmap and all(m in MARKS for m in ds[1:]):composed(c,ds[0],ds[1:])
# Cyrillic non-Russian but useful in Ukrainian, Belarusian, Serbian and Kazakh.
for c,b in [('І','I'),('і','i'),('Ј','J'),('ј','j'),('Ѕ','S'),('ѕ','s'),('Ә','Ə'),('ә','ə')]:add(c,get(b),width(b))
for c,b in [('Ї','І'),('ї','і')]: composed(c,b,'\u0308')
# refit Russian Ё/Й to the shared accents and their lowercase counterparts
for c,b,m in [('Ё','Е','\u0308'),('ё','е','\u0308'),('Й','И','\u0306'),('й','и','\u0306')]:composed(c,b,m)
# remaining regional glyphs: original mirrors and reshaped shared letter components.
for c,b in [('Є','Э'),('є','э')]:
 g=get(b);add(c,scale(g,xfact=-1,yfact=1,origin=(width(b)/2,0)),width(b))
for c,b in [('Ґ','Г'),('ґ','г')]:
 g=get(b);x=g.bounds[2]-48;y=g.bounds[3];add(c,unary_union([g,box(x-45,y-60,x+48,y+95)]),width(b))
# ASCII spaces and blanks, and common Latin symbols built from own outlines.
for c,b in [(' ',' '),(' ',' '),(' ',' '),('‑','-')]:
 add(c,get(b),165 if c==' ' else A[cmap[ord('0')]] if c==' ' else width(b))
# proportional figures and open-zero option; main tabular figures retain original width
zero=get('O');zero=scale(zero,xfact=(width('0')-98)/(zero.bounds[2]-zero.bounds[0]),yfact=1,origin=(zero.bounds[0],0));zero=centered(zero,width('0'))
put('zero.open',zero,width('0'))
for c in '0123456789':
 g=get(c);w=round(g.bounds[2]-g.bounds[0]+92);put(gn(c)+'.prop',centered(g,w),w)
put('zero.open.prop',centered(zero,round(zero.bounds[2]-zero.bounds[0]+92)),round(zero.bounds[2]-zero.bounds[0]+92))
# ASCII fallback symbols needed for modern workflow.
for c in ['©','®','™','§','¶','µ','¬','¤','¢','ª','º','¹','²','³','¼','½','¾','¿','¡']:
 if ord(c) in cmap:continue
 if c in '©®':
  ring=scale(get('O'),xfact=1.25,yfact=1.02,origin=(0,0));adv=round(ring.bounds[2]+48)
  inner=scale(get('C' if c=='©' else 'R'),xfact=.50,yfact=.50,origin=(0,0))
  inner=centered(inner,adv,185)
  add(c,unary_union([ring,inner]),adv)
 elif c=='™':
  t=scale(get('T'),xfact=.54,yfact=.54,origin=(0,0));m=scale(get('M'),xfact=.54,yfact=.54,origin=(0,0));add(c,unary_union([shifted(t,0,330),shifted(m,345,330)]),790)
 elif c in '¹²³ªº':
  b={'¹':'1','²':'2','³':'3','ª':'a','º':'o'}[c];g=scale(get(b),xfact=.6,yfact=.6,origin=(0,0));add(c,shifted(g,y=720-g.bounds[3]),round(width(b)*.6))
 elif c in '¿¡':
  b='?' if c=='¿' else '!';g=get(b);add(c,scale(g,xfact=-1,yfact=-1,origin=(width(b)/2,255)),width(b))
 elif c=='µ':add(c,unary_union([get('u'),box(42,-190,145,108)]),width('u'))
 elif c=='¢':add(c,unary_union([get('c'),stroke([(width('c')/2,-67),(width('c')/2,580)],66)]),width('c'))
 elif c=='¤':add(c,unary_union([scale(get('o'),xfact=.67,yfact=.67,origin=(0,0)),stroke([(38,360),(95,304)],66),stroke([(325,360),(270,304)],66),stroke([(38,-8),(95,48)],66),stroke([(325,-8),(270,48)],66)]),390)
 elif c=='¬':poly(c,500,'42,415 458,415 458,195 356,195 356,313 42,313')
 elif c=='¶':poly(c,585,'145,720 543,720 543,0 439,0 439,617 356,617 356,0 252,0 252,310 145,310 42,413 42,617')
 elif c=='§':
  g=scale(get('S'),xfact=.87,yfact=.65,origin=(0,0));add(c,unary_union([shifted(g,0,252),shifted(g,0,-40)]),round(width('S')*.87))
 else:
  a,b={'¼':('1','4'),'½':('1','2'),'¾':('3','4')}[c]
  g=scale(get(a),xfact=.44,yfact=.56,origin=(0,0));h=scale(get(b),xfact=.44,yfact=.56,origin=(0,0))
  add(c,unary_union([shifted(g,4,320),stroke([(218,0),(448,720)],65),shifted(h,470,0)]),780)
# Last Latin-1 and Latin Extended-A characters, including Catalan and obsolete forms.
for c,b in [('Ŀ','L'),('ŀ','l')]:
 g=get(b);adv=width(b)+128;add(c,unary_union([g,shifted(get('·'),width(b)-10)]),adv)
add('ŉ',unary_union([get('’'),shifted(get('n'),165)]),width('n')+165)
poly('ſ',385,'42,0 42,616 145,720 343,720 343,617 194,617 145,569 145,50 95,0')
add('¦',unary_union([box(42,0,140,281),box(42,439,140,720)]),182)
for c,m in [('¨','\u0308'),('¯','\u0304'),('´','\u0301'),('¸','\u0327')]:
 g=MARKS[m];adv=round(g.bounds[2]-g.bounds[0]+82);add(c,centered(g,adv,720-g.bounds[3] if c!='¸' else 0),adv)
# Soft hyphen is a default-ignorable formatting character, not a visible glyph.
# Space widths, letter extents, and diacritic overhang policy.
for c in ['Ł','ł']:
 n=gn(c);g=G[n];q=shifted(g,x=18-min(g.bounds[0],18));G[n]=q;A[n]=max(A[n],round(q.bounds[2]+18))
for c in '+−×÷=≠<>±¬':
 if ord(c) in cmap:
  n=gn(c);G[n]=centered(G[n],width('0'));A[n]=width('0')
from georgian import add_georgian
add_georgian(add)
from cyrillic_extended import add_extended_cyrillic
add_extended_cyrillic(globals())
from vietnamese import add_vietnamese, add_vietnamese_alternates, vietnamese_ccmp
add_vietnamese(globals())
# True small caps are smaller uppercase outlines with optically restored strokes.
SC={}
for cp,n in list(cmap.items()):
 c=chr(cp);u=c.upper()
 if not c.isalpha() or len(u)!=1 or ord(u) not in cmap or 'GEORGIAN' in ud.name(c,''):continue
 un=cmap[ord(u)]
 if un not in SC:
  g=G[un];adv=A[un]
  if g.is_empty:continue
  q=scale(g,xfact=.76,yfact=.72,origin=(0,0)).buffer(9,join_style=2,mitre_limit=2)
  q=shifted(q,x=32-q.bounds[0]);name=un+'.sc'
  put(name,q,round(q.bounds[2]+32));SC[un]=name
# The small-cap U ring is optically redrawn: the regular ring retains
# sufficient counter clearance rather than being reduced along with the cap.
u_sc=G['uni0055.sc'];ring=MARKS['\u030a'];ring=centered(ring,A['uni0055.sc'],u_sc.bounds[3]+79-ring.bounds[1])
G['uni016E.sc']=unary_union([u_sc,ring]);A['uni016E.sc']=A['uni0055.sc']
# Discretionary programming/UI ligatures, disabled unless selected.
add('↔',unary_union([get('→'),scale(get('→'),xfact=-1,yfact=1,origin=(407,0))]),815)
for c,b in [('≤','<'),('≥','>')]:
 q=scale(get(b),xfact=1,yfact=.75,origin=(0,0));add(c,unary_union([shifted(q,y=135),box(42,0,510,83)]),552)
 add(c,centered(get(c),width('0')),width('0'))
# A more text-oriented double-storey a, available as a selective alternate.
a_alt=shape('95,515 415,515 518,412 518,0 145,0 42,103 42,200 145,303 415,303 415,366 369,412 42,412 42,462','145,149 192,103 415,103 415,200 192,200 145,154')
A_ALT={'uni0061':'uni0061.alt'}
put('uni0061.alt',a_alt,560)
for c,(b,marks) in base_pairs.items():
 if b!='a':continue
 g=a_alt;adv=560
 for m in marks:
  z=MARKS[m];pos=g.bounds[3]+42-z.bounds[1] if ud.combining(m)==230 else g.bounds[1]
  g=unary_union([g,centered(z,adv,pos)])
 name=gn(c)+'.alt';put(name,g,adv);A_ALT[gn(c)]=name
add_vietnamese_alternates(globals())
from currencies import add_currencies
CURRENCY_NEW={gn(c) for c in add_currencies(globals())}
from technical_symbols import add_technical_symbols, TECH_TABULAR
TECH_NEW={gn(chr(cp)) for cp in add_technical_symbols(globals())}
from numerics import add_numerics, numeric_features, NUMERIC_NAMES, numeric_weight_geometry
add_numerics(globals())
# Remaining combining marks and punctuation not designed intentionally stay absent.
# small-cap alternates for all lowercase stems, retaining original all-caps mode.
# consistent outline policy: no copying of an external typeface; all shapes built above.
def make_features():
 lines=['languagesystem DFLT dflt;','languagesystem latn dflt;','languagesystem latn AZE;','languagesystem latn TRK;','languagesystem cyrl dflt;','languagesystem geor dflt;']
 pairs=[]
 # Optical kerning guided by actual opposing shapes. Account for the lowest
 # diagonal/bar overlap, using a conservative positive ink gap at each scanline.
 items=[n for cp,n in cmap.items() if (chr(cp).isalpha() or chr(cp) in '.,:;!?\'"-') and len(chr(cp).encode())<4 and not G[n].is_empty]
 # First generate manual pair taxonomy across base Latin/Russian + lowercase,
 # then extend to composed accented forms by class membership.
 groups={
  'A':'AÀÁÂÃÄÅĀĂĄǍА','V':'VВ'[:1],'W':'WŴ','Y':'YÝŸŶУ','T':'TŢŤŦТ','L':'LĹĻĽŁ','F':'F','P':'PР','R':'RŔŖŘ','K':'KĶК','O':'OÒÓÔÕÖØŌŐŎОӨ','C':'CÇĆĈĊČС','S':'SŚŜŞŠ','D':'DÐĎĐ','a':'aàáâãäåāăąǎа','o':'oòóôõöøōőŏо','e':'eèéêëēĕėęěе','u':'uùúûüūŭůűų','v':'v','w':'wŵ','y':'yýÿŷу','r':'rŕŗř','t':'tţťŧ','f':'f','p':'pр','c':'cçćĉċčс','s':'sśŝşš','dot':'. ,' .replace(' ','')}
 # derive groups of glyphs, no repeated glyph in same class.
 for k,v in groups.items():
  names=list(dict.fromkeys(cmap[ord(c)] for c in v if ord(c) in cmap))
  if k=='a':names+=list(A_ALT.values())
  lines.append('@k_'+k+' = ['+' '.join(names)+'];')
  scnames=list(dict.fromkeys(SC[n] for n in names if n in SC))
  if scnames:lines.append('@k_sc'+k+' = ['+' '.join(scnames)+'];')
 kern={
 ('A','V'):-84,('V','A'):-84,('A','W'):-55,('W','A'):-55,('A','Y'):-85,('Y','A'):-85,('A','T'):-68,('T','A'):-68,
 ('L','T'):-64,('L','V'):-77,('L','Y'):-86,('L','W'):-47,('F','A'):-47,('P','A'):-58,('R','V'):-35,('R','Y'):-38,
 ('T','a'):-75,('T','o'):-75,('T','e'):-75,('T','u'):-48,('T','y'):-36,('V','a'):-57,('V','o'):-55,('V','e'):-55,
 ('W','a'):-40,('W','o'):-37,('W','e'):-37,('Y','a'):-78,('Y','o'):-78,('Y','e'):-78,('Y','u'):-56,
 ('F','o'):-31,('F','a'):-40,('P','o'):-23,('K','O'):-28,('K','o'):-32,
 ('O','A'):-20,('A','O'):-20,('O','V'):-25,('V','O'):-25,('O','Y'):-30,('Y','O'):-30,
 ('T','dot'):-60,('V','dot'):-60,('Y','dot'):-66,('F','dot'):-72,('P','dot'):-65,('W','dot'):-40,
 ('v','a'):-23,('v','o'):-22,('w','a'):-20,('y','a'):-30,('y','o'):-25,('r','dot'):-55,('f','dot'):-25,('f','o'):-18,('f','a'):-18,
 ('a','v'):-18,('o','v'):-20,('o','y'):-23,('e','y'):-20}
 lines.append('feature kern {')
 for (a,b),v in kern.items():
  lines.append(f'pos @k_{a} @k_{b} {v};')
  if a.isupper() and b.isupper() and a in ['A','V','W','Y','T','L','F','P','R','K','O','C','S','D'] and b in ['A','V','W','Y','T','L','F','P','R','K','O','C','S','D']:
   lines.append(f'pos @k_sc{a} @k_sc{b} {round(v*.62)};')
   lines.append(f'pos @k_{a} @k_sc{b} {round(v*.48)};')
 lines.append('} kern;')
 # localized lower/uppercase aliases and selectable legacy all-cap presentation
 lower=[]
 for cp,n in sorted(cmap.items()):
  ch=chr(cp);upper=ch.upper()
  if ch.islower() and len(upper)==1 and ord(upper) in cmap and n!=cmap[ord(upper)]:
   lower.append((n,cmap[ord(upper)]))
 lines+=['lookup TurkicDottedI {','sub uni0069 by uni0130;','} TurkicDottedI;','lookup LegacyCaps {']+[f'sub {n} by {u};' for n,u in lower]+['} LegacyCaps;']
 lines+=['feature ss01 {','featureNames { name "Legacy Capitals"; };','script DFLT; language dflt; lookup LegacyCaps;','script latn; language dflt; lookup LegacyCaps;','language AZE exclude_dflt; lookup TurkicDottedI; lookup LegacyCaps;','language TRK exclude_dflt; lookup TurkicDottedI; lookup LegacyCaps;','script cyrl; language dflt; lookup LegacyCaps;','script geor; language dflt; lookup LegacyCaps;','} ss01;']
 lines+=['feature case {','script geor;']+[f'sub uni{0x10D0+i:04X} by uni{0x1C90+i:04X};' for i in range(33)]+['} case;']
 lines+=['feature ss02 {','featureNames { name "Open Zero"; };','sub uni0030 by zero.open;','sub uni0030.prop by zero.open.prop;','} ss02;']
 lines+=['feature ss03 {','featureNames { name "Double Storey A"; };']+[f'sub {n} by {a};' for n,a in A_ALT.items()]+['} ss03;']
 lines+=['feature pnum {']+[f'sub {gn(c)} by {gn(c)}.prop;' for c in '0123456789']+['sub zero.open by zero.open.prop;','} pnum;','feature tnum {']+[f'sub {gn(c)}.prop by {gn(c)};' for c in '0123456789']+['sub zero.open.prop by zero.open;','} tnum;']
 lines+=['lookup TurkicSmallCapI {','sub uni0069 by uni0130.sc;','} TurkicSmallCapI;','lookup DefaultSmallCaps {']+[f'sub {n} by {SC[cmap[ord(chr(cp).upper())]]};' for cp,n in sorted(cmap.items()) if chr(cp).islower() and len(chr(cp).upper())==1 and ord(chr(cp).upper()) in cmap and cmap[ord(chr(cp).upper())] in SC]+['} DefaultSmallCaps;','feature smcp {','script DFLT; language dflt; lookup DefaultSmallCaps;','script latn; language dflt; lookup DefaultSmallCaps;','language AZE exclude_dflt; lookup TurkicSmallCapI; lookup DefaultSmallCaps;','language TRK exclude_dflt; lookup TurkicSmallCapI; lookup DefaultSmallCaps;','script cyrl; language dflt; lookup DefaultSmallCaps;','} smcp;']
 lines+=['feature c2sc {']+[f'sub {n} by {SC[n]};' for cp,n in sorted(cmap.items()) if chr(cp).isupper() and n in SC]+['} c2sc;']
 lines+=['feature dlig {','sub uni003C uni002D uni003E by uni2194;','sub uni002D uni003E by uni2192;','sub uni003C uni002D by uni2190;','sub uni0021 uni003D by uni2260;','sub uni003C uni003D by uni2264;','sub uni003E uni003D by uni2265;','} dlig;']
 # Basic NFC substitution to make decomposed accent sequences identical to composed letters.
 lines+=['feature ccmp {']+vietnamese_ccmp(globals())+[f'sub {gn(b)} '+' '.join(gn(m) for m in marks)+f' by {gn(c)};' for c,(b,marks) in sorted(base_pairs.items(),key=lambda v:-len(v[1][1])) if len(marks)>=1 and all(gn(q) in G for q in [b,c,*marks])]+['} ccmp;']
 # Support non-precomposed combining marks as well as ccmp sequences.
 for m,g in MARKS.items():
  if ud.combining(m)==230:
   lines.append(f'markClass {gn(m)} <anchor 0 {round(g.bounds[1])}> @TOP;')
  else:lines.append(f'markClass {gn(m)} <anchor 0 0> @BOTTOM;')
 lines.append('feature mark {')
 for cp,n in cmap.items():
  if chr(cp).isalpha() and not G[n].is_empty and A[n]>0:
   x=round(A[n]/2);_,low,_,high=G[n].bounds
   lines.append(f'pos base {n} <anchor {x} {round(high+67)}> mark @TOP <anchor {x} {round(low)}> mark @BOTTOM;')
 lines.append('} mark;')
 return '\n'.join(lines)
FEA=make_features()+"\n"+numeric_features()
def iter_polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 if hasattr(g,'geoms'):return [p for a in g.geoms for p in iter_polys(a)]
 return []
def glyph(g):
 p=TTGlyphPen(None)
 for geom in iter_polys(g):
  geom=orient(geom,sign=-1.0)
  for ring in [geom.exterior,*geom.interiors]:
   pts=[]
   for x,y in list(ring.coords)[:-1]:
    xy=(round(x),round(y))
    if not pts or xy!=pts[-1]:pts.append(xy)
   if len(pts)>2 and len(set(pts))>2:
    p.moveTo(pts[0]);[p.lineTo(q) for q in pts[1:]];p.closePath()
 return p.glyph()
def weight_geometry(g,adv,delta,n):
 if delta==0 or g.is_empty:return g,adv
 if n in NUMERIC_NAMES:return numeric_weight_geometry(g,adv,delta,n,weight_geometry)
 if n in ('uni00A7','uni0111','uni0127') and delta>17:delta=17
 # Preserve all meaningful holes in small symbols and eliminate overlap at heavier weights.
 hole_count=lambda z:sum(len(p.interiors) for p in iter_polys(z))
 q=g.buffer(delta,join_style=2,mitre_limit=2)
 while (hole_count(q)!=hole_count(g) or len(iter_polys(q))!=len(iter_polys(g))) and delta>0:
  delta-=2;q=g.buffer(delta,join_style=2,mitre_limit=2)
 while (q.is_empty or len(iter_polys(q))!=len(iter_polys(g))) and delta<0:
  delta+=1;q=g.buffer(delta,join_style=2,mitre_limit=2)
 if q.is_empty:raise ValueError(n)
 # Match baseline and top/bottom of the designed letter: weight is not vertical stretch.
 x0,y0,x1,y1=g.bounds
 xx0,yy0,xx1,yy1=q.bounds
 if y1-y0>0 and yy1-yy0>0:
  q=scale(q,yfact=(y1-y0)/(yy1-yy0),origin=(0,yy0));q=shifted(q,y=y0-q.bounds[1])
 # Keep sidebearings at least 18 and retain tabular widths. Proportional text
 # expands from its original advance to avoid touching at heavier weights.
 if adv==0:return q,adv
 tabular=(n in ({gn(c) for c in '0123456789+−×÷=≠<>±¬≤≥'}|{gn(c) for c in TECH_TABULAR}|{'zero.open'}))
 if tabular:
  if q.bounds[2]-q.bounds[0]>adv-32:q=scale(q,xfact=(adv-32)/(q.bounds[2]-q.bounds[0]),origin=(0,0))
  q=centered(q,adv)
 else:
  actual=max(adv,round(q.bounds[2]+18-min(0,q.bounds[0]-18)))
  if q.bounds[0]<18:q=shifted(q,x=18-q.bounds[0])
  adv=max(actual,round(q.bounds[2]+18))
 return q,adv
def build(style,weight,delta,kind='ttf'):
 old=ROOT/'input/RivenDisplayPreview-Regular.ttf'
 order=TTFont(old).getGlyphOrder() if old.exists() else ['.notdef']
 order=order+[n for n in G if n not in order]
 fb=FontBuilder(1000,isTTF=(kind=='ttf'));fb.setupGlyphOrder(order);fb.setupCharacterMap(cmap)
 notdef=shape('42,720 548,720 548,0 42,0','146,615 444,615 444,105 146,105');geoms={'.notdef':notdef};glyphs={'.notdef':glyph(notdef)};metrics={'.notdef':(590,42)}
 for n,g in G.items():
  q,adv=weight_geometry(g,A[n],delta,n)
  q=set_precision(q,1,mode='valid_output') if not q.is_empty else q
  geoms[n]=q;glyphs[n]=glyph(q);metrics[n]=(round(adv),round(q.bounds[0]) if not q.is_empty else 0)
 if kind=='ttf':fb.setupGlyf(glyphs)
 else:
  from fontTools.pens.t2CharStringPen import T2CharStringPen
  charstrings={}
  for n,g in geoms.items():
   pen=T2CharStringPen(metrics[n][0],None)
   for geom in iter_polys(g):
    geom=orient(geom,sign=-1.0)
    for ring in [geom.exterior,*geom.interiors]:
     pts=[(round(x),round(y)) for x,y in list(ring.coords)[:-1]]
     if len(set(pts))>2:
      pen.moveTo(pts[0])
      for xy in pts[1:]:pen.lineTo(xy)
      pen.closePath()
   charstrings[n]=pen.getCharString()
  fb.setupCFF(f'RivenDisplayPreview-{style}',{'FullName':f'Riven Display Preview {style}','FamilyName':'Riven Display Preview','Weight':style,'version':'0.200'},charstrings,{})
 fb.setupHorizontalMetrics(metrics);fb.setupHorizontalHeader(ascent=1035,descent=-250)
 family='Riven Display Preview'; # Install alongside existing game asset without conflict.
 full=f'{family} {style}'
 fb.setupNameTable({'familyName':family if style in ['Regular','Bold'] else family+' '+style,'styleName':style if style in ['Regular','Bold'] else 'Regular','typographicFamily':family,'typographicSubfamily':style,'uniqueFontIdentifier':f'FAINI:{family}:{style}:0.2','fullName':full,'psName':f'RivenDisplayPreview-{style}','version':'Version 0.200','copyright':'Copyright 2026 FAINI Tech by Kamil Kerimov. Private development preview.','description':'Original chamfered display lettering from Blaster: Riven Orbit. Private preview.','designer':'Kamil Kerimov / FAINI Tech','manufacturer':'FAINI Tech','vendorURL':'https://kamilkerimov.com/'})
 fb.setupOS2(version=4,sTypoAscender=1035,sTypoDescender=-250,sTypoLineGap=0,usWinAscent=1080,usWinDescent=250,sCapHeight=720,sxHeight=515,usWeightClass=weight,fsSelection=(32 if style=='Bold' else 64)|128,achVendID='FANI')
 fb.font['head'].macStyle=1 if style=='Bold' else 0
 fb.font['head'].fontRevision=0.2
 fb.setupPost(keepGlyphNames=True);fb.font.recalcTimestamp=False;fb.font['head'].created=fb.font['head'].modified=3880656000
 addOpenTypeFeaturesFromString(fb.font,FEA)
 from layout_polish import polish
 polish(fb.font)
 fb.font['name'].names=[n for n in fb.font['name'].names if n.platformID!=1]
 if kind=='ttf':
  from fontTools.ttLib import newTable
  from fontTools.ttLib.tables.ttProgram import Program
  prep=newTable('prep');prep.program=Program();prep.program.fromBytecode(bytes.fromhex('B8 01 FF 85 B0 04 8D'));fb.font['prep']=prep
 fb.font['OS/2'].recalcUnicodeRanges(fb.font);fb.font['OS/2'].recalcCodePageRanges(fb.font)
 stem=OUT/f'RivenDisplayPreview-{style}'
 fb.save(str(stem)+('.ttf' if kind=='ttf' else '.otf'))
 if kind=='ttf':fb.font.flavor='woff2';fb.save(str(stem)+'.woff2')
 return fb.font
if __name__=='__main__':
 for style,w,d in [('Light',300,-13),('Regular',400,0),('Medium',500,8),('SemiBold',600,17),('Bold',700,28)]:
  f=build(style,w,d);build(style,w,d,'otf');print(style,len(f.getBestCmap()),len(f.getGlyphOrder()))
 (ROOT/'source/features.fea').write_text(FEA)
 print('built',len(cmap),'mapped unicode codepoints')
