"""Montaje con gráficos originales y movimiento basado en los cortes reales del agente."""
from prism_reel_scenes import *
from PIL import ImageChops
import time, concurrent.futures, textwrap
from concurrent.futures import ProcessPoolExecutor

# Mantener la altura de los rótulos separada del área de subtítulos.
def race(im,t,n,q):
    if n==1:
        slide(im,still("sara1.png"),(0,0,1920,1080),(640,360,1),(670,376,1.085),q,0)
        upper(im,t)
        box(im,1173,662,618,187,ink,28,edge)
        txt(im,1216,705,"SARA     /     SIMULACIÓN",27,mint,770)
        txt(im,1213,763,"¿Y si hubiera respaldo?",45,white,800,fit=535)
        return
    if n==2:
        screen(im,(95.13,98.95),t,q,"Una consulta,|dos caminos","En paralelo","Ambos proveedores|recibirían la petición|al mismo tiempo.",(720,450,1),(823,459,1.19))
        return
    headline(im,"El mismo informe por dos rutas","V-003    ·    Se usa la primera respuesta completa y válida.",t)
    x0,x1=418,1560
    border=x0+120/260*(x1-x0)
    for y in range(355,785,22):
        line(im,[(border,y),(border,y+9)],amber,3)
    txt(im,border,315,"Plazo de 120 s",25,amber,720,"c")
    for i,(provider,secs,desc,col) in enumerate([("Andes",242,"Tiempo registrado",purple),("Litoral",64,"Tiempo simulado",mint)]):
        y=390+i*210
        a=out((n-3-i+q)*1.14)
        txt(im,127,y,provider,52,white,760)
        txt(im,130,y+72,desc,25,soft,580)
        meter(im,x0,y+30,x1-x0,a*secs/260,col,48)
        if a>0:
            txt(im,x1+49,y+9,f"{round(a*secs)} s",59,col,800,a=out(a*8))
            dot(im,x0+(x1-x0)*(a*secs/260),y+54,12,white)
    tag(im,418,784,'VENTAJA ESTIMADA     /     178 SEGUNDOS' if n==5 else 'COMPARACIÓN    /    DATOS FICTICIOS',mint if n==5 else purple,True)

def costs(im,t,n,q):
    if n==1:
        units(im,t,"DECISIÓN    /    RESPALDO","¿3.600 COP?","Hay que pagar cada consulta,|incluso si el primer proveedor cumple.",amber)
    elif n<5:
        headline(im,"¿Qué solicitudes reciben respaldo?","Cada punto es una consulta elegible a Andes, en orden de llegada.",t)
        chosen=round(36*ease((t-.14)/3.3)) if n==2 else 36
        for j in range(121):
            x,y=120+j%19*49,388+j//19*64
            dot(im,x,y,16 if j<chosen else 12,mint if j<chosen else '#43466a')
            if j<chosen:dot(im,x,y,6,'#174849')
        txt(im,115,859,'Con respaldo',25,mint,670)
        txt(im,370,859,'Sin respaldo',25,soft,570)
        dot(im,345,873,10,edge)
        box(im,1126,345,676,488,'#151932',31,edge)
        txt(im,1177,396,'COSTO ADICIONAL SIMULADO',24,purple,760)
        txt(im,1168,469,f"{chosen} × 100",92,white,800)
        txt(im,1175,600,f"{chosen*100:,} COP".replace(",","."),81,mint,800)
        txt(im,1179,749,"Se cobra cada intento.",35,soft,600)
    else:
        screen(im,15,t,q,"Primero se|elige el grupo","36 consultas","Se mantiene el orden|de llegada. Después se|mide el resultado.",(1014,460,1.35),(1040,470,1.64))

