"""Control reproducible de audio, subtítulos y video final de PRISM."""
from prism_reel_sources import *
import difflib,unicodedata,re,sys
from concurrent.futures import ThreadPoolExecutor

timing=json.loads((WORK/'edit.json').read_text('utf8'))
rows=timing['cues']
target=timing["frames"]
stem=VIDEO/"PRISM-AI-Truora"
def norm(t):
    return re.sub(r"[^a-z0-9 ]","",unicodedata.normalize('NFKD',t.lower()))
def voice():
    import vosk
    vosk.SetLogLevel(-1)
    model=vosk.Model(str(next(WORK.glob("vosk-model-small-es-*/am")).parent))
    wav=WORK/'master.wav'
    raw=subprocess.check_output([FF,'-loglevel','error','-i',str(wav),'-ac','1','-ar','16000','-f','s16le','-'])
    audio=np.frombuffer(raw,'<i2')/32768
    assert abs(len(audio)/16000-target/30)<.045
    def inspect(row):
        l=(row['start']-2)*16000//30
        r=(row['stop']+2)*16000//30
        pcm=audio[l:r]
        rec=vosk.KaldiRecognizer(model,16000)
        data=[]
        for i in range(0,len(pcm),4800):
            if rec.AcceptWaveform(pcm[i:i+4800].astype('f').__mul__(32767).astype('<i2').tobytes()):
                data.append(json.loads(rec.Result())['text'])
        data.append(json.loads(rec.FinalResult())['text'])
        words=' '.join(data).strip()
        score=difflib.SequenceMatcher(None,norm(row["text"]),norm(words)).ratio()
        return dict(take=row["file"],script=row["text"],said=words,match=round(score,3),level=round(20*np.log10(np.maximum(pcm.std(),1e-10)),1))
    with ThreadPoolExecutor(2) as pool:
        check=list(pool.map(inspect,rows))
    (WORK/"master-asr.json").write_text(json.dumps(check,ensure_ascii=False,indent=2),'utf8')
    print("Nivel medio por frase",np.percentile([v["level"] for v in check],[0,50,100]),"coincidencias",np.percentile([v["match"] for v in check],[0,50,100]))
    for v in check:
        if v['match']<.83:print(v['take'],v['match'],v['said'])
def validate():
    path=stem.with_suffix('.mp4')
    subs=stem.with_suffix('.srt').read_text('utf8').strip().split('\n\n')
    assert len(subs)==len(rows)
    last=-1
    for sub,r in zip(subs,rows):
        a,b=sub.splitlines()[1].split(" --> ")
        def seconds(x):
            h,m,s=x.replace(',','.').split(':')
            return 3600*int(h)+60*int(m)+float(s)
        assert last<=seconds(a)<seconds(b)<300
        assert abs(seconds(a)-r["start"]/30)<.001
        last=seconds(b)
        assert ' '.join(sub.splitlines()[2:])==r['text']
    print("SRT",len(subs),"último",last,flush=True)
    with av.open(str(path)) as c:
        v=c.streams.video[0]
        a=c.streams.audio[0]
        print('video',v.width,v.height,v.codec_context.name,v.average_rate,v.frames,'audio',a.name,a.rate,'duración',c.duration/1e6,'bytes',path.stat().st_size,flush=True)
        assert v.width==1920 and v.height==1080 and v.codec_context.name=="h264" and v.frames==target and v.average_rate==30
        assert c.duration/1e6<300 and a.name=='aac' and a.rate==48000
        assert abs(a.duration*a.time_base-v.duration*v.time_base)<.09
    with av.open(str(path)) as c:
        v=c.streams.video[0]
        v.thread_count=3
        wanted={r['start']+r['frames']//2:(r['b'],r['n']) for r in rows}
        sheetpics=[]
        names=[]
        count=0
        for j,fr in enumerate(c.decode(v)):
            assert abs(fr.time-j/30)<.025,(fr.time,j)
            count+=1
            if j%24==0 and 12<j<target-30:
                assert fr.to_ndarray(format='gray')[::8,::8].std()>8,j
            if j in wanted:
                sheetpics.append(fr.reformat(268,151,format='rgb24').to_image())
                names.append('.'.join(map(str,wanted[j])))
        assert count==target
        for i in range(0,len(names),24):
            sheet(sheetpics[i:i+24],names[i:i+24],f'control-{i}.jpg',4,(268,151))
        print('DECODE OK',count,len(sheetpics))
    with av.open(str(path)) as c:
        parts=[frame.to_ndarray() for frame in c.decode(audio=0)]
        signal=np.hstack(parts)
        print('audio',signal.shape, round(20*np.log10(np.abs(signal).max()),2),'dBFS',flush=True)
        assert abs(signal.shape[-1]/48000-target/30)<.06
        assert np.isfinite(signal).all() and abs(signal).max()<1
if __name__=='__main__':
    if 'voice' in sys.argv:voice()
    else:validate()
