"""Local numeric source contract. AI text cannot override a series or its units."""
import csv,re,io,math,zipfile
from decimal import Decimal,InvalidOperation
from datetime import date,datetime
from pathlib import Path
from openpyxl import load_workbook
from svg_to_pptx.native_objects.chart_data import _category_series

LAYOUTS=['자동','표지','요약','KPI','비교','추세','차트와 해설','재무표','프로세스']
CHARTS=['자동','세로막대','가로막대','선','누적','구성비','해제']
MISSING={'','—','–','-','NA','N/A','결측','미집계'}
from cases12 import TYPES
CHARTS+=TYPES
def number(s):
    if s.strip() in MISSING: return None
    s=s.strip()
    if not re.fullmatch(r'[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?',s): raise ValueError('숫자 또는 빈 셀이 필요합니다. '+s[:24])
    d=Decimal(s.replace(',',''))
    if abs(d)>10**13 or len(d.as_tuple().digits)>15 or d.as_tuple().exponent < -8: raise ValueError('지원 정밀도는 유효숫자 15자리 및 소수 8자리입니다.')
    return int(d) if d==int(d) else float(d)

def excel(path):
    if path.stat().st_size>20_000_000: raise ValueError('20MB 이하만 지원합니다.')
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist())>60_000_000: raise ValueError('압축 해제 크기 초과')
    book=load_workbook(path,read_only=True,data_only=True,keep_links=False)
    parts=[]
    try:
        for ws in book.worksheets:
            if ws.sheet_state!='visible': continue
            if (ws.max_row or 1000)>500 or (ws.max_column or 100)>30: raise ValueError('표 모드는 시트당 500행, 30열까지 읽습니다.')
            rows=[]
            for row in ws.iter_rows():
                fields=[]
                for c in row:
                    v=c.value
                    if c.data_type=='e': raise ValueError('Excel 오류 셀을 먼저 확인하세요.')
                    if isinstance(v,datetime): v=v.isoformat(sep=' ') if v.time().isoformat()!='00:00:00' else v.date().isoformat()
                    if isinstance(v,(float,int)) and '%' in (c.number_format or ''): v=format(Decimal(str(v))*100,'f')+'%'
                    t='' if v is None else str(v).strip()
                    if any(x in t for x in '\n\t|'): raise ValueError('셀 내부 줄바꿈·탭·세로줄은 지원하지 않습니다.')
                    fields.append(t)
                if any(fields): rows.append(fields)
            if not rows: continue
            n=max(max(i for i,v in enumerate(r) if v)+1 for r in rows)
            parts.append('# '+ws.title+'\n'+'\n'.join(' | '.join(r[:n]) for r in rows))
    finally: book.close()
    if not parts: raise ValueError('표시 가능한 데이터가 없습니다.')
    return '\n\n'.join(parts)

def matrix(lines,title):
    sep='|' if '|' in lines[0] else '\t' if '\t' in lines[0] else ','
    rows=[[v.strip() for v in row] for row in csv.reader(lines,delimiter=sep)]
    head=rows[0]
    if len(rows)<3 or not 2<=len(head)<=9 or any(len(r)!=len(head) for r in rows):
        raise ValueError('표는 머리글, 범주 2개 이상, 동일한 열 수가 필요합니다. 빈칸은 — 로 적으세요.')
    labels=[r[0] for r in rows[1:]]
    if len(labels)>12: raise ValueError('한 표에 범주를 12개까지 넣으세요.')
    for group in (head,labels):
        if len(set(group))!=len(group) or any(not s or len(s)>36 or s.startswith(('=','@','+','http:','https:','mailto:')) or re.search(r'[\x00-\x1f]',s) for s in group): raise ValueError('머리글과 범주는 고유한 일반 텍스트 1~36자로 지정하세요.')
    from strategy import mapped,kindof
    key=kindof(head[0])
    if not key:
        if len(head)==2 and labels[0]=='계획' and labels[-1] in ('실적','총계'): key='워터폴'
        elif len(head)==4 and labels[-1]=='기준선': key='버블'
        elif len(head)==3 and labels[-1]=='기준선': key='사분면'
        elif len(head)==3 and '매출' in head[1] and '이익률' in head[2] and head[2].endswith('(%)'): key='혼합'
        elif len(head)==3 and '실적' in head[1] and '목표' in head[2]: key='불릿'
        elif len(head)==3 and '하방' in head[1] and '상방' in head[2]: key='토네이도'
    if key: return [mapped(rows,title,key)]
    groups={}
    for j,h in enumerate(head[1:],1):
        m=re.fullmatch(r'(.+?)\s*[\[(]([^()\[\]]{1,12})[\])]',h)
        name,unit=(m[1].strip(),m[2].strip()) if m else (h,'')
        vals=[r[j] for r in rows[1:]]
        active=[v for v in vals if v not in MISSING]
        if not active: raise ValueError(h+' 열에 숫자가 없습니다.')
        if unit and not unit.strip(): raise ValueError('단위가 비어 있습니다.')
        if any(v.endswith('%') for v in active):
            if unit not in ('','%') or not all(v.endswith('%') for v in active): raise ValueError('백분율 단위가 일치하지 않습니다.')
            unit='%'
            vals=[v.removesuffix('%') for v in vals]
        groups.setdefault(unit or '?'+str(j),[]).append({'name':h,'values':[number(v) for v in vals]})
    result=[]
    for u,series in groups.items():
        for start in range(0,len(series),4):
            ss=series[start:start+4]
            unit='단위 미지정' if u.startswith('?') else u
            if all(None not in t['values'] for t in ss): ss=_category_series({'series':ss},labels)
            result.append(dict(axis=head[0],cats=labels,series=ss,unit=unit,caption=title[:48]))
    return result

