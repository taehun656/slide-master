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
from typography import wrap,width,fit
from functools import lru_cache
METRIC=re.compile(r'[+-]?\d[\d,]*(?:\.\d+)?\s*(?:%p|%|억원|만원|백만원|명|개|건|원|배|톤)')
def scene(page,table,style,idx,total,layout='자동',chart='자동',mode='자동'):
    from report import report
    chosen,k=choose(page,table,layout,chart)
    if table and layout=='자동' and chart=='자동' and chosen in ('추세','차트와 해설'):
        cats=table['cats']
        biggest=max(width(s,18) for s in cats)
        legends=sum(width(s['name'],18)+65 for s in table['series'])
        if legends>1080 or biggest>345 or len(cats)*len(table['series'])>38:
            chosen,k='재무표','해제'
        elif k in ('세로막대','선') and biggest*len(cats)>990:
            k='가로막대' if len(table['series'])*len(cats)<=20 else '해제'
            if k=='해제':chosen='재무표'
    return report(page,table,style,idx,total,chosen,k,mode)

def plans(entries,style,choices):
    pages=[]
    for parent,(p,t) in enumerate(entries):
        opts=choices.get(parent,('자동','자동'))
        def add(page,table,options):
            try:
                scene(page,table,style,1,1,*options)
                pages.append((parent,page,table,options))
            except OverflowError:
                notes=page['points']
                if table is not None and notes:
                    add(dict(page,points=[]),table,options)
                    add(dict(page,continued=True),None,('요약','자동'))
                elif table and len(table['cats'])>=4 and choose(page,table,*options[:2])[0]=='재무표':
                    mid=len(table['cats'])//2
                    for part in (slice(None,mid),slice(mid,None)):
                        section=dict(table,cats=table['cats'][part],series=[dict(a,values=a['values'][part]) for a in table['series']])
                        add(page,section,('재무표','해제'))
                elif len(notes)>1:
                    mid=(len(notes)+1)//2
                    add(dict(page,points=notes[:mid]),None,options)
                    add(dict(page,points=notes[mid:],continued=True),None,options)
                elif notes and options[0]!='요약':add(page,None,('요약','자동'))
                else: raise ValueError('표나 본문의 긴 항목을 나눠 주세요.')
        add(p,t,opts)
    return [(parent,scene(p,t,style,i+1,len(pages),*opts)) for i,(parent,p,t,opts) in enumerate(pages)]
