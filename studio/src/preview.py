from theme14 import colors,resolve,heat,panel,series_for
import typography,font_pair
import tkinter as tk
from tkinter import ttk,messagebox as mb
from records import LAYOUTS,CHARTS
from layout import plans,INK,LIGHT
from native import palette,labels
def paint(canvas,items,s,style):
    pal14=colors(style)
    canvas.delete('all')
    def rect(x,y,w,h,c): canvas.create_rectangle(x*s,y*s,(x+w)*s,(y+h)*s,fill=resolve(pal14,c,'panel' if panel(c,w,h) else 'shape'),outline='')
    def line(x,y,x2,y2,c): canvas.create_line(x*s,y*s,x2*s,y2*s,fill=resolve(pal14,c),width=2)
    def text(x,y,v,size,c,b=False):
        canvas.create_text(x*s,y*s,anchor='sw',text=v,fill=resolve(pal14,c,'text'),font=(typography.faces[0 if b else 1],-max(7,round(size*s)),'bold' if b else 'normal'))
    for it in items:
        if it[0] in ('special','more'):
            from preview12 import plot
            plot(canvas,it,s,rect,text,line,pal14)
        if it[0]=='rect': rect(*it[1:])
        if it[0]=='text': text(*it[1:])
        if it[0]=='poly': canvas.create_polygon(*[v*s for pt in it[1] for v in pt],fill=resolve(pal14,it[2],'panel'))
        if it[0] in ('table','heat'):
            from native import table_plan
            _,x,y,w,h,t,accent=it
            widths,heights,size,lines=table_plan(t,w,h)
            ymax=max([abs(q) for a in t['series'] for q in a['values'] if q is not None]+[1])
            for i,row in enumerate(lines):
                xx=x
                for j,cell in enumerate(row):
                    bg=accent if not i else LIGHT if i%2 else 'white'
                    fg='white' if not i else INK
                    if i and j and it[0]=='heat':
                        q=t['series'][j-1]['values'][i-1]
                        bg,reverse=heat(q,ymax)
                        if reverse:fg='white'
                    rect(xx,y,widths[j]-1,heights[i]-1,bg)
                    for z,v in enumerate(cell):
                        pos=xx+9 if not j else xx+widths[j]-10-typography.width(v,size,not i)
                        text(pos,y+heights[i]/2+size*(.48+1.35*(z-(len(cell)-1)/2)),v,size,fg,not i)
                    xx+=widths[j]
                y+=heights[i]
        if it[0]!='chart': continue
        _,x,y,w,h,t,kind,accent=it
        pal=palette(accent) if kind=='구성비' else series_for([a['name'] for a in t['series']])
        series=t['series']
        n=len(t['cats'])
        if kind=='구성비':
            angle=0
            for j,v in enumerate(series[0]['values']):
                canvas.create_arc((x+30)*s,(y+20)*s,(x+h-30)*s,(y+h-40)*s,start=angle,extent=min(359.99,3.6*v),fill=resolve(pal14,pal[j]),outline='white')
                angle+=3.6*v
                rect(x+h-20,y+40+43*j,14,14,pal[j])
                text(x+h+2,y+55+43*j,t['cats'][j]+' '+str(v)+'%',17,INK)
            continue
        vals=[v for a in series for v in a['values'] if v is not None]
        low=min([0]+vals)
        high=max([0]+vals)
        if kind=='누적': high=max(sum(a['values'][j] for a in series) for j in range(n))
        span=high-low or 1
        h-=65
        for i,a in enumerate(series):
            rect(x+10+i*w/len(series),y+h+46,14,14,pal[i])
            text(x+30+i*w/len(series),y+h+60,a['name'],15,INK,True)
        if kind=='가로막대':
            pad=max(175,max(typography.width(v,15) for v in t['cats'])+15)
            x+=pad
            w-=pad+10
            zero=x-low*w/span
            line(zero,y,zero,y+h,INK)
            for j,v in enumerate(t['cats']):
                text(x-pad,y+(j+.65)*h/n,v,15,INK)
                for i,a in enumerate(series):
                    num=a['values'][j]
                    if num is not None: rect(zero,y+(j+.12+i*.75/len(series))*h/n,num*w/span,h/n*.72/len(series),pal[i])
            continue
        zero=y+high*h/span
        line(x,zero,x+w,zero,INK)
        stack=[0]*n
        for i,a in enumerate(series):
            last=None
            for j,num in enumerate(a['values']):
                mid=x+w*(j+.5)/n
                if not i: text(mid-23,y+h+28,t['cats'][j],14,INK)
                if num is None:
                    last=None
                    continue
                top=zero-h*num/span
                if kind=='선':
                    if last: line(*last,mid,top,pal[i])
                    rect(mid-4,top-4,8,8,pal[i])
                    last=(mid,top)
                elif kind=='누적':
                    rect(mid-w/n*.29,top-stack[j],w/n*.58,zero-top,pal[i])
                    stack[j]+=zero-top
                else:
                    bw=w/n*.62/len(series)
                    rect(mid-w/n*.31+i*bw,top,bw,zero-top,pal[i])

