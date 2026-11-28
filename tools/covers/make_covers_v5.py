"""Batch 5+ cover (VISUAL DESIGN — HANDOFF, sec. 2). Full uncropped frame + navy card.
usage: python3 make_covers_v5.py spec.json outdir
spec: {"V01": {"frame": "path.png", "title": "YOUR VENUS", "sym": "♀", "hook": ["line1","line2"], "y0": 1215}}
sym: a glyph (DejaVu Sans), "PLUTO" (drawn), or "✦" (star, for no-planet videos)."""
import json, sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY=(16,24,52); GOLD=(186,150,82); PARCH=(240,228,204)
CR=glob.glob('/usr/share/fonts/**/CrimsonText-SemiBold.ttf',recursive=True)[0]
CRB=glob.glob('/usr/share/fonts/**/CrimsonText-Bold.ttf',recursive=True)[0]
DJ=glob.glob('/usr/share/fonts/**/DejaVuSans.ttf',recursive=True)[0]
F=lambda p,s: ImageFont.truetype(p,s)
def draw_pluto(d,cx,top,s,col):
    w=max(2,int(s*0.075)); r=s*0.40; cy=top+0.42*s
    d.arc((cx-r,cy-r,cx+r,cy+r),0,180,fill=col,width=w)
    rc=s*0.17; ccy=top+0.30*s
    d.ellipse((cx-rc,ccy-rc,cx+rc,ccy+rc),outline=col,width=w)
    d.line((cx,cy+r-w/2,cx,top+1.30*s),fill=col,width=w)
    d.line((cx-0.27*s,top+1.07*s,cx+0.27*s,top+1.07*s),fill=col,width=w)
def layout(d,words_text,maxw,hi=150,lo=70):
    """Hook as big as possible: one line if it fits at >=110px, else best 2-line split."""
    words=words_text.split()
    for sz in range(hi,109,-2):
        if d.textlength(words_text,font=F(CR,sz))<=maxw: return sz,[words_text]
    best=(0,None)
    for i in range(1,len(words)):
        ls=[' '.join(words[:i]),' '.join(words[i:])]
        for sz in range(hi,lo-1,-2):
            if max(d.textlength(l,font=F(CR,sz)) for l in ls)<=maxw:
                if sz>best[0] or (sz==best[0] and abs(len(ls[0])-len(ls[1]))<best[2]): best=(sz,ls,abs(len(ls[0])-len(ls[1])))
                break
    return best[0],best[1]
def head_top(img):
    a=np.asarray(img.convert('RGB')).astype(float)
    wall=a[60:120].reshape(-1,3).mean(0)
    rows=(np.abs(a[:,380:700]-wall).sum(2)>60).mean(1)
    return next(y for y in range(150,1900) if rows[y]>0.08)
BRIGHT_GOLD=(236,194,92)
def series_block(c,v,head_top,ssz=160,tsz=102,stroke=4,embolden=2):
    """One row: big symbol left, YOUR X right. Bright gold, thin crisp navy outline, no blur.
    Same size on every cover; sits above the head, may overlap the top of the head on close-ups."""
    d=ImageDraw.Draw(c); tf=F(CRB,tsz); t=v['title']; gap=18
    sp=int(tsz*0.02); tw=sum(d.textlength(ch,font=tf) for ch in t)+sp*(len(t)-1)
    rowh=ssz; top=max(262, head_top-rowh-30); cy=top+rowh/2
    total=ssz+gap+tw; x=540-total/2
    print('  series row width',int(total))
    if v['sym']=='PLUTO':
        draw_pluto(d,x+ssz/2,top,ssz*0.75,NAVY); draw_pluto(d,x+ssz/2,top,ssz*0.75,BRIGHT_GOLD)
    else:
        f=F(DJ,ssz); bb=d.textbbox((0,0),v['sym'],font=f,stroke_width=stroke)
        p=(x+ssz/2-(bb[0]+bb[2])/2, cy-(bb[1]+bb[3])/2)
        d.text(p, v['sym'], font=f, fill=NAVY, stroke_width=stroke+embolden, stroke_fill=NAVY)
        d.text(p, v['sym'], font=f, fill=BRIGHT_GOLD, stroke_width=embolden, stroke_fill=BRIGHT_GOLD)
    x+=ssz+gap; tb=d.textbbox((0,0),'YOUR',font=tf); ty=cy-(tb[1]+tb[3])/2; xs=[]
    for ch in t: xs.append(x); x+=d.textlength(ch,font=tf)+sp
    for col,sw in ((NAVY,stroke+embolden),(BRIGHT_GOLD,embolden)):   # all outline first, then all gold
        for ch,xx in zip(t,xs): d.text((xx,ty),ch,font=tf,fill=col,stroke_width=sw,stroke_fill=col)
def cover(v,out):
    fr=Image.open(v['frame']).convert('RGB'); W,H=fr.size
    cw=W; ch=int(cw*16/9)
    if ch>H: ch=H; cw=int(ch*9/16)
    c=fr.crop((W//2-cw//2,0,W//2+cw//2,ch)).resize((1080,1920),Image.LANCZOS)
    ht=v.get('head_top') or head_top(c)
    c=c.filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2)).convert('RGBA')
    series_block(c,v,ht)
    d0=ImageDraw.Draw(c)
    x0,x1=60,1020; pad=44
    hook=' '.join(v['hook']) if isinstance(v['hook'],list) else v['hook']
    hs,lines=layout(d0,hook,(x1-x0)-2*pad)
    lh=int(hs*1.02)
    y1=v.get('y1',1660); y0=y1-(34+len(lines)*lh+34)
    sh=Image.new('RGBA',c.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0+6,y0+14,x1+6,y1+14),radius=30,fill=(0,0,0,110))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(c)
    d.rounded_rectangle((x0,y0,x1,y1),radius=30,fill=NAVY)
    d.rounded_rectangle((x0+14,y0+14,x1-14,y1-14),radius=20,outline=GOLD,width=3)
    hf=F(CR,hs); y=y0+34
    for l in lines:
        tw=d.textlength(l,font=hf); d.text(((1080-tw)/2,y-hs*0.12),l,font=hf,fill=PARCH); y+=lh
    c=c.convert('RGB'); c.save(out,quality=92)
    c.crop((0,240,1080,1680)).save(out.replace('_cover','_grid'),quality=90)
    print(out,'head',ht,'hook',hs,'px',len(lines),'line(s), card',y0,y1)
spec=json.load(open(sys.argv[1])); os.makedirs(sys.argv[2],exist_ok=True)
for k,v in spec.items(): cover(v,f"{sys.argv[2]}/{k}_cover.jpg")
