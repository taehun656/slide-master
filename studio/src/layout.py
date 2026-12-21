import json,re,math
from pathlib import Path
from records import choose
G=json.loads(Path(__file__).with_name('geometry.json').read_text())
INK='#13273C'
MUTED='#486078'
WHITE='#FFFFFF'
LIGHT='#F1F5F9'
def color(c):
    return tuple(int(c[i:i+2],16) for i in (1,3,5))
def dark(c):
    return c if sum(color(c))<405 else '#'+''.join(f'{int(v*.55):02x}' for v in color(c))
def tint(c):
    return '#'+''.join(f'{round(232+v*.09):02x}' for v in color(c))
def fmt(v): return '—' if v is None else f'{v:,}' if isinstance(v,int) else f'{v:,.8f}'.rstrip('0').rstrip('.')
def wrap(s,w,size):
    n=max(1,int(w/(size*1.07)))
    lines=[]
    while len(s)>n:
        cut=s.rfind(' ',0,n+1)
        cut=cut if cut>n*.65 else n
        lines.append(s[:cut].strip())
        s=s[cut:].strip()
    if s: lines.append(s)
    return lines
def scene(page,table,style,idx,total,layout='자동',chart='자동'):
    name,accent,theme=style
    accent=accent.upper()
    strong=dark(accent)
    soft=tint(accent)
    layout,chart=choose(page,table,layout,chart)
    if layout=='전략 분석':
        from strategy import design
        return design(page,table,style,idx,total,chart)
    items=[]
    def rect(x,y,w,h,c): items.append(('rect',x,y,w,h,c))
    def text(x,y,s,size,c=INK,bold=False): items.append(('text',x,y,s,size,c,bold))
    def block(x,y,w,h,s,size=24,c=INK,bold=False):
        while size>=12:
            lines=wrap(s,w,size)
            if len(lines)*size*1.36<=h: break
            size-=1
        if size<12: raise ValueError('본문이 너무 깁니다. 항목을 나누거나 다른 배치를 선택하세요.')
        for i,line in enumerate(lines): text(x,y+size+i*size*1.36,line,size,c,bold)
    title=page['title']
    points=page['points']
    n=len(points)
    rect(0,0,1280,720,WHITE)
    if layout=='표지':
        if theme in ('executive','ink','rail'):
            rect(0,0,1280,720,strong)
            rect(68,125,106,7,G['accent'] if theme=='executive' else WHITE)
            block(68,155,1140,146,title,55,WHITE,True)
            c=WHITE
        else:
            rect(0,0,365,720,accent)
            rect(52,82,80,6,WHITE)
            text(52,180,f'{idx:02}',72,WHITE,True)
            block(412,76,816,205,title,52,strong,True)
            c=INK
        x=68 if c==WHITE else 414
        for j,s in enumerate(points): block(x,320+j*(350/n),1210-x,332/n,s,25,c)
        return items,layout,chart
    if theme=='executive':
        rect(0,0,1280,111,strong)
        rect(0,108,210,5,G['accent'])
    elif theme=='rail':
        rect(0,0,32,720,accent)
        rect(64,108,1150,3,accent)
    elif theme=='ink':
        rect(0,0,1280,720,soft)
        rect(61,23,9,74,accent)
    elif theme=='editorial':
        rect(0,0,1280,14,accent)
        rect(60,108,162,4,accent)
    elif theme=='report': rect(62,107,1156,2,accent)
    head=WHITE if theme=='executive' else strong
    block(86 if theme=='ink' else 64,27,1014,68,title,39,head,True)
    text(1130,68,f'{idx:02} / {total:02}',19,head,True)
    if layout=='KPI':
        for i,s in enumerate(points):
            x,y,w,h=G['cards'][i]
            if n<=2: y,h=165,470
            if n==1: w=1160
            rect(x,y,w,h,WHITE if theme=='ink' else soft)
            rect(x+15,y+19,6,65,accent)
            v=re.search(r'[+-]?\d[\d,.]*\s*(?:%|억원|만원|백만원|명|개|건|원)',s)
            text(x+35,y+66,v[0] if v and len(v[0])<=15 else f'{i+1:02}',38,strong,True)
            block(x+35,y+94,w-68,h-104,s,24)
    elif layout in ('비교','프로세스'):
        for i,s in enumerate(points):
            w=1160/n-16
            x=68+i*(w+16)
            y,h=168,465
            if layout=='비교':
                if n==3:
                    x,y,w,h=G['compare'][i]
                    y+=44
                    h-=44
                rect(x,y,w,h,soft if theme!='ink' else WHITE)
                rect(x,y,w,84,strong if i%2==0 else INK)
                text(x+22,y+55,f'{i+1:02}',30,WHITE,True)
            else:
                y=205
                items.append(('poly',[(x+(a-235)/195*w,y+b-220) for a,b in G['arrow']],strong if i%2==0 else INK))
                text(x+w/2-16,y+57,f'{i+1:02}',28,WHITE,True)
            block(x+22,y+108,w-42,335,s,23)
    elif layout=='요약':
        side=theme in ('rail','editorial','executive') and n>1
        if side:
            rect(64,150,411,515,strong)
            text(96,212,'01',29,WHITE,True)
            block(96,242,348,388,points[0],29,WHITE,True)
        rows=points[1:] if side else points
        x=510 if side else 64
        h=520/len(rows)
        for j,s in enumerate(rows):
            y=151+j*h
            rect(x,y,1210-x,2,accent)
            text(x,y+48,f'{j+1+int(side):02}',24,strong,True)
            block(x+66,y+18,1136-x,h-23,s,26)
    elif layout=='재무표':
        text(64,150,table['axis']+'   /   '+table['unit'],17,MUTED)
        items.append(('table',64,169,1152,486,table,strong))
        text(65,690,'—  값 없음',16,MUTED)
    else:
        descriptor=table['series'][0]['name'] if len(table['series'])==1 else table['unit']
        text(64,148,table['axis'].replace('[누적가능]','')+'   /   '+descriptor,17,MUTED)
        if any(None in s['values'] for s in table['series']): text(986,148,'빈 구간은 미집계',16,MUTED)
        below=layout=='추세' or (theme=='report' and sum(map(len,points))<140)
        if below:
            x,y,w,h=G['plot']
            area=(x*1.25,161,w*1.25,h*.84)
            x,y,w,h=G['notes']
            xx,yy,ww,hh=x*1.25,y*.94,w*1.25,h*1.06
        else:
            area=(59,167,744,490)
            xx,yy,ww,hh=828,163,389,504
        items.append(('chart',*area,table,chart,accent))
        rect(xx,yy,ww,hh,WHITE if theme=='ink' else soft)
        rect(xx,yy,6,hh,accent)
        for j,s in enumerate(points):
            col=j%2 if below and n>1 else 0
            row=j//2 if below else j
            width=ww/(2 if below and n>1 else 1)
            height=hh/(math.ceil(n/2) if below else n)
            block(xx+22+col*width,yy+10+row*height,width-39,height-13,s,21,strong,j==0)
    return items,layout,chart
