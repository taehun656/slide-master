"""Resolve semantic paint tokens in both the SVG/Office pipeline and Tk preview."""
from pathlib import Path
from lxml import etree as ET
import colorsys,io,zipfile,re

A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
C='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
# Reserved intermediate sRGB paints; a design's actual RGB values never serve as keys.
SERIES=['#004165','#E08E34','#299D8F','#9667B0','#6985A3','#D76966']
def rgb(c):return tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
def hexcolor(v):return '#'+''.join(f'{round(255*x):02X}' for x in v)
def mix(c,m,o):
    h,l,s=colorsys.rgb_to_hls(*rgb(c))
    return hexcolor(colorsys.hls_to_rgb(h,min(1,l*m/100000+o/100000),s))
def colors(style):
    primary=style[1].upper()
    h,l,s=colorsys.rgb_to_hls(*rgb(primary))
    if s<.18:h={'executive':.54,'ink':.62,'minimal':.58}.get(style[2],.57)
    # Catalog publishes only a primary color. Derive separated companion hues.
    companions=[(.49,.52,.73),(-.14,.38,.63),(.21,.50,.47),(-.30,.44,.61),(.36,.50,.60)]
    accents=[primary]+[hexcolor(colorsys.hls_to_rgb((h+a)%1,b,c)) for a,b,c in companions]
    return dict(dk1='#101B25',lt1='#FFFFFF',dk2='#18354A',lt2='#EFF4F8',
                hlink=accents[0],folHlink=accents[3],**{'accent'+str(i+1):v for i,v in enumerate(accents)})
def series_for(names):
    # Use semantic ordering only when it remains one-to-one.
    def slot(name):
        if re.search('실적|당년|당기|현재|actual',name,re.I):return 0
        if re.search('목표|계획|예산|plan|budget|target',name,re.I):return 1
        if re.search('전년|전기|이전|prior',name,re.I):return 2
    slots=[slot(n) for n in names]
    used=[s for s in slots if s is not None]
    if len(names)<2 or len(used)!=len(set(used)):return SERIES
    free=iter([i for i in range(6) if i not in used])
    return [SERIES[next(free) if i is None else i] for i in slots]
def heat(q,top):
    if q is None:return '#E0E6EA',False
    if not q:return '#F1F5F9',False
    n=max(1,min(100,round(100*abs(q)/top)))
    return ('#FA01' if q>0 else '#FA02')+f'{n:02X}',n>=60
def role(c,kind='shape'):
    c=c.upper()
    if c=='#F00101':return 'accent1',52000,48000
    if c=='#F00102':return 'accent2',46000,0
    if c in SERIES:
        idx=SERIES.index(c)+1
        if kind in ('text','panel'):return 'accent'+str(idx),36000,0
        return 'accent'+str(idx),[80,72,82,77,88,68][idx-1]*1000,0
    if c.startswith(('#FA01','#FA02')):
        n=int(c[-2:],16)
        slot='accent'+str(int(c[3:5],16))
        if n>=60:return slot,24000,(100-n)*315
        amt=10000+n*390
        return slot,amt,100000-amt
    if c in ('#FFFFFF','WHITE'):return 'lt1',100000,0
    if c in ('#13273C','#404040','#183955'):return 'dk2',49000,0
    if c=='#486078':return 'dk2',69000,0
    if c=='#A94719':return 'accent2',33000,0
    if c=='#136B76':return 'accent3',36000,0
    if c=='#FFE600':return 'accent2',33000,67000
    if c=='#E47829':return 'accent2',72000,0
    if c=='#7897AC':return 'accent1',49000,51000
    if c=='#EAF2F3':return 'accent3',6000,94000
    if c in ('#E8EEF1','#F1F5F9'):return 'accent1',6000,94000
    if c in ('#E0E6EA','#DEE7EE','#DFE7EE'):return 'dk2',14000,86000
    if c in ('#D9DED8','#D6E0E8','#D9E4EF','#D9D9D9'):return 'accent1',18500,81500
    if c in ('#C7D5E0','#B6CAD7','#D3DFE7','#D9E2EA','#D4DFE7'):return 'accent1',25000,75000
    raise ValueError('정의되지 않은 테마 색상 '+c)
