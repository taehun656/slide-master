import re,json,zipfile,tempfile,shutil
from pathlib import Path
from defusedxml import ElementTree as ET
from html import escape
import font_pair,slide_copy
from svg_to_pptx import create_pptx_with_native_svg
from svg_to_pptx.pptx_package import builder
# Studio keeps temporary outputs private. Never widen their Windows ACLs.
builder._relax_output_permissions=lambda path: []
from pptx import Presentation

def extract(path):
    if path.stat().st_size>20_000_000: raise ValueError('입력 파일은 20MB 이하만 가능합니다.')
    if path.suffix.lower() in ('.txt','.md','.csv'): return path.read_text(encoding='utf-8-sig')
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist())>60_000_000: raise ValueError('압축 해제 크기 초과')
        def node(name): return ET.fromstring(z.read(name))
        def runs(n): return ''.join(t.text or '' for t in n.iterfind('.//{*}t'))
        if path.suffix.lower()=='.xlsx':
            pool=[runs(i) for i in node('xl/sharedStrings.xml')] if 'xl/sharedStrings.xml' in z.namelist() else []
            lines=[]
            for name in sorted(z.namelist()):
                if not re.fullmatch('xl/worksheets/sheet[0-9]+.xml',name): continue
                lines.append(name)
                for row in node(name).iterfind('.//{*}row'):
                    fields=[]
                    for c in row.iterfind('{*}c'):
                        v=c.findtext('{*}v','')
                        if c.get('t')=='s': v=pool[int(v)]
                        if c.get('t')=='inlineStr': v=runs(c)
                        fields.append(c.get('r','')+'='+v)
                    lines.append('  '.join(fields))
            return '\n'.join(lines)
        names=['word/document.xml'] if path.suffix.lower()=='.docx' else sorted([s for s in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',s)],key=lambda s:int(re.search(r'\d+',s)[0]))
        return '\n'.join(runs(p) for n in names for p in node(n).iterfind('.//{*}p'))

def parse(s):
    d=json.loads(re.sub(r'^~~~(?:json)?\s*|\s*~~~$','',s.strip().replace(chr(96)*3,'~~~')))
    if not isinstance(d,list) or not 1<=len(d)<=12: raise ValueError('1~12장 배열이 필요합니다.')
    for page in d:
        if not isinstance(page,dict) or not isinstance(page.get('title'),str) or not isinstance(page.get('points'),list) or not 1<=len(page['points'])<=4: raise ValueError('제목과 본문 1~4개를 확인하세요.')
        for i,t in enumerate([page['title']]+page['points']):
            if not isinstance(t,str) or not t.strip() or len(t)>(86 if i==0 else 220) or re.search(r'[\x00-\x1f\ud800-\udfff]',t): raise ValueError('제목 86자, 항목 220자 이내 한 줄로 작성하세요.')
    return d

def polish(s):
    for old,new in slide_copy.REDUCTIONS.items():
        changed=s.replace(old,new)
        if slide_copy.allowed(s,changed): return changed
    return s


from layout import plans
import strategy
from native import add_chart,add_table,underlying
import os
def compose(entries,style,choices):
    return [s for _,s in plans(entries,style,choices)]
def render(entries,path,style,pair,root,choices):
    head,hw,body,bw=pair
    head=font_pair.resolve(head,hw) or '맑은 고딕'
    body=font_pair.resolve(body,bw) or '맑은 고딕'
    import typography
    typography.configure(head,body)
    scenes=compose(entries,style,choices)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        files=[]
        for i,(items,_,_) in enumerate(scenes,1):
            out=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">']
            for item in items:
                if item[0]=='special':
                    data=escape(json.dumps(strategy.payload(*item[1:])))
                    out.append(f'<g id="chart" data-pptx-native="chart" data-pptx-json="{data}"><rect width="1" height="1" fill="#FFFFFF"/></g>')
                if item[0]=='rect':
                    _,x,y,w,h,c=item
                    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
                elif item[0]=='text':
                    _,x,y,s,size,c,bold=item
                    family,weight=(head,hw) if bold else (body,bw)
                    out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="{escape(family)}" font-weight="{weight}" fill="{c}">{escape(s)}</text>')
                elif item[0]=='poly':
                    points=' '.join(f'{x},{y}' for x,y in item[1])
                    out.append(f'<polygon points="{points}" fill="{item[2]}"/>')
            f=Path(tmp)/f'{i:02}.svg'
            f.write_text(''.join(out)+'</svg>',encoding='utf8')
            files.append(f)
        dest=Path(tmp)/'slides.pptx'
        create_pptx_with_native_svg(files,dest,canvas_format='ppt169',workers=1,verbose=False,transition=None,use_compat_mode=False,pptx_structure='flat',native_objects=True)
        deck=Presentation(dest)
        if len(deck.slides)!=len(scenes): raise ValueError('슬라이드 수 확인 실패')
        for slide,(items,_,_) in zip(deck.slides,scenes):
            for item in items:
                if item[0]=='chart': add_chart(slide,item,body)
                if item[0] in ('heat','more'): strategy.draw_native(slide,item,body)
                if item[0]=='table': add_table(slide,item,body)
        deck.core_properties.author='Slide Master Studio'
        deck.core_properties.last_modified_by='Slide Master Studio'
        deck.save(dest)
        strategy.tune(dest,scenes)
        from theme14 import bind_theme
        bind_theme(dest,style)
        from check12 import verify
        with zipfile.ZipFile(dest) as z:
            for idx,(ops,_,_) in enumerate(scenes,1):
                for it in ops:
                    if it[0]=='special': verify(z,idx,it[1],it[2])
                    if it[0]=='more': verify(z,idx,it[5],it[6])
        reread=Presentation(dest)
        for slide,(items,_,_) in zip(reread.slides,scenes):
            if any(it[0] in ('special','more') for it in items): continue
            charts=[sh.chart for sh in slide.shapes if sh.has_chart]
            targets=[v[5] for v in items if v[0]=='chart']
            if len(charts)!=len(targets): raise ValueError('차트 개수 오류')
            for c,t in zip(charts,targets):
                if [list(s.values) for s in c.series]!=[underlying(t,s) for s in t['series']]: raise ValueError('차트 원자료 대사 실패')
        with tempfile.NamedTemporaryFile(dir=Path(path).parent,delete=False,suffix='.tmp') as stream: stage=Path(stream.name)
        try:
            shutil.copyfile(dest,stage)
            os.replace(stage,path)
        finally: stage.unlink(missing_ok=True)
