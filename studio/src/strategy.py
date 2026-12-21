import math,re
from decimal import Decimal
from cases12 import TYPES,CASES
from layout import INK,WHITE,LIGHT,MUTED,fmt,dark,tint,wrap
from native import palette
from records import number
import unicodedata
from lxml import etree as E
import io,zipfile
from pathlib import Path

def wordwrap(s,width,sz):
    factor=lambda ch: 1 if unicodedata.east_asian_width(ch) in ('W','F') else .62
    length=lambda word: sum(map(factor,word))*sz
    rows=[]
    line=''
    for word in s.split():
        full=(line+' '+word).strip()
        if line and length(full)>width*.96:
            rows.append(line)
            line=''
        if length(word)>width*.96:
            chunks=wrap(word,width,sz)
            rows+=chunks[:-1]
            line=chunks[-1]
        else: line=(line+' '+word).strip()
    return rows+[line]
def kindof(axis):
    return next((k for k in TYPES if '['+k+']' in axis),None)
def mapped(rows,title,kind):
    head=rows[0]
    if len(head)>5: raise ValueError('전략 차트는 수치 열이 최대 4개입니다.')
    ss=[]
    for j,h in enumerate(head[1:],1):
        m=re.fullmatch(r'(.+?)\s*\(([^()]{1,12})\)',h)
        if not m: raise ValueError('각 열에 단위를 붙이세요. 예: 매출(억원)')
        vals=[]
        for row in rows[1:]:
            s=row[j]
            if s.endswith('%') and m[2]!='%': raise ValueError('백분율과 머리글의 단위를 확인하세요.')
            vals.append(number(s.removesuffix('%')))
        ss.append(dict(name=h,unit=m[2],values=vals))
    return dict(axis=head[0],cats=[r[0] for r in rows[1:]],series=ss,unit=ss[0]['unit'],caption=title[:48],kind=kind)

def values(t):
    return [s['values'] for s in t['series']]
def validate(t,k):
    cats=t['cats']
    ss=t['series']
    n=len(cats)
    u=[s.get('unit',t['unit']) for s in ss]
    v=values(t)
    def need(ok,reason):
        if not ok: raise ValueError(k+' · '+reason)
    need(max(map(len,cats))<=12 and max(len(s['name']) for s in ss)<=20,'범주 12자, 계열명 20자 이내로 줄이세요.')
    need(n<=8,'범주를 최대 8개로 줄이세요.')
    expected={'워터폴':1,'버블':3,'파레토':1}
    if k in ('히트맵','100% 누적'): need(2<=len(ss)<=4,'수치 열 2~4개가 필요합니다.')
    else: need(len(ss)==expected.get(k,2),f"수치 열 {expected.get(k,2)}개가 필요합니다. 예시를 확인하세요.")
    if k not in ('버블','산점','사분면','혼합'): need(len(set(u))==1 and u[0]!='단위 미지정','열 단위를 통일하세요.')
    if k=='워터폴': need(u[0]!='%','증감은 금액 단위를 사용하세요.')
    for i,a in enumerate(v):
        for j,q in enumerate(a):
            if k=='히트맵' or (k=='버블' and i==2 and j==n-1 and cats[j]=='기준선'): continue
            need(q is not None,'빈 셀은 임의로 채우지 않습니다. 원자료를 보완하세요.')
    if k=='워터폴':
        need(cats[0]=='계획' and cats[-1] in ('실적','총계') and n>=3,'첫 행은 계획, 중간은 부호를 포함한 증감, 마지막은 실적 또는 총계여야 합니다.')
        amount=Decimal(str(v[0][0]))
        for i in range(1,n):
            q=Decimal(str(v[0][i]))
            if cats[i].startswith('소계') or i==n-1:
                need(q==amount,f'{cats[i]} 입력값 {q}과 누적값 {amount}이 다릅니다.')
            else:
                need(not re.search('총계|합계|실적|누계',cats[i]),'중간 합계 행은 소계로 표시하세요.')
                amount+=q
    if k=='혼합': need(u[0]!='%' and u[1]=='%','첫 열은 금액, 다음 열은 비율(%)로 지정하세요.')
    if k in ('버블','사분면','산점'):
        if k!='산점':
            need(cats[-1]=='기준선' and n>=3,'마지막 행에 기준선 | X값 | Y값을 입력하세요.')
            need(all(min(a[:-1])<a[-1]<max(a[:-1]) for a in v[:2]),'기준선은 각 축의 관측 범위 안에 두세요.')
        if k=='버블': need(v[2][-1] is None and min(v[2][:-1])>0 and u[2]!='%','크기는 양수이고 기준선의 크기는 빈칸이어야 합니다.')
        need(len(set(zip(v[0],v[1])))==n,'같은 좌표가 겹칩니다. 항목을 분리하세요.')
        need(n-(k!='산점')<=6,'사업은 6개 이하로 나누세요.')
    if k in ('파레토','100% 누적'):
        need(not any(re.search('합계|소계|총계|전체|누계|total',c,re.I) for c in cats+[s['name'] for s in ss]),'합계 행과 열은 제외하세요.')
        need(all(q>=0 for a in v for q in a) and u[0]!='%','음수·비율을 합산할 수 없습니다.')
    if k=='파레토': need(sum(v[0])>0,'전체 값이 0입니다.')
    if k=='100% 누적': need('[누적가능]' in t['axis'] and all(sum(r)>0 for r in zip(*v)),'중복이 없는 항목에만 [누적가능]을 표시하고 각 행의 합계를 확인하세요.')
    if k=='토네이도': need(all(a<=0<=b for a,b in zip(*v)),'하방은 0 이하, 상방은 0 이상이어야 합니다.')
    if k=='불릿': need(min(v[0])>=0 and min(v[1])>0,'실적은 0 이상, 목표는 양수로 입력하세요.')
    if k=='히트맵': need(any(q is not None for a in v for q in a),'수치가 필요합니다.')
    if k=='슬로프': need(n<=5,'비교할 항목을 5개 이하로 줄이세요.')
    if k in ('워터폴','혼합','파레토','100% 누적'): need(n*max(map(len,cats))<=58,'가로축 레이블이 깁니다. 범주명을 줄이세요.')
    return k

