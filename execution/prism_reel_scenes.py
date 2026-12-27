"""Escenas editoriales, gráficos y fragmentos de la aplicación desplegada."""
from prism_reel_art import *

EDIT=json.loads((WORK/'edit.json').read_text('utf8'))
CUTS=EDIT['cues']
N=EDIT['frames']
START=[0]+[0 if b==1 else next(c['start'] for c in CUTS if c['b']==b) for b in range(1,21)]+[N]
ROWS={b:[c for c in CUTS if c['b']==b] for b in range(1,21)}
QCOLOR=[purple,mint,amber,aqua]
TABS=['EL CASO','LAS PRUEBAS','EL AGENTE','LA SIMULACIÓN','EL PILOTO']

def units(im,t,topic,value,caption,purple_value=purple):
    txt(im,105,263,topic,30,mint,780)
    txt(im,101,339,value,134,purple_value,800,a=out(t*1.8),fit=1610)
    for j,x in enumerate(caption.split('|')):
        txt(im,110,563+j*71,x,56,white,690,a=out((t-.15)*2),fit=1660)

def question(im,t,n,q):
    headline(im,"¿Qué atenderías primero?","Mensajes recibidos por el equipo de soporte",t)
    for i,(label0,number,c) in enumerate([("Fallas de descarga",20,purple),("Demoras",3,mint)]):
        x=105+i*879
        box(im,x,346,830,438,'#13162c',31,colorfade(ink,c,.38))
        txt(im,x+56,396,label0,44,white,760)
        show=out((t-(0 if i==0 else 2.95))/.6)
        if show:
            txt(im,x+46,505,str(round(show*number)),152,c,800)
            for j in range(number):
                u=out((t-(0 if i==0 else 2.95)-.028*j)/.42)
                if not u:continue
                a=x+353+j%5*85
                b=486+(j//5*64)+round((1-u)*18)
                col=colorfade('#15182b',c,u)
                box(im,a,b,66,44,col,13)
                ImageDraw.Draw(im).polygon([(a+9,b+37),(a+9,b+54),(a+26,b+38)],col)
                line(im,[(a+13,b+16),(a+51,b+16)],ink,3)
                line(im,[(a+13,b+26),(a+38,b+26)],ink,3)
    if n==3:txt(im,960,823,"¿Cuántos informes hay detrás de cada grupo?",40,white,730,'c',out(q*5))

def title(im,t,u):
    section(im,108,240,"TRUORA     /     ANALISTA DE PROVEEDORES","Los que no|se quejan","¿Qué problema merece|una prueba primero?",t,800)
    beam(im,1380,522,410,t)
    txt(im,1362,792,'PRISM  AI',48,white,800,'c')
    txt(im,114,810,"Esteban Castañeda Morales",34,white,730)
    txt(im,114,867,"Ingeniero de Sistemas   ·   Datos simulados",28,soft,500)

def proof(im,t,n,q):
    if n<3:
        screen(im,(50.5,55.4) if n==1 else 4,t,q,"El buzón de|soporte","20 frente a 3","Cada mensaje cuenta.|Una persona puede|escribir varias veces.",(1000,440,1.28),(1110,437,1.55))
    elif n==3:
        screen(im,(56.03,59.62),t,q,"Al revisar los|registros","4 frente a 48","Contamos cada informe|una sola vez.",(899,440,1.41),(1040,448,1.61))
    elif n==4:
        screen(im,(65.14,69.02),t,q,"Unir por|referencia","20 → 4","Una línea conecta cada|mensaje con su informe.",(1003,457,1.35),(1070,450,1.66))
    else:
        screen(im,(70.7,74.45),t,q,"Un mismo|archivo","V-002","5 mensajes sobre|el mismo incidente.",(723,453,1.46),(718,455,1.92))
def dots(im,x,y,t,count,first=0,mode=0):
    d=ImageDraw.Draw(im)
    for j in range(count):
        px=x+j%20*46
        py=y+j//20*45
        state=mint if j<first else amber
        a=out((t-.0035*j)*3.2)
        if a:
            dot(im,px,py,13*a,state if j>=first-13 or mode else '#50afaa')
            if j<first and mode==0 and j>=152:dot(im,px,py,18,None,'#b6fff0',2)
def hall(im,t,n,q):
    if n==1:
        screen(im,(10.9,14.4),t,q,"Una sola|acción","Analizar el caso","PRISM clasifica, verifica|y prepara la propuesta.",(441,543,1.55),(414,626,1.85))
    elif n==2:
        headline(im,"¿Qué relaciona el agente?","Un identificador común permite comprobar cada mensaje.",t)
        for i,(code,desc,text0,color) in enumerate([("23","mensajes","Lo que cuenta soporte",purple),("200","informes","Lo que registra el sistema",mint)]):
            left=[100,1140][i]
            box(im,left,346,679,420,'#13152e',30,colorfade(ink,color,.48))
            txt(im,left+48,385,code,128,color,800,a=out(q*4))
            txt(im,left+54,557,desc,50,white,730)
            txt(im,left+54,652,text0,33,soft,520)
        for i in range(6):
            line(im,[(782,426+i*48),(1140,426+i*48)],edge,2)
            dot(im,783+357*((t*.53+i*.18)%1),426+i*48,6,mint)
        box(im,838,510,244,78,'#272442',27,purple)
        txt(im,960,529,'ID · V-003',34,white,800,'c')
    else:
        screen(im,[(36.45,39.56),(39.72,42.96),(43.26,47.45)][n-3],t,q,*[
          ("Fuera del|plazo","48 de 200","El plazo acordado|es de 120 segundos."),
          ("Hubo una|queja","3 demoras","El registro respalda|la espera."),
          ("La espera|invisible","45 demoras","PRISM las encontró|al revisar los tiempos.")][n-3],(950,433,1.23),(1045,466,1.52))
def evidence(im,t,n,q):
    if n==1:
        screen(im,6,t,q,"¿Cuál afecta a|más informes?","48 vs. 4","Las demoras afectan a|12 veces más informes.",(986,448,1.35),(1090,446,1.76))
    elif n<=3:
        screen(im,(78.23,81.67) if n==2 else 9,t,q,"Sin mensaje|a soporte","242 segundos" if n==2 else "+122 s","Informe V-003|Plazo de 120 segundos.",(725,437,1.39+n*.11),(715,410,1.9))
    elif n==4:
        screen(im,(84.9,88.35),t,q,"Dónde se|concentran","Andes","Registro vial|200 informes trazables.",(830,530,1.12),(1030,551,1.47))
    else:
        screen(im,(89.29,92.7),t,q,"¿En qué etapa|se retrasó?","45 registros","Pedir a Andes el detalle|de los tiempos.",(712,449,1.34),(717,405,1.52))

def doe(im,t,n,q):
    if n<3:
        section(im,110,245,"ARQUITECTURA     /     DOE","Cómo trabaja|el agente","Esteban Castañeda Morales|Ingeniero de Sistemas",t)
        box(im,939,174,882,651,'#11152b',31,edge)
        txt(im,998,231,'Codex    /    Instrucción inicial',32,mint,790)
        txt(im,998,313,'AGENTS.md',54,white,800)
        for k,msg in enumerate(['«Tú operas dentro de una arquitectura de','3 capas que separa responsabilidades','para maximizar la confiabilidad».']):
            txt(im,998,440+k*59,msg,37,soft,530,a=out((t-.11*k)/.65),fit=770)
        tag(im,999,708,"DIRECTIVAS    /    ORQUESTACIÓN    /    EJECUCIÓN",purple)
        return
    headline(im,"Tres capas para una decisión","La IA ayuda a entender el texto. Las reglas fijan los cálculos.",t)
    for i,(letter,name,desc,location) in enumerate([('D','Directivas','Definir el caso y el plazo','AGENTS.md'),('O','Orquestación','Elegir la ruta de análisis','orchestration/prism.json'),('E','Ejecución','Contar y simular','execution/prism_flow.py')]):
        x=110+566*i
        k=out(((n-3)+q-i)*4)
        c=QCOLOR[i]
        box(im,x,368,530,412,colorfade("#11132b",c,.077*k),28,colorfade(edge,c,k),2)
        txt(im,x+39,415,letter,102,c,800,a=max(.3,k))
        txt(im,x+43,568,name,42,white,760,fit=443)
        txt(im,x+43,647,desc,29,soft,510,fit=451)
        txt(im,x+43,720,location,26,c,660)
        if n==i+3:marker(im,x+460,453,t,c)
    txt(im,110,842,"Codex apoyó el diseño, la programación y las pruebas.",33,soft,500)

def flow(im,t,n,q):
    if n<=2:
        section(im,104,225,'INTERFAZ    /    PRISM AI','De un clic|a una petición','React crea las pantallas.|TypeScript comprueba los tipos.',t,605)
        tag(im,107,679,'VITE    /    npm run build' if n==2 else 'src/main.tsx',mint,True)
        slide(im,still(1),(773,182,1050,658),(720,450,1),(750,498,1.15),q)
        txt(im,782,869,'POST  /api/resolve' if n==1 else "dist/    →    interfaz compilada",31,mint,690)
        return
    headline(im,'n8n elige la ruta','Flujo de PRISM  /  '+ 'orchestration/prism.json',t)
    box(im,100,340,1720,473,'#111530',32,edge)
    for x in range(139,1800,35):
        for y in range(360,804,35):dot(im,x,y,1,'#333853')
    nodes=[(266,573,'Recibir caso','Webhook'),(630,573,'¿Es el caso guiado?','Condición'),(1130,469,'Investigar los 23 mensajes','HTTP · Python'),(1130,698,'Contrastar un comentario','HTTP · Python'),(1653,573,'Devolver análisis','Respuesta')]
    for i in range(2):
        y1=469 if i==0 else 698
        c=[mint,purple][i]
        pts=[(266,573),(630,573),(840,y1),(1130,y1),(1410,y1),(1653,573)]
        line(im,pts,colorfade(edge,c,.55),3)
        f=(t*.39+i*.2)%1*5
        j=int(f)
        dot(im,ip(pts[j][0],pts[j+1][0],f-j),ip(pts[j][1],pts[j+1][1],f-j),9,c)
        txt(im,797,y1-53,'Lote' if not i else 'Mensaje',23,c,730,'c')
    for j,(x,y,name,kind) in enumerate(nodes):
        w=[238,300,418,423,286][j]
        active=j<2 or j==4 or n==4 and j==2 or n==5 and j==3
        c=mint if j!=3 else purple
        box(im,x-w/2,y-61,w,122,'#1a2141',22,c if active else edge,3)
        txt(im,x,y-34,kind,21,c if active else dim,740,'c')
        txt(im,x,y+4,name,28,white,760,'c',fit=w-24)
    txt(im,114,853,"Python   →   POST  /webhook/prism     ·     Red privada de Railway",31,mint,620)
def local_ai(im,t,n,q):
    if n<3:
        headline(im,'¿Qué cuenta este mensaje?','Modelo local en español   /   TF-IDF + k-NN',t)
        box(im,102,374,793,315,'#181b3b',34,edge)
        txt(im,148,424,"MENSAJE DE EJEMPLO",24,purple,760)
        txt(im,150,493,"«Llevo varios minutos",51,white,765)
        txt(im,150,562,"esperando el informe»",51,white,765)
        for i,msg in enumerate(['Aún espero mi informe.','El resultado tarda mucho.','La consulta sigue en proceso.']):
            y=342+i*123
            c=[mint,purple,aqua][i]
            line(im,[(900,517),(952,517),(1030,y+42),(1062,y+42)],c,2)
            u0=(t*.68+.1*i)%1
            dot(im,ip(948,1030,u0),ip(517,y+42,u0),5,c)
            box(im,1060,y,737,93,'#171932',18,edge)
            txt(im,1095,y+24,msg,35,white,610,a=out((t-.15*i)*2))
        tag(im,1059,744,"TEMA DETECTADO     /     DEMORA",mint,True)
        txt(im,111,835,"La semejanza de textos ayuda a clasificar. El plazo se verifica con los registros.",32,soft,500)
    else:
        headline(im,"Cada informe se cuenta una vez","Reglas reproducibles en Python   /   execution/prism_engine.py",t)
        for j,(s,name,desc) in enumerate([("V-003","Identificador","Agrupar referencias"),("120 s","Plazo","Comprobar cada entrega"),("100 COP","Costo por intento","Sumar todos los intentos")]):
            x=105+569*j
            box(im,x,355,536,395,'#151931',28,edge)
            txt(im,x+41,413,name,31,soft,630,fit=444)
            txt(im,x+38,503,s,86,QCOLOR[j],800,a=out((t-.06*j)*2),fit=448)
            txt(im,x+41,663,desc,30,white,610,fit=449)
        txt(im,109,835,'El cálculo parte de 200 informes y 23 mensajes de ejemplo.',34,mint,640)

def gemini(im,t,n,q):
    headline(im,"¿Cómo se explica la decisión?" if n<=3 else "Comprobar antes de mostrar","execution/prism_flow.py     ·     generateContent    /    application/json",t)
    box(im,104,343,989,503,'#121629',28,edge)
    txt(im,143,378,"API DE GEMINI    /    PETICIÓN",24,purple,790)
    if n<=2:
        vals=['"a_tiempo": 152,','"simulados": 165,','"recuperados": 13,','"costo_COP": 3600,','"accion": "pilot"']
        for j,v in enumerate(vals):
            txt(im,163,457+j*64,v,39,[white,aqua,mint,amber,purple][j],670,a=out((t-.14*j)*3))
    else:
        txt(im,149,458,"systemInstruction",37,white,780)
        for j,msg in enumerate(["«No atribuyas culpa ni inventes datos.","Usa dos frases breves sin números","porque se muestran aparte»."]):
            txt(im,148,550+j*58,msg,40,mint,620,a=out((t-.08*j)*3),fit=890)
    if n<5:
        txt(im,1167,382,'Validación de Python',42,white,790,fit=619)
        for i,s in enumerate(['Respuesta completa','Acción autorizada','Formato JSON válido','Consejo sin cifras nuevas']):
            y=506+i*75
            yes=n==4 and q>i*.18
            dot(im,1184,y+13,10,mint if yes else purple)
            txt(im,1217,y,s,34,white if yes else soft,620,fit=580)
    else:
        a=json.loads((UI/'datos.json').read_text("utf8"))
        txt(im,1162,379,"Origen de esta toma",39,white,780)
        tag(im,1160,458,a["fuente"],amber,True)
        txt(im,1166,581,'«Prueba el respaldo con una',36,white,650,fit=611)
        txt(im,1166,636,'muestra nueva y compara',36,white,650)
        txt(im,1166,692,'calidad y costo».',36,white,650)
        txt(im,1164,773,'El cálculo se conserva.',28,mint,620)

def cloud(im,t,n,q):
    if n==1:
        section(im,108,229,"DESPLIEGUE    /    N8N","Del período|de prueba a la|edición propia","El flujo se conserva en un archivo|que el equipo puede volver a usar.",t,780)
        box(im,989,235,805,515,'#151832',33,edge)
        for i,(s,v) in enumerate([("n8n Cloud","Prueba finalizada"),("n8n Community","Flujo alojado en Railway")]):
            yy=326+i*233
            dot(im,1084,yy+21,20,[amber,mint][i])
            txt(im,1151,yy,s,46,white,800)
            txt(im,1151,yy+70,v,32,[amber,mint][i],610)
        line(im,[(1084,375),(1084,523)],edge,3)
        marker(im,1084,ip(375,523,ease(q)),t)
        return
    headline(im,"Dos servicios en Railway","Docker define qué necesita cada servicio para arrancar.",t)
    for i,(x,cap,code,lines0,title0) in enumerate([(107,'Aplicación','Dockerfile',['FROM python:3.12-slim','COPY dist/ ./dist/','USER 65534'],'Acceso con código'),(1006,'Flujo privado','orchestration/Dockerfile',['FROM n8nio/n8n:2.50.20','USER node','/opt/prism/bootstrap.cjs'],'n8n · Red interna')]):
        c=[mint,purple][i]
        box(im,x,344,805,445,'#151931',27,c)
        txt(im,x+45,388,cap,46,white,790)
        txt(im,x+45,471,code,31,c,760)
        for j,row in enumerate(lines0):
            txt(im,x+49,550+j*64,row,33,soft,520,fit=686,a=out((t-j*.07)/.64))
        txt(im,x+12,833,title0,33,c,700)
    line(im,[(912,573),(1006,573)],purple,3)
    dot(im,912+94*(t*.85%1),573,10,mint)
    if n>=3:txt(im,1805,841,'Composio · Despliegue',24,soft,580,'r')
