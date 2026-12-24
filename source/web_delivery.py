"""Optional web files: fixed Regular (full coverage) or a custom fixed-copy webfont.

python source/web_delivery.py dist/static/FainiOrbit-Regular.ttf dist/web/FainiOrbit-Regular-full.woff2
python source/web_delivery.py dist/FainiOrbit-VF.ttf out/title-vf.woff2 --text-file text/scene.txt
Without --text-file, coverage & axes are unchanged. With it the input must be the
entire set of known UI strings; never use this option for arbitrary user input.
"""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
import json
import unicodedata
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData
from fontTools import subset

def emit(src,dst,copy=None):
    f=TTFont(src,recalcTimestamp=False); cmap=f.getBestCmap()
    if copy is not None:
        raw=Path(copy).read_text(encoding='utf-8-sig'); chars=set(raw)-set('\t\n\r')
        if not chars: raise ValueError('There are no display characters in the text file.')
        missing={c for c in chars if ord(c) not in cmap}
        if missing: raise ValueError('Unsupported source characters: '+', '.join('U+%04X'%ord(c) for c in sorted(missing)))
        # Preserve features including language-specific locl shaping and alternates.
        points={ord(c) for ch in chars for form in ('NFC','NFD') for c in unicodedata.normalize(form,ch) if ord(c) in cmap}
        # Whole-string NFC may also compose sequences not in the above.
        points|={ord(c) for form in ('NFC','NFD') for c in unicodedata.normalize(form,raw) if ord(c) in cmap}
        opt=subset.Options(); opt.layout_features=['*'];opt.name_IDs=['*'];opt.name_legacy=False;opt.notdef_outline=True
        s=subset.Subsetter(options=opt);s.populate(unicodes=points);s.subset(f)
    expected=set(f.getBestCmap()); expected_axes=[(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in f['fvar'].axes] if 'fvar' in f else []
    choices=[]
    for transform in (('glyf','loca'),('glyf','loca','hmtx')):
        f.flavor='woff2';f.flavorData=WOFF2FlavorData(transformedTables=set(transform))
        buf=BytesIO(); f.save(buf);choices.append((len(buf.getvalue()),transform,buf.getvalue()))
    length,transform,data=min(choices,key=lambda c:c[0])
    loaded=TTFont(BytesIO(data))
    got_axes=[(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in loaded['fvar'].axes] if 'fvar' in loaded else []
    assert expected==set(loaded.getBestCmap()) and got_axes==expected_axes
    dst=Path(dst);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
    return dict(path=dst.name,characters=len(expected),axes=got_axes,bytes=length,woff2_transforms=list(transform))
if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('font');ap.add_argument('output');ap.add_argument('--text-file')
    opt=ap.parse_args();print(json.dumps(emit(opt.font,opt.output,opt.text_file),ensure_ascii=False,indent=2))