def facts(t,k):
    validate(t,k)
    cats=t['cats'][:]
    names=[s['name'] for s in t['series']]
    v=[a[:] for a in values(t)]
    if k in ('파레토','토네이도'):
        order=sorted(range(len(cats)),key=lambda j: -v[0][j] if k=='파레토' else v[0][j]-v[1][j])
        cats=[cats[i] for i in order]
        v=[[s[i] for i in order] for s in v]
    return cats,names,v


def payload(t,k,accent):
    cats,names,v=facts(t,k)
    p=dict(x=54,y=198,width=810,height=438,style={'colors':palette(accent)},show_legend=True)
    if k=='워터폴':
        p.update(type='waterfall',categories=cats,values=v[0],subtotals=[i for i,c in enumerate(cats) if i in (0,len(cats)-1) or c.startswith('소계')],show_legend=False)
    if k in ('혼합','파레토'):
        cumulative=[sum(v[0][:i+1])/sum(v[0]) for i in range(len(cats))] if k=='파레토' else [float(Decimal(str(x))/100) for x in v[1]]
        p.update(type='combo',categories=cats,series=[dict(type='column',name=names[0],values=v[0]),dict(type='line',axis='secondary',name='누적 비중(%)' if k=='파레토' else names[1],values=cumulative)],axes={'value':{'minimum':min([0]+v[0]),'major_gridlines':True},'secondary_value':{'number_format':'0.0%','minimum':min([0]+cumulative),'maximum':1 if k=='파레토' else max([0]+cumulative)*1.15 or .01}})
    if k in ('사분면','산점','버블'):
        count=len(cats)-int(k!='산점')
        series=[]
        for i in range(count):
            entry=dict(name=cats[i],x=[v[0][i]],y=[v[1][i]])
            if k=='버블': entry['size']=[v[2][i]]
            series.append(entry)
        axes={}
        for i,key in enumerate(['x','y']):
            a=v[i][:count]
            pad=(max(a)-min(a) or max(1,abs(max(a))))*.25
            axes[key]=dict(minimum=min(a)-pad,maximum=max(a)+pad,major_gridlines=True,label_position='low',number_format='0.##"%"' if names[i].endswith('(%)') else 'General')
        p.update(type='bubble' if k=='버블' else 'scatter',series=series,axes=axes)
    return p

