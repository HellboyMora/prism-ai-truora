"""Genera las notas breves y el manual desde la muestra y los prompts que usa PRISM."""
from pathlib import Path
import ast
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit, ImageReader
from reportlab.lib.colors import HexColor
from prism_engine import dataset, simulate_live
from prism_ai import SYSTEM_PROMPT, classify_batch

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"entrega"
OUT.mkdir(exist_ok=True)
url="https://prism-production-c6b3f6d7.up.railway.app/"
tree=ast.parse((ROOT/"execution/prism_flow.py").read_text("utf8"))
prompt=next(n.value.value for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(getattr(t,"id","")=="prompt" for t in n.targets))
data=dataset()
pred=classify_batch([m["text"] for m in data["messages"]])
sim=simulate_live()
reported={m["checkId"] for m,r in zip(data["messages"],pred) if r["category"]=="demora"}
downloads={m["checkId"] for m,r in zip(data["messages"],pred) if r["category"]=="descarga"}
assert (len(sim["lateIds"]),len(set(sim["lateIds"])-reported),len(downloads),sim["after"],sim["extraCost"])==(48,45,4,165,3600)
ink="#171637";violet="#5932BF";mint="#006D65";body="#363956"
def txt(x,y,t,size=11,color=ink,font="Helvetica"):
    assert x+c.stringWidth(t,font,size)<582,(t,x)
    c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,y,t)
def rect(x,y,w,h,color,r=10):
    c.setFillColor(HexColor(color));c.roundRect(x,y,w,h,r,fill=1,stroke=0)
def begin(name,title,pages):
    global c,total,title0
    c=Canvas(str(OUT/name),pagesize=(595,842))
    c.setAuthor("Esteban Castañeda Morales");c.setTitle(title);total=pages;title0=title
def page(no,section,heading,lead):
    global y
    c.bookmarkPage(f"p{no}")
    c.addOutlineEntry(heading,f"p{no}",0)
    if total==17 and no>1:
        txt(450,32,"Índice",9,violet,"Helvetica-Bold")
        c.linkRect("","p1",(444,25,486,45),thickness=0)
    rect(0,756,595,86,ink,0)
    c.setStrokeColor(HexColor("#9DDCD7"));c.setLineWidth(1.2)
    p=c.beginPath();p.moveTo(45,779);p.lineTo(59,805);p.lineTo(73,779);p.close();c.drawPath(p)
    c.line(59,805,57,786);c.line(57,786,73,779);c.line(57,786,45,779)
    txt(85,786,"PRISM AI",17,"#FFFFFF","Helvetica-Bold")
    txt(360,789,section.upper(),10,"#B6F2E5","Helvetica-Bold")
    txt(44,716,heading,25,ink,"Helvetica-Bold")
    c.setLineWidth(.6);c.setStrokeColor(HexColor("#DFDAF4"));c.line(44,51,551,51)
    txt(44,32,"Diseñado y desarrollado por Esteban Castañeda Morales   ·   Ingeniero de Sistemas   ·   © 2026",8.7,body)
    txt(510,32,f"{no:02} / {total:02}",9,violet,"Helvetica-Bold")
    y=690
    para(lead,12,17,mint)
def para(s,size=11,lh=15.5,color=body):
    global y
    for row in simpleSplit(s,"Helvetica",size,507):
        txt(44,y,row,size,color);y-=lh
    y-=9
def block(h,s):
    global y
    y-=4;txt(44,y,h,14,violet,"Helvetica-Bold");y-=20;para(s)
def call(h,s,code=False):
    global y
    size=10.3 if code else 11
    lines=simpleSplit(s,"Helvetica",size,472)
    height=42+len(lines)*14
    rect(44,y-height+9,507,height,"#F1F0FE" if code else "#E6F7F4")
    txt(59,y-10,h,11,violet if code else mint,"Helvetica-Bold")
    y-=29
    for row in lines:
        txt(59,y,row,size,body);y-=14
    y-=22
def link():
    global y
    txt(44,y,"Abrir PRISM en Railway",11,violet,"Helvetica-Bold")
    c.linkURL(url,(43,y-4,181,y+11),relative=0)
    txt(190,y,"Acceso privado · El código se comparte por separado.",10,body)
    y-=26
def finish():
    print(title0,c.getPageNumber(),round(y))
    assert y>=40,"Texto demasiado largo"
    c.showPage()
def stats(items):
    global y
    for i,(value,legend) in enumerate(items):
        x=44+172*i;rect(x,y-54,163,64,"#F1F0FE")
        txt(x+12,y-17,value,20,violet,"Helvetica-Bold")
        txt(x+12,y-39,legend,10,body)
    y-=80
