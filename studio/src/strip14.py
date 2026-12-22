from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
folder=Path(sys.argv[1])/'themes'
def compare(name,ids,out,size=550):
    w,h=size,round(size*9/16)
    im=Image.new('RGB',((w+6)*3+6,56+(h+6)*len(ids)),'#DFE6EF')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,im.width,49),fill='#162E45')
    for j,key in enumerate(['Studio','Aspect','RedViolet']):
        x=6+j*(w+6)
        d.text((x+10,10),['Studio 1.4','PowerPoint   /   Aspect','PowerPoint   /   Red Violet'][j],fill='white',font=ImageFont.truetype('malgunbd.ttf',20))
        for i,num in enumerate(ids):
            png=Image.open(folder/f'{name}-{key}{num}.png')
            im.paste(png.resize((w,h),Image.Resampling.LANCZOS),(x,56+i*(h+6)))
    im.save(folder/(out+'.png'))
for name in sys.argv[2:]:
    if name=='Strategy':
        for i,nums in enumerate([[1,2,3],[4,5,6],[7,8,9],[10,11,12]]):
            compare(name,nums,'Compare'+str(i+1))
        compare(name,[1,2,3,8,11],'Overview',420)
    else:compare(name,range(1,7) if name!='quarter' else range(1,4),name+'-compare',395)
