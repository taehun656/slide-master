"""Measure against installed Windows faces at the same 96 dpi as the SVG scene."""
import ctypes as ct
from ctypes import wintypes as wt
from functools import lru_cache
import re
gdi=ct.WinDLL('gdi32')
gdi.CreateCompatibleDC.restype=wt.HDC
gdi.CreateFontW.restype=wt.HANDLE
gdi.SelectObject.restype=wt.HANDLE
gdi.SelectObject.argtypes=[wt.HDC,wt.HANDLE]
gdi.GetTextExtentPoint32W.argtypes=[wt.HDC,wt.LPCWSTR,ct.c_int,ct.POINTER(wt.SIZE)]
gdi.DeleteObject.argtypes=[wt.HANDLE]
dc=gdi.CreateCompatibleDC(None)
faces=('맑은 고딕','맑은 고딕')
def configure(head,body):
    global faces
    faces=head,body
@lru_cache(maxsize=18000)
def measured(s,name,b):
    font=gdi.CreateFontW(-100,0,0,0,700 if b else 400,0,0,0,1,0,0,0,0,name)
    old=gdi.SelectObject(dc,font)
    try:
        size=wt.SIZE()
        if not gdi.GetTextExtentPoint32W(dc,s,len(s.encode('utf-16le'))//2,ct.byref(size)):raise ValueError('글자 폭을 측정하지 못했습니다.')
        return size.cx/100
    finally:
        gdi.SelectObject(dc,old)
        gdi.DeleteObject(font)
def width(s,size,b=False):
    return measured(s,faces[0 if b else 1],b)*size*1.055
def wrap(s,w,size,b=False):
    # Prefer word boundaries. Balance the last two lines to avoid orphan words.
    if width(s,size,b)<=w:return [s]
    words=[]
    for word in s.split():
        while width(word,size,b)>w:
            end=max(1,next((i-1 for i in range(1,len(word)+1) if width(word[:i],size,b)>w),len(word)))
            if end<len(word) and word[end] in '.,)%]':end=max(1,end-1)
            words.append(word[:end])
            word=word[end:]
        if word:words.append(word)
    rows=[]
    line=[]
    for word in words:
        if line and width(' '.join(line+[word]),size,b)>w:
            rows.append(line)
            line=[]
        line.append(word)
    if line:rows.append(line)
    if len(rows)>1:
        a,z=rows[-2:]
        while len(a)>1 and width(' '.join(z),size,b)<w*.53 and width(' '.join([a[-1]]+z),size,b)<=w:
            if width(' '.join(a[:-1]),size,b)<w*.36:break
            z.insert(0,a.pop())
    return [' '.join(r) for r in rows]
def fit(s,w,h,sz,b=False,minimum=18):
    for k in range(sz,minimum-1,-1):
        rows=wrap(s,w,k,b)
        if len(rows)*k*1.33<=h:return k,rows
    raise OverflowError('문구를 다음 장으로 분리합니다.')
