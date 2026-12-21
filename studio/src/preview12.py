from cases12 import CASES,TYPES,tagged,sample_pages,sample_text
from strategy import facts
from native import palette
from layout import INK,LIGHT,MUTED,fmt
import tkinter as tk
from tkinter import ttk,messagebox as mb
from tkinter.scrolledtext import ScrolledText
import math,re
def plot(canvas,item,scale,rect,text,line):
    if item[0]=='special':
        _,t,k,accent=item
    else:
        _,x,y,w,h,t,k,accent=item
    cats,names,v=facts(t,k)
    p=palette(accent)
    n=len(cats)
    x,y,w,h=120,224,705,338
    def dot(a,b,r,c):
        canvas.create_oval((a-r)*scale,(b-r)*scale,(a+r)*scale,(b+r)*scale,fill=c,outline='white')
    def label(i,a): text(a-17,y+h+35,cats[i][:7],15,INK)
    def legend(keys):
        for j,s in enumerate(keys):
            text(74+j*790/len(keys),632,s[:15],16,p[j],True)
    if k in ('버블','산점','사분면'):
        n-=int(k!='산점')
        def norm(a,q):
            data=a[:n]
            return ((q-min(data))/(max(data)-min(data) or 1)+.25)/1.5
        def xx(i): return x+w*norm(v[0],v[0][i])
        def yy(i): return y+h*(1-norm(v[1],v[1][i]))
        line(x,y,x,y+h,MUTED)
        line(x,y+h,x+w,y+h,MUTED)
        if k!='산점':
            line(x,yy(-1),x+w,yy(-1),INK)
            line(xx(-1),y,xx(-1),y+h,INK)
        for i in range(n):
            r=48*math.sqrt(v[2][i]/max(v[2][:n])) if k=='버블' else 7
            dot(xx(i),yy(i),r,p[i])
            text(xx(i)-20,yy(i)-r-3,cats[i],15,INK)
        legend(cats[:n])
        return
    if k=='히트맵':
        top=max([abs(q) for a in v for q in a if q is not None]+[1])
        for j,a in enumerate(v):
            col=233+j*602/len(v)
            text(col+7,228,names[j],16,INK,True)
            for i,q in enumerate(a):
                r=246+i*357/n
                if j==0: text(65,r+178/n,cats[i],16,INK)
                rect(col,r,602/len(v)-3,357/n-3,'#EEEEEE' if q is None else '#C16C33' if q<0 else '#286398' if q/top>.5 else '#C6DBEE')
                text(col+9,r+178/n,fmt(q),17,'white' if q and (q<0 or q/top>.5) else INK)
        return
    if k=='토네이도':
        limit=max(abs(z) for a in v for z in a) or 1
        for j,c in enumerate(cats):
            yp=y+(j+.5)*h/n
            text(58,yp+8,c,16,INK)
            for i in range(2): rect(510,yp-14,v[i][j]*302/limit,28,p[i])
        legend(names)
        return
    if k=='슬로프':
        lo=min(0,*v[0],*v[1])
        hi=max(0,*v[0],*v[1])
        for i,c in enumerate(cats):
            a,b=[y+h*(hi-u[i])/(hi-lo or 1) for u in v]
            line(158,a,762,b,p[i])
            dot(158,a,6,p[i])
            dot(762,b,6,p[i])
        legend(cats)
        return
    if k=='워터폴':
        rows=[]
        cur=0
        for i,(c,q) in enumerate(zip(cats,v[0])):
            total=i==0 or i==n-1 or c.startswith('소계')
            start=0 if total else cur
            cur=start+q
            rows.append((start,cur,2 if total else int(q<0)))
        lo=min(0,*[q for a,q,j in rows])
        hi=max(0,*[q for a,q,j in rows])
        yp=lambda q:y+h*(hi-q)/(hi-lo or 1)
        line(x,yp(0),x+w,yp(0),MUTED)
        for i,(a,b,j) in enumerate(rows):
            left=x+w*(i+.15)/n
            rect(left,yp(a),w*.7/n,yp(b)-yp(a),p[j])
            if i<n-1: line(left+.7*w/n,yp(b),left+w/n,yp(b),MUTED)
            text(left,min(yp(a),yp(b))-4,fmt(v[0][i]),16,INK)
            label(i,left+.32*w/n)
        return
    if k=='100% 누적':
        for i,c in enumerate(cats):
            left=x+w*(i+.2)/n
            bottom=y+h
            for j,arr in enumerate(v):
                amount=h*arr[i]/sum(a[i] for a in v)
                rect(left,bottom-amount,.6*w/n,amount,p[j])
                bottom-=amount
            label(i,left+.3*w/n)
        legend(names)
        return
    vals=v[0]
    ratios=v[1] if k=='혼합' else [100*sum(vals[:i+1])/sum(vals) for i in range(n)]
    lo=min(0,*vals)
    hi=max(0,*vals)
    low=min(0,*ratios)
    high=max(0,*ratios)
    prev=None
    for i,q in enumerate(vals):
        mid=x+w*(i+.5)/n
        rect(mid-.28*w/n,y+h*hi/(hi-lo or 1),.56*w/n,-q*h/(hi-lo or 1),p[0])
        yp=y+h*(high-ratios[i])/(high-low or 1)
        if prev: line(*prev,mid,yp,p[1])
        dot(mid,yp,5,p[1])
        prev=(mid,yp)
        label(i,mid)
    legend([names[0],names[1] if k=='혼합' else '누적 비중(%)'])