def impact(im,t,n,q):
    if n<=2:
        headline(im,"Informes entregados en dos minutos","La muestra se mantiene en 200. Cada punto representa un informe.",t)
        after=n==2
        for i in range(200):
            x,y=132+i%20*53,368+46*(i//20)
            if i<152:c='#68caba'
            elif i<165 and after:c=colorfade(amber,mint,out((t-.052*(i-152))/.5))
            else:c=amber
            dot(im,x,y,15,c)
            if after and 152<=i<165:dot(im,x,y,21,None,white,2)
        txt(im,115,854,"A tiempo",26,mint,740)
        dot(im,301,870,10,amber)
        txt(im,327,854,'Fuera de plazo',26,amber,740)
        txt(im,1295,370,"CON RESPALDO" if after else "PUNTO DE PARTIDA",27,mint,740)
        txt(im,1283,448,str(152+round(ease(q*1.62)*13) if after else 152),160,white,800)
        txt(im,1293,668,"de 200 a tiempo",45,soft,580)
        txt(im,1295,764,'82,5 %' if after else '76 %',56,purple,800)
    elif n==3:
        screen(im,(116.2,120.58),t,q,"¿Cuánto vale|cada mejora?","3.600 ÷ 13","Unos 277 COP por cada|informe recuperado.",(1038,440,1.44),(1093,456,1.67))
    else:
        screen(im,(186.91,190.06) if n==4 else (190.17,194.05),t,q,"Demoras en|la muestra","48 → 35" if n==4 else "−27,1 %","Estimación sobre las|48 demoras iniciales." if n==4 else "13 de 48 demoras|se evitarían en esta|simulación.",(1062,453,1.54),(1058,454,1.71))

def testprice(im,t,n,q):
    if n<=3:
        screen(im,[(124.09,127.4),(127.91,131.2),(132.43,135.85)][n-1],t,q,*[
            ("Límite por|cada mejora","277 COP","Ese es el costo estimado|de recuperar un informe."),
            ("Investigar|con Andes","200 < 277","El costo por mejora|supera el tope."),
            ("Hacer una|prueba","300 > 277","El costo por mejora|cabe en el límite.")][n-1],(351,538 if n==1 else 462,1.5),(361,600 if n==1 else 480,1.73),True)
    else:
        screen(im,(137.55,141.9) if n==4 else (143,147.88),t,q,"Cambiar el|gasto total" if n==4 else "Comparar|propuestas","1.800 COP" if n==4 else "158 de 200","18 consultas a Litoral.|El precio por intento|se mantiene." if n==4 else "6 mejoras estimadas.|300 COP por mejora.",(418,340,1.35) if n==4 else (700,465,1.21),(370,319,1.7) if n==4 else (718,432,1.4),True)

def lab(im,t,n,q):
    if n==1:
        screen(im,(149.44,152.77),t,q,"¿Los registros|respaldan|la queja?","Una consulta","Texto ficticio. Podemos|cambiar la referencia.",(430,470,1.26),(342,460,1.57),True)
    elif n==2:
        screen(im,(153.28,157.67),t,q,"El tiempo sí|coincide","242 s","V-003 superó el plazo|de dos minutos.",(893,418,1.05),(1070,394,1.53))
    elif n==3:
        screen(im,(157.98,160.71),t,q,"El mensaje|es el mismo","V-003 → V-001","Cambia el registro|que se consulta.",(719,446,1.08),(736,410,1.22))
    elif n==4:
        screen(im,24,t,q,"La entrega fue|puntual","48 segundos","V-001 llegó dentro|del plazo.",(1061,419,1.55),(1063,408,1.84))
    else:
        screen(im,24,t,q,"Revisar antes|de responder","Aclarar","El equipo revisa|el borrador y decide|si lo envía.",(1050,654,1.49),(1052,751,2.16))
def filelab(im,t,n,q):
    screen(im,[(165.17,167.37),(167.41,170.94),(172.12,175.9)][n-1],t,q,*[
        ("Comentarios|en lote","Archivo CSV","Una columna llamada|«comentario»."),
        ("Clasificación|por tema","6 mensajes","Análisis local con|ejemplos en español."),
        ("Inspeccionar|el grupo","Exportar CSV","Los 200 informes|siguen intactos.")][n-1],
        [(362,417,1.39),(788,456,1.04),(1038,454,1.35)][n-1],
        [(339,514,1.72),(1024,425,1.53),(1057,525,1.64)][n-1],n==1)

def tasks(im,t,n,q):
    if n<3:
        screen(im,(196.85,200.64) if n==1 else (200.68,205.63),t,q,"De la idea|a la tarea" if n==1 else "Guardar|el avance","Seguimiento" if n==1 else "En curso","Comparar el respaldo|en una muestra nueva." if n==1 else "Producto e Ingeniería|revisarán los resultados.",(720,409,1.22),(716,437 if n==1 else 560,1.37))
    elif n==3:
        headline(im,"Supabase guarda cada ejecución","PostgreSQL   /   supabase/schema.sql",t)
        box(im,104,340,1001,473,'#151933',24,edge)
        schema=(ROOT/'supabase/schema.sql').read_text('utf8').splitlines()
        code=[s.strip() for s in schema if re.match(r'^(create table|kind |inputs |outputs |created_at )',s.strip())]
        for j,s in enumerate(code[:5]):
            txt(im,145,404+72*j,s,33,mint if j in (0,2,3) else white,670,a=out((t-j*.08)*2),fit=910)
        for j,(a,b) in enumerate([('inputs','Caso y presupuesto'),('outputs','Resultado y tarea')]):
            c=[purple,mint][j]
            txt(im,1206,401+j*190,a,57,c,800)
            txt(im,1206,488+j*190,b,37,white,580)
            line(im,[(1110,447+j*190),(1176,447+j*190)],c,3)
            dot(im,1110+66*(t%1),447+j*190,6,c)
        txt(im,108,850,'La sesión del navegador limita qué propuestas se pueden consultar.',30,soft,550)
    else:
        screen(im,(177.86,181.56),t,q,"Recuperar el|mismo plan","2 propuestas","Una por presupuesto.|Cada tarea conserva|su propio estado.",(723,417,1.19),(710,415,1.47))
def report(im,t,n,q):
    if n==1:
        screen(im,(206.78,208.75),t,q,"Una propuesta|para el equipo","Informe HTML","El documento reúne|pruebas, costo y plan.",(686,626,1.16),(607,750,1.55))
    else:
        screen(im,(221.77,223.14) if n==2 else (223.34,224.39),t,q,"Comparar dos|grupos nuevos" if n==2 else "Cuándo|detener la|prueba","Andes + Litoral" if n==2 else "Calidad","Medir el plazo, el costo|y las discrepancias." if n==2 else "Se detiene si empeora|la calidad del informe.",(707,524,1.47),(736,626,1.72))

def close_film(im,t,n,q,tt):
    if n<=2:
        slide(im,still('sara2.png'),(0,0,1020,1080),(488,360,1.01),(477,354,1.117),tt,0)
        tag(im,1110,217,"SARA   /   CASO FICTICIO",mint)
        txt(im,1105,360,'0 reclamos',98,white,800,fit=720)
        txt(im,1110,507,'La espera quedó registrada.',42,mint,740,a=out(tt*2),fit=724)
        for i in range(48):
            x=1121+(i%12)*53
            y=651+i//12*50
            dot(im,x,y,13*out((tt-.2-i*.009)*6),amber if i<3 else purple)
        return
    beam(im,1388,456,398,t)
    txt(im,127,212,'PRISM AI',124,white,800,a=out(t/.46))
    txt(im,133,406,'Los que no se quejan',60,mint,775,a=out((t-.17)/.56))
    txt(im,132,552,'Diseñado y desarrollado por',35,soft,520)
    txt(im,129,617,'Esteban Castañeda Morales',56,white,760,fit=1020)
    txt(im,134,700,'Ingeniero de Sistemas',36,purple,680)
    txt(im,134,849,'Caso simulado   ·   Narración sintética   ·   Imágenes de Sara generadas con IA',26,soft,550,fit=1650)
    if tt>.21:txt(im,1794,992,'TRUORA     /     AI FIRST',24,mint,800,'r',out((tt-.21)*3))

def breakdown(b,f):
    rows=ROWS[b]
    j=max(0,bisect.bisect_right([r['start'] for r in rows],f)-1)
    r=rows[j]
    return j+1,(f-r["start"])/FPS,limit((f-r["start"])/(r["end"]-r["start"]))

def animate(b,f):
    im=header(b).copy()
    n,t,q=breakdown(b,f)
    t=max(0,t)
    span=START[b+1]-START[b]
    u=(f-START[b])/span
    sec=(f-START[b])/FPS
    def render(asset,h,s,d,focus=(720,450,1),finish=None,left=False):
        screen(im,asset,t,q,h,s,d,focus,finish,left)
    if b==1:
        if n==8:
            units(im,t,"PRISM AI    /    LOS QUE NO SE QUEJAN","¿Cómo lo descubrirías?","Sara sigue esperando. Soporte recibió cero mensajes.",mint)
        else:sara(im,sec,u)
    elif b==2:question(im,sec,n,q)
    elif b==3:title(im,sec,u)
    elif b==4:hall(im,t,n,q)
    elif b==5:proof(im,t,n,q)
    elif b==6:evidence(im,t,n,q)
    elif b==7:doe(im,t,n,q)
    elif b==8:flow(im,t,n,q)
    elif b==9:local_ai(im,t,n,q)
    elif b==10:gemini(im,t,n,q)
    elif b==11:cloud(im,t,n,q)
    elif b==12:race(im,t,n,q)
    elif b==13:costs(im,t,n,q)
    elif b==14:impact(im,t,n,q)
    elif b==15:testprice(im,t,n,q)
    elif b==16:lab(im,t,n,q)
    elif b==17:filelab(im,t,n,q)
    elif b==18:tasks(im,t,n,q)
    elif b==19:report(im,t,n,q)
    else:close_film(im,(f-ROWS[20][2]['start'])/FPS,n,q,u)
    if 1<b<20:
        total=f/N
        line(im,[(96,1044),(1824,1044)],'#2a3049',4)
        line(im,[(96,1044),(96+1728*total,1044)],purple,4)
        dot(im,96+1728*total,1044,6,mint)
    if f<13 : im=Image.blend(Image.new("RGB",im.size,ink),im,out(f/13))
    if f>N-30: im=Image.blend(im,Image.new("RGB",im.size,'#070815'),ease((f-N+30)/29))
    return im
@lru_cache(3)
def caption_art(caption):
    tile=Image.new("RGBA",(W,155))
    for j in range(155):line(tile,[(0,j),(W-1,j)],(5,7,19,round(246*ease(j/55))),1)
    lines=caption.splitlines()
    for j,s in enumerate(lines):
        txt(tile,960,41+(2-len(lines))*27+j*53,s,42,white,660,'c',fit=1690)
    return tile
def captions():
    data=(VIDEO/"PRISM-AI-Truora.srt").read_text('utf8').strip().split('\n\n')
    return ['\n'.join(d.splitlines()[2:]) for d in data]
CAP=captions()
def paint(b,f,sub=True):
    im=animate(b,f)
    # La firma y el cierre tienen su propio espacio libre.
    if sub:
        r=ROWS[b][breakdown(b,f)[0]-1]
        if r['start']<=f<r['stop']+min(3,r['end']-r['stop']):
            z=caption_art(CAP[CUTS.index(r)])
            paste(im,z,0,925)
    if b not in (1,20) and f<START[b]+10:
        a=1-out((f-START[b]+2)/12)
        if a:
            x=round(W*a)
            box(im,0,0,x,1080,ink,0)
            line(im,[(x,0),(x,1080)],purple,6)
    return im
def file(b):
    return WORK/f'part-{b:02}.mp4'

def encode(b):
    """Cada capítulo se puede reanudar independientemente."""
    t0=time.monotonic()
    target=file(b)
    part=target.with_suffix('.inprogress.mp4')
    if target.exists() and os.getenv('PRISM_REDO')!='1':
        with av.open(str(target)) as chk:
            if chk.streams.video[0].frames==START[b+1]-START[b]:
                return b,"cache"
    proc=subprocess.Popen([FF,'-nostdin','-loglevel','error','-y','-f','rawvideo','-video_size','1920x1080','-framerate',str(FPS),'-pix_fmt','rgb24','-i','pipe:0','-an','-filter_threads','1','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p','-threads','2','-c:v','libx264','-preset','veryfast','-crf','16','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(part)],stdin=subprocess.PIPE)
    try:
        for f in range(START[b],START[b+1]):
            frame=paint(b,f)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        rc=proc.wait()
    if rc:raise RuntimeError(rc)
    with av.open(str(part)) as movie:
        assert movie.streams.video[0].frames==START[b+1]-START[b]
    part.replace(target)
    return b,round(time.monotonic()-t0,1)

def contact(chapters,per='cue',size=(312,175),name='corte.jpg'):
    def pick():
        for b in chapters:
            for k,r in enumerate(ROWS[b]):
                if per=='main' and k!=len(ROWS[b])//2:continue
                yield b,r['n'],r['start']+int(.65*r['frames'])
    jobs=list(pick())
    def pics():
        for b,n,f in jobs:
            yield paint(b,f)
    sheet(pics(),[f'{b}.{n}' for b,n,_ in jobs],name,4,size)
def finalize():
    files=[file(i) for i in range(1,21)]
    assert all(f.exists() for f in files)
    part=VIDEO/'PRISM-AI-Truora.mp4'
    with (WORK/'join.txt').open('w',encoding="utf8") as outp:
        for f in files:outp.write("file '"+f.name+"'\n")
    ffmpeg('-f','concat','-safe',0,'-i',WORK/'join.txt','-i',WORK/'master.wav','-map','0:v','-map','1:a','-map_metadata','-1','-metadata','title=PRISM AI · Los que no se quejan','-metadata','artist=Esteban Castañeda Morales','-metadata','comment=Truora · Analista de proveedores de producto · Simulación con datos ficticios y narración sintética','-metadata:s:a:0','language=spa','-c:v','copy','-c:a','aac','-b:a','192k','-ar',48000,'-t',f'{N/FPS:.6f}','-movflags','+faststart',part)
    print('MP4',part.stat().st_size,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='look':
        c=sys.argv[2]
        if c=='all':
            contact(range(1,21),'main',name='corte.jpg')
        elif c=='detail':
            contact([int(i) for i in sys.argv[3:]],size=(358,202),name="detail.jpg")
        else:
            b,k=map(int,c.split('.'));row=ROWS[b][k-1];paint(b,row['start']+int(.55*row['frames'])).resize((960,540)).save(WORK/'still.jpg',quality=93)
    elif sys.argv[1]=='master':finalize()
    else:
        blocks=[int(i) for i in sys.argv[1:]] or list(range(1,21))
        with ProcessPoolExecutor(max_workers=3) as pool:
            for job in concurrent.futures.as_completed([pool.submit(encode,b) for b in blocks]):
                print('FIN',job.result(),flush=True)
        if len(blocks)==20:finalize()
