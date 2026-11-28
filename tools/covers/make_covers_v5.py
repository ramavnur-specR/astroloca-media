"""Batch 5+ cover (VISUAL DESIGN — HANDOFF, sec. 2). Full uncropped frame + navy card.
usage: python3 make_covers_v5.py spec.json outdir
spec: {"V01": {"frame": "path.png", "title": "YOUR VENUS", "sym": "♀", "hook": ["line1","line2"], "y0": 1215}}
sym: a glyph (DejaVu Sans), "PLUTO" (drawn), or "✦" (star, for no-planet videos)."""
import json, sys, os, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY=(16,24,52); GOLD=(186,150,82); PARCH=(240,228,204)
CR=glob.glob('/usr/share/fonts/**/CrimsonText-SemiBold.ttf',recursive=True)[0]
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
def cover(v,out):
    fr=Image.open(v['frame']).convert('RGB'); W,H=fr.size
    cw=W; ch=int(cw*16/9)
    if ch>H: ch=H; cw=int(ch*9/16)
    c=fr.crop((W//2-cw//2,0,W//2+cw//2,ch)).resize((1080,1920),Image.LANCZOS)
    c=c.filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2)).convert('RGBA')
    d0=ImageDraw.Draw(c)
    x0,x1=60,1020; pad=44
    hook=' '.join(v['hook']) if isinstance(v['hook'],list) else v['hook']
    hs,lines=layout(d0,hook,(x1-x0)-2*pad)
    lh=int(hs*1.02)
    head=30+34+14            # top pad + small symbol/title row + gap
    y1=v.get('y1',1660); y0=y1-(head+len(lines)*lh+30)
    assert y0>=240, y0
    sh=Image.new('RGBA',c.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0+6,y0+14,x1+6,y1+14),radius=30,fill=(0,0,0,110))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(c)
    d.rounded_rectangle((x0,y0,x1,y1),radius=30,fill=NAVY)
    d.rounded_rectangle((x0+14,y0+14,x1-14,y1-14),radius=20,outline=GOLD,width=3)
    # small row: symbol + series title, centred
    kf=F(CR,30); k=v['title']; tw=d.textlength(k,font=kf); sy=y0+30; gap=14; ssz=30
    total=ssz+gap+tw; sx=540-total/2
    if v['sym']=='PLUTO': draw_pluto(d,sx+ssz/2,sy+2,ssz*0.8,GOLD)
    else:
        f=F(DJ,ssz); bb=d.textbbox((0,0),v['sym'],font=f)
        d.text((sx+ssz/2-(bb[0]+bb[2])/2, sy+17-(bb[1]+bb[3])/2), v['sym'], font=f, fill=GOLD)
    kb=d.textbbox((0,0),k,font=kf)
    d.text((sx+ssz+gap, sy+17-(kb[1]+kb[3])/2), k, font=kf, fill=GOLD)
    hf=F(CR,hs); y=y0+head
    for l in lines:
        tw=d.textlength(l,font=hf); d.text(((1080-tw)/2,y-hs*0.12),l,font=hf,fill=PARCH); y+=lh
    c.convert('RGB').save(out,quality=92); print(out,'hook',hs,'px',len(lines),'line(s), card',y0,y1)
spec=json.load(open(sys.argv[1])); os.makedirs(sys.argv[2],exist_ok=True)
for k,v in spec.items(): cover(v,f"{sys.argv[2]}/{k}_cover.jpg")
