from cases12 import CASES,tagged,sample_text,sample_pages
from records import read_source,bind,grounded,excel,number
from engine import render
import font_pair
from pathlib import Path
from openpyxl import Workbook
def make_book(path):
    wb=Workbook()
    wb.remove(wb.active)
    for row in CASES:
        lines=tagged(row).splitlines()
        ws=wb.create_sheet(row[2][:31])
        header=[s.strip() for s in lines[1].split('|')]
        ws.append(header)
        for r in lines[2:]:
            label,*vs=[s.strip() for s in r.split('|')]
            ws.append([label]+[number(v) for v in vs])
            for i,col in enumerate(header[1:],2):
                c=ws.cell(ws.max_row,i)
                if col.endswith('(%)') and c.value is not None:
                    c.value/=100
                    c.number_format='0%'
    wb.save(path)
def produce(folder):
    f=Path(folder)
    make_book(f/'Strategy.xlsx')
    source=excel(f/'Strategy.xlsx')
    pages=sample_pages()
    entries=bind(pages,source,'전략 보고')
    render(entries,f/'Strategy.pptx',['Halifax MMR','#004165','report'],font_pair.PRESETS['default'][0],f,{})
    return source,pages
if __name__=='__main__': produce('evidence')
