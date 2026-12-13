import sys,json
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[3],device="cpu",compute_type="int8",cpu_threads=4)
import numpy as np,subprocess
aud=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
segs,info=m.transcribe(aud,word_timestamps=True,language="en",vad_filter=False)
out=[]
for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[[w.word,w.start,w.end] for w in s.words]})
    print(f"{s.start:.1f} {s.text}",flush=True)
json.dump(out,open(sys.argv[2],"w"))
