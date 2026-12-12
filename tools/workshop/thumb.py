import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1280,720
FR="/root/.fonts/FrankRuhl.ttf"; HB="/root/.fonts/Heebo.ttf"
NAVY=(20,27,51); PARCH=(243,230,203); GOLD=(236,194,92)
def font(path,size,wght):
    f=ImageFont.truetype(path,size,layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
def make(src,title,out,lines=None):
    fr=Image.open(src).convert("RGB")
    s=1.15; fr=fr.resize((int(1280*s),int(720*s)),Image.LANCZOS)
    x0=int(640*s-420); y0=12
    bg=fr.crop((x0,y0,x0+W,y0+H))
    # night-sky panel on the right, fading leftwards
    panel=Image.new("RGB",(W,H),NAVY)
    pd=ImageDraw.Draw(panel)
    for y in range(H):  # subtle vertical gradient like the card sky
        t=y/H; c=tuple(int(a*(1-t)+b*t) for a,b in zip((42,63,99),(11,15,31)))
        pd.line([(0,y),(W,y)],fill=c)
    random.seed(len(title))
    for _ in range(70):
        x=random.randint(560,W-10); y=random.randint(10,H-10); r=random.choice([1,1,1,2])
        a=random.randint(120,230); pd.ellipse([x-r,y-r,x+r,y+r],fill=(255,243,214))
    mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask)
    for x in range(W):
        a=0 if x<560 else min(245,int((x-560)/180*245))
        md.line([(x,0),(x,H)],fill=a)
    img=Image.composite(panel,bg,mask)
    d=ImageDraw.Draw(img)
    right=W-56; maxw=600
    words=title.split()
    if lines is None: lines=[title]
    # fit size
    size=130
    while size>50:
        f=font(FR,size,900)
        if all(d.textlength(l,font=f,direction="rtl",language="he")<=maxw for l in lines): break
        size-=4
    lh=int(size*1.08); total=lh*len(lines)
    top=(H-total)//2-40
    for i,l in enumerate(lines):
        w=d.textlength(l,font=f,direction="rtl",language="he")
        x=right-w; y=top+i*lh
        d.text((x+3,y+4),l,font=f,fill=(0,0,0),direction="rtl",language="he")
        d.text((x,y),l,font=f,fill=PARCH,direction="rtl",language="he",stroke_width=0)
    # gold rule with star
    yr=top+total+28
    d.line([(right-maxw*0.62,yr),(right-maxw*0.36,yr)],fill=GOLD,width=3)
    d.line([(right-maxw*0.26,yr),(right,yr)],fill=GOLD,width=3)
    sf=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",34)
    d.text((right-maxw*0.31,yr),"✦",font=sf,fill=GOLD,anchor="mm")
    hf=font(HB,34,600); sub="רם אבנור · אסטרולוגיה טנטרית"
    w=d.textlength(sub,font=hf,direction="rtl",language="he")
    d.text((right-w,yr+22),sub,font=hf,fill=GOLD,direction="rtl",language="he")
    logo=Image.open("/home/claude/astroloca-media/tools/cards/logo_cream.png")
    lw=230; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
    img.paste(logo,(W-lw-40,H-logo.height-30),logo)
    img.save(out,"JPEG",quality=92)
if __name__=="__main__":
    import json
    for j in json.loads(sys.argv[1]): make(**j)
