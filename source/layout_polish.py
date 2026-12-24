"""GDEF classification and functional small-cap variant for modifier apostrophe.
Only genuine Unicode combining marks and the encoded punctuation-specific
small-cap adjustment; actual Vietnamese O/U + horn composition stays in ccmp.
"""
from fontTools.ttLib import TTFont
from pathlib import Path
import sys
def polish(font):
    # U+031B has nonspacing-mark semantics. Valid Vietnamese base+horn
    # sequences are composed by ccmp, so no generic bottom-mark attachment.
    if 'uni031B' in font.getGlyphOrder():
        font['GDEF'].table.GlyphClassDef.classDefs['uni031B']=3
    if 'uni02BC.sc' not in font.getGlyphOrder():return
    t=font['GSUB'].table
    for r in t.FeatureList.FeatureRecord:
        if r.FeatureTag not in ('smcp','c2sc'):continue
        for idx in r.Feature.LookupListIndex:
            lookup=t.LookupList.Lookup[idx]
            for sub in lookup.SubTable:
                s=getattr(sub,'ExtSubTable',sub)
                if hasattr(s,'mapping') and ('uni0061' in s.mapping or 'uni0041' in s.mapping):
                    s.mapping['uni02BC']='uni02BC.sc'
def main():
    for arg in sys.argv[1:]:
        p=Path(arg);f=TTFont(p,recalcTimestamp=False);polish(f)
        tmp=p.with_suffix(p.suffix+'.tmp');f.save(tmp);tmp.replace(p)
if __name__=='__main__':main()
