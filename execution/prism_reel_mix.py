"""Mezcla de la banda de PRISM con un reloj de fotogramas común para imagen y subtítulos."""
from prism_reel_sources import *
import wave, math, re, functools

FPS=30
SR=24000
STEP=SR//FPS
STEM=VIDEO/"PRISM-AI-Truora"
def wavread(file):
    with wave.open(str(file)) as w:
        assert w.getsampwidth()==2
        return np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").astype(np.float32).reshape(-1,w.getnchannels())/32768

def wavwrite(file,signal,rate=SR):
    with wave.open(str(file),'wb') as f:
        f.setparams((1 if signal.ndim<2 else signal.shape[1],2,rate,0,"NONE",""))
        f.writeframes((np.clip(signal,-1,1)*32767).astype("<i2").tobytes())

def timestamp(frame):
    ms=round(frame*1000/FPS)
    return "00:%02d:%02d,%03d"%(ms//60000,ms//1000%60,ms%1000)

def splitphrase(t):
    if len(t)<=40:return t
    words=t.split()
    def cost(n):
        a=' '.join(words[:n])
        b=' '.join(words[n:])
        bad=words[n-1].lower() in ['al','la','el','en','de','por','que','los','las','para','al','del','una','un','y','a','sin','cada','doscientos','veintisiete','tres','mil','ciento','sesenta','cuarenta','más','cien','ocho','cincuenta','treinta','dos','cuatro']
        return max(0,max(len(a),len(b))-43)*12+abs(len(a)-len(b))+(26 if bad else 0)-(9 if a.endswith((',', '.', '?')) else 0)
    n=min(range(1,len(words)),key=cost)
    return ' '.join(words[:n])+'\n'+' '.join(words[n:])

def timeline():
    rows=json.loads((WORK/'voz.json').read_text('utf8'))
    assert rows[-1]['b']==20
    durations=[len(wavread(SOURCE/'voz-masculina'/r["file"]))/SR for r in rows]
    start=26
    end=112
    intervals=[]
    for i,r in enumerate(rows[:-1]):
        gap=5 if r['text'].endswith(',') else 9
        if r['b']!=rows[i+1]['b']:gap=17
        if (r['b'],r['n']) in [(1,3),(1,6),(2,3),(3,3),(6,5),(11,4),(12,4),(15,4),(19,3)]:gap=24
        intervals.append(gap)
    avail=round(288*FPS)-sum(intervals)-start-end
    ratio=sum(durations)*FPS/avail
    ratio=max(.92,ratio)
    t=start
    srt=[]
    pieces=[]
    for j,(r,dur) in enumerate(zip(rows,durations)):
        n=round(dur*FPS/ratio)
        gap=intervals[j] if j<len(intervals) else 0
        r.update(start=t,frames=n,stop=t+n,end=t+n+gap)
        src=SOURCE/'voz-masculina'/r["file"]
        x=wavread(src).ravel()
        pieces.append(x)
        pieces.append(np.zeros(round(gap*STEP*ratio),np.float32))
        words=splitphrase(r["text"])
        srt.append(f"{j+1}\n{timestamp(t)} --> {timestamp(t+n+min(3,gap))}\n{words}\n")
        t+=n+gap
    frames=t+end
    assert frames<300*FPS
    print('velocidad',ratio,'duración',frames/FPS, 'subtítulos',len(rows),'caracteres/s', round(max(len(r['text'])*FPS/r['frames'] for r in rows),1))
    (WORK/"edit.json").write_text(json.dumps(dict(cues=rows,frames=frames,ratio=ratio),ensure_ascii=False,indent=1),'utf8')
    STEM.with_suffix('.srt').write_text('\n'.join(srt),'utf8')
    wavwrite(WORK/'speaker.wav',np.concatenate(pieces))
    ffmpeg('-i',WORK/'speaker.wav','-af',f'atempo={ratio:.6f},highpass=f=70,equalizer=f=5600:t=q:w=1.1:g=-1.8,acompressor=threshold=0.14:ratio=2.3:attack=15:release=160:makeup=1.4,loudnorm=I=-16:TP=-2.3:LRA=8','-ar',SR,'-ac',1,WORK/'talk.wav')
    speech=wavread(WORK/'talk.wav')[:,0]
    samples=frames*STEP
    waveform=np.zeros(samples,np.float32)
    waveform[start*STEP:start*STEP+len(speech)]=speech
    wavwrite(WORK/'spoken.wav',waveform)
    # Fundir tramos musicales con cambios de instrumentación en los cortes del caso.
    bed=wavread(SOURCE/'PRISM-instrumental.wav')[::2].copy()
    mix=np.zeros((samples,2),np.float32)
    lens=[.0,.44,.16,.29,.0]
    overlap=4*SR
    offset=0
    for k,pos in enumerate(lens):
        length=(samples+4*overlap)//5
        if k==4:length=samples-offset
        sel=round((len(bed)-length)*(1 if k==4 else pos))
        fragment=bed[sel:sel+length].copy()
        level=np.ones(len(fragment),np.float32)
        if k:level[:overlap]=np.sin(np.linspace(0,np.pi/2,overlap))
        if k<4:level[-overlap:]=np.cos(np.linspace(0,np.pi/2,overlap))
        mix[offset:offset+len(fragment)]+=fragment*level[:,None]
        offset+=length-overlap
    rms=np.sqrt(np.mean(mix.reshape(-1,STEP,2)**2,axis=(1,2)))
    local=np.convolve(np.pad(rms,(24,25),mode="edge"),np.ones(50)/50,mode="valid")
    gain=np.clip(.014/np.maximum(local,.003),.32,1.52)
    gain[:30]*=np.linspace(0,1,30)
    gain[-135:]*=np.linspace(1,0,135)
    mix*=np.interp(np.arange(samples)/STEP,np.arange(frames),gain).astype('f')[:,None]
    rng=np.random.default_rng(851)
    def sound(t,f0,f1,len_s,vol,l=0.5):
        x=np.arange(round(SR*len_s))/SR
        y=np.sin(2*np.pi*(f0*x+.5*(f1-f0)*x*x/len_s)) if f0 else rng.standard_normal(len(x))
        y*=np.exp(-6*x/len_s)*np.minimum(1,x/.003)*vol
        a=int(t*SR);mix[a:a+len(x)]+=y[:,None]*np.array([1-l,l])*1.38
    def mark(n,k):return next(r['start']/FPS for r in rows if (r['b'],r['n'])==(n,k))
    for i in range(4):sound(mark(1,5)+i*.92,1000,560,.11,.036,.7)
    for n,k in [(1,4),(2,3),(4,1),(5,3),(10,1),(12,1),(13,1),(14,2),(15,3),(16,3),(18,1),(19,1),(20,3)]:
        t0=mark(n,k)-.09
        sound(t0,0,0,.05,.011);sound(t0,680,635,.3,.027);sound(t0+.062,1010,1000,.343,.02)
    for n in (3,7,11,12,20):
        sound(mark(n,1)-.32,165,52,.66,.045)
    for i in range(2):
        mix[:,i]+=waveform
    print('peak dBFS',round(float(20*np.log10(abs(mix).max())),1))
    wavwrite(WORK/'mix.wav',mix)
    ffmpeg('-i',WORK/'mix.wav','-af','loudnorm=I=-15.5:TP=-1.7:LRA=8','-ar',48000,'-c:a','pcm_s16le',WORK/'master.wav')
    ffmpeg('-i',WORK/'spoken.wav','-ss','0','-t','47','-c:a','libmp3lame','-b:a','160k',VIDEO/'voces'/'PRISM-voz-masculina.mp3')
if __name__=="__main__":timeline()
