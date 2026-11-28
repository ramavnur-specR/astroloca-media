# usage: fixtok.py in.json out.json '[[ts, n_words, "replacement words"], ...]'
import json,sys
t=json.load(open(sys.argv[1])); fx=json.loads(sys.argv[3]); w=[]
for s,ts in t:
    if s.startswith(" ") or not w: w.append([ts,s.strip()])
    else: w[-1][1]+=s
for ts,n,rep in fx:
    i=next(k for k,(a,_) in enumerate(w) if abs(a-ts)<0.02)
    old=" ".join(x for _,x in w[i:i+n]); w[i:i+n]=[[w[i][0],rep]]; print(f"{old!r} -> {rep!r}")
json.dump([[" "+x,a] for a,x in w],open(sys.argv[2],"w"))