def open_preview(app,entries,style,choices,pair):
    head,hw,body,bw=pair
    typography.configure(font_pair.resolve(head,hw) or '맑은 고딕',font_pair.resolve(body,bw) or '맑은 고딕')
    w=tk.Toplevel(app)
    w.title('페이지별 배치 및 차트')
    w.transient(app)
    w.grab_set()
    bar=ttk.Frame(w,padding=10)
    bar.pack(fill='x')
    def combo(lbl,values,width):
        ttk.Label(bar,text=lbl).pack(side='left',padx=5)
        c=ttk.Combobox(bar,state='readonly',width=width,values=values)
        c.pack(side='left')
        c.current(0)
        return c
    page=combo('페이지',[f'{i+1}. '+p['title'] for i,(p,_) in enumerate(entries)],23)
    layout=combo('배치',LAYOUTS,13)
    chart=combo('차트',CHARTS,14)
    mode=combo('해설',['자동','측면','하단'],6)
    part=combo('분할',['1'],4)
    s=min(.78,(w.winfo_screenwidth()-90)/1280,(w.winfo_screenheight()-260)/720)
    canvas=tk.Canvas(w,width=1280*s,height=720*s,highlightthickness=0)
    canvas.pack()
    message=tk.StringVar()
    ttk.Label(w,textvariable=message,padding=8).pack(anchor='w')
    ttk.Label(w,text='배치 미리보기입니다. PowerPoint의 축·범례·글꼴은 다를 수 있습니다. 차트를 해제하면 숫자 표가 표시됩니다.',padding=7).pack(anchor='w')
    def update(*_):
        i=page.current()
        try:
            p,t=entries[i]
            l,c=layout.get(),chart.get()
            opts=(l,c,mode.get())
            plan=plans(entries,style,{**choices,i:opts})
            group=[(n,r) for n,(parent,r) in enumerate(plan,1) if parent==i]
            pos=min(max(part.current(),0),len(group)-1)
            part['values']=[str(x+1) for x in range(len(group))]
            part.current(pos)
            num,(items,ll,cc)=group[pos]
            paint(canvas,items,s,style)
            choices[i]=opts
            message.set(f'{num}/{len(plan)}장   ·   {style[0]}   /   {ll}   /   {cc}   ·   적용됨'+('   ·   '+t['caption']+'   '+t['unit'] if t else ''))
        except ValueError as e:
            message.set('적용 안 됨 · '+str(e))
    def select(*_):
        l,c,m=(tuple(choices.get(page.current(),('자동','자동')))+('자동',))[:3]
        mode.set(m)
        part.current(0)
        layout.set(l)
        chart.set(c)
        update()
    page.bind('<<ComboboxSelected>>',select)
    for combo in (layout,chart,mode,part): combo.bind('<<ComboboxSelected>>',update)
    ttk.Button(bar,text='닫기',command=w.destroy).pack(side='right')
    select()
    return w
