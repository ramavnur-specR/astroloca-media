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
def series_block(c,v,top,bottom):
    """Big gold symbol + bold gold caps title, navy soft halo + faint gold glow, centred in [top,bottom]."""
    S=1.0
    while True:
        ssz=int(130*S); tsz=int(70*S); gap=int(12*S)
        if ssz+gap+tsz<=bottom-top or S<0.5: break
        S-=0.05
    h=ssz+gap+tsz; y=top+(bottom-top-h)/2
    lay=Image.new('RGBA',c.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    if v['sym']=='PLUTO': draw_pluto(d,540,y,ssz*0.78,GOLD+(255,))
    else:
        f=F(DJ,ssz); bb=d.textbbox((0,0),v['sym'],font=f)
        d.text((540-(bb[0]+bb[2])/2, y-bb[1]+(ssz-(bb[3]-bb[1]))/2), v['sym'], font=f, fill=GOLD+(255,))
    tf=F(CRB,tsz); t=v['title']
    # letter-spaced caps
    sp=int(tsz*0.08); w=sum(d.textlength(ch,font=tf) for ch in t)+sp*(len(t)-1); x=540-w/2; ty=y+ssz+gap
    tb=d.textbbox((0,0),'Y',font=tf)
    for ch in t:
        d.text((x,ty-tb[1]),ch,font=tf,fill=GOLD+(255,)); x+=d.textlength(ch,font=tf)+sp
    a=lay.split()[3]
    # soft navy glow (dilated + blurred) so gold reads on the light wall, then a faint warm gold glow
    halo=Image.new('RGBA',c.size,NAVY+(0,)); halo.putalpha(a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(int(14*S))).point(lambda p:min(255,int(p*1.6))))
    glow=Image.new('RGBA',c.size,(240,205,130,0)); glow.putalpha(a.filter(ImageFilter.GaussianBlur(4)).point(lambda p:int(p*0.5)))
    c.alpha_composite(halo); c.alpha_composite(glow); c.alpha_composite(lay)
def cover(v,out):
    fr=Image.open(v['frame']).convert('RGB'); W,H=fr.size
    cw=W; ch=int(cw*16/9)
    if ch>H: ch=H; cw=int(ch*9/16)
    c=fr.crop((W//2-cw//2,0,W//2+cw//2,ch)).resize((1080,1920),Image.LANCZOS)
    ht=v.get('head_top') or head_top(c)
    c=c.filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2)).convert('RGBA')
    series_block(c,v,262,ht-22)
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