begin("PRISM-Notas.pdf","PRISM AI · Notas del reto",2)
page(1,"Notas del reto   /   Producto","Los que no se quejan","¿Qué conviene corregir primero cuando los usuarios que más esperan casi nunca escriben a soporte?")
link()
block("Mi punto de partida como analista de proveedores","En este rol revisaría incidentes, tiempos de respuesta, calidad y costos. Elegí automatizar una tarea concreta. Quise pasar de quejas dispersas a una prioridad verificable y un plan que Producto e Ingeniería puedan probar con un proveedor.")
block("La pregunta que cambia la prioridad","Una app de reparto espera un informe de verificación antes de activar la cuenta de un mensajero. Preparé 23 mensajes y 200 informes ficticios. Si mirara solo el buzón, investigaría primero las descargas. Quise comprobar si esa decisión se sostenía al contar informes diferentes.")
stats([("20 mensajes","sobre 4 descargas"),("3 de 48","demoras con reclamo"),("45","demoras sin reclamo")])
block("Cómo responde el agente","La IA local clasifica los comentarios por tema. Python cruza referencias únicas y contrasta los tiempos con un plazo de dos minutos. Las 48 demoras se concentran en consultas de Andes al registro vial. Esto justifica investigar la etapa, sin atribuir culpa ni inferir abandono.")
call("Propuesta · Probar un segundo proveedor","En las primeras 36 solicitudes a Andes simulé consultar también a Litoral y usar la primera respuesta válida. Cada intento cuesta 100 COP. Por 3.600 COP, 13 informes más llegarían a tiempo. El costo unitario de 277 COP cabe en el límite ficticio de 300 COP.")
block("Qué entregaría al equipo","PRISM guarda la propuesta y crea una tarea de revisión a siete días. Compararía dos grupos nuevos con y sin respaldo. Mediría puntualidad, costo adicional por mejora y discrepancias de contenido. Detendría el piloto si la calidad empeora.")
para("La simulación pasa de 152 a 165 informes a tiempo sobre 200. Son 6,5 puntos porcentuales más de puntualidad. La reducción relativa de demoras sería 13 de 48, un 27,1 %. Son hipótesis del ejercicio.",10.4,14)
para("React y TypeScript muestran la decisión. n8n conecta el análisis de Python con el flujo de trabajo. El servidor guarda el plan en Supabase. Docker permite ejecutarlo en Railway.",9.8,13)
finish()
page(2,"Notas del reto   /   Diseño","Cómo utilicé la inteligencia artificial","Separé la interpretación del lenguaje de los cálculos que un equipo debe poder reproducir.")
block("Dónde interviene la IA","Un clasificador local compara cada mensaje con ejemplos etiquetados en español y conserva la frase que respalda el tema. Python cuenta, simula y aplica la regla de costo. Gemini explica la recomendación y puede aportar otra lectura de una queja si el usuario lo solicita.")
call("Instrucción de recomendación · Texto enviado a Gemini",prompt,True)
block("Por qué diseñé así las instrucciones","La acción ya calculada viaja con las cifras agregadas. Pido una explicación corta, separada de los números, y valido que respete la acción. Para la segunda opinión pido categoría, cita literal y una pregunta si hay ambigüedad. Así puedo comprobar qué leyó el modelo y qué falta saber. El manual reproduce ambos prompts.")
block("Cómo me apoyé en IA para construir PRISM","Usé Codex para preparar datos sintéticos, implementar el flujo con Python y n8n, diseñar la interfaz y probar el agente. Al revisar la experiencia pedí que la propuesta fuera visible sin completar un cuestionario y que cada cifra pudiera comprobarse en registros concretos.")
block("Tres obstáculos y las decisiones que tomé","Al vencer la prueba de n8n Cloud utilicé n8n Community y un servicio privado en Railway. Cuando Gemini no devolvió una respuesta válida conservé el cálculo y una explicación local identificada. Para evitar inflar la mejora, el simulador elige solicitudes por orden de llegada y cobra todos los intentos, incluso si Andes responde a tiempo.")
call("Qué falta validar antes de usarlo con clientes","El lote es sintético y la cobertura equivalente de Litoral es un supuesto. Validaría el clasificador con comentarios autorizados, el costo real de la alternativa y la calidad de los datos. La demo no contrata proveedores, envía respuestas ni decide quién puede trabajar.")
finish()
c.save()
def screen(no,heading,lead,capture,items):
    global y
    page(no,"Producto   /   Guía de uso",heading,lead)
    img=ImageReader(str(ROOT/"docs"/(capture+".jpg")))
    w,h=img.getSize()
    scale=min(507/w,286/h)
    c.drawImage(img,(595-w*scale)/2,y-h*scale+5,width=w*scale,height=h*scale,mask="auto")
    y-=h*scale+14
    for j,(title,copy) in enumerate(items):
        rect(44,y-5,22,22,"#EAE6FA",7)
        txt(52,y+2,str(j+1),10,violet,"Helvetica-Bold")
        txt(76,y,title,12.2,ink,"Helvetica-Bold")
        y-=17
        for line in simpleSplit(copy,"Helvetica",10.9,472):
            txt(76,y,line,10.9,body);y-=14.3
        y-=15
    finish()

