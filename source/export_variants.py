"""Static normal-width fallbacks and optional script-specific web subsets."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
import unicodedata as ud,json
ROOT=Path(__file__).resolve().parents[1];path=ROOT/'dist/FainiOrbit-VF.ttf'
target=ROOT/'dist/static';target.mkdir(exist_ok=True)
for n,w in [('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]:
 f=instantiateVariableFont(TTFont(path),{'wght':w,'wdth':100},inplace=True,updateFontNames=True)
 assert 'fvar' not in f
 f.recalcTimestamp=False;f.save(target/f'FainiOrbit-{n}.ttf')
 print('static',n,f['name'].getDebugName(1),f['name'].getDebugName(2))
# Full mixed-script version is safest. These alternatives are standalone
# subsets for pages with homogeneous language; punctuation is shared.
folder=ROOT/'dist/web';folder.mkdir(exist_ok=True)
full=TTFont(path);cmap=full.getBestCmap()
cyr=[cp for cp in cmap if 'CYRILLIC' in ud.name(chr(cp),'')]
latin=[cp for cp in cmap if 'LATIN' in ud.name(chr(cp),'')]
geor=[cp for cp in cmap if 'GEORGIAN' in ud.name(chr(cp),'')]
common=[cp for cp in cmap if cp not in cyr and cp not in latin and cp not in geor]
stats={}
for n,points in [('Latin',set(latin+common)),('Cyrillic',set(cyr+common)),('Georgian',set(geor+common))]:
 f=TTFont(path);options=subset.Options();options.layout_features=['*'];options.name_IDs=['*'];options.name_legacy=False;options.notdef_outline=True
 ss=subset.Subsetter(options=options);ss.populate(unicodes=points);ss.subset(f)
 f.flavor='woff2';f.recalcTimestamp=False
 dst=folder/f'FainiOrbit-{n}-VF.woff2';f.save(dst)
 assert 'fvar' in TTFont(dst)
 stats[n]={'characters':len(f.getBestCmap()),'bytes':dst.stat().st_size}
 print(n,stats[n])
(ROOT/'qa/web-subsets.json').write_text(json.dumps(stats,indent=2))
