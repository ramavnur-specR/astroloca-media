# mkfix.py name trim_pad_start trim_pad_end < lines   (each line: "idx|text"; idx may be "a-b" to span segs; text empty = drop)
import json,sys
name=sys.argv[1]; ps=float(sys.argv[2]); pe=float(sys.argv[3])
segs=json.load(open(f"/home/claude/work/{name}_asr.json"))
cues=[];used=set()
for line in sys.stdin:
    line=line.rstrip("\n")
    if not line.strip() or "|" not in line: continue
    k,t=line.split("|",1)
    a,b=(k.split("-")+[k])[:2] if "-" in k else (k,k)
    a,b=int(a),int(b); used.update(range(a,b+1))
    if t.strip(): cues.append([segs[a]["start"],segs[b]["end"],t.strip()])
missing=[i for i in range(len(segs)) if i not in used]
if missing: print("WARNING segs not covered:",missing)
d={"trim":[round(cues[0][0]-ps,2), round(cues[-1][1]+pe,2)],"cues":cues}
json.dump(d,open(f"/home/claude/work/{name}_fix.json","w"),ensure_ascii=False,indent=0)
print(name,"trim",d["trim"],len(cues),"cues")
