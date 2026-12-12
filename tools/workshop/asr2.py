import sys, json, time, numpy as np, soundfile as sf, sherpa_onnx
M="/home/claude/work/sherpa-onnx-whisper-turbo/turbo-"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"encoder.int8.onnx", decoder=M+"decoder.int8.onnx", tokens=M+"tokens.txt", language="he", num_threads=2, tail_paddings=800)
cfg = sherpa_onnx.VadModelConfig()
cfg.silero_vad.model="/home/claude/work/silero_vad.onnx"; cfg.silero_vad.min_silence_duration=0.25; cfg.silero_vad.min_speech_duration=0.2; cfg.silero_vad.max_speech_duration=9; cfg.silero_vad.threshold=0.45
cfg.sample_rate=16000
for name in sys.argv[1:]:
    t=time.time()
    a, sr = sf.read(f"/home/claude/work/raw/{name}.wav", dtype="float32")
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=600)
    segs=[]
    w=512
    for i in range(0,len(a),w):
        vad.accept_waveform(a[i:i+w])
        while not vad.empty():
            segs.append((vad.front.start, np.array(vad.front.samples))); vad.pop()
    vad.flush()
    while not vad.empty():
        segs.append((vad.front.start, np.array(vad.front.samples))); vad.pop()
    out=[]
    for st, smp in segs:
        s = rec.create_stream(); s.set_option("max_tokens_per_second","40"); s.accept_waveform(16000, smp); rec.decode_stream(s)
        r=s.result
        out.append({"start":st/16000,"end":(st+len(smp))/16000,"text":r.text})
    json.dump(out, open(f"/home/claude/work/{name}_asr.json","w"), ensure_ascii=False, indent=0)
    print(name, len(segs), "segs", round(time.time()-t), "s", flush=True)
