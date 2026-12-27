"""Contraste local de las tomas de voz con el texto de referencia."""
from prism_reel_sources import *
import vosk, difflib, re, unicodedata,time

def key(s):
    return re.sub('[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()))
def check(folder):
    vosk.SetLogLevel(-1)
    model=vosk.Model(str(WORK/'vosk-model-small-es-0.42'))
    report={}
    for item in json.loads((WORK/'voz.json').read_text('utf8')):
        name=item['file']
        rec=vosk.KaldiRecognizer(model,16000)
        rec.SetWords(True)
        with av.open(str(folder/name)) as cont:
            rs=av.AudioResampler(format='s16',layout='mono',rate=16000)
            pcm=b''.join(r.to_ndarray().tobytes() for f in cont.decode(audio=0) for r in rs.resample(f))
        data=[]
        for j in range(0,len(pcm),8000):
            if rec.AcceptWaveform(pcm[j:j+8000]):
                data+=json.loads(rec.Result()).get('result',[])
        data+=json.loads(rec.FinalResult()).get('result',[])
        got=' '.join(v['word'] for v in data)
        expected=key(item.get('text') or item.get('texto'))
        score=difflib.SequenceMatcher(None,expected,key(got)).ratio()
        report[name]=dict(score=round(score,3),said=got,words=data)
        if score<.87 or len(expected)/item['sec']>24 or len(expected)/item['sec']<8:
            print(name,round(score,2),round(item['sec'],2),got,flush=True)
    (WORK/'controlvoz.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('min',min(r['score'] for r in report.values()),'verified',len(report))
if __name__=="__main__": check(SOURCE/'voz-masculina')
