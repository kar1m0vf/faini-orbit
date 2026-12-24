"""Fast equivalent build from independently approved optically corrected masters."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import build
from family_metadata import set_style,set_stat,set_identity_avar,STYLES
from build_family import designspace
root=Path(__file__).resolve().parents[1]
for italic in [False,True]:
 sty='italic' if italic else 'upright'
 directory=root/'masters'/sty
 for style,w in [('Light',300),('Regular',400),('Bold',700)]:
  for width in [85,100,115]:
   name=f'RivenDisplayLab-{style}-{width}.ttf'
   candidate=root/'optical_review'/'patched'/sty/name
   f=TTFont(candidate if candidate.exists() else directory/name,recalcTimestamp=False)
   set_style(f,style,italic);f.save(directory/name)
 ds=designspace(directory,italic)
 path=root/'source'/('FainiOrbit-Italic.designspace' if italic else 'FainiOrbit-Upright.designspace');ds.write(path)
 f,_,_=build(ds);set_style(f,'Regular',italic,True);set_stat(f,italic);set_identity_avar(f)
 out=root/'unoptimized'/('FainiOrbit-Italic-VF.ttf' if italic else 'FainiOrbit-VF.ttf')
 f.save(out);print(out, f['head'].fontRevision, len(f.getGlyphOrder()),flush=True)
