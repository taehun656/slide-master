from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import io,base64
from preview import paint
from layout import plans
from sources import powershell
import records
def uri(data):return 'data:image/png;base64,'+base64.b64encode(data).decode()
@lru_cache(100)
def font(size,b):return ImageFont.truetype('malgunbd.ttf' if b else 'malgun.ttf',size)
class Surface:
    def __init__(self):
        self.im=Image.new('RGB',(1280,720),'white');self.d=ImageDraw.Draw(self.im)
    def delete(self,*a):pass
    def create_rectangle(self,x,y,u,v,**k):self.d.rectangle((min(x,u),min(y,v),max(x,u),max(y,v)),fill=k['fill'])
    def create_line(self,*p,**k):self.d.line(p,**k)
    def create_text(self,x,y,text,fill,font:tuple,**k):
        self.d.text((x,y),str(text),fill=fill,font=globals()['font'](-font[1],font[2]=='bold'),anchor='ls')
    def create_polygon(self,*pts,**k):self.d.polygon(pts,**k)
    def create_arc(self,*pts,start,extent,**k):self.d.pieslice(pts,-start-extent,-start,**k)
    def create_oval(self,*pts,**k):self.d.ellipse(pts,**k)
def image(items,style,small=False):
    surface=Surface();paint(surface,items,1,style)
    im=surface.im.resize((480,270)) if small else surface.im
    buf=io.BytesIO();im.save(buf,'PNG');return uri(buf.getvalue())
def example(style,i):
    tab=records.matrix(['기간|매출(억원)','상반기|35','하반기|54'], '매출 현황')[0]
    p={'title':['경영 현황과 실행 과제','판매 실적과 주요 과제','성장 전략과 실행 계획'][i%3],'points':['운영 효율 개선','신규 고객 확보','제품 경쟁력 강화']}
    opts=['표지','차트와 해설','비교'][i%3]
    return image(plans([(p,tab if i%3==1 else None)],style,{0:(opts,'자동')})[0][1][0],style,True)
def screens(path,scenes,style,enabled):
    if enabled:
        try:
            powershell('office.ps1',path,45)
            return [uri(path.with_name(path.name+'.'+str(i+1)+'.png').read_bytes()) for i in range(len(scenes))],'PowerPoint 실제 출력'
        except Exception:pass
    return [image(ops,style) for _,(ops,_,_) in scenes],'엔진 미리보기 · Office와 차이 가능'
