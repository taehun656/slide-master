import tkinter as tk
from tkinter import ttk,messagebox as mb
from records import LAYOUTS,CHARTS
from layout import scene,INK,LIGHT
from native import palette,labels
def paint(canvas,items,s):
    canvas.delete('all')
    def rect(x,y,w,h,c): canvas.create_rectangle(x*s,y*s,(x+w)*s,(y+h)*s,fill=c,outline='')
    def line(x,y,x2,y2,c): canvas.create_line(x*s,y*s,x2*s,y2*s,fill=c,width=2)
    def text(x,y,v,size,c,b=False):
        canvas.create_text(x*s,y*s,anchor='sw',text=v,fill=c,font=('Malgun Gothic',-max(7,round(size*s)),'bold' if b else 'normal'))
    for it in items:
        if it[0] in ('special','more','heat'):
            from preview12 import plot
            plot(canvas,it,s,rect,text,line)
        if it[0]=='rect': rect(*it[1:])
        if it[0]=='text': text(*it[1:])
        if it[0]=='poly': canvas.create_polygon(*[v*s for pt in it[1] for v in pt],fill=it[2])
        if it[0]=='table':
            _,x,y,w,h,t,accent=it
            rows=labels(t)
            rowh=h/len(rows)
            for i,row in enumerate(rows):
                rect(x,y+i*rowh,w,rowh,accent if not i else LIGHT if i%2 else 'white')
                for j,v in enumerate(row): text(x+10+j*w/len(row),y+(i+.65)*rowh,v[:15],16,'white' if not i else INK)
        if it[0]!='chart': continue
        _,x,y,w,h,t,kind,accent=it
        pal=palette(accent)
        series=t['series']
        n=len(t['cats'])
        if kind=='구성비':
            angle=0
            for j,v in enumerate(series[0]['values']):
                canvas.create_arc((x+30)*s,(y+20)*s,(x+h-30)*s,(y+h-40)*s,start=angle,extent=min(359.99,3.6*v),fill=pal[j],outline='white')
                angle+=3.6*v
                text(x+h-20,y+55+43*j,t['cats'][j]+' '+str(v)+'%',17,pal[j])
            continue
        vals=[v for a in series for v in a['values'] if v is not None]
        low=min([0]+vals)
        high=max([0]+vals)
        if kind=='누적': high=max(sum(a['values'][j] for a in series) for j in range(n))
        span=high-low or 1
        h-=65
        for i,a in enumerate(series):
            text(x+10+i*w/len(series),y+h+60,a['name'][:16],15,pal[i],True)
        if kind=='가로막대':
            x+=174
            w-=184
            zero=x-low*w/span
            line(zero,y,zero,y+h,INK)
            for j,v in enumerate(t['cats']):
                text(x-173,y+(j+.65)*h/n,v[:11],15,INK)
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
                if not i: text(mid-23,y+h+28,t['cats'][j][:8],14,INK)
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

def open_preview(app,entries,style,choices):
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
            items,ll,cc=scene(p,t,style,i+1,len(entries),l,c)
            paint(canvas,items,s)
            choices[i]=(l,c)
            message.set(f'{style[0]}   /   {ll}   /   {cc}   ·   적용됨'+('   ·   '+t['caption']+'   '+t['unit'] if t else ''))
        except ValueError as e:
            message.set('적용 안 됨 · '+str(e))
    def select(*_):
        l,c=choices.get(page.current(),('자동','자동'))
        layout.set(l)
        chart.set(c)
        update()
    page.bind('<<ComboboxSelected>>',select)
    for combo in (layout,chart): combo.bind('<<ComboboxSelected>>',update)
    ttk.Button(bar,text='닫기',command=w.destroy).pack(side='right')
    select()
    return w
