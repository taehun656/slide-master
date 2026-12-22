"""One 1280×720 scene for native output and preview; independent of sample titles."""
import re,math
from layout import INK,WHITE,LIGHT,MUTED,fmt,dark,tint,width,wrap,fit,METRIC,G
from native import palette
from strategy import facts
from records import temporal

def report(page,t,style,idx,total,layout,k,mode):
    theme=style[2]
    from theme14 import SERIES
    ink=SERIES[0]
    accent=ink if theme!='executive' else '#136B76'
    pale=tint(accent)
    ops=[]
    def rect(x,y,w,h,c):ops.append(('rect',x,y,w,h,c))
    def text(x,y,s,size=20,c=INK,b=False):ops.append(('text',x,y,s,size,c,b))
    def block(x,y,w,h,s,size=23,c=INK,b=False,minimum=18):
        sz,rows=fit(s,w,h,size,b,minimum)
        for j,line in enumerate(rows):text(x,y+sz*(1+1.33*j),line,sz,c,b)
        return len(rows)*sz*1.33
    def finish():return ops,layout,k
    title=page['title']
    notes=page['points'][:]
    rect(0,0,1280,720,WHITE)
    if layout=='표지':
        rect(0,0,1280,720,ink)
        rect(70,88,98,7,G['accent'] if theme=='executive' else WHITE)
        text(70,145,'MANAGEMENT REPORT',19,WHITE,True)
        block(67,189,1150,228,title,59,WHITE,True,30)
        rect(70,455,1140,1,WHITE)
        for j,s in enumerate(notes):block(70,478+j*196/len(notes),1130,190/len(notes),s,25,WHITE)
        return finish()
    category=k if layout=='전략 분석' else layout
    # Promote a complete takeaway only when the original subject fits in the running head.
    if t and not t.get('kind') and notes and title==t['caption'] and width(title,17,True)<410 and notes[0].endswith('니다.') and len(notes[0])<=45:
        category=title
        title=notes.pop(0)
    if page.get('continued'):category+='   /   계속'
    sz,lines=fit(title,1160,132,40,True,24)
    base=53+len(lines)*sz*1.31
    bg=theme=='executive'
    if bg:rect(0,0,1280,base+9,ink)
    if theme=='rail':rect(0,0,16,720,ink)
    if theme=='ink':rect(0,0,1280,base+9,pale)
    if theme=='editorial':rect(0,0,1280,7,ink)
    if theme!='minimal':rect(56,24,26,5,G['accent'] if bg else accent)
    text(94 if theme!='minimal' else 56,35,category,17,WHITE if bg else ink,True)
    text(1130,35,f'{idx:02}   /   {total:02}',16,WHITE if bg else MUTED,True)
    for j,line in enumerate(lines):text(54,43+sz*(1+j*1.31),line,sz,WHITE if bg else INK,True)
    if not bg:rect(56,base+8,1168,2,'#C7D5E0')
    top=base+30
    if layout in ('요약','프로세스','비교','KPI'):
        n=len(notes)
        if not n:return finish()
        if page.get('sourceLabel') and layout=='요약' and top<221 and n<=2 and all(width(s,32,True)<2200 for s in notes):
            # Give short findings a strong reading order without adding claims.
            y=top+43
            for i,s in enumerate(notes):
                h=(590-y)/(n-i)
                rect(56,y,1168,h-14,LIGHT if i==0 else pale)
                rect(56,y,7,h-14,accent)
                text(90,y+h/2+9,f'{i+1:02}',32,accent,True)
                size,rows=fit(s,946,h-58,40 if n==1 else 32,True,22)
                block(198,y+(h-14-len(rows)*size*1.33)/2,946,h-38,s,size,ink,True,22)
                y+=h
            rect(56,626,1168,2,'#C7D5E0')
            block(56,640,1160,47,'근거   '+page['sourceLabel'],17,MUTED,False,14)
        elif layout=='KPI':
            if n==1 and top<240 and page.get('sourceLabel') and METRIC.search(notes[0]) and width(notes[0],24,True)<1900:
                m=METRIC.search(notes[0])
                rect(56,top+40,1168,333,LIGHT)
                rect(56,top+40,9,333,accent)
                block(105,top+95,1070,150,m[0],105 if page.get('emphasis') else 84,accent,True,32)
                block(105,top+253,1070,106,notes[0],31,ink,True,18)
                block(56,634,1160,53,'근거   '+page['sourceLabel'],17,MUTED,False,14)
                return finish()
            cols=2 if n==4 else n
            cw=1168/cols
            rh=min(250,(675-top)/math.ceil(n/cols))
            y0=top+max(0,(655-top-rh*math.ceil(n/cols))*.45)
            for i,s in enumerate(notes):
                x=56+i%cols*cw
                y=y0+i//cols*rh
                m=METRIC.search(s)
                rect(x,y,cw-16,3,accent)
                if m:
                    block(x,y+26,cw-32,95,m[0],72 if page.get('emphasis') else 56,accent,True,26)
                    label=(s[:m.start()]+' '+s[m.end():]).strip() if m.end()==len(s) else s
                    if label:block(x,y+127,cw-33,rh-141,label,25)
                else:block(x,y+30,cw-36,rh-46,s,27,INK,True)
        elif layout in ('비교','프로세스') and max(width(s,24) for s in notes)<1100:
            w=1168/n
            y=top+73
            for i,s in enumerate(notes):
                x=56+i*w
                col=accent if i%2==0 else INK
                if layout=='프로세스':
                    ops.append(('poly',[(x+(a-235)/195*(w-9),y+b-220) for a,b in G['arrow']],col))
                    text(x+w*.42,y+57,f'{i+1:02}',30,WHITE,True)
                else:
                    rect(x,y,w-22,4,col)
                    text(x,y+72,f'{i+1:02}',43,col,True)
                block(x+8,y+118,w-35,653-y-118,s,28,INK,True,20)
        else:
            lengths=[len(wrap(s,1000,25,True)) for s in notes]
            gap=min(90,max(31,(662-top-sum(lengths)*33)/n))
            y=top+12
            for j,s in enumerate(notes):
                h=(660-y)*lengths[j]/sum(lengths[j:])-gap
                rect(56,y,1168,2,'#D3DFE7')
                text(57,y+44,f'{j+1:02}',25,accent,True)
                y+=block(151,y+15,1056,h,s,32 if not j else 26,ink if not j else INK,j==0,21)+gap
        return finish()
    is_spec=layout=='전략 분석'
    cats,names,v=facts(t,k) if is_spec else (t['cats'],[s['name'] for s in t['series']],[s['values'] for s in t['series']])
    n=len(cats)
    xy=k in ('버블','산점','사분면')
    unit=t['unit']
    label='   ·   '.join(names)
    if notes==[' · '.join(names)]:notes=[]
    if xy:label='     '.join(a+'  '+b for a,b in zip(['X','Y','크기'],names))
    if k in ('혼합','파레토'):label='왼쪽 막대    '+names[0]+'         오른쪽 선    '+('누적 비중(%)' if k=='파레토' else names[1])
    if k=='워터폴':label=names[0]+'     /     계획·소계·실적은 절대액, 변동 요인은 증감액'
    if not is_spec and len(names)>1:label=re.sub(r'\[[^\]]+\]','',t['axis'])+'     /     '+('열별 단위' if len({s.get('unit',unit) for s in t['series']})>1 else unit)
    if k=='히트맵':label='단위   '+unit+'       부호별 색상 구분 · 진할수록 절댓값이 큽니다.'
    if k=='토네이도':label+='     /     변화폭 순서 · 각 가정은 독립적'
    if k=='불릿':label+='     /     막대는 실적, 세로선은 목표'
    if k=='덤벨':label+='     /     큰 표식은 시작, 작은 표식은 종료'
    if k=='100% 누적':label='범주별 구성비 (%)     /     원자료 단위  '+unit
    if any(None in a for a in v) and k!='버블':label+='      ·      미집계는 빈 구간 또는 —'
    if page.get('emphasis'):
        pairs=[(a[i],cats[i],names[j],t['series'][j].get('unit',unit)) for j,a in enumerate(v) for i in range(len(a)) if a[i] is not None and cats[i]!='기준선']
        if pairs:
            val,cat,name,u=pairs[-1]
            rect(56,top,1168,66,LIGHT)
            block(72,top+9,1120,58,cat+'   /   '+name+'     '+fmt(val)+('' if u=='단위 미지정' else u),34,accent,True,18)
            top+=78
    top+=block(56,top-5,1160,72,label,19,MUTED,True,16)+11
    side=mode=='측면' or (mode=='자동' and (xy or (n<=3 and len(v)==1 and not is_spec and k!='해제') or sum(width(s,21) for s in notes)>1280))
    side=side and bool(notes or xy) and (mode=='측면' or not (n>=7 or len(v)>3 or layout=='재무표'))
    bottom=671
    w=1168
    if side:
        w=757
        x=855
        rect(832,top,2,bottom-top,'#D9E2EA')
        y=top
        if xy:
            count=n-int(k!='산점')
            cols=['X','Y','크기'][:len(v)]
            roww=356
            colw=(roww-120)/len(cols)
            if max(width(fmt(u),17) for a in v for u in a if u is not None)<colw-3 and max(width(s,17) for s in cats)<113:
                for j,s in enumerate(cols):text(x+125+j*colw,y+18,s,17,MUTED,True)
                y+=30

                for i,s in enumerate(cats):
                    rect(x,y,365,1,'#D4DFE7')
                    if i<count:rect(x,y+14,10,10,palette(ink)[i])
                    text(x+18,y+25,s,17,INK,True)
                    for j,a in enumerate(v):text(x+125+j*colw,y+25,fmt(a[i]) if a[i]!=None else '',17)
                    y+=36
                y+=15
            elif k!='산점':y+=block(x,y,356,90,f'기준선   X {fmt(v[0][-1])}   Y {fmt(v[1][-1])}',19,ink,True)
        if not xy and n<=3 and len(v)==1 and notes and v[0][-1]!=None and not is_spec:
            end=n-1 if temporal(t) else max((i for i,a in enumerate(v[0]) if a!=None),key=lambda i:v[0][i])
            if unit!='단위 미지정':
                y+=block(x,y,360,70,cats[end],21,MUTED,True)
                y+=block(x,y+7,360,90,fmt(v[0][end])+unit,48,accent,True,23)+24
        for j,s in enumerate(notes):
            if y+28>bottom:raise OverflowError()
            rect(x,y,358,2,accent if j==0 else '#D4DFE7')
            y+=block(x,y+13,356,bottom-y-14,s,23 if j==0 else 21,ink if j==0 else INK,j==0,19)+32
    elif notes:
        cols=min(len(notes),2)
        ww=1168/cols
        rows=math.ceil(len(notes)/cols)
        lines=max(len(wrap(s,ww-42,21,True)) for s in notes)
        height=rows*(lines*29+17)+14
        if bottom-height-top<310:raise OverflowError()
        bottom-=height
        rect(56,bottom+12,1168,2,'#B6CAD7')
        for j,s in enumerate(notes):
            x=56+(j%cols)*ww
            y=bottom+27+(j//cols)*(lines*29+17)
            rect(x,y+5,5,22,accent)
            block(x+17,y,ww-42,lines*29+6,s,21,ink if not j else INK,not j,19)
    if k=='워터폴':
        cells=[a+' '+('+' if b>0 and j not in (0,n-1) and not a.startswith('소계') else '')+fmt(b) for j,(a,b) in enumerate(zip(cats,v[0]))]
        if max(width(a,18,True) for a in cells)<w/n-9:
            bottom-=49
            rect(56,bottom+5,w,43,pale)
            for i,s in enumerate(cells):
                text(56+(i+.5)*w/n-width(s,18,True)/2,bottom+33,s,18,'#A94719' if v[0][i]<0 else ink,True)
        else:
            rows=wrap('   /   '.join(cells),w,18,True)
            bottom-=len(rows)*25+7
            for i,s in enumerate(rows):text(56,bottom+23+25*i,s,18,ink,True)
    h=bottom-top
    if h<210:raise OverflowError()
    area=(56,top,w,h)
    if layout=='재무표' or k=='히트맵':
        from native import table_plan
        table_plan(t,w,h)
        ops.append(('heat' if k=='히트맵' else 'table',*area,t,ink))
    elif k in ('불릿','덤벨'):
        lo,hi=min([0]+v[0]+v[1]),max([0]+v[0]+v[1])
        left=56+min(w*.31,max(150,max(width(c,20,True) for c in cats)+24))
        end=56+w-max(184,max(width(fmt(a)+' / '+fmt(b),20,True) for a,b in zip(*v))+22)
        if end-left<140:raise ValueError('수치 표시 폭이 부족합니다. 하단 해설을 선택하세요.')
        pos=lambda q:left+(q-lo)/(hi-lo or 1)*(end-left)
        for i,a in enumerate(cats):
            y=top+(i+.5)*h/n
            rect(56,top+i*h/n,w,1,'#DFE7EE')
            ss,rr=fit(a,left-68,h/n-4,21,True,16)
            block(56,y-ss*len(rr)*.665,left-68,h/n-4,a,ss,INK,True,16)
            rect(left,y-3,end-left,6,'#DEE7EE')
            b,e=pos(v[0][i]),pos(v[1][i])
            if k=='불릿':
                if b>left:rect(left,y-14,b-left,28,ink)
                rect(e-6,y-26,12,52,WHITE)
                rect(e-3,y-24,6,48,'#E47829')
            else:
                rect(min(b,e),y-3,max(abs(b-e),2),6,'#7897AC')
                rect(b-12,y-12,24,24,'#E47829')
                rect(e-10,y-10,20,20,WHITE)
                rect(e-8,y-8,16,16,ink)
            text(end+22,y+7,fmt(v[0][i])+' / '+fmt(v[1][i]),20,ink,True)
    elif k in ('워터폴','혼합','파레토','버블','산점','사분면'):ops.append(('special',t,k,ink,area))
    else:ops.append(('more' if is_spec else 'chart',*area,t,k,ink))
    return finish()
