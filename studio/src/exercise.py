from examples import *
from engine import render
from pathlib import Path
import font_pair
def export(folder,styles,table=table_text):
    folder=Path(folder)
    pair=font_pair.PRESETS['default'][0]
    pages,options=cases(table)
    for name,data,s,opts in [('quarter',bind(prior,prior_text,'분기 실적'),0,{}),('excel',bind(pages,table,'예제'),2,options),('layouts',narrative()[0],1,narrative()[1])]:
        render(data,folder/(name+'.pptx'),styles[s],pair,folder,opts)
if __name__=='__main__':
    export('evidence',[['Halifax','#004165','report'],['Exec','#2E2E38','executive'],['Mckinsey','#0F2A4A','rail']])


def make_input(path):
    from openpyxl import Workbook
    from records import number
    wb=Workbook()
    wb.remove(wb.active)
    for block in table_text.split('\n\n'):
        title,header,*rows=block.splitlines()
        ws=wb.create_sheet(title[2:])
        ws.append([s.strip() for s in header.split('|')])
        for row in rows:
            label,*vals=row.split('|')
            ws.append([label.strip()]+[number(s) for s in vals])
            if '(%)' in header:
                cell=ws.cell(ws.max_row,2)
                cell.value/=100
                cell.number_format='0%'
    wb.save(path)