def resolve(pal,c,kind='shape'):
    slot,m,o=role(c,kind)
    return mix(pal[slot],m,o)
def scheme(el,slot,m=100000,o=0):
    el.tag=A+'schemeClr'
    el.set('val',slot)
    if m!=100000:el.insert(0,ET.Element(A+'lumMod',val=str(m)))
    if o:el.insert(1,ET.Element(A+'lumOff',val=str(o)))
def fill(parent,slot,m,o):
    sf=ET.Element(A+'solidFill')
    scheme(ET.SubElement(sf,A+'schemeClr'),slot,m,o)
    parent.insert(0,sf)
def panel(c,w,h):
    return c in (SERIES[0],'#13273C') and h>=70 and w>=100
def bind_theme(path,style):
    pal=colors(style)
    out=io.BytesIO()
    with zipfile.ZipFile(path) as src,zipfile.ZipFile(out,'w') as dst:
        for info in src.infolist():
            n=info.filename
            data=src.read(info)
            if re.fullmatch(r'ppt/(theme/theme\d+|slides/slide\d+|charts/[^/]+)\.xml',n):
                root=ET.fromstring(data)
                if n.startswith('ppt/theme/'):
                    cs=root.find('.//'+A+'clrScheme')
                    cs.set('name','Studio · '+style[0])
                    for node in cs:
                        name=ET.QName(node).localname
                        if name in pal:
                            for child in list(node):node.remove(child)
                            ET.SubElement(node,A+'srgbClr',val=pal[name][1:])
                else:
                    combo=root.find('.//'+C+'barChart') is not None and root.find('.//'+C+'lineChart') is not None
                    for node in list(root.iter(A+'srgbClr')):
                        c='#'+node.get('val').upper()
                        kind='shape'
                        tags={ET.QName(a).localname for a in node.iterancestors()}
                        if tags.intersection({'rPr','defRPr','endParaRPr'}):kind='text'
                        elif 'tcPr' in tags:kind='panel'
                        elif 'sp' in tags and c in SERIES:
                            parent=next(a for a in node.iterancestors() if ET.QName(a).localname=='sp')
                            dims=parent.find('.//'+A+'xfrm/'+A+'ext')
                            if dims is not None and panel(c,int(dims.get('cx'))/9525,int(dims.get('cy'))/9525):kind='panel'
                        if combo and 'barChart' in tags and c==SERIES[0]:c='#F00101'
                        if combo and 'lineChart' in tags and c==SERIES[1]:c='#F00102'
                        scheme(node,*role(c,kind))
                    if root.tag==C+'chartSpace':
                        for run in root.iter(A+'defRPr'):
                            if run.find(A+'solidFill') is None:fill(run,'dk2',49000,0)
                        # Explicit axis strokes also cover charts with no pre-existing line style.
                        for axis in [*root.iter(C+'catAx'),*root.iter(C+'valAx')]:
                            sp=axis.find(C+'spPr')
                            if sp is None:
                                sp=ET.Element(C+'spPr')
                                anchor=axis.find(C+'txPr')
                                if anchor is None:anchor=axis.find(C+'crossAx')
                                anchor.addprevious(sp)
                            ln=sp.find(A+'ln')
                            if ln is None:ln=ET.SubElement(sp,A+'ln',w='11000')
                            if ln.find(A+'solidFill') is None:
                                for old in list(ln.findall(A+'noFill')):ln.remove(old)
                                fill(ln,'accent1',50000,30000)
                        for marker in root.iter(C+'marker'):
                            sp=marker.find(C+'spPr')
                            if sp is not None and sp.find(A+'ln') is None:ET.SubElement(ET.SubElement(sp,A+'ln'),A+'noFill')
                            if sp is not None and combo:
                                ln=sp.find(A+'ln')
                                ln.clear()
                                ln.set('w','14500')
                                fill(ln,'lt1',100000,0)
                data=ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
            dst.writestr(info,data)
    Path(path).write_bytes(out.getvalue())
