import zipfile,io,math,posixpath
from lxml import etree as ET
from openpyxl import load_workbook
from strategy import facts
from pathlib import Path

def book(z,i):
    def target(part,kind):
        directory,filename=posixpath.split(part)
        rel=ET.fromstring(z.read(directory+'/_rels/'+filename+'.rels'))
        entry=next(q for q in rel if q.get('Type').split('/')[-1] in kind)
        return posixpath.normpath(posixpath.join(directory,entry.get('Target'))).lstrip('/')
    chart=target('ppt/slides/slide'+str(i)+'.xml',('chart','chartEx'))
    data=target(chart,('package',))
    wb=load_workbook(io.BytesIO(z.read(data)),data_only=True)
    return list(wb.active.values),ET.fromstring(z.read(chart))
def expected(t,k):
    cats,names,v=facts(t,k)
    if k in ('산점','버블','사분면'):
        n=len(cats)-int(k!='산점')
        return [[x for row in list(zip(*v))[:n] for x in row]]
    if k=='슬로프': return [[name]+arr for name,arr in zip(names,v)]
    if k=='혼합': v[1]=[q/100 for q in v[1]]
    if k=='파레토': v.append([sum(v[0][:i+1])/sum(v[0]) for i in range(len(cats))])
    return [list(row) for row in zip(cats,*v)]
def same(a,b):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)): return math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b
def verify(z,i,t,k):
    rows,chart=book(z,i)
    expected_rows=expected(t,k)
    if len(rows)-1!=len(expected_rows) or any(len(r)!=len(q) or not all(same(a,b) for a,b in zip(r,q)) for r,q in zip(rows[1:],expected_rows)):
        raise ValueError(f'{i}장 내장 차트 값이 원자료와 다릅니다.')
    return rows,chart
