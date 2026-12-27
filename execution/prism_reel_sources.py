"""Prepara el material de la película de PRISM en local. No usa credenciales."""
from pathlib import Path
import sys
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".tmp" / "reel"
WORK.mkdir(exist_ok=True,parents=True)
VIDEO = ROOT / "video"
SOURCE = VIDEO / "fuentes"
UI = SOURCE / "pantalla"
sys.path.insert(0, str(ROOT/".tmp/video-libs"))
import av
import numpy as np
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
FF=imageio_ffmpeg.get_ffmpeg_exe()
def ffmpeg(*opts):
    subprocess.run([FF,'-hide_banner','-loglevel','error','-y',*map(str,opts)],check=True)

def get_frames(path,times,view=(320,200)):
    with av.open(str(path)) as cap:
        channel=cap.streams.video[0]
        channel.thread_type='AUTO'
        for at in times:
            cap.seek(int(at/channel.time_base),stream=channel)
            for frame in cap.decode(channel):
                if float(frame.time)>=at-.02:
                    yield frame.reformat(*view,format='rgb24').to_image()
                    break
def sheet(pics,labels,name,n=4,size=(267,150)):
    w,h=size
    board=Image.new("RGB",(n*w,(h+21)*((len(labels)+n-1)//n)), '#161928')
    d=ImageDraw.Draw(board)
    for i,(pic,label) in enumerate(zip(pics,labels)):
        pic.thumbnail((w-2,h))
        x=i%n*w
        y=i//n*(h+21)
        board.paste(pic,(x,y))
        d.text((x+3,y+h),str(label),font=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",13),fill='white')
    board.save(WORK/name,quality=88)

if __name__=='__main__':
    mark=json.loads((UI/'marcas.json').read_text('utf8'))
    t=[s for name,s in mark if not name.startswith("clic") and name!='fin']
    sheet(get_frames(UI/'recorrido.webm',t),[str(i+1)+" · "+str(x) for i,x in enumerate(t)],"demo.jpg",5,(218,137))
    clips=list(get_frames(SOURCE/'Sara-Flow.mp4',[0,1.8,4.25,6.6],(1280,720)))
    for i,im in enumerate(clips):
        im.save(WORK/f"sara{i}.png")
    sheet(clips,range(4),'sara.png',2,(380,214))
    for a in sorted((VIDEO/'voces').glob("*.mp3")):
        ffmpeg('-i',a,'-f','null','-')
    for font in (ROOT/'dist/assets').glob("*.woff2"):
        import fontTools.ttLib as ft
        f=ft.TTFont(str(font))
        f.flavor=None
        f.save(str(WORK/(font.name.split('-')[0]+'.ttf')))