def read_source(text,title):
    datasets=[]
    narrative=[]
    for block in re.split(r'\n\s*\n',text.strip()):
        lines=[x.strip(' \r') for x in block.splitlines() if x.strip()]
        if not lines: continue
        caption=lines.pop(0)[2:] if lines[0].startswith('# ') else title
        if lines and len(lines)>1 and ('|' in lines[0] or '\t' in lines[0] or (len(lines)>=3 and all(',' in x for x in lines) and re.search(r',\s*-?\d',lines[1]))):
            datasets+=matrix(lines,caption)
        else: narrative+=lines
    return datasets,narrative

def previous(text):
    out=[]
    for metric,unit in [('매출','억원'),('영업이익','억원'),('판매량','개')]:
        pat=rf'{metric}(?:은|는)?\s*1분기\s*([0-9,.-]+)\s*{unit}\s*,\s*2분기\s*([0-9,.-]+)\s*{unit}'
        matches=re.findall(pat,text)
        if len(matches)==1 and all(re.fullmatch(r'[+-]?[0-9,]+(?:[.]\d+)?',v) for v in matches[0]):
            a,b=matches[0]
            out+=matrix([f'기간|{metric}({unit})',f'1분기|{a}',f'2분기|{b}'],metric)
    return out


def table_page(t):
    names=[s['name'] for s in t['series']]
    return dict(title=t['caption'] or names[0],points=[' · '.join(names)[:86]])
def source_pages(text,title):
    tables,lines=read_source(text,title)
    if not tables: tables=previous(text)
    if tables:
        pages=[table_page(t) for t in tables]
        if previous(text) and not re.search(r'[\t|]',text):
            for p,t in zip(pages,tables):
                p['points']=[f"{c} {v}{t['unit']}" for c,v in zip(t['cats'],t['series'][0]['values'])]
        return pages
    lines=lines or ['본문을 입력하세요.']
    return [dict(title=title,points=lines[i:i+4]) for i in range(0,len(lines),4)]
def digits(s):
    return {Decimal(n) for n in re.findall(r'(?<![\d.])-?\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d{3}\b)','',s))}
def grounded(pages,text,title):
    allowed=digits(text+' '+title)
    for page in pages:
        if digits(' '.join([page['title']]+page['points']))-allowed:
            raise ValueError('원자료에서 찾을 수 없는 숫자가 있습니다. 초안을 확인하고 수정하세요.')
def bind(pages,text,title):
    tables,_=read_source(text,title)
    previous_data=[] if tables else previous(text)
    if tables and len(pages)!=len(tables): raise ValueError('표와 초안의 개수가 다릅니다. 로컬 정리로 표별 초안을 만드세요.')
    result=[]
    for i,p in enumerate(pages):
        t=tables[i] if i<len(tables) else None
        if previous_data:
            match=[d for d in previous_data if d['caption'] in p['title']]
            if len(match)==1: t=match[0]
        if t and tables:
            # Keep numbers anchored to this table, not another slide in the same deck.
            raw=' '.join([t['caption'],t['axis'],*t['cats']]+[s['name']+' '+' '.join(str(v) for v in s['values']) for s in t['series']])
            grounded([p],raw,title)
        result.append((p,t))
    return result

