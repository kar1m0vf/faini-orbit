"""Faini Orbit 1.0 legal and release metadata, applied without outline edits."""
from pathlib import Path
import argparse
from fontTools.ttLib import TTFont
COPYRIGHT='Copyright 2026 Kamil Kerimov (FAINI Tech).'
LICENSE_DESCRIPTION='This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
LICENSE_URL='https://openfontlicense.org'
DESCRIPTION='Angular variable display and interface type family developed from the original Blaster: Riven Orbit lettering.'
def apply_license(font):
    table=font['name']
    values={0:COPYRIGHT,8:'FAINI Tech',9:'Kamil Kerimov / FAINI Tech',10:DESCRIPTION,11:'https://kamilkerimov.com/',13:LICENSE_DESCRIPTION,14:LICENSE_URL}
    table.names=[r for r in table.names if r.nameID not in values or (r.platformID,r.platEncID,r.langID)==(3,1,0x409)]
    for i,s in values.items():table.setName(s,i,3,1,0x409)
    font['OS/2'].fsType=0 # Installable embedding, consistent with OFL.
def tag_release(font,variant):
    apply_license(font)
    font['head'].fontRevision=1.0
    table=font['name']
    sub=table.getDebugName(17) or table.getDebugName(2)
    vals={3:f'FAINI:Faini Orbit:{sub}:{variant}:1.0',5:'Version 1.000'}
    table.names=[r for r in table.names if r.nameID not in vals or (r.platformID,r.platEncID,r.langID)==(3,1,0x409)]
    for i,s in vals.items():table.setName(s,i,3,1,0x409)
def variant_name(path):
    n=path.name
    for label in ('Latin','Cyrillic','Georgian'):
        if '-'+label+'-' in n:return 'web-'+label.lower()
    if '-Weight-' in n:return 'weight'
    if n.endswith('-VF.ttf') or n.endswith('-VF.woff2'):return 'full'
    return 'static'
def update(path,release=True):
    f=TTFont(path,lazy=True,recalcBBoxes=False,recalcTimestamp=False)
    if release:tag_release(f,variant_name(path))
    else:apply_license(f)
    f.save(path)
    f.close()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('directory',type=Path);ap.add_argument('--source-fonts',action='store_true');a=ap.parse_args()
    for p in sorted(a.directory.rglob('*')):
        if p.suffix.lower() in ('.ttf','.woff2'):update(p,not a.source_fonts)
if __name__=='__main__':main()
