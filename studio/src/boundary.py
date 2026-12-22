"""Offline synthetic stress fixture. No network or account required."""
from pathlib import Path
from openpyxl import Workbook
from records import excel,bind
from engine import render
import json
def produce(folder,style,pair):
    w=Workbook()
    a=w.active
    a.title='월별 성과'
    a.append(['기간','수도권(억원)','중부권(억원)','영남권(억원)','호남권(억원)'])
    for i in range(1,9):a.append([str(i)+'월',i*3-10,None if i==4 else 7-i,0 if i==3 else 3*i,i-10])
    b=w.create_sheet('장기 프로젝트별 정산')
    b.append(['대상 지역별 공급 계약','계획(백만원)','실적(백만원)','비용(백만원)','손익(백만원)'])
    for i in range(12):b.append(['지역별 장기 공급 계약 이행 및 고객사 정산 기준 구분 '+str(i+1),100+i,None if i==2 else i-8,58+i,-9+i])
    c=w.create_sheet('분기 수주')
    c.append(['기간','계약(건)'])
    c.append(['상반기',15])
    c.append(['하반기',29])
    w.save(folder/'Boundary.xlsx')
    note='월별 손익은 계약 기간과 정산 시점에 따라 달라집니다. 해당 권역에서 확인한 원자료만 포함하고 아직 집계되지 않은 비용은 별도로 확인한 뒤 반영합니다. '
    points=[a+' '+note*2 for a in ['수도권','중부권','영남권','호남권']]
    pages=[dict(title='지역별 월별 손익 추이와 계약 이행 시점을 함께 고려한 수익성 검토 및 미집계 항목의 후속 관리 방안',points=points),dict(title='장기 공급 계약 정산 기준과 고객사별 손익',points=['미집계 금액은 빈칸으로 유지합니다.']),dict(title='수주 증가',points=['상반기 15건','하반기 29건'])]
    source=excel(folder/'Boundary.xlsx')
    (folder/'Boundary.json').write_text(json.dumps(pages,ensure_ascii=False),encoding='utf8')
    render(bind(pages,source,'월별 성과'),folder/'Boundary.pptx',style,pair,folder,{})
    return source,pages