begin("PRISM-Manual.pdf","PRISM AI · Manual de producto y continuidad",17)
page(1,"Producto   /   Inicio","¿Qué problema conviene resolver?","PRISM ayuda al equipo de producto a encontrar fallas que casi nadie reporta, estimar una mejora y dejar una tarea para comprobarla.")
link()
call("Un caso para empezar","Sara necesita el resultado de una verificación para repartir pedidos. Hay 20 mensajes por descargas y solo 3 por demoras. ¿Qué atenderías primero? En PRISM puedes comprobar cuántos informes diferentes hay detrás de esas quejas.")
block("Elige tu ruta","Si quieres ver la decisión, pulsa Analizar el caso y después Ver resultado final. Para explorar el razonamiento sigue los cuatro pasos del caso. Para instalarlo o modificarlo, ve a la página 14.")
txt(44,y,"Índice interactivo",15,violet,"Helvetica-Bold");y-=24
for j,(name,num) in enumerate([("Entrada y acceso",2),("Hallazgo y guía",3),("Pruebas y mensajes",4),("Mapa y registros",5),("Solución y proveedores",6),("Cambiar presupuesto",7),("Resultado ejecutivo",8),("Tareas e historial",9),("Probar una queja",10),("Clasificar un CSV",11),("Mapa tecnológico",12),("Prompts y controles",13),("Instalar desde cero",14),("Operar y mantener",15),("Criterios de aceptación",16),("Diccionario de herramientas",17)]):
    x=44+(j%2)*256; top=y-(j//2)*29
    rect(x,top-7,249,24,"#F1EFFB" if j%2==0 else "#EAF9F6",6)
    txt(x+9,top,f"{num:02}",10,violet,"Helvetica-Bold");txt(x+37,top,name,10.6,body)
    c.linkRect("",f"p{num}",(x,top-7,x+249,top+17),thickness=0)
y-=245
para("En cada página, pulsa Índice para volver. Las capturas corresponden a una ejecución local con información ficticia. El tiempo, la fecha y la fuente de la explicación pueden variar.",10.2,14)
finish()
screen(2,"Abre el caso de Sara","Un informe es la respuesta que la aplicación espera para poder activar una cuenta. El proveedor es la empresa que consulta los datos y devuelve esa respuesta.","inicio",[
 ("Elige cómo entrar","Abre la demo de la página 1. En la web privada, pega el código recibido con la invitación. Si no tienes código, puedes abrir la copia local incluida en el ZIP siguiendo la página 14."),
 ("Pulsa Analizar el caso una vez","El botón indica que PRISM está trabajando. La IA interpreta los mensajes y el servidor comprueba los registros. Al terminar, verás el hallazgo, una propuesta y el estado de la tarea."),
 ("Distingue el caso de una prueba libre","El caso incluye 23 mensajes y 200 informes ya preparados. Para escribir tu propio ejemplo, abre Probar mensaje después de entrar. No incluyas datos personales."),
 ("Vuelve a tu trabajo","Si ya analizaste el caso en este navegador, Ver propuestas guardadas te lleva al historial sin generar otra propuesta. Si la sesión venció, introduce de nuevo el código.")])
screen(3,"Hallazgo · Los que no se quejan","La primera pantalla responde qué problema tiene mayor alcance. El plazo acordado en este ejemplo es de dos minutos por informe.","hallazgo",[
 ("Lee el número del centro","Las 48 luces representan informes tardíos. Las tres luces naranjas señalan quejas por demora. Las otras 45 indican que la demora existe aunque nadie haya escrito para reportarla."),
 ("Cambia lo que ves","Pulsa 3 con reclamo o 45 sin reclamo. El centro cambia de número. Pulsa Ver ejemplo para leer el tiempo registrado y los mensajes de ese grupo. Todos recupera el círculo inicial."),
 ("Sigue la guía a tu ritmo","Guíame ilumina una parte de la pantalla. Usa Siguiente, Atrás o Cerrar guía. Los cuatro números superiores permiten saltar entre etapas. El botón de pausa detiene el movimiento decorativo."),
 ("Ve directo al resultado","Ver resultado final abre la propuesta descargable. Si quieres defender la prioridad, pulsa Ver las pruebas. El tiempo de análisis mide la ejecución del servidor, no el ahorro de horas de una persona.")])
screen(4,"Pruebas · Varios mensajes, un solo caso","Una persona puede escribir varias veces sobre el mismo archivo. El equipo necesita saber cuántos informes distintos presentan un problema.","agrupacion",[
 ("Alterna los dos conteos","Contar mensajes muestra 20 textos de descarga y 3 sobre espera. Contar informes cambia el orden de prioridad. Hay 4 archivos con error de descarga y 48 entregas tardías."),
 ("Sigue las líneas de colores","Ver cómo se agrupan los mensajes conecta cada texto de descarga con su informe. Abre V-002 y lee sus cinco mensajes. Todos apuntan al mismo archivo. Repetir vuelve a dibujar los enlaces."),
 ("Revisa una demora silenciosa","Pulsa Ver este informe. V-003 tardó 242 segundos frente a los 120 acordados. Su registro permite saber que llegó tarde aunque no tenga un reclamo por demora."),
 ("Elige cuánto detalle necesitas","Volver a comparar recupera las barras. Explorar los 200 informes abre los datos. Comprobar una queja lleva al laboratorio. Ver la solución continúa el caso.")])
screen(5,"Mapa · Encuentra la evidencia","El mapa sirve para responder una pregunta concreta del equipo, por ejemplo qué registros respaldan las 45 demoras que pasaron inadvertidas.","mapa",[
 ("Abre un punto o usa la lista","En Pruebas pulsa Explorar los 200 informes. Cada punto es una solicitud. Consulta la leyenda y pulsa uno. En móvil, Ver registros permite buscar por número sin tocar un punto pequeño."),
 ("Busca V-003","El detalle identifica proveedor, fuente, costo original, segundos y estado de descarga. La raya marca el plazo. El costo del informe original es distinto del gasto adicional de pedir un respaldo."),
 ("Comprueba el alcance","Ver las 45 demoras sin reclamo filtra la lista. Leer mensajes muestra las 23 entradas y sus referencias. Una demora prueba que se superó el plazo. No demuestra abandono ni culpa."),
 ("Conserva la evidencia","Cómo funciona PRISM, al pie de la pantalla, explica la tecnología. Con el análisis abierto, Descargar análisis con evidencias guarda los datos en JSON, un archivo estructurado para revisión técnica.")])
screen(6,"Solución · Dos respuestas en paralelo","Andes consulta el registro vial. Litoral sería una segunda empresa a la que se pediría el mismo informe al mismo tiempo. Se usaría la primera respuesta completa y válida.","solucion",[
 ("Lee las dos barras","V-003 tardó 242 segundos con Andes. En la simulación, Litoral tardaría 64. Una barra corta representa menos espera. La línea de 120 segundos marca el plazo. Repetir vuelve a mostrar el ejemplo."),
 ("Descubre cómo decidió PRISM","En Cómo llegó PRISM a la solución elige Agrupar, Verificar, Simular o Proponer. Las cifras quedan visibles hasta que cambies de etapa. Revisarlas no consume otra consulta de Gemini."),
 ("Comprueba qué se comparó","La prueba cubre las primeras 36 solicitudes a Andes por orden de llegada. Cobrar cada intento evita suponer que se sabía por adelantado qué solicitud iba a fallar."),
 ("Elige una acción","Volver a los tiempos recupera la comparación. Descargar propuesta guarda un resumen de texto. Ver seguimiento abre el informe ejecutivo. El laboratorio de presupuesto es opcional.")])
screen(7,"Presupuesto · ¿Cuánto vale mejorar?","El presupuesto es el dinero total disponible. El límite por mejora es cuánto aceptarías pagar para que un informe adicional llegue a tiempo. Las cifras están en pesos colombianos ficticios.","presupuesto",[
 ("Compara antes y después","En Solución pulsa Probar otro presupuesto. Sin respaldo devuelve 152 informes a tiempo. Restaurar ejemplo recupera 3.600 COP. Cada 100 COP paga otro intento, incluso cuando Andes llega primero."),
 ("Haz la cuenta","De 36 intentos, 13 cambian un retraso por una entrega puntual. Dividir 3.600 entre 13 da unos 277 COP por mejora. Las 35 demoras restantes seguirían fuera de plazo."),
 ("Cambia el máximo por mejora","Con 200 COP conviene investigar los tiempos con Andes. Con 300 COP cabe una prueba con Litoral. Si no hay mejora, PRISM recomienda investigar. El límite se compara sin redondear."),
 ("Guarda una alternativa","Pulsa Guardar y ver propuesta. En Seguimiento selecciona el importe. El caso inicial sigue disponible. Si guardas el mismo escenario, recuperas su tarea. Cambiar solo el límite puede cambiar la recomendación.")])
screen(8,"Resultado final · Qué entregar al equipo","PRISM recomienda una prueba controlada. Antes de ampliar el uso de Litoral hay que comprobar la calidad de los informes con una muestra nueva.","plan",[
 ("Distingue el resultado observado del estimado","En los 200 registros, 152 llegaron a tiempo. La propuesta estima 165 a tiempo. Pasar del 76 % al 82,5 % significa mejorar la puntualidad en 6,5 puntos porcentuales."),
 ("Abre el ejemplo del 27,1 %","Pulsa Hoy para ver las 48 demoras. Con ayuda cambia de color las 13 que llegarían a tiempo. Se dividen 13 entre 48 porque se mide la reducción de demoras. Quedan 35."),
 ("Comparte el resultado","Descargar informe ejecutivo guarda un HTML autónomo. Ábrelo en un navegador e imprime a PDF si lo necesitas. Consultar evidencia vuelve a Pruebas o despliega la evidencia del historial."),
 ("Conoce el límite","La tarea queda registrada dentro de la demo. No se contrata un proveedor, se activa una cuenta ni se envían correos. El equipo debe ejecutar la prueba real y registrar el resultado.")])
screen(9,"Seguimiento · Comprueba la mejora","Producto e Ingeniería reciben una propuesta de revisión a siete días dentro de la demo. La persona responsable puede cambiar la fecha y conservar el resultado que observe.","tarea",[
 ("Abre la tarea correcta","Elige el presupuesto en Seguimiento. Pulsa Gestionar seguimiento para editar el responsable, la fecha y el estado. El monto de arriba te indica a qué propuesta pertenece la tarea."),
 ("Asigna responsable y fecha","Usa un área ficticia. Pendiente significa que aún no empieza la revisión. En curso indica que se está probando. Guarda el cambio y espera el aviso Seguimiento guardado."),
 ("Registra evidencia antes de cerrar","Cerrado exige texto en Resultado observado. Por ejemplo, «Mejoró el tiempo, pero faltaron campos. Se detuvo la ampliación». Copiar tarea prepara el texto para compartir."),
 ("Vuelve a consultarlo","Entra desde Ver propuestas guardadas en el mismo navegador. Al repetir un escenario se conserva su avance. Copiar tarea deja el texto en el portapapeles para compartirlo. Descarga la ficha antes de cambiar de equipo.")])
screen(10,"Laboratorio · Una queja, dos respuestas","En Probar mensaje, la IA identifica el tema del texto y el registro permite comprobarlo. El ejemplo es independiente del caso de Sara.","mensaje",[
 ("Pulsa Analizar comentario","Con V-003, la frase sobre una espera coincide con 242 segundos registrados. Comprobar el tema no confirma todos los detalles que pudiera afirmar el mensaje."),
 ("Cambia solo el informe","Pulsa Comparar con el informe V-001. La misma frase se cruza con 48 segundos. Ahora corresponde confirmar la referencia y la hora antes de investigar con el proveedor."),
 ("Prueba los otros ejemplos","Descarga comprueba si hubo un error de archivo. Contradicción da un resultado incompatible con el mensaje. Sin referencia y Mensaje ambiguo muestran cuándo pedir más información."),
 ("Revisa antes de compartir","Copiar respuesta toma un borrador que se arma con plantillas. La segunda opinión de Gemini es opcional y requiere conexión configurada. Si los modelos discrepan se pide aclaración.")])
screen(11,"Laboratorio · Clasifica un archivo","Usa Archivo CSV para agrupar muchos comentarios. Un CSV es una tabla de texto. En este ejercicio basta una columna con un mensaje ficticio por fila.","csv",[
 ("Descarga y modifica la plantilla","Elige Descargar ejemplo CSV. Deja comentario como encabezado y escribe entre 1 y 100 filas de 5 a 600 caracteres. Guarda en CSV UTF-8, máximo 32 KB. Entrecomilla los textos con comas."),
 ("Carga y clasifica","Elige el archivo guardado y pulsa Clasificar archivo. El ejemplo devuelve tres demoras, dos mensajes de descarga y un mensaje de otro tema. Elige una barra para leer los comentarios de ese grupo."),
 ("Interpreta el resultado","Los conteos describen mensajes. Sin identificadores ni tiempos no se puede deducir cuántas solicitudes fallaron. Descargar clasificación conserva todas las filas con su tema."),
 ("Si aparece un error","Elimina columnas adicionales, enlaces, fórmulas y datos personales. El filtro puede omitir nombres. El servidor clasifica en memoria con la IA local. No guarda el CSV ni lo envía a Gemini.")])


page(12,"Manual   /   Arquitectura","Qué hace cada tecnología","El navegador muestra el caso. El servidor coordina el análisis y es el único componente de la aplicación que utiliza las claves externas.")
for i,(label,explanation) in enumerate([
  ("01    Interfaz","React, TypeScript y Vite   /   Muestra el caso y llama a Python."),
  ("02    Servidor","Python   /   Valida la sesión y solicita el análisis del lote."),
  ("03    Orquestación","n8n   /   Distingue el lote guiado de un mensaje individual."),
  ("04    Evidencia","IA local y Python   /   Clasifican, cruzan registros y simulan."),
  ("05    Explicación","Gemini   /   Redacta una explicación de la acción calculada."),
  ("06    Registro","Supabase   /   Conserva la propuesta y la tarea de seguimiento.")]):
    rect(44,y-25,507,35,"#F2F0FC" if i%2==0 else "#E9F8F5",7)
    txt(55,y-11,label,10.5,violet if not i%2 else mint,"Helvetica-Bold")
    txt(186,y-11,explanation,10,body)
    y-=41
y-=14
block("Qué sucede al pulsar Analizar el caso","La interfaz solicita POST /api/resolve. El servidor envía el modo guiado a n8n. Este llama al análisis interno de Python, que agrupa los mensajes, comprueba los plazos y devuelve la evidencia. El servidor valida el lote, simula el respaldo, aplica la regla de costo y guarda la propuesta y la tarea.")
block("Qué rutas siguen los otros controles","Un mensaje individual usa la otra rama de n8n. El CSV, los cambios de presupuesto, la consulta de historial y el seguimiento van directamente a Python. La animación de Solución vuelve a mostrar el resultado guardado sin pedir otro análisis ni consumir Gemini.")
block("Cómo se publica y qué funciona localmente","Docker empaqueta cada servicio. Railway aloja la app web pública con acceso por código y un servicio n8n privado. En la copia sin conexión, Python coordina las tareas, SQLite sustituye a Supabase y se emplean reglas locales para explicar la solución.")
call("Herramientas de construcción","Codex ayudó a programar y probar. Composio facilitó la administración del despliegue. Quien abre la aplicación no necesita cuentas en estas herramientas.")
finish()
page(13,"Manual   /   IA","Instrucciones y controles","Estos dos textos se extraen del código que utiliza Gemini. La clasificación inicial del caso utiliza un modelo local y no requiere prompts.")
call("1   Recomendación   /   execution/prism_flow.py",prompt,True)
para("La petición incluye totales, costo, límite, plazo, número de mejoras y acción. Se exige JSON con action y advice. Solo se admite la acción calculada y una explicación sin cifras de 20 a 650 caracteres. Si la respuesta falla o se agota la cuota se conserva la explicación local.",10.8,14.8)
call("2   Segunda opinión   /   execution/prism_ai.py",SYSTEM_PROMPT,True)
para("Se envía el comentario ficticio sin la referencia de formato V-003. Se valida que la cita esté en el original. Si los modelos discrepan se solicita aclaración. La cita permite auditar la lectura y la opción incierto evita imponer una categoría cuando faltan datos.",10.8,14.8)
block("Qué significa la IA local","TF-IDF da más peso a las palabras y fragmentos que distinguen un tema. El algoritmo de vecinos cercanos compara el comentario con ejemplos en español ya etiquetados. La semejanza mide afinidad textual. No estima la probabilidad de que un proveedor haya causado el error.")
para("El borrador de respuesta se arma con plantillas según la evidencia. Pedir una segunda opinión a Gemini es opcional. La muestra, el presupuesto y los datos de prueba no se modifican al explorar el laboratorio.",10.5,14.5)
finish()
page(14,"Manual   /   Instalación","Abrir una copia del proyecto","La web publicada es la ruta más rápida. Para reproducir el caso sin internet, extrae el ZIP completo y abre la carpeta PRISM-AI. Necesitas Python 3.12.")
block("Windows","Abre Abrir PRISM.cmd. Deja abierta la ventana del servidor. Si no aparece el navegador, visita http://127.0.0.1:8743. Para detenerlo pulsa Ctrl+C en la ventana del servidor.")
block("macOS o Linux","Abre la terminal dentro de PRISM-AI y ejecuta python3 server.py --offline --open. Si el puerto está ocupado añade --port 8750 y usa http://127.0.0.1:8750. En Windows el comando equivalente empieza por python.")
call("Qué debes ver","El ZIP incluye la interfaz compilada en dist. Prueba el caso y comprueba 45 demoras sin reclamo, 13 mejoras y 277 COP. En Cómo funciona PRISM aparecerán Python y SQLite. El archivo de datos se crea en .tmp/prism.sqlite3.")
block("Para modificar la interfaz","Usa Node.js 22.12 o la rama 24 con npm. Ejecuta npm ci y después npm run build. Para desarrollo inicia python server.py --offline en una terminal y npm run dev en otra. Vite dirige las llamadas /api al servidor del puerto 8743.")
block("Para conectar servicios propios","En una copia de trabajo usa .env.example como plantilla de .env. En Supabase ejecuta supabase/schema.sql y configura SUPABASE_URL y SUPABASE_SECRET_KEY. Para Gemini define GEMINI_API_KEY y PRISM_GEMINI_MODEL con un modelo disponible. Reinicia Python sin --offline.")
block("Para incorporar n8n Community","Sigue orchestration/README.md. El instalador execution/setup_n8n.py prepara el flujo y el secreto de la instancia local. En Windows, Iniciar demo completa.cmd inicia los procesos. Ejecuta python execution/verify_stack.py --n8n --supabase si ambos están conectados. La comprobación guarda un ejemplo aislado.")
call("Separación de entornos","No copies las claves de la demo. En un nuevo despliegue configura secretos propios y publica solo el servicio prism. Los pasos, puertos y nombres de variables están en docs/arquitectura.md y orchestration/README.md.")
finish()
page(15,"Manual   /   Continuidad","Dónde cambiar y cómo comprobar","Empieza por una copia sin credenciales y datos ficticios. Pon en marcha el caso fijo antes de cambiar cualquier regla.")
block("Interfaz y animaciones","src/main.tsx coordina acceso, navegación y seguimiento. Story.tsx dibuja las cuatro etapas y la ayuda. Explain.tsx agrupa mensajes y explica la decisión. Field.tsx muestra los 200 registros. Work.tsx contiene el resumen, el CSV y la comparación de mensajes.")
block("Análisis, reglas y datos","server.py recibe las peticiones. En execution, prism_flow.py enlaza el análisis con la decisión. prism_ai.py clasifica y consulta a Gemini. prism_engine.py genera la muestra y simula. prism_comments.py procesa el CSV. prism_store.py guarda y recupera las ejecuciones.")
block("Cómo saber si sigue funcionando","Desde la raíz ejecuta python -m unittest discover -s tests -v. Para probar la interfaz instala las dependencias de desarrollo y Chrome. Inicia python server.py --offline --port 8744 y en otra terminal ejecuta npm run test:ui. Usa una copia de ensayo, ya que estas pruebas guardan propuestas ficticias.")
block("Si la demo pide de nuevo el código","La autorización web dura cuatro horas. La cookie que separa historiales dura siete días. Otra pestaña del mismo navegador permite retomar el caso. Cambiar de navegador o borrar las cookies puede impedir recuperarlo. Descarga el informe antes de cambiar de equipo. La caducidad de la cookie no borra las filas de la base.")
block("Si una integración no responde","Revisa Cómo funciona PRISM y el mensaje en pantalla. Si Gemini no responde, verifica la fuente de la explicación. Ante una demora de n8n o Supabase consulta las propuestas y los registros del servidor antes de repetir una escritura. El modo local permite aislar el problema.")
block("Antes de usar datos reales","El caso es una demostración. Sustituye el código compartido por identidades individuales, define permisos, retención, borrado y límites persistentes. Valida los ejemplos, el plazo y la tarifa con el equipo responsable. Los datos de prueba y las reglas fijas se documentan en docs/arquitectura.md.")
call("Referencia rápida","README.md explica cómo iniciar. docs/arquitectura.md detalla las rutas, los supuestos y la configuración. Los archivos de prueba están en tests. Regenera los PDF con python execution/brief.py y el ZIP con python execution/package_demo.py.")
finish()
page(16,"Producto   /   Validación","Cómo aceptar la entrega","Usa la muestra incluida y los valores iniciales. Cada comprobación tiene un resultado observable. Si falla, conserva la pantalla y el paso exacto para reproducirlo.")
block("01   Analista de proveedores · Elegir una prioridad","Abre la sesión y pulsa Analizar el caso una sola vez. Debe aparecer una propuesta con tarea. Comprueba 20 mensajes sobre 4 descargas y 3 quejas por 48 demoras. En Pruebas localiza V-003 y verifica que supera el plazo de dos minutos.")
block("02   Producto · Poner a prueba la recomendación","En Solución confirma 36 intentos y 13 mejoras por 3.600 COP. Cambia el límite por mejora de 300 a 200 COP. Al superar ese máximo, la propuesta debe pasar de probar el respaldo a investigar. Recupera el ejemplo original.")
block("03   Operaciones · Entregar el trabajo","Descarga el informe y ábrelo sin conexión. Comprueba que dice 165 a tiempo y presenta la mejora como estimación. Cierra una tarea con una observación ficticia y búscala en otra pestaña del mismo navegador. El resultado debe seguir ahí.")
block("04   Soporte · Evitar una conclusión equivocada","Compara la misma queja con V-003 y V-001. Una queda respaldada por el tiempo y la otra requiere más contexto. Prueba un texto sin referencia. El borrador debe pedir información. Ninguna respuesta se envía a una persona.")
block("05   Equipo técnico · Reproducir el análisis","Extrae el paquete en una carpeta limpia. Ejecuta la copia local sin claves. La clasificación del CSV de ejemplo debe sumar seis textos. Comprueba que la recomendación se mantiene sin Gemini y que la aplicación identifica la fuente utilizada.")
call("Dónde revisar el reto","Las notas resumen el problema, el diseño de instrucciones y los obstáculos. Las páginas 2 a 11 enseñan el producto. Las páginas 12 a 15 y 17 permiten retomarlo. El video de hasta cinco minutos se entrega aparte.")
finish()
page(17,"Manual   /   Referencia","Qué aporta cada herramienta","Para probar la web solo necesitas el navegador y el código de acceso. Esta lista sirve para identificar qué pieza revisar cuando quieras cambiar algo.")
block("Pantallas y movimiento","React 19 organiza las pantallas. TypeScript ayuda a detectar errores de datos antes de publicar. HTML y CSS dan estructura, color y movimiento. Canvas y SVG dibujan el prisma, las luces y los gráficos. Lucide aporta iconos. Inter y Manrope son las tipografías.")
block("Construcción y servidor","Node.js ejecuta las herramientas de desarrollo. npm instala las bibliotecas y Vite genera dist, la web lista para servir. Python 3.12 entrega esa web y atiende solicitudes HTTP. La aplicación intercambia datos en JSON y admite tablas de comentarios en CSV.")
block("Coordinación y memoria","n8n Community recibe una solicitud automática por una dirección privada llamada webhook y la dirige al análisis adecuado. Supabase ofrece PostgreSQL, donde se conservan los análisis y las tareas. SQL define las tablas. SQLite cumple esa función en un archivo local.")
block("Inteligencia artificial","TF-IDF y vecinos cercanos reconocen temas por parecido con ejemplos. Gemini, mediante la API de Google, explica la propuesta y puede revisar un mensaje. Codex ayudó a diseñar, programar y probar el producto durante el desarrollo.")
block("Publicación y conexión","Docker describe cómo empaquetar la web y n8n por separado. Railway ejecuta ambos servicios y mantiene n8n en una red privada. Composio facilitó la conexión con Railway durante el despliegue. El análisis de un caso funciona sin acceso a Composio.")
block("Pruebas y documentación","unittest verifica las reglas de Python. Playwright Core controla Chrome para comprobar la interfaz. ReportLab genera los PDF. pypdf y pypdfium2 permiten revisar su texto y su aspecto. PowerShell y los accesos .cmd facilitan el arranque en Windows.")
call("Dónde preguntar primero","Si cambian las cifras, revisa los registros y las reglas en Python. Si falla una pantalla, revisa React. Si falta una propuesta, comprueba la sesión y el almacenamiento antes de repetir el análisis.")
finish()
c.save()
