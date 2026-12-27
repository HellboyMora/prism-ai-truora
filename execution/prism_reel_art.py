"""Arte de PRISM AI. Coordenadas de lienzo en 1920×1080. Interfaz y tomas originales."""
from prism_reel_sources import *
from PIL import ImageFilter,ImageOps
import math, random, functools, bisect, re, os
from math import sin,cos,pi
from functools import lru_cache
W,H=1920,1080
FPS=30
white='#f6f6ff'
mint='#7ff5db'
purple='#bba4ff'
aqua='#83ccff'
amber='#ffb07b'
soft='#c8cce4'
ink='#0d0f20'
edge='#414567'
dim='#919abf'
violet='#7651ff'
def limit(t):
    return max(0.,min(1.,t))

def ease(t):
    t=limit(t)
    return t*t*(3-2*t)
def out(t):
    return 1-(1-limit(t))**3
def ip(a,b,t):
    return a+(b-a)*t

@lru_cache(320)
def face(size,weight):
    ft=ImageFont.truetype(str(WORK/'manrope.ttf' if weight>=650 else WORK/'inter.ttf'),size)
    ft.set_variation_by_axes([weight])
    return ft

@lru_cache(560)
def label(s,size,color,weight):
    ft=face(size,weight)
    x,y,r,b=ft.getbbox(s,anchor="lt")
    layer=Image.new('RGBA',(r-x+8,b-y+8))
    ImageDraw.Draw(layer).text((4-x,4-y),s,fill=color,font=ft,anchor="lt")
    return layer

def paste(im,pic,x=0,y=0,alpha=1):
    if alpha<=0:return
    if pic.mode=='RGBA':
        a=pic.getchannel("A")
        if alpha<.999:a=a.point(lambda v: int(v*alpha))
        im.paste(pic,(round(x),round(y)),a)
    else:im.paste(pic,(round(x),round(y)))

def txt(im,x,y,s,sz=32,col=white,wt=650,align='l',a=1,fit=1760):
    s=str(s)
    if a<=0 or not s:return
    sz=int(sz)
    tile=label(s,sz,col,wt)
    if tile.width>fit+8:
        sz=max(13,int((fit-3)*sz/tile.width))
        tile=label(s,sz,col,wt)
    x=x-4-(tile.width-8)*dict(l=0,c=.5,r=1)[align]
    paste(im,tile,x,y-4,a)

def box(im,x,y,w,h,color='#161931',radius=25,outline=None,width=2):
    if w<=0 or h<=0:return
    ImageDraw.Draw(im).rounded_rectangle((round(x),round(y),round(x+w),round(y+h)),min(radius,int(w/2),int(h/2)),color,outline,width)
def line(im,coords,color,width=2):
    ImageDraw.Draw(im).line([(round(a),round(b)) for a,b in coords],color,width=width,joint='curve')
def dot(im,x,y,r,c,ol=None,w=1):
    ImageDraw.Draw(im).ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),c,ol,w)
def marker(im,x,y,t,c=mint):
    phase=(t*1.17)%1
    dot(im,x,y,9,None,c,2)
    dot(im,x,y,12+phase*17,None,colorfade('#161b35',c,1-phase),2)
    dot(im,x,y,5,c)
def colorfade(a,b,t):
    return tuple(int(ip(int(a[k:k+2],16),int(b[k:k+2],16),limit(t))) for k in [1,3,5])