def design(page,t,style,idx,total,k):
    cats,names,v=facts(t,k)
    ink=dark(style[1])
    accent=style[1]
    ops=[]
    def rect(x,y,w,h,c): ops.append(('rect',x,y,w,h,c))
    def text(x,y,s,sz=19,c=INK,b=False): ops.append(('text',x,y,s,sz,c,b))
    def block(x,y,w,h,s,sz,c=INK,b=False):
        while sz>=12:
            lines=wordwrap(s,w,sz)
            if len(lines)*sz*1.3<=h: break
            sz-=1
        if sz<12: raise ValueError('해설을 줄이세요.')
        for j,line in enumerate(lines): text(x,y+sz+j*sz*1.3,line,sz,c,b)
    rect(0,0,1280,720,WHITE)
    rect(0,0,1280,8,accent)
    text(57,46,k+'   /   '+f'{idx:02} — {total:02}',17,ink,True)
    block(55,57,1170,65,page['title'],37,INK,True)
    rect(55,132,1170,2,accent)
    label='  ·  '.join(names)
    if k in ('버블','산점','사분면'): label='    '.join(a+'  '+b for a,b in zip(['X','Y','크기'],names))
    if k in ('혼합','파레토'): label='막대  '+names[0]+'  (왼쪽)     선  '+('누적 비중(%)' if k=='파레토' else names[1])+'  (오른쪽)'
    if k=='워터폴': label=names[0]+'   /   계획과 실적은 절대액, 나머지는 증감액'
    block(55,147,804,46,label,18,MUTED,True)
    rect(889,153,337,506,tint(accent))
    rect(889,153,337,6,accent)
    q=CASES[TYPES.index(k)][1]
    if t.get('caption')!=CASES[TYPES.index(k)][2]: q='자료에서 확인한 핵심 내용'
    block(913,179,288,91,q,23,ink,True)
    rect(913,285,286,2,WHITE)
    notes=page['points']
    for j,s in enumerate(notes): block(913,300+j*342/len(notes),285,334/len(notes)-7,s,19,INK)
    n=len(cats)
    footer=''
    if k in ('워터폴','혼합','파레토','버블','산점','사분면'):
        ops.append(('special',t,k,accent))
        if k=='워터폴':
            footer='   '.join(f'{a} {fmt(b) if j in (0,n-1) or a.startswith("소계") else format(b,"+g")}' for j,(a,b) in enumerate(zip(cats,v[0])))
        if k in ('버블','사분면'): footer=f'기준선    X {fmt(v[0][-1])}    /    Y {fmt(v[1][-1])}     ·     각 점은 범례의 사업 또는 조직을 뜻합니다.'
        if k=='파레토': footer='누적 비중  =  왼쪽부터 누적한 값 ÷ 전체 합계'
    elif k=='히트맵':
        ops.append(('heat',55,204,802,426,t,ink))
        footer='음수는 주황, 양수는 파랑으로 표시합니다. 진할수록 절댓값이 크며 — 는 미집계입니다.'
    elif k in ('불릿','덤벨'):
        vals=v[0]+v[1]
        low,high=min([0]+vals),max([0]+vals)
        def pos(z): return 259+(z-low)/(high-low or 1)*427
        h=388/n
        for i,a in enumerate(cats):
            y=224+h*(i+.5)
            block(56,y-19,182,40,a,17,INK,True)
            rect(257,y-2,430,4,'#DCE6F0')
            b,e=pos(v[0][i]),pos(v[1][i])
            if k=='불릿':
                if b>259: rect(259,y-11,b-259,22,ink)
                rect(e-2,y-20,5,40,'#E38637')
            else:
                rect(min(b,e),y-3,max(abs(b-e),2),6,'#91A7BD')
                rect(b-8,y-8,16,16,'#E38637')
                rect(e-7,y-7,14,14,ink)
            block(712,y-18,146,38,fmt(v[0][i])+' / '+fmt(v[1][i]),17,INK,True)
        footer='남색은 실적, 주황 세로선은 목표입니다.' if k=='불릿' else '주황은 첫 번째 값, 남색은 두 번째 값입니다.'
    else:
        ops.append(('more',55,191,807,450,t,k,accent))
        if k=='100% 누적': footer='원자료의 절대액을 내장하고 범주별 합계를 100%로 표시합니다.'
        if k=='토네이도': footer='기준 대비 변화폭이 큰 순서입니다. 각 시나리오는 독립적입니다.'
    if footer: block(55,653,810,52,footer,16,MUTED)
    return ops,'전략 분석',k


