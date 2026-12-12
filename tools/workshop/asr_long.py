# second-opinion pass: decode merged windows (up to ~26 s) of consecutive VAD segments
import sys, json, numpy as np, soundfile as sf, sherpa_onnx
M="/home/claude/work/sherpa-onnx-whisper-turbo/turbo-"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"encoder.int8.onnx", decoder=M+"decoder.int8.onnx", tokens=M+"tokens.txt", language="he", num_threads=2, tail_paddings=800)
for name in sys.argv[1:]:
    a,_=sf.read(f"/home/claude/work/raw/{name}.wav",dtype="float32")
    segs=json.load(open(f"/home/claude/work/{name}_asr.json"))
    groups=[]; cur=[]
    for i,s in enumerate(segs):
        if cur and s["end"]-segs[cur[0]]["start"]>26: groups.append(cur); cur=[]
        cur.append(i)
    if cur: groups.append(cur)
    out=[]
    for g in groups:
        st=max(0,segs[g[0]]["start"]-0.2); en=segs[g[-1]]["end"]+0.2
        s=rec.create_stream(); s.set_option("max_tokens_per_second","25"); s.accept_waveform(16000,a[int(st*16000):int(en*16000)]); rec.decode_stream(s)
        out.append({"segs":g,"start":st,"end":en,"text":s.result.text})
    json.dump(out,open(f"/home/claude/work/{name}_long.json","w"),ensure_ascii=False,indent=0)
    print(name,"long done",flush=True)
