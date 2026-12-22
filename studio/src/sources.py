"""Only local extraction. Each record retains its source and location."""
import re,io,csv,subprocess,os,zipfile,tempfile
from pathlib import Path
from decimal import Decimal
from PIL import Image
from defusedxml import ElementTree as ET
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from records import matrix
BASE=Path(__file__).resolve().parent
def powershell(script,file,timeout=35):
    return subprocess.run([str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'),'-NoProfile','-NonInteractive','-File',str(BASE/script),str(file.resolve())],capture_output=True,timeout=timeout,creationflags=subprocess.CREATE_NO_WINDOW,check=True).stdout.decode('utf8').strip()

def extract(path,name):
    rows=[]; tables=[]; warnings=[]; keys={}
    def add(where,text):
        text=' '.join(str(text).split())
        if text:
            if len(text)>2500 or len(rows)>=1500:raise ValueError('문단 2,500자 또는 자료 1,500행 초과. 나눠서 추가하세요.')
            rows.append([name+' · '+where,text])
    def grid(title,data,locations):
        if not data:return
        if len(data)>500 or max(map(len,data))>30:raise ValueError('표는 500행 × 30열까지 지원합니다.')
        width=max(map(len,data))
        data=[r+['']*(width-len(r)) for r in data]
        for loc,r in zip(locations,data):add(loc,' | '.join(r))
        if len(data)<3 or width<2:return
        for loc,r in zip(locations[1:],data[1:]):
            for k,v in enumerate(r[1:],1):
                if r[0] and data[0][k] and re.fullmatch(r'[+-]?[\d,.]+%?',v):
                    keys.setdefault((data[0][k],r[0]),[]).append((str(Decimal(v.rstrip('%').replace(',','')).normalize())+('%' if v.endswith('%') else ''),loc))
        try:
            if any('|' in c for r in data for c in r):raise ValueError('셀 내부 구분자')
            for t in matrix(['|'.join(r) for r in data],title[:70]):
                tables.append((t,list(range(len(rows)-len(data),len(rows)))))
        except ValueError as e:warnings.append(title+' · 표 자동 연결 제외, 원문만 사용 · '+str(e))
    def ocr(im,loc):
        try:
            im.thumbnail((3600,3600))
            with tempfile.TemporaryDirectory(dir=path.parent) as td:
                f=Path(td)/'scan.png';im.convert('RGB').save(f)
                text=powershell('ocr.ps1',f)
            if not text:raise ValueError()
            for i,line in enumerate(text.splitlines(),1):add(loc+f' OCR {i}행',line)
            warnings.append(loc+' Windows OCR · 인식한 숫자를 원본과 대조하세요.')
        except Exception:warnings.append(loc+' OCR 실패 · Windows OCR 언어 팩 및 이미지 상태를 확인하세요.')
    ext=path.suffix.lower()
    if ext in ('.xlsx','.docx','.pptx'):
        with zipfile.ZipFile(path) as z:
            if sum(i.file_size for i in z.infolist())>60_000_000 or len(z.infolist())>3000:raise ValueError('압축 해제 60MB 또는 파일 수 한도 초과')
            if ext=='.docx':
                doc=ET.fromstring(z.read('word/document.xml'))
                for i,p in enumerate(doc.iterfind('.//{*}p'),1):add(f'{i}문단',''.join(t.text or '' for t in p.iterfind('.//{*}t')))
            if ext=='.pptx':
                from pptx import Presentation
                for i,slide in enumerate(Presentation(path).slides,1):
                    if slide._element.get('show')=='0':warnings.append(f'숨긴 {i}장 제외');continue
                    for j,s in enumerate(slide.shapes,1):
                        if s.has_text_frame:
                            for n,para in enumerate(s.text_frame.paragraphs,1):add(f'{i}장 {j}번 {n}문단',para.text)
                        if s.has_table:
                            for n,r in enumerate(s.table.rows,1):add(f'{i}장 표{j} {n}행',' | '.join(c.text for c in r.cells))
                        if s.has_chart:warnings.append(f'{i}장 내장 차트 제외 · Excel을 추가하세요.')
        if ext=='.xlsx':
            wb=load_workbook(path,data_only=True,keep_links=False)
            try:
                for ws in wb.worksheets:
                    if ws.sheet_state!='visible':warnings.append('숨김 시트 제외');continue
                    if ws.max_row>500 or ws.max_column>30:raise ValueError('시트당 500행 × 30열까지 지원합니다.')
                    hidden={i for c in ws.column_dimensions.values() if c.hidden for i in range(c.min,c.max+1)}
                    cols=[i for i in range(1,ws.max_column+1) if i not in hidden]
                    if hidden or any(r.hidden for r in ws.row_dimensions.values()):warnings.append('숨김 행·열 제외')
                    data=[];loc=[]
                    for i in range(1,ws.max_row+1):
                        if ws.row_dimensions[i].hidden:continue
                        r=[]
                        for j in cols:
                            c=ws.cell(i,j);v=c.value
                            if c.data_type=='e':raise ValueError(ws.title+'!'+c.coordinate+' 오류값')
                            if isinstance(v,(int,float)) and '%' in c.number_format:v=format(Decimal(str(v))*100,'f')+'%'
                            r.append('' if v is None else ' '.join(str(v).split()))
                        if any(r):
                            data.append(r);loc.append(ws.title+'!'+','.join(get_column_letter(j)+str(i) for j in cols))
                    grid(ws.title,data,loc)
                warnings.append('저장된 값만 사용 · 수식 미계산과 빈 셀은 결측으로 처리합니다.')
            finally:wb.close()
    elif ext in ('.txt','.md','.csv'):
        text=path.read_text(encoding='utf-8-sig')
        if ext=='.csv':
            data=list(csv.reader(io.StringIO(text)))
            grid(Path(name).stem,data,[str(i+1)+'레코드' for i in range(len(data))])
        else:
            for i,l in enumerate(text.splitlines(),1):add(str(i)+'행',l)
    elif ext=='.pdf':
        import pypdfium2 as pdf
        with pdf.PdfDocument(str(path)) as doc:
            if len(doc)>30:raise ValueError('PDF 30쪽까지 지원합니다.')
            for i,page in enumerate(doc,1):
                layer=page.get_textpage()
                text=layer.get_text_bounded().strip()
                if text:
                    for j,line in enumerate(text.splitlines(),1):add(f'{i}쪽 {j}행',line)
                else:
                    scale=min(2.5,3200/max(page.get_size()))
                    ocr(page.render(scale=scale).to_pil(),f'{i}쪽')
            warnings.append('PDF 표는 읽기 순서대로 텍스트 추출 · 열 연결과 혼합 이미지 인식은 지원하지 않습니다.')
    elif ext in ('.png','.jpg','.jpeg','.bmp','.webp'):
        with Image.open(path) as im:
            if im.width*im.height>24000000:raise ValueError('이미지 2,400만 화소 초과')
            ocr(im,'이미지')
    else:raise ValueError('지원하지 않는 파일 형식')
    if not rows:raise ValueError('읽을 수 있는 내용 없음 · '+' '.join(warnings))
    return dict(name=name,rows=rows,tables=tables,warnings=list(dict.fromkeys(warnings)),keys=keys)