def draw_native(slide,item,font):
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE as CT,XL_LEGEND_POSITION,XL_TICK_LABEL_POSITION
    from pptx.util import Pt
    from native import unit,fill,rgb,add_table
    if item[0]=='heat':
        add_table(slide,('table',*item[1:]),font)
        tbl=slide.shapes[-1].table
        data=values(item[5])
        top=max([abs(v) for s in data for v in s if v is not None]+[1])
        for j,arr in enumerate(data):
            for i,q in enumerate(arr):
                c=tbl.cell(i+1,j+1)
                ratio=abs(q or 0)/top
                target=(33,87,145) if (q or 0)>0 else (198,92,28)
                bg='#'+''.join(f'{round(249*(1-ratio)+z*ratio):02X}' for z in target)
                fill(c,bg if q is not None else '#E0E6EA')
                for par in c.text_frame.paragraphs: par.font.color.rgb=rgb(WHITE if ratio>.60 else INK)
        return
    _,x,y,w,h,t,k,accent=item
    cats,names,v=facts(t,k)
    data=CategoryChartData()
    percent=t['unit']=='%'
    if k=='슬로프':
        data.categories=names
        for name,r in zip(cats,zip(*v)): data.add_series(name,list(r))
        typ=CT.LINE_MARKERS
    else:
        data.categories=cats
        for name,arr in zip(names,v): data.add_series(name,arr)
        typ=CT.COLUMN_STACKED_100 if k=='100% 누적' else CT.BAR_STACKED
    c=slide.shapes.add_chart(typ,*map(unit,(x,y,w,h)),data).chart
    c.has_legend=True
    c.legend.position=XL_LEGEND_POSITION.BOTTOM
    c.legend.include_in_layout=False
    c.font.name=font
    c.font.size=Pt(12)
    c.category_axis.tick_label_position=XL_TICK_LABEL_POSITION.LOW
    c.value_axis.major_gridlines.format.line.color.rgb=rgb('#D9E4EF')
    if k=='토네이도':
        c.category_axis.reverse_order=True
        limit=max(abs(a) for arr in v for a in arr) or 1
        scale=10**math.floor(math.log10(limit))
        step=next(m*scale for m in (.1,.2,.25,.5,1,2,5) if 5*m*scale>=limit*1.08)
        c.value_axis.minimum_scale=-5*step
        c.value_axis.maximum_scale=5*step
        c.value_axis.major_unit=step
    if k!='슬로프': c.plots[0].overlap=100
    if k=='100% 누적': c.value_axis.tick_labels.number_format='0%'
    for i,s in enumerate(c.series):
        col=palette(accent)[i]
        if k=='슬로프':
            s.smooth=False
            s.format.line.color.rgb=rgb(col)
            s.format.line.width=Pt(3)
            fill(s.marker.format,col)
        else:
            fill(s.format,col)
            s.invert_if_negative=False

def tune(path,scenes):
    # Preserve native ChartEx parts. Axis crossing is specified in source units.
    active={i:it for i,(ops,_,_) in enumerate(scenes,1) for it in ops if it[0]=='special'}
    if not active: return
    ns={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart','a':'http://schemas.openxmlformats.org/drawingml/2006/main','cx':'http://schemas.microsoft.com/office/drawing/2014/chartex'}
    out=io.BytesIO()
    with zipfile.ZipFile(path) as z,zipfile.ZipFile(out,'w') as save:
        for info in z.infolist():
            b=z.read(info)
            m=re.match(r'ppt/charts/chart(?:Ex)?(\d+)01\.xml$',info.filename)
            if m and int(m[1]) in active:
                _,t,k,_=active[int(m[1])]
                root=E.fromstring(b)
                if k!='워터폴':
                    chart=root.find('c:chart',ns)
                    if chart.find('c:legend',ns) is None:
                        legend=E.fromstring('<c:legend xmlns:c="'+ns['c']+'"><c:legendPos val="b"/><c:layout/><c:overlay val="0"/></c:legend>')
                        chart.find('c:plotArea',ns).addnext(legend)
                if k=='워터폴':
                    for a in root.xpath('//cx:title',namespaces=ns): a.getparent().remove(a)
                if k in ('버블','사분면'):
                    for ax in root.xpath('//c:valAx',namespaces=ns):
                        sign=ax.find('c:axPos',ns).get('val')
                        across=values(t)[1 if sign in ('b','t') else 0][-1]
                        node=ax.find('c:crosses',ns)
                        if node is None: node=ax.find('c:crossesAt',ns)
                        if node is None:
                            node=E.Element('{'+ns['c']+'}crossesAt')
                            ax.find('c:crossAx',ns).addnext(node)
                        node.tag='{'+ns['c']+'}crossesAt'
                        node.set('val',str(across))
                        fmt=ax.find('c:numFmt',ns)
                        if fmt is not None and '%' in fmt.get('formatCode',''): fmt.set('formatCode','0"%"')
                        sp=ax.find('c:spPr',ns)
                        if sp is not None: ax.remove(sp)
                        (ax.find('c:txPr',ns) if ax.find('c:txPr',ns) is not None else ax.find('c:crossAx',ns)).addprevious(E.fromstring('<c:spPr xmlns:c="'+ns['c']+'" xmlns:a="'+ns['a']+'"><a:ln w="23000"><a:solidFill><a:srgbClr val="183955"/></a:solidFill><a:prstDash val="dash"/></a:ln></c:spPr>'))
                b=E.tostring(root,encoding='utf-8',xml_declaration=True,standalone=True)
            save.writestr(info,b)
    Path(path).write_bytes(out.getvalue())
