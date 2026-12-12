# build_ass.py name  -> reads work/{name}_fix.json : {"trim":[start,end], "cues":[[seg_start, seg_end, "text"], ...]}
import json, sys, re
name=sys.argv[1]
d=json.load(open(f"/home/claude/work/{name}_fix.json"))
t0,t1=d["trim"]
MAX=40
WEAK={"על","של","את","עם","אל","כי","גם","או","זה","זו","אם","לא","הם","הן","היא","הוא","אני","מה","כל","בין","לבין","אבל","וגם","ואת","אז","רק","איך","שבו","יש"}
def split_line(text):
    words=text.split()
    if len(text)<=MAX or len(words)<2: return [text]
    n=max(2,-(-len(text)//MAX))
    import itertools
    best=None
    L=len(words)
    def cost(lines):
        lens=[len(" ".join(x)) for x in lines]
        c=max(lens)*1.0 + (max(lens)-min(lens))*0.3 + 25*len(lines)
        if max(lens)>MAX+4: c+=100
        for x in lines[:-1]:
            last=x[-1]
            if last[-1] in ",.:;?!—": c-=8
            if last in WEAK: c+=10
        if len(lines[-1])==1 and len(lines[-1][0])<5: c+=15
        for x in lines:
            if " ".join(x).count('"')%2: c+=30
        return c
    for k in (n,n+1):
        if k>L: break
        for cuts in itertools.combinations(range(1,L),k-1):
            idx=(0,)+cuts+(L,)
            lines=[words[idx[i]:idx[i+1]] for i in range(k)]
            c=cost(lines)
            if best is None or c<best[0]: best=(c,lines)
    return [" ".join(x) for x in best[1]]
def ts(x):
    x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h}:{m:02d}:{s:05.2f}"
ev=[]
for s,e,text in d["cues"]:
    text=re.sub(r"\s+"," ",text).strip()
    if not text: continue
    parts=split_line(text)
    tot=sum(len(p) for p in parts)
    cur=s
    for p in parts:
        dur=(e-s)*len(p)/tot
        ev.append([cur-t0,cur+dur-t0,p]); cur+=dur
# timing polish: start 0.05 early; hold up to 0.35 s; never overlap next cue
for c in ev: c[0]=max(0,c[0]-0.05)
for i,c in enumerate(ev):
    nxt=ev[i+1][0] if i+1<len(ev) else (t1-t0)
    c[1]=nxt-0.02 if nxt-c[1]<0.6 else min(c[1]+0.35,nxt-0.02)
RLM="‏"
hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: He,Heebo Medium,44,&H00FFFFFF,&H00FFFFFF,&H00141008,&H80000000,0,0,0,0,100,100,0,0,1,2.6,1.2,2,80,80,38,177

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open(f"/home/claude/work/{name}.ass","w",encoding="utf-8") as f:
    f.write(hdr)
    for s,e,p in ev:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},He,,0,0,0,,\u202b{RLM}{p}{RLM}\u202c\n")
print(name,len(ev),"cues; longest",max(len(p) for _,_,p in ev))
