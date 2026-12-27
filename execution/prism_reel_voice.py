"""Locución española en local. Cada frase se conserva como una toma sin editar."""
from prism_reel_sources import *
import onnxruntime as rt
from kokoro_onnx import Kokoro
import re, wave, time

AUDIO=VIDEO/"fuentes"/"voz-masculina"
AUDIO.mkdir(exist_ok=True)
# Los saltos se usan para alinear los movimientos y los subtítulos con las pausas reales.
lines="""Sara ya tiene el casco y la mochila.
Está lista para salir a repartir.
Pero hay un problema.
Su cuenta sigue pendiente de verificación.
La aplicación espera un informe para confirmar sus datos.
Pasan dos minutos. Sara sigue esperando.
Y nunca escribe a soporte.
¿Cómo descubrirías su problema?

Hoy recibes veinte mensajes por fallas de descarga,
y solo tres por demoras.
Si pudieras resolver un problema, ¿por cuál empezarías?

Esa es la decisión que enfrenta un analista de proveedores.
Con PRISM puede comparar tiempos, calidad y costos.
Veamos cómo funciona con datos ficticios.

Al pulsar Analizar el caso,
el agente cruza veintitrés mensajes con doscientos informes.
Cada luz representa un informe que tardó más de dos minutos.
Las tres luces naranjas tienen reclamo.
En las otras cuarenta y cinco demoras, nadie se quejó.

En Pruebas, contemos primero los mensajes.
Parece urgente corregir las descargas.
Ahora contemos informes.
Los veinte mensajes se refieren a solo cuatro archivos.
Abro uno y encuentro cinco reclamos sobre la misma descarga.

En cambio, hubo cuarenta y ocho demoras.
Este informe tardó cuatro minutos y dos segundos.
Más del doble del plazo, sin una sola queja.
Las demoras se concentran en consultas de Andes al registro vial.
Eso nos indica dónde investigar. Falta comprobar la causa.

¿Cómo llegó el agente a esa conclusión?
Esteban usó Codex para organizar el proyecto en tres capas.
Las directivas definen el objetivo.
La orquestación coordina los pasos.
Y los programas de ejecución hacen los cálculos reproducibles.

La interfaz usa React y TypeScript.
Vite prepara la versión que se publica.
El servidor de Python llama a un flujo privado de n8n.
Una condición dirige el caso completo por una ruta
y los comentarios individuales por otra.

El modelo local aprendió con ejemplos en español.
Compara las palabras de cada mensaje y reconoce el tema.
Python agrupa los informes por identificador,
verifica el plazo y calcula los costos.

¿Dónde interviene Gemini?
Recibe la recomendación calculada y las cifras.
La instrucción pide explicar la decisión en dos frases breves.
Python comprueba que se respete la acción y valida el formato.
En esta ejecución se activó la explicación local.

Cuando venció la prueba en la nube, Esteban instaló la versión comunitaria de n8n.
Docker empaqueta la aplicación y el flujo por separado.
Con apoyo de Composio, Esteban los desplegó en Railway.
El flujo es privado y la aplicación pide un código de acceso.

Volvamos a Sara.
¿Qué pasaría si Litoral consultara los datos al mismo tiempo que Andes?
Con Andes, el informe tardó doscientos cuarenta y dos segundos.
En la simulación, Litoral respondería en sesenta y cuatro.
Usaríamos la primera respuesta completa y válida.

¿Invertirías tres mil seiscientos pesos colombianos?
PRISM simula un respaldo para las primeras treinta y seis consultas a Andes,
en orden de llegada.
Cada intento cuesta cien pesos, aunque Andes responda a tiempo.
Así evitamos elegir de antemano las consultas que van a fallar.

De los doscientos informes, ciento cincuenta y dos llegaron a tiempo.
Con el respaldo serían ciento sesenta y cinco.
Trece mejoras por unos doscientos setenta y siete pesos cada una.
Las demoras bajarían de cuarenta y ocho a treinta y cinco.
Eso equivale a una reducción estimada del veintisiete coma uno por ciento.

Probemos el límite por mejora.
Con doscientos pesos conviene investigar.
Con trescientos, probar el respaldo.
Si bajamos el presupuesto total a mil ochocientos pesos,
llegarían a tiempo ciento cincuenta y ocho informes.

En el laboratorio podemos comprobar una queja.
Aquí el registro confirma la espera.
Cambio el número de informe y mantengo el mismo mensaje.
Ahora el registro muestra una entrega a tiempo.
PRISM propone pedir una aclaración y redacta una respuesta.

También podemos cargar un archivo de comentarios.
La inteligencia artificial agrupa los seis mensajes por tema.
Podemos revisar cada grupo y descargar la clasificación.

En Seguimiento, cada propuesta tiene una tarea,
un responsable y una fecha de revisión.
Supabase guarda los datos de entrada y los resultados en PostgreSQL.
Al recuperar una propuesta, conservamos su avance y evitamos duplicados.

El informe ejecutivo propone una prueba para Producto e Ingeniería.
Comparar dos grupos nuevos, medir tiempos y costos,
y detener la prueba si se pierde calidad.

Sara nunca escribió a soporte.
Aun así, pudimos detectar la demora.
Con PRISM, el equipo sabe qué mejora probar primero,
cuánto costaría y cómo comprobar si funciona."""
assert len(lines.split("\n\n"))==20
def spoken(t):
    for orig,pron in {"PRISM":"Prism","TypeScript":"Táip script","React":"Riáct","Codex":"Códex","n8n":"ene ocho ene","Gemini":"Yémini","Python":"Páiton","Docker":"Dóquer","Composio":"Compósio","Railway":"Réil güey","Supabase":"Súper béis","PostgreSQL":"Póstgres, ese cu ele","Vite":"Vit"}.items():
        t=t.replace(orig,pron)
    return t

