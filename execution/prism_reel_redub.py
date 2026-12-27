"""Reemplaza la voz, conserva el video H.264 y reutiliza el fondo de la mezcla anterior."""
from prism_reel_dub import *

def take(k):
    # Las tomas tecnológicas corregidas conservan los nombres tal como se ven en pantalla.
    corrected={"07-02","08-01","08-03","09-03","10-01","10-04","11-01","11-02","11-03","18-03"}
    preferred={"08-01":"08-01b","09-03":"09-03b","10-01":"10-01b","18-03":"18-03b"}
    if k in corrected:
        return D/"tecnologia"/(preferred.get(k,k)+".wav")
    return VO/(k+".wav")
def resample(raw,source,target):
    if source==target:return raw
    if raw.ndim==1:
        return np.interp(np.arange(round(len(raw)*target/source))*source/target,np.arange(len(raw)),raw).astype(np.float32)
    return np.stack([resample(ch,source,target) for ch in raw.T],axis=1)

def stretch(path,t):
    n=len(readwav(path))
    ratio=n/SR/t
    if ratio>1.17 or ratio<.76:
        print(path.stem,round(ratio,3),"atempo fuera de rango sugerido",flush=True)
    pcm=subprocess.check_output([FF,"-nostdin","-loglevel","error","-i",str(path),"-ac","1","-af",
        f"atempo={ratio:.7f},highpass=f=68",'-ar',str(SR),'-f','f32le','pipe:1'])
    out=np.frombuffer(pcm,"<f4").copy()
    return out[:round(SR*t)]
def fits(items):
    count=round(duration*SR)
    v=np.zeros(count,dtype='f')
    for i,rows in enumerate(items):
        k=unit(rows[0])
        path=take(k)
        a=rows[0]['start']/RATE+.026
        b=rows[-1]['stop']/RATE-.022
        data=readwav(path).ravel()
        # No alargar artificialmente las pausas cortas; preservar acento y dinámica.
        limitsec=b-a
        target=min(limitsec,len(data)/SR*1.14)
        target=max(target, limitsec-.25)
        x=stretch(path,target)
        rms=math.sqrt(np.mean(x**2))
        x*=min(.245/(rms+.003),.74/(abs(x).max()+.001))
        z=min(len(x)//4,round(.012*SR))
        x[:z]*=np.linspace(0,1,z)
        x[-z:]*=np.linspace(1,0,z)
        offset=round(a*SR)
        assert offset+len(x)<=count and np.max(np.abs(v[offset:offset+len(x)]))==0
        v[offset:offset+len(x)]=x
    return v

def preview(source,target,parts):
    cmd=[FF,'-hide_banner','-loglevel','error','-y','-i',str(source)]
    links=[]
    for j,b in enumerate(parts):
        cue=[q for q in cues if q['b']==b]
        clip=f'[0:a]atrim=start={cue[0]["start"]/RATE:.4f}:end={cue[-1]["end"]/RATE:.4f},asetpts=PTS-STARTPTS[a{j}]'
        links.append(clip)
    names=''.join(f'[a{j}]' for j in range(len(links)))
    subprocess.run([*cmd,'-filter_complex',';'.join(links)+';'+names+f'concat=n={len(links)}:v=0:a=1[out]',
       '-map','[out]','-c:a','libmp3lame','-b:a','160k',str(target)],check=True)

def render():
    # mix.wav se guardó antes del limitador y contiene la voz antigua sin procesado posterior.
    mix=readwav(WORK/'mix.wav')
    old=readwav(WORK/'spoken.wav')
    assert mix.shape==(len(old),2)
    bg=mix-old
    voice=fits(groups())
    savewav(D/'voice.wav',voice)
    ffmpeg('-i',D/'voice.wav','-af','highpass=f=65,equalizer=f=300:t=q:w=0.7:g=1.15,equalizer=f=2900:t=q:w=0.9:g=-1.35,equalizer=f=5900:t=q:w=1.1:g=-1.1,acompressor=threshold=0.19:ratio=1.9:attack=18:release=135:makeup=1.2,loudnorm=I=-16:TP=-2.4:LRA=8','-ar',SR,'-ac',1,D/'new_stem.wav')
    speech=readwav(D/'new_stem.wav').ravel()
    signal=resample(bg,24000,SR)
    diff=len(speech)-len(signal)
    if diff>0:speech=speech[:len(signal)]
    elif diff<0:speech=np.pad(speech,(0,-diff))
    signal=signal*.91+speech[:,None]
    savewav(D/'mix2.wav',signal)
    ffmpeg('-i',D/'mix2.wav','-af','loudnorm=I=-15.5:TP=-1.9:LRA=8','-ar',48000,'-c:a','pcm_s16le',D/'master2.wav')
    preview(D/'master2.wav',VIDEO/'voces'/'PRISM-Narracion-V2.mp3',[1,8,11,18])
    source=VIDEO/'PRISM-AI-Truora.mp4'
    temp=D/'salida.mp4'
    target=VIDEO/'PRISM-AI-Truora-V2.mp4'
    ffmpeg('-i',source,'-i',D/'master2.wav','-map','0:v:0','-map','1:a:0','-map_metadata',0,
           '-c:v','copy','-c:a','aac','-b:a','192k','-metadata:s:a:0','language=spa',
           '-movflags','+faststart','-t',f'{duration:.6f}',temp)
    verify(source,temp)
    temp.replace(target)
    print("Final",target.name,target.stat().st_size,flush=True)

def verify(original,updated):
    def digest(path):
        with av.open(str(path)) as c:
            v=c.streams.video[0]
            result=v.frames,v.width,v.height,v.duration*v.time_base,v.average_rate
            assert result[:3]==(clock['frames'],1920,1080) and v.average_rate==30
            h=hashlib.sha256()
            for p in c.demux(v):h.update(bytes(p))
            return result,h.hexdigest()
    assert digest(updated)==digest(original),"La imagen debe conservar los mismos paquetes H.264"
    with av.open(str(updated)) as c:
        a=c.streams.audio[0]
        assert a.rate==48000 and a.name=='aac' and abs(float(a.duration*a.time_base)-duration)<.06
        signal=np.hstack([f.to_ndarray() for f in c.decode(a)])
        assert np.isfinite(signal).all() and np.abs(signal).max()<1 and abs(signal.shape[-1]/48000-duration)<.06
        print("Video idéntico",digest(updated)[0],"audio pico",round(float(20*np.log10(np.abs(signal).max())),2),flush=True)

if __name__=="__main__":render()