@lru_cache(1)
def base():
    yy,xx=np.ogrid[:H:3,:W:3]
    fog=np.zeros((H//3,W//3,3))
    for cx,cy,w,h,rgb in [(1510,260,670,460,[41,31,99]),(75,1000,840,525,[27,19,65]),(1850,940,580,540,[5,26,41])]:
        fog+=np.exp(-((xx-cx)/w)**2-((yy-cy)/h)**2)[...,None]*rgb
    a=Image.fromarray((fog+[8,10,25]).astype('uint8')).resize((W,H),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(a)
    rng=random.Random(968)
    for j in range(280):
        x=rng.randrange(W);y=rng.randrange(H)
        dot(a,x,y,rng.choice([.6,1.1,1.4]),rng.choice(['#444674','#2a2f56','#36346d']))
    for i in range(12):
        path=[(x,790+174*math.sin(x/356+i*.027)-.16*x+i*11) for x in range(0,W+1,10)]
        line(a,path,'#302954',1)
    return a

def prism(im,x,y,s=56,t=0):
    d=ImageDraw.Draw(im)
    p=[(x,y-s*.52),(x-s*.54,y+s*.42),(x+s*.54,y+s*.42),(x-s*.095,y+s*.18)]
    for i,c in enumerate(['#dcd9ff','#8060f8','#ac95ff']):
        d.polygon([p[i],p[(i+1)%3],p[3]],c)
    d.line(p[:3]+p[:1],'#e6e0ff',max(1,int(s/110)))
    if s>100:
        for a,b in zip(p,p[1:]):
            dot(im,*a,4,white)
        line(im,[p[0],p[3],p[2]],'#eeeaff',2)
def beam(im,x,y,radius,t):
    for j in range(7):
        col=[purple,'#9280ff','#7497ff','#65ccf1','#65e3df',mint,'#c6fbf6'][j]
        y1=y-5+j*3
        y2=y+(j-3)*76
        line(im,[(0,y+42+j*6),(x-radius/3,y1),(x+radius/3,y1),(W,y2)],col,2)
        pct=(t*.45+j*.12)%1
        dot(im,ip(x+radius/3,W,pct),ip(y1,y2,pct),4,col)
    prism(im,x,y,radius,t)
def section(im,x,y,sub,headline,descr,t,space=740):
    q=out(t/.6)
    txt(im,x,y,sub,25,mint,800,a=q,fit=space)
    for i,row in enumerate(headline.split('|')):
        v=out((t-.06-i*.07)/.7)
        txt(im,x,y+59+i*88+25*(1-v),row,82,purple if i else white,800,a=v,fit=space)
    y+=61+len(headline.split('|'))*88+22
    for i,row in enumerate(descr.split('|')):
        txt(im,x,y+45*i,row,33,soft,500,a=out((t-.25-i*.055)/.56),fit=space)

def tag(im,x,y,s,c=mint,large=False):
    z=28 if large else 23
    w=int(face(z,750).getlength(s))+47
    box(im,x,y,w,z+33,colorfade('#0c1022',c,.115),30,colorfade('#141932',c,.5))
    txt(im,x+23,y+14,s,z,c,750)
def headline(im,s,desc,t):
    u=out(t/.54)
    txt(im,108,157+20*(1-u),s,69,white,800,a=u,fit=1694)
    txt(im,111,250,desc,33,soft,480,a=out((t-.09)/.5),fit=1682)

def meter(im,x,y,w,v,c=mint,h=17):
    box(im,x,y,w,h,'#313451',h//2)
    if v>0:box(im,x,y,max(2,w*min(1,v)),h,c,h//2)
def chip(im,x,y,k,heading,copy,active=1,width=600,c=mint):
    col=colorfade("#6b729e",c,active)
    dot(im,x,y+23,28,'#151832',col,2)
    txt(im,x,y+12,str(k),24,col,800,'c')
    txt(im,x+52,y+2,heading,37,colorfade('#737baf',white,active),760,fit=width-72)
    txt(im,x+52,y+59,copy,27,colorfade('#616786',soft,active),500,fit=width-72)

@lru_cache(5)
def still(which):
    if isinstance(which,int):
        path=sorted(UI.glob('*.png'))[which-1]
    else:path=WORK/which
    return Image.open(path).convert("RGB")
class Movie:
    def __init__(self,path):
        self.file=av.open(str(path))
        self.s=self.file.streams.video[0]
        self.s.thread_count=2
        self.it=None
        self.at=-1
        self.img=None
    def read(self,t):
        if self.it is None or t<self.at-.095 or t>self.at+1.25:
            self.file.seek(max(0,int((t-.09)/self.s.time_base)),stream=self.s)
            self.it=self.file.decode(self.s)
            self.at=-10
        if self.at<t-.017:
            for f in self.it:
                self.at=f.time
                if self.at>=t-.018:
                    self.img=f.to_image()
                    break
        if self.img is None:raise ValueError(t)
        return self.img
@lru_cache(2)
def video(name):
    return Movie(UI/'recorrido.webm' if name=='ui' else SOURCE/'Sara-Flow.mp4')

@lru_cache(28)
def matte(w,h,k):
    mask=Image.new("L",(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),k,255)
    return mask

def camera(im,src,pos,focus,radius=22):
    left,top,w,h=pos
    cx,cy,zoom=focus
    ww=min(src.width,src.height*w/h)/zoom
    hh=ww*h/w
    x=max(0,min(src.width-ww,cx-ww/2))
    y=max(0,min(src.height-hh,cy-hh/2))
    crop=src.resize((w,h),Image.Resampling.BILINEAR,(x,y,min(src.width,x+ww),min(src.height,y+hh)))
    if radius:
        box(im,left-2,top-2,w+4,h+4,"#56547f",radius+1)
        im.paste(crop,(left,top),matte(w,h,radius))
    else:im.paste(crop,(left,top))

def slide(im,src,area,a,b,progress,r=22):
    camera(im,src,area,[ip(j,k,ease(progress)) for j,k in zip(a,b)],r)

def screen(im,asset,t,u,head,stat,note,focus=(720,450,1),finish=None,left=False):
    offset=out(t/.43)
    x=90 if left else 622
    x+=round((1-offset)*45)
    src=video('ui').read(asset[0]+u*(asset[1]-asset[0])) if isinstance(asset,tuple) else still(asset)
    # La pantalla tiene dos columnas. Ocultar el texto cortado de la columna vecina.
    end=finish or (focus[0],focus[1],focus[2]*1.06)
    def view(point):
        xx,yy,z=point
        if isinstance(asset,tuple) and asset[0] in (10.9,167.41,149.44,165.17,157.98,50.5,56.03): return (720,450,1)
        if isinstance(asset,tuple) and asset[0] in (127.91,132.43):return (350,459,1.91)
        if isinstance(asset,tuple) and asset[0] in (137.55,124.09):return (350,345,1.91)
        if isinstance(asset,tuple) and asset[0]==65.14:return (1080,460,1.95)
        if asset==4: return (1080,350,1.92)
        if head.startswith("Una sola"):return (720,505,1.22)
        if head.startswith("Una consulta,"):return (720,454,1.0)
        if "mismo mensaje" in head:return (720,448,1.)
        if 605<=xx<=840:return (xx,yy,z)
        pos=345 if xx<605 else 1082
        if head.startswith("Comparar|propuestas"):return (720,376,1.04)
        if z<1.07:return (720,450,1)
        return (pos,yy,min(2.14,max(1.91,z+.22)))
    if isinstance(asset,tuple) and asset[0] in (165.17,167.41,149.44,56.03,153.28):
        focus=(720,450,1) if asset[0]!=56.03 else (1082,456,1.81)
    if isinstance(asset,tuple) and asset[0] in (137.55,124.09):
        focus, end=(350,320,1.9),(352,287,2.04)
    if isinstance(asset,tuple) and asset[0]==177.86:focus,end=(720,450,1),(717,380,1.09)
    if head.startswith("Comparar dos") or head.startswith("Cuándo"):
        focus,end=(702,503,1.23),(717,554,1.51)
    startview,lastview=view(focus),view(end)
    slide(im,src,(x,139,1208,756),startview,lastview,u)
    a=1349 if left else 86
    tag(im,a,264,"PRISM   /   DEMO",purple)
    for j,m in enumerate(head.split('|')):
        txt(im,a,370+j*64+17*(1-offset),m,56,white,800,a=offset,fit=465)
    b=375+len(head.split('|'))*64
    txt(im,a,b+24,stat,57,mint,800,a=out((t-.12)/.45),fit=473)
    for j,m in enumerate(note.split('|')):
        txt(im,a,b+125+j*43,m,31,soft,490,a=out((t-.16-j*.04)/.5),fit=464)

chapters=["La espera de Sara","La decisión","PRISM AI","El hallazgo","Dos formas de contar","La evidencia","Diseño del agente","Orquestación","Clasificación","La llamada a Gemini","Despliegue","El segundo proveedor","Presupuesto","Impacto simulado","Comparar escenarios","Probar un mensaje","Análisis de archivos","Seguimiento","El experimento","Los que no se quejan"]
def frame_base(b):
    im=base().copy()
    prism(im,111,62,49)
    txt(im,154,41,"PRISM",37,white,800)
    txt(im,287,46,"AI",23,purple,800)
    line(im,[(357,38),(357,80)],edge,2)
    txt(im,390,46,chapters[b-1],28,soft,620)
    txt(im,1822,48,"CASO FICTICIO     /     TRUORA",21,mint,760,'r')
    return im

@lru_cache(2)
def header(b):return frame_base(b)
def upper(im,t):
    box(im,90,60,269,49,'#14152a',25)
    dot(im,116,85,6,mint)
    txt(im,136,73,'CASO FICTICIO',21,white,800)
def sara(im,t,u,photo=0):
    if t<8.0:
        pic=video('sara').read(min(7.95,t))
        camera(im,pic,(0,0,W,H),(640,360,1),0)
        upper(im,t)
        if t>1.2:
            z=out((t-1.2)/.6)
            x=1210+int((1-z)*230)
            box(im,x,710,589,136,"#101329",23,'#8477b2')
            txt(im,x+36,738,'SARA',28,mint,800)
            txt(im,x+36,784,'Repartidora en espera',35,white,730)
        return
    source=still('sara3.png')
    slide(im,source,(0,0,962,1080),(515,360,1),(493,347,1.1),u,0)
    prism(im,1054,110,47)
    txt(im,1100,91,"PRISM AI     /     CASO FICTICIO",24,white,750)
    txt(im,1038,215,'Activación pendiente',56,white,790,fit=790)
    txt(im,1044,304,"Falta el informe de verificación.",34,soft,490)
    k=round(ip(0,120,ease((t-9.3)/3.5)))
    txt(im,1050,430,f"{k//60:02}:{k%60:02}",155,amber if k>=120 else mint,800)
    meter(im,1046,645,712,k/120,amber if k>=120 else mint)
    txt(im,1051,690,"Plazo de entrega · 2 minutos",30,soft,530)
    if u>.70:txt(im,1049,790,'0 mensajes a soporte',42,mint,780,a=out((u-.7)*12))