def temporal(t):
    return bool(re.search('기간|연도|분기|월별|일자|날짜|year|date|month',t['axis'],re.I)) or all(re.search(r'분기|월$|년$|^20[0-9]{2}[-./]',v) for v in t['cats']) or all(re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?|\d+(?:년|분기|월|일)|Q[1-4]',s) for s in t['cats'])
def choose(p,t,layout,chart):
    if layout not in LAYOUTS or chart not in CHARTS: raise ValueError('지원하지 않는 선택입니다.')
    if chart in TYPES or (chart=='자동' and t and t.get('kind') and layout not in ('재무표','표지','요약','KPI','비교','프로세스')):
        from strategy import validate
        if not t: raise ValueError('전략 분석은 표 데이터를 먼저 넣으세요.')
        return '전략 분석',validate(t,t['kind'] if chart=='자동' else chart)
    if t and t.get('kind') and chart not in ('해제','자동') and (len({s['unit'] for s in t['series']})>1 or t['kind'] in ('버블','사분면','워터폴')):
        raise ValueError('혼합 단위·기준선·워터폴 자료는 일반 차트에 그대로 합칠 수 없습니다.')
    if layout=='자동':
        if t:
            layout='추세' if temporal(t) and len(t['cats'])>=3 else '차트와 해설'
            if chart=='해제' or (max(map(len,t['cats']))*len(t['cats'])>72 and max(map(len,t['cats']))<=8) or max(map(len,t['cats']))>16 or max(len(s['name']) for s in t['series'])>22: layout='재무표'
        elif '표지' in p['title']: layout='표지'
        elif re.search('절차|프로세스|단계|일정|로드맵',p['title']): layout='프로세스'
        elif '비교' in p['title']: layout='비교'
        elif any(digits(a) for a in p['points']): layout='KPI'
        else: layout='요약'
    if not t:
        if layout in ('추세','차트와 해설','재무표') or chart not in ('자동','해제'): raise ValueError('표가 필요한 배치입니다. 첫 줄에 기간 | 매출(억원)을 적고 두 행 이상 입력하세요.')
        return layout,'해제'
    if layout not in ('추세','차트와 해설','재무표'):
        if chart not in ('자동','해제'): raise ValueError('차트에는 추세 또는 차트와 해설 배치를 선택하세요.')
        return layout,'해제'
    if layout=='재무표' or chart=='해제': return '재무표','해제'
    if chart=='자동':
        if t['axis'].endswith('[누적가능]'):
            return choose(p,t,layout,'누적')
        if t['unit']=='%' and len(t['series'])==1 and re.search('구성비|비중|점유율|share',t['series'][0]['name'],re.I):
            try: return choose(p,t,layout,'구성비')
            except ValueError: pass
        chart='가로막대' if max(map(len,t['cats']))>8 else '선' if temporal(t) and len(t['cats'])>=3 else '세로막대'
    ss=t['series']
    if chart in ('누적','구성비'):
        vals=[v for s in ss for v in s['values']]
        if any(v is None or v<0 for v in vals) or any(re.search('합계|총계|소계|누계|전체|total|subtotal',n,re.I) for n in t['cats']+[s['name'] for s in ss]):
            raise ValueError('음수·결측·합계가 포함된 자료는 누적 또는 구성비에 쓸 수 없습니다.')
        if chart=='구성비' and (len(ss)!=1 or t['unit']!='%' or temporal(t) or not math.isclose(sum(vals),100,rel_tol=0,abs_tol=1e-7) or len(vals)>6):
            raise ValueError('구성비는 기간이 아닌 범주 2~6개, 단일 % 계열, 합계 100만 허용합니다.')
        if chart=='누적' and (len(ss)<2 or t['unit'] in ('%','단위 미지정') or not t['axis'].endswith('[누적가능]')):
            raise ValueError('서로 중복되지 않는 합산 가능 항목만 범주 머리글 뒤에 [누적가능]을 붙이세요. 단위가 같은 2개 이상 계열이 필요합니다.')
    if max(map(len,t['cats']))>16 or max(len(s['name']) for s in ss)>22: raise ValueError('긴 범주·계열은 재무표를 사용하세요.')
    if chart in ('세로막대','선','누적') and max(map(len,t['cats']))*len(t['cats'])>72: raise ValueError('범주가 길어 가로막대 또는 재무표가 필요합니다.')
    return layout,chart
