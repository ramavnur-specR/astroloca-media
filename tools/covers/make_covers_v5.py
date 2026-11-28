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
def fit(d,lines,maxw,start=96):
    s=start
    while s>40 and max(d.textlength(l,font=F(CR,s)) for l in lines)>maxw: s-=2
    return s
def cover(v,out):
    fr=Image.open(v['frame']).convert('RGB'); W,H=fr.size
    cw=W; ch=int(cw*16/9)
    if ch>H: ch=H; cw=int(ch*9/16)
    c=fr.crop((W//2-cw//2,0,W//2+cw//2,ch)).resize((1080,1920),Image.LANCZOS)
    c=c.filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2)).convert('RGBA')
    hook=v['hook']; d0=ImageDraw.Draw(c)
    hs=fit(d0,hook,860-80)
    # card anchored to the bottom of the 3:4 grid crop so it sits below the chin
    x0,x1=110,970; y1=v.get('y1',1660); y0=y1-(195+len(hook)*int(hs*1.12)+45)
    assert y0>=240 and y1<=1680, (y0,y1)
    sh=Image.new('RGBA',c.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0+6,y0+14,x1+6,y1+14),radius=30,fill=(0,0,0,110))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(c)
    d.rounded_rectangle((x0,y0,x1,y1),radius=30,fill=NAVY)
    d.rounded_rectangle((x0+16,y0+16,x1-16,y1-16),radius=20,outline=GOLD,width=3)
    if v['sym']=='PLUTO': draw_pluto(d,540,y0+38,58,GOLD)
    else:
        f=F(DJ,64); bb=d.textbbox((0,0),v['sym'],font=f)
        d.text((540-(bb[0]+bb[2])/2, y0+40-bb[1]), v['sym'], font=f, fill=GOLD)
    kf=F(CR,36); k=v['title']; tw=d.textlength(k,font=kf); d.text(((1080-tw)/2,y0+122),k,font=kf,fill=GOLD)
    d.line((540-140,y0+176,540-20,y0+176),fill=GOLD,width=2); d.line((540+20,y0+176,540+140,y0+176),fill=GOLD,width=2)
    hf=F(CR,hs); y=y0+195
    for l in hook:
        tw=d.textlength(l,font=hf); d.text(((1080-tw)/2,y),l,font=hf,fill=PARCH); y+=int(hs*1.12)
    c.convert('RGB').save(out,quality=92); print(out,'hook size',hs,'card',y0,y1)
spec=json.load(open(sys.argv[1])); os.makedirs(sys.argv[2],exist_ok=True)
for k,v in spec.items(): cover(v,f"{sys.argv[2]}/{k}_cover.jpg")
