from pptx.enum.chart import XL_CHART_TYPE as CT,XL_LEGEND_POSITION,XL_TICK_LABEL_POSITION,XL_MARKER_STYLE
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
from pptx.chart.data import CategoryChartData
from pptx.util import Pt,Emu
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from layout import INK,WHITE,LIGHT,fmt,dark,wrap
from records import CHARTS
import re
def rgb(c): return RGBColor.from_string(c[1:])
def unit(v): return Emu(round(v*9525))
def palette(accent): return [dark(accent),'#E08E34','#299D8F','#9667B0','#6985A3','#D76966']
def fill(obj,c):
    obj.fill.solid()
    obj.fill.fore_color.rgb=rgb(c)
def labels(t):
    return [[re.sub(r'\[[^\]]+\]','',t['axis'])]+[s['name'] for s in t['series']]]+[[c]+[fmt(s['values'][i]) for s in t['series']] for i,c in enumerate(t['cats'])]
def add_table(slide,item,font):
    _,x,y,w,h,t,c=item
    data=labels(t)
    rows,cols=len(data),len(data[0])
    table=slide.shapes.add_table(rows,cols,*map(unit,(x,y,w,h))).table
    first=max(w/cols,w*.29)
    widths=[first]+[(w-first)/(cols-1)]*(cols-1)
    for j,width in enumerate(widths): table.columns[j].width=unit(width)
    for i,row in enumerate(data):
        for j,s in enumerate(row):
            cell=table.cell(i,j)
            cell.margin_top=cell.margin_bottom=Pt(0)
            cell.margin_left=cell.margin_right=Pt(5)
            cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            size=21
            while size>11 and len(wrap(s,widths[j]-22,size))*size*1.34>h/rows-3: size-=1
            if len(wrap(s,widths[j]-22,size))*size*1.34>h/rows-2: raise ValueError('표의 긴 항목을 줄이거나 표를 두 개로 나누세요.')
            cell.text='\n'.join(wrap(s,widths[j]-22,size))
            fill(cell,c if not i else LIGHT if i%2 else WHITE)
            for p in cell.text_frame.paragraphs:
                p.alignment=PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
                p.space_before=p.space_after=Pt(0)
                p.font.name=font
                p.font.size=Pt(size*.73)
                p.font.bold=not i
                p.font.color.rgb=rgb(WHITE if not i else INK)

def underlying(t,s):
    from decimal import Decimal
    return [float(Decimal(str(v))/100) if v is not None and t['unit']=='%' else v for v in s['values']]
def add_chart(slide,item,font):
    _,x,y,w,h,t,kind,accent=item
    data=CategoryChartData()
    data.categories=t['cats']
    for s in t['series']: data.add_series(s['name'],underlying(t,s),number_format='0.##%' if t['unit']=='%' else 'General')
    typ=dict(zip(CHARTS[1:-1],[CT.COLUMN_CLUSTERED,CT.BAR_CLUSTERED,CT.LINE_MARKERS,CT.COLUMN_STACKED,CT.PIE]))[kind]
    chart=slide.shapes.add_chart(typ,*map(unit,(x,y,w,h)),data).chart
    chart.has_title=False
    chart.font.name=font
    chart.font.size=Pt(11)
    chart.font.color.rgb=rgb(INK)
    chart.has_legend=len(t['series'])>1 or kind=='구성비'
    if chart.has_legend:
        chart.legend.position=XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout=False
        chart.legend.font.size=Pt(11)
    pal=palette(accent)
    for i,series in enumerate(chart.series):
        c=pal[i]
        if kind=='선':
            series.format.line.color.rgb=rgb(c)
            series.format.line.width=Pt(2.4)
            series.marker.style=XL_MARKER_STYLE.CIRCLE
            series.marker.size=6
            fill(series.marker.format,c)
            series.marker.format.line.color.rgb=rgb(c)
            series.smooth=False
        elif kind=='구성비':
            for j,pt in enumerate(series.points): fill(pt.format,pal[j])
        else:
            fill(series.format,c)
            series.invert_if_negative=False
    if kind!='구성비':
        axis=chart.category_axis
        axis.tick_label_position=XL_TICK_LABEL_POSITION.LOW
        axis.tick_labels.font.size=Pt(10 if len(t['cats'])<=8 else 9)
        chart.value_axis.tick_labels.font.size=Pt(10)
        if t['unit']=='%': chart.value_axis.tick_labels.number_format='0.##%'
        chart.value_axis.has_major_gridlines=True
        chart.value_axis.major_gridlines.format.line.color.rgb=rgb('#D6E0E8')
        chart.value_axis.major_gridlines.format.line.width=Pt(.7)
        vals=[v for s in t['series'] for v in s['values'] if v is not None]
        if kind!='선':
            if min(vals)>=0: chart.value_axis.minimum_scale=0
            if max(vals)<=0 and min(vals)<0: chart.value_axis.maximum_scale=0
        if kind in ('가로막대','세로막대') and len(t['series'])*len(t['cats'])<=8 and max(map(lambda v:len(fmt(v)),vals))<=7:
            plot=chart.plots[0]
            plot.has_data_labels=True
            plot.data_labels.show_value=True
            plot.data_labels.font.size=Pt(11)
            plot.data_labels.font.color.rgb=rgb(INK)
            if t['unit']=='%': plot.data_labels.number_format='0.##%'
            from pptx.enum.chart import XL_LABEL_POSITION
            plot.data_labels.position=XL_LABEL_POSITION.OUTSIDE_END
        if kind=='누적': chart.plots[0].overlap=100
        if kind=='가로막대': axis.reverse_order=True
    else:
        plot=chart.plots[0]
        plot.has_data_labels=True
        plot.data_labels.show_value=False
        plot.data_labels.show_percentage=True
        from pptx.enum.chart import XL_LABEL_POSITION
        plot.data_labels.position=XL_LABEL_POSITION.OUTSIDE_END
        plot.data_labels.font.size=Pt(11)
    chart_el=chart._chartSpace.find(qn('c:chart'))
    gap=chart_el.find(qn('c:dispBlanksAs'))
    if gap is None:
        gap=OxmlElement('c:dispBlanksAs')
        chart_el.insert_element_before(gap,'c:showDLblsOverMax','c:extLst')
    gap.set('val','gap')
