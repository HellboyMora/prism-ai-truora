"""Segunda pista del video. Duraciones, encuadre y subtítulos se toman de la primera edición."""
from prism_reel_sources import *
import sys,json,wave,types,os,re,math,hashlib,time
from concurrent.futures import ThreadPoolExecutor
D=WORK/"dub"
D.mkdir(exist_ok=True)
MODELS=WORK/"super3"
VO=SOURCE/"narrador"
VO.mkdir(exist_ok=True)
SR=44100
RATE=30
clock=json.loads((WORK/"edit.json").read_text(encoding="utf8"))
cues=clock['cues']
duration=clock['frames']/RATE
def saytime(row):return (row['stop']-row['start'])/RATE
def readwav(p):
    with wave.open(str(p),'rb') as w:
        assert w.getsampwidth()==2
        return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f').reshape(-1,w.getnchannels())/32768
def savewav(path,x,sr=SR):
    with wave.open(str(path),'wb') as w:
        w.setparams((1 if x.ndim==1 else x.shape[1],2,sr,0,'NONE',''))
        w.writeframes((np.clip(x,-.99995,.99995)*32767).astype('<i2').tobytes())
def init():
    # Solo se importa el motor de inferencia local de supertonic; ya están todos los pesos.
    package=types.ModuleType("supertonic")
    package.__path__=[str(ROOT/".tmp"/"reel"/"tts-free"/"supertonic")]
    sys.modules["supertonic"]=package
    from supertonic.core import Supertonic,Style,UnicodeProcessor
    import onnxruntime as ort
    cfg=ort.SessionOptions()
    cfg.intra_op_num_threads=4
    cfg.inter_op_num_threads=1
    cfg.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    cfg.add_session_config_entry('session.intra_op.allow_spinning','0')
    base=MODELS/'onnx'
    def model(k):
        return ort.InferenceSession(str(base/(k+'.onnx')),sess_options=cfg,providers=['CPUExecutionProvider'])
    engine=Supertonic(json.loads((base/'tts.json').read_text()),UnicodeProcessor(str(base/'unicode_indexer.json')),
       *map(model,['duration_predictor','text_encoder','vector_estimator','vocoder']))
    def loadstyle(name):
        template=json.loads((MODELS/"voice_styles"/(name+'.json')).read_text())
        return [np.array(template['style_'+k]['data'],dtype='f').reshape(template['style_'+k]['dims']) for k in ["ttl","dp"]]
    preprocess=engine.text_processor._preprocess_text
    def names(t,lang):
        # Delimitar las marcas de software con los códigos del propio diccionario multilingüe.
        result=preprocess(t,lang)
        for name,pron in {'React':'React','TypeScript':'Type Script','Python':'Python','Railway':'Railway','Codex':'Codex','Gemini':'Gemini','Docker':'Docker','Supabase':'Super Base'}.items():
            if name in result:
                result=result.replace(name,'</es><en>'+pron+'</en><es>')
        return result
    engine.text_processor._preprocess_text=names
    def run(t,style='M2' ,speed=1.05,seed=44,steps=7):
        np.random.seed(seed)
        styles=loadstyle(style)
        if style=='M4':
            styles=[.79*x+.21*y for x,y in zip(styles,loadstyle('M1'))]
        voice=Style(*styles)
        y,d=engine([t],voice,total_step=steps,speed=speed,lang='es')
        y=y.reshape(-1)[:int(d[0]*SR)]
        assert len(y)>SR*.33 and np.max(abs(y))>0.01
        return trim(y)
    return run
def trim(y):
    bins=220
    f=np.sqrt(np.mean(y[:len(y)//bins*bins].reshape(-1,bins)**2,axis=1))
    idx=np.flatnonzero(f>max(.001,f.max()*.016))
    y=y[max(0,idx[0]*bins-1380):min(len(y),idx[-1]*bins+2730)].copy()
    y/=np.max(np.abs(y))/.86
    n=280
    y[:n]*=np.linspace(0,1,n)
    y[-n:]*=np.linspace(1,0,n)
    return y



# Pausas de intención. Unimos las continuaciones para mantener el tono de la misma frase.
JOINS={"01-01","01-03","01-06","02-01","04-01","06-02","07-03","08-04","09-03","10-01","12-01","13-02","14-01","15-04","16-03","18-01","19-02","20-03"}
def unit(r):
    return r['file'].split('.')[0]

def groups():
    batches=[]
    for r in cues:
        if batches and unit(batches[-1][-1]) in JOINS:
            batches[-1].append(r)
        else:
            batches.append([r])
    return batches

def pron(t):
    for a,b in {"PRISM":"Prism","n8n":"ene ocho ene","Vite":"Vit","Composio":"Compósio","PostgreSQL":"Póstgres, ese cu ele"}.items():
        t=t.replace(a,b)
    return t

def make(names):
    engine=init()
    for rows in sorted(groups(),key=lambda rs:(rs[0]['b'] not in [8,10,11,18,7,1],rs[0]['b'])):
        k=unit(rows[0])
        if names and k not in names:continue
        text=pron(" ".join(r["text"] for r in rows))
        path=VO/(k+".wav")
        if path.exists():continue
        speed={1:1.005,2:1.04,3:1.025,5:1.04,7:1.05,8:1.04,10:1.04,12:1.02,13:1.045,14:1.045,15:1.025,20:.99}.get(rows[0]['b'],1.045)
        speed+=.008*((rows[0]['n']%3)-1)
        seed=207+rows[0]['b']*111+rows[0]['n']*2
        x=engine(text,'M4',speed,seed,7)
        dest=(rows[-1]['stop']-rows[0]['start'])/RATE
        if len(x)/SR/dest>1.225 or len(x)/SR/dest<.74:
            rate=max(.82,min(1.30,speed*len(x)/SR/dest))
            x=engine(text,'M4',rate,seed,7)
        savewav(path,x)
        print(k,round(len(x)/SR,2),round(len(x)/SR/dest,2),flush=True)
if __name__=="__main__":make(sys.argv[1:])
