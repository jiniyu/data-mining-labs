# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.util import Emu
import os, html, base64, re
BASE='.'
PPT=os.path.join(BASE,'抖音年轻人情绪数据汇报.pptx')
PNG=os.path.join(BASE,'PPT图表','png')
OUT=os.path.join(BASE,'PPT预览.html')
prs=Presentation(PPT)
SW=prs.slide_width/914400; SH=prs.slide_height/914400
PX=110
def em(v): return (v or 0)/914400
def rgb(c):
    try: return '#'+str(c)
    except Exception: return '#000000'
slides=[]
for i,s in enumerate(prs.slides,1):
    parts=[]
    for sh in s.shapes:
        l,t,w,h=[em(x) for x in (sh.left,sh.top,sh.width,sh.height)]
        if sh.shape_type==13 or sh.__class__.__name__=='Picture':
            img=sh.image
            fn=None
            for f in os.listdir(PNG):
                if os.path.getsize(os.path.join(PNG,f))==len(img.blob): fn=f; break
            src=os.path.join(PNG,fn) if fn else None
            if src is None:
                src='/tmp/_pic.png'; open(src,'wb').write(img.blob)
            parts.append(f'<img src="file://{src}" style="position:absolute;left:{l*PX}px;top:{t*PX}px;width:{w*PX}px">')
        elif sh.has_text_frame and sh.text_frame.text.strip():
            ps=[]
            for p in sh.text_frame.paragraphs:
                rs=''
                for r in p.runs:
                    sz=r.font.size.pt if r.font.size else 18
                    col='#000'
                    try: col='#'+str(r.font.color.rgb)
                    except Exception: pass
                    fw='700' if r.font.bold else '400'
                    rs+=f'<span style="font-size:{sz*PX/72:.1f}px;color:{col};font-weight:{fw}">{html.escape(r.text)}</span>'
                al=p.alignment
                ta={None:'left',1:'left',2:'center',3:'right'}.get(int(al) if al is not None else None,'left')
                ls=p.line_spacing or 1.0
                ps.append(f'<div style="text-align:{ta};line-height:{ls}">{rs}</div>')
            parts.append(f'<div style="position:absolute;left:{l*PX}px;top:{t*PX}px;width:{w*PX}px">'+''.join(ps)+'</div>')
        else:
            fill='#ffffff'
            try: fill='#'+str(sh.fill.fore_color.rgb)
            except Exception: pass
            parts.append(f'<div style="position:absolute;left:{l*PX}px;top:{t*PX}px;width:{w*PX}px;height:{h*PX}px;background:{fill}"></div>')
    slides.append(f'<div class="sl"><div class="in">{"".join(parts)}</div><div class="no">{i}</div></div>')
doc=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>PPT预览</title><style>
body{{margin:0;background:#e9ebef;font-family:'PingFang SC',sans-serif}}
.sl{{position:relative;width:{SW*PX}px;height:{SH*PX}px;background:#fff;margin:22px auto;box-shadow:0 2px 14px rgba(0,0,0,.15);overflow:hidden}}
.in{{position:absolute;inset:0}}
.no{{position:absolute;right:8px;bottom:6px;font-size:12px;color:#999}}
</style></head><body>{"".join(slides)}</body></html>'''
open(OUT,'w',encoding='utf-8').write(doc)
print('ok',OUT,len(slides))