def wizard(parent,source,apply):
    from records import read_source
    win=tk.Toplevel(parent)
    win.title('전략 차트 · 질문과 열 연결')
    win.transient(parent)
    win.grab_set()
    win.geometry('875x648')
    top=ttk.Frame(win,padding=12)
    top.pack(fill='x')
    choice=ttk.Combobox(top,state='readonly',values=TYPES,width=16)
    choice.pack(side='left')
    choice.current(0)
    title=tk.StringVar()
    ttk.Label(top,textvariable=title,font=('Malgun Gothic',13,'bold'),padding=5).pack(side='left')
    prompt=tk.StringVar()
    ttk.Label(win,textvariable=prompt,wraplength=830,padding=12).pack(anchor='w')
    content=ScrolledText(win,font=('Malgun Gothic',11),height=10,wrap='none',padx=10,pady=8)
    content.pack(fill='both',expand=True,padx=14)
    ttk.Label(win,text='첫 열은 범주입니다. 수치 열은 아래에서 역할 순서대로 고르세요. 각 열의 단위는 괄호 안에 적습니다.',padding=10).pack(anchor='w')
    slots=ttk.Frame(win,padding=6)
    slots.pack(fill='x')
    combos=[]
    def map_columns():
        for ch in slots.winfo_children(): ch.destroy()
        combos.clear()
        rows=content.get('1.0','end-1c').strip().splitlines()
        if rows and rows[0].startswith('# '): rows=rows[1:]
        if not rows: return
        headers=[s.strip() for s in rows[0].replace('\t','|').split('|')[1:]]
        if not 1<=len(headers)<=4: raise ValueError('범주 뒤에 수치 열을 1~4개 넣으세요.')
        roles={'워터폴':['계획·증감·총계'],'혼합':['막대','보조축 선'],'버블':['X','Y','크기'],'사분면':['X','Y'],'산점':['X','Y'],'파레토':['발생량'],'덤벨':['시작','종료'],'슬로프':['시작','종료'],'불릿':['실적','목표'],'토네이도':['하방','상방']}.get(choice.get(),[])
        for i,h in enumerate(headers):
            f=ttk.Frame(slots,padding=5)
            f.pack(side='left')
            ttk.Label(f,text=roles[i] if i<len(roles) else f'계열 {i+1}').pack(anchor='w')
            cb=ttk.Combobox(f,state='readonly',values=headers,width=19)
            cb.pack()
            cb.current(i)
            combos.append(cb)
    def edit(s):
        content.delete('1.0','end')
        content.insert('1.0',s)
        map_columns()
    def select(*_):
        row=CASES[choice.current()]
        title.set(row[1])
        prompt.set('예시  /  '+row[2]+'\n'+{'워터폴':'계획과 소계·실적은 절대액입니다. 증감은 부호를 포함하며 누적액과 일치해야 합니다.','버블':'마지막 행은 기준선입니다. X와 Y는 관측 범위 안의 값, 크기는 빈칸으로 둡니다.','사분면':'마지막 행의 기준선에 두 축의 목표를 넣으세요.','100% 누적':'서로 겹치지 않는 합산 가능한 항목일 때만 [누적가능]을 유지하세요.','혼합':'맨 처음 열은 기간, 금액을 막대에, 비율(%)을 오른쪽 선에 연결합니다.'}.get(row[0],'예시의 열 순서와 단위를 참고해 바꾸세요. 결측은 히트맵에서만 허용합니다.'))
        edit(tagged(row))
    def load_left():
        if not source.strip(): raise ValueError('먼저 Excel 표 또는 텍스트를 불러오세요.')
        edit(re.split(r'\n\s*\n',source.strip())[0])
    def commit():
        raw=content.get('1.0','end-1c').strip()
        parts=raw.splitlines()
        caption=parts.pop(0) if parts and parts[0].startswith('# ') else '# '+choice.get()
        indices=[cb.current()+1 for cb in combos]
        if not indices or len(set(indices))!=len(indices): raise ValueError('각 열을 한 번씩 선택하세요.')
        out=[caption]
        for j,row in enumerate(parts):
            fields=[v.strip() for v in row.replace('\t','|').split('|')]
            if len(fields)!=len(indices)+1: raise ValueError('표를 수정한 뒤 열 다시 읽기를 누르세요.')
            if j==0:
                for k in TYPES: fields[0]=fields[0].replace('['+k+']','')
                fields[0]+='['+choice.get()+']'
            out.append(' | '.join([fields[0]]+[fields[i] for i in indices]))
        result='\n'.join(out)
        ts,_=read_source(result,choice.get())
        if len(ts)!=1: raise ValueError('표 하나를 입력하세요.')
        from strategy import validate
        validate(ts[0],choice.get())
        pos=choice.current()
        notes=sample_pages()[pos] if result==tagged(CASES[pos]) else None
        if apply(result,[notes] if notes else None): win.destroy()
    def all_cases():
        if apply(sample_text(),sample_pages()): win.destroy()
    choice.bind('<<ComboboxSelected>>',select)
    f=ttk.Frame(win,padding=10)
    f.pack(fill='x')
    for name,fn in [('왼쪽 첫 표 가져오기',load_left),('열 다시 읽기',map_columns),('선택한 표 적용',commit),('예제 12장 불러오기',all_cases),('닫기',win.destroy)]:
        ttk.Button(f,text=name,command=fn).pack(side='left',padx=4)
    select()
    return win
