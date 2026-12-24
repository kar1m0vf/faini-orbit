"""Style linking for a family with two separate wght/wdth variable files."""
from fontTools.otlLib.builder import buildStatTable
from release_metadata import apply_license
from fontTools.ttLib import newTable
import math
FAMILY='Faini Orbit'
STYLES=[('Light',300),('Regular',400),('Medium',500),('SemiBold',600),('Bold',700)]
ANGLE=12
SHEAR=math.tan(math.radians(ANGLE))
PIVOT=250
def style_parts(style,italic):
    if italic:return 'Italic' if style=='Regular' else style+' Italic'
    return style
def set_style(font,style='Regular',italic=False,variable=False):
    weight=dict(STYLES)[style]
    sub=style_parts(style,italic)
    legacy_family=FAMILY if style in ('Regular','Bold') else FAMILY+' '+style
    legacy_style=sub if style in ('Regular','Bold') else ('Italic' if italic else 'Regular')
    n={1:legacy_family,2:legacy_style,3:f'FAINI:{FAMILY}:{sub}:1.0',4:FAMILY+' '+sub,5:'Version 1.000',
       6:'FainiOrbit-'+sub.replace(' ',''),16:FAMILY,17:sub}
    if variable:
        n[4]=FAMILY+' Italic' if italic else FAMILY
        n[25]='FainiOrbitItalic' if italic else 'FainiOrbit'
    for i,s in n.items():font['name'].setName(s,i,3,1,0x409)
    font['name'].names=[n for n in font['name'].names if n.platformID!=1]
    font['OS/2'].usWeightClass=weight
    fs=font['OS/2'].fsSelection & ~(1|32|64|512)
    if italic:fs|=1
    if style=='Bold':fs|=32
    elif not italic:fs|=64
    font['OS/2'].fsSelection=fs|128
    font['head'].macStyle=(font['head'].macStyle&~3)|(1 if style=='Bold' else 0)|(2 if italic else 0)
    font['head'].fontRevision=1.0; font['post'].italicAngle=-ANGLE if italic else 0
    font['hhea'].caretSlopeRise=1000 if italic else 1
    font['hhea'].caretSlopeRun=round(1000*SHEAR) if italic else 0
    font['hhea'].caretOffset=0
    apply_license(font)
    font.recalcTimestamp=False

def set_stat(font,italic=False):
    values=[{'value':v,'name':n,'flags':2 if v==400 else 0,**({'linkedValue':700} if v==400 else {})} for n,v in STYLES]
    slope={'value':1,'name':'Italic'} if italic else {'value':0,'name':'Roman','flags':2,'linkedValue':1}
    buildStatTable(font,[{'tag':'wght','name':'Weight','ordering':0,'values':values},
      {'tag':'wdth','name':'Width','ordering':1,'values':[{'value':85,'name':'Condensed'},{'value':100,'name':'Normal','flags':2},{'value':115,'name':'Expanded'}]},
      {'tag':'ital','name':'Italic','ordering':2,'values':[slope]}],elidedFallbackName='Italic' if italic else 'Regular')
    font['name'].names=[n for n in font['name'].names if n.platformID!=1]

def set_identity_avar(font):
    avar=newTable('avar');avar.segments={a.axisTag:{-1.0:-1.0,0.0:0.0,1.0:1.0} for a in font['fvar'].axes};font['avar']=avar