def start():
    cfg=rt.SessionOptions()
    cfg.intra_op_num_threads=4
    cfg.inter_op_num_threads=1
    core=rt.InferenceSession(str(WORK/'kokoro-v1.0.onnx'),sess_options=cfg,providers=['CPUExecutionProvider'])
    return Kokoro.from_session(core,str(WORK/'voices-v1.0.bin'))

def generate():
    k=start()
    voice=.83*k.get_voice_style('em_alex')+.17*k.get_voice_style('em_santa')
    print('Voz ES',voice.shape,flush=True)
    config=[]
    for i,part in enumerate(lines.split('\n\n'),1):
        for j,line in enumerate(part.splitlines(),1):
            name=f"{i:02}-{j:02}.wav"
            file=AUDIO/name
            if not file.is_file():
                y,hz=k.create(spoken(line),voice,lang="es-419",speed=1.015,trim=False)
                # El recorte mantiene margen para las consonantes de entrada y salida.
                idx=np.flatnonzero(abs(y)>max(.002,abs(y).max()*.012))
                y=y[max(0,idx[0]-1650):idx[-1]+2800]
                y=y/np.max(abs(y))*.85
                fade=min(int(.009*hz),len(y)//3)
                y[:fade]*=np.linspace(0,1,fade)
                y[-fade:]*=np.linspace(1,0,fade)
                with wave.open(str(file),'wb') as w:
                    w.setparams((1,2,hz,0,'NONE',''))
                    w.writeframes((y*32767).astype('<i2').tobytes())
            with wave.open(str(file)) as w:
                dur=w.getnframes()/w.getframerate()
            config.append(dict(b=i,n=j,text=line,sec=round(dur,4),file=name))
        print(i,round(sum(x['sec'] for x in config),1),flush=True)
        (WORK/'voz.json').write_text(json.dumps(config,ensure_ascii=False,indent=1),'utf8')

if __name__=="__main__":generate()
