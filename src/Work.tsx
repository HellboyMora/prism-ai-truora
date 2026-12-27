import React,{useState} from "react"
import {ArrowRight, CheckCircle2, ClipboardList, Download, FileUp, LoaderCircle, MessageCircle, Sparkles, Clock3} from "lucide-react"
import {api,Decision,Guide,label,money,Result} from "./api"

export type Tracking={owner:string,date:string,status:string,result:string}
export type Resolution=Decision & {analysis:Guide,task?:Tracking,elapsedMs:number}
const duration=(ms:number)=>ms<1000?ms+" ms":(ms/1000).toLocaleString("es-CO",{maximumFractionDigits:2})+" s"
function saveFile(name:string,type:string,text:string){
  const url=URL.createObjectURL(new Blob([text],{type}))
  const a=document.createElement("a")
  a.href=url;a.download=name;a.click()
  setTimeout(()=>URL.revokeObjectURL(url),2000)
}
function escapeText(s:string){
  return s.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;")
}
const rate=(d:Decision)=>(d.outputs.recovered/d.outputs.lateIds.length*100).toLocaleString("es-CO",{maximumFractionDigits:1})+" %"
const reviewPlan=["Pedir a Andes los tiempos de las consultas que llegaron tarde.","Comparar una consulta a tiempo con otra tardía para localizar la demora.","Acordar una corrección y medir de nuevo antes de invertir."]
const plan=["Comparar dos grupos nuevos, uno con Andes y otro con Andes y Litoral en paralelo.","Medir cuántos informes llegan en dos minutos y cuánto cuesta cada mejora.","Verificar que los datos estén igual de completos. Detener la prueba si baja la calidad."]
function exportPlan(d:Decision,t?:Tracking){
  const s=d.outputs,a=d.inputs.audit,pilot=d.inputs.choice==="pilot"
  const reason=explain(d)
  const html='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>PRISM · Informe ejecutivo</title>'+
  '<style>body{margin:4% auto;padding:0 6%;max-width:760px;font:16px/1.48 system-ui;color:#202044}h1{line-height:1.12}h2{font-size:19px;color:#5235ac;margin:20px 0 5px}p{margin:6px 0}strong{color:#503bab}article{border-left:4px solid #00a890;padding:8px 18px;margin:16px 0;background:#effaf7}small{color:#505673}body{overflow-wrap:anywhere}@media print{body{font-size:11pt;margin:0 auto}}</style>'+
  '<small>PRISM AI · INFORME EJECUTIVO · CASO FICTICIO · '+new Date(d.created_at).toLocaleDateString("es-CO")+'</small>'+
  (pilot?'<h1>Reducir las demoras de verificación</h1><p>Probar a Litoral como segundo proveedor en una muestra controlada. Conservar la primera respuesta válida.</p>':'<h1>Investigar la demora con Andes</h1><p>Revisar los tiempos antes de pagar por otro proveedor.</p>')+
  (a?'<h2>Por qué es prioritario</h2><p>De 200 informes, '+a.late+' superaron los dos minutos. '+a.silent+' de esas demoras no tuvieron reclamo. Los 20 mensajes de descarga correspondían a '+a.downloads+' informes. La demora por sí sola no demuestra responsabilidad del proveedor.</p>':'<p>Alternativa simulada sobre 200 informes. Se observaron '+s.lateIds.length+' demoras.</p>')+
  '<article><strong>Estimación · '+rate(d)+' menos demoras</strong><p>'+s.baseline+' → '+s.after+' informes a tiempo. Quedarían '+s.remaining+' demoras. '+escapeText(reason)+'</p></article>'+
  '<p>Se simularon las primeras '+s.attempts+' solicitudes a Andes en orden de llegada. Cada intento costaría 100 COP, para un total de '+money(s.extraCost)+'. No se efectuaron pagos.</p>'+
  '<h2>Plan de acción</h2><ol>'+(pilot?plan:reviewPlan).map(x=>'<li>'+x+'</li>').join("")+'</ol>'+
  (a?'<p><strong>'+escapeText(a.source)+'</strong> · '+escapeText(a.advice)+'</p>':'')+
  '<h2>Seguimiento</h2><p>'+(t?.date?escapeText([t.owner,t.date,t.status,t.result||"Resultado pendiente"].join(" · ")):"Pendiente de asignación")+'</p>'+
  '<hr><small>Diseñado y desarrollado por Esteban Castañeda Morales · Ingeniero de Sistemas · © 2026 PRISM AI · Datos simulados</small></html>'
  saveFile("PRISM-informe-ejecutivo.html","text/html;charset=utf-8",html)
}
function Impact({d}:{d:Decision}){
  const [after,show]=useState(true)
  const [open,toggle]=useState(false)
  const s=d.outputs
  const saved=new Set(s.recoveredIds)
  const total=s.lateIds.length
  return <div className="impact">
    <button className="link" aria-expanded={open} onClick={()=>toggle(!open)}><Sparkles/>{open?"Ocultar ejemplo":"¿De dónde sale el "+rate(d)+"? Ver ejemplo"}</button>
    {open&&<section className="explainImpact">
      <div>
        <h3>Imagina que cada punto es un informe tardío.</h3>
        <p>Empezamos con {total} demoras. Si otra empresa ayudara, {s.recovered} de esos informes llegarían a tiempo. Quedarían {s.remaining} tardíos.</p>
        <b>{s.recovered} de {total} equivale al {rate(d)} de las demoras.</b>
      </div>
      <div>
        <div className="lens">
          <button aria-pressed={!after} onClick={()=>show(false)}>Hoy</button>
          <button aria-pressed={after} onClick={()=>show(true)}>Con ayuda</button>
        </div>
        <div aria-hidden="true" className="impactGrid">{s.lateIds.map((id,i)=><i key={id} className={after&&saved.has(id)?"rescued":""} style={{transitionDelay:(i%12)*28+"ms"}}/>)}</div>
        <div className="impactKey" aria-live="polite"><span>{after?s.remaining:total} tarde</span><span>{after?s.recovered:0} a tiempo</span></div>
      </div>
    </section>}
  </div>
}
function explain(d:Decision){
  const s=d.outputs,cap=d.inputs.ceiling
  if(!s.recovered)return "Sin entregas adicionales a tiempo, conviene investigar con Andes."
  const cost="Cada mejora costaría unos "+money(s.extraCost/s.recovered)
  if(cap==null)return cost+"."
  return cost+(s.extraCost<=cap*s.recovered?", dentro del límite de ":", por encima del límite de ")+money(cap)+"."
}
export function Executive({d,tracking,task,proof}:{d:Decision,tracking?:Tracking,task:()=>void,proof:()=>void}){
  const a=d.inputs.audit,s=d.outputs,pilot=d.inputs.choice==="pilot"
  return <section className="executive">
    <div className="over"><CheckCircle2/> {a?"Caso inicial":"Alternativa"} · {money(s.extraCost)} · Simulación</div>
    <h2>{pilot?<>Reducir la espera <em>con un segundo proveedor</em></>:<>Investigar con Andes <em>antes de gastar más</em></>}</h2>
    <p>{a?"De las "+a.late+" demoras, "+a.silent+" no tienen reclamo. ":""}{pilot?"Probar a Litoral junto a Andes y usar la primera respuesta completa. ":"Pedir los tiempos de cada etapa para averiguar dónde está la demora. "}{explain(d)}</p>
    <div className="benefits">
      <div><b>{rate(d)}</b><span>menos demoras · de {s.lateIds.length} a {s.remaining}</span></div>
      <div><b>+{s.recovered}</b><span>informes a tiempo · de {s.baseline} a {s.after}</span></div>
      <div><b>{s.recovered?money(s.extraCost/s.recovered):"—"}</b><span>{s.recovered?"por informe adicional a tiempo":"sin mejora estimada"}</span></div>
    </div>
    {s.recovered>0&&<Impact d={d}/>}
    <p className="fine">Estimación sobre 200 informes. Simular {s.attempts} solicitudes costaría {money(s.extraCost)} en total. Aún falta validar el resultado con casos nuevos.</p>
    <div className="actionPlan">
      <div><h3>Plan de acción</h3>{(pilot?plan:reviewPlan).map((txt,i)=><p key={txt}><span>{i+1}</span>{txt}</p>)}</div>
      <div className="checkIn"><h3>{tracking?.status==="Cerrado"?"Revisión cerrada":"Próxima revisión"}</h3>
        {tracking?.date?<><b>{tracking.owner}</b><p>{new Date(tracking.date+"T12:00:00").toLocaleDateString("es-CO",{dateStyle:"long"})} · {tracking.status}</p><p>{tracking.result?"Resultado registrado · "+tracking.result:"PRISM preparó la tarea. Cuando el equipo haga la prueba, registra aquí qué pasó."}</p></>:<p>Falta asignar fecha y responsable.</p>}
        <button className="primary" onClick={task}><ClipboardList/>Gestionar seguimiento</button>
      </div>
    </div>
    <div className="storyLinks">
      <button className="quiet" onClick={()=>exportPlan(d,tracking)}><Download/>Descargar informe ejecutivo</button>
      <button className="link" onClick={proof}>Consultar evidencia <ArrowRight/></button>
    </div>
    <small>El informe se abre sin conexión en el navegador. Puedes imprimirlo o guardarlo como PDF.</small>
  </section>
}
export function Receipt({result,show}:{result:Resolution,show:()=>void}){
  const g=result.analysis
  return <div className="receipt">
    <span><CheckCircle2/>Análisis completado en {duration(result.elapsedMs)}</span>
    <small>{g.messages.length} mensajes · {g.late.length+result.outputs.baseline} informes · {new Set(g.messages.map(m=>m.category)).size} temas · {result.reused?"Propuesta recuperada":"1 propuesta"}{result.task?.date?" · 1 tarea":" · Seguimiento por asignar"}</small>
    <button className="link" onClick={show}>Ver resultado final <ArrowRight/></button>
  </div>
}

type Batch={model:string,counts:Record<string,number>,rows:{text:string,category:string,evidence:string}[]}
export function CsvLab(){
  const [file,select]=useState<File>()
  const [report,set]=useState<Batch>()
  const [filter,choose]=useState("")
  const [error,fail]=useState("")
  const [busy,wait]=useState(false)
  async function run(){
    if(!file||busy)return
    wait(true);fail("");set(undefined);choose("")
    try{
      if(!/\.csv$/i.test(file.name)||file.size>32768)throw Error("Elige un CSV de hasta 32 KB.")
      let text=""
      try{text=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer())}
      catch{throw Error("Guarda el archivo como CSV UTF-8 y vuelve a probar.")}
      if(/@|https?:\/\/|www\.|(?:\d[\s()+.-]*){6}|\b(?:c[eé]dula|dni|pasaporte|tel[eé]fono|celular|direcci[oó]n|me llamo|mi nombre es)\b/i.test(text))
        throw Error("Quita los posibles datos personales o enlaces antes de analizar.")
      set(await api<Batch>("comments",{csv:text}))
    }catch(e){fail((e as Error).message)}finally{wait(false)}
  }
  const ordered=Object.entries(report?.counts||{}).sort((a,b)=>b[1]-a[1])
  const top=ordered.filter(([,n])=>n===ordered[0][1]).map(([k])=>label[k])
  return <div className="layout batch">
    <section className="box">
      <div className="over"><FileUp/> Clasificación por lotes</div>
      <h2>Prueba con tus mensajes</h2>
      <p>Usa solo comentarios ficticios. Descarga la plantilla, cambia los textos y vuelve a cargarla. Una fila por mensaje.</p>
      <a className="link" download href="/prism-ejemplo.csv"><Download/> Descargar ejemplo CSV</a>
      <label className="drop">Archivo CSV · UTF-8
        <input type="file" accept=".csv,text/csv" disabled={busy} onChange={e=>{select(e.target.files?.[0]);set(undefined);fail("")}}/>
        <small>Una columna llamada comentario · Hasta 100 filas y 32 KB.</small>
      </label>
      <p className="fine">El servidor procesa el texto con la IA local, sin enviarlo a Gemini ni guardarlo en la base de datos. El filtro puede pasar por alto nombres u otros datos personales.</p>
      <button className="primary" disabled={!file||busy} onClick={run}>{busy?<LoaderCircle className="spin"/>:<Sparkles/>}Clasificar archivo</button>
      {error&&<p className="fail" role="alert">{error}</p>}
    </section>
    <section className="box batchResults" aria-live="polite">
      {report?<><div className="over"><CheckCircle2/> {report.rows.length} comentarios clasificados</div>
        <h2>{top.length===1?"Tema más frecuente":"Empate entre temas"}</h2><p>{top.join(" · ")}</p>
        <div className="batchBars">{ordered.map(([k,n])=><button key={k} aria-pressed={filter===k} onClick={()=>choose(filter===k?"":k)}>
          <span>{label[k]}</span><span className="beamBar"><i style={{width:n/report.rows.length*100+"%"}}/></span><b>{n}</b>
        </button>)}</div>
        <p>Elige un tema para ver sus comentarios. Para saber cuántos informes fallaron, faltan sus números y registros de entrega.</p>
        <div className="batchRows">{report.rows.filter(r=>!filter||filter===r.category).map((r,i)=><p key={i}><b>{label[r.category]}</b> · {r.text}</p>)}</div>
        <button className="quiet" onClick={()=>saveFile("PRISM-clasificacion.csv","text/csv;charset=utf-8","\ufefftema,comentario\n"+report.rows.map(r=>[label[r.category],r.text].map(x=>'"'+x.replaceAll('"','""')+'"').join(",")).join("\n"))}><Download/> Descargar clasificación</button>
      </>:<><MessageCircle/><h2>¿De qué se quejan más?</h2><p>PRISM agrupa los mensajes por tema. Con el ejemplo podrás comparar demoras y descargas, leer cada comentario y descargar el resultado.</p></>}
    </section>
  </div>
}

export function Reply({out}:{out:Result}){
  const [copied,say]=useState(false)
  const c=out.check
  const response=out.status==="review"?"¿Podrías confirmar el número del informe y en qué paso ocurrió el problema?":out.status==="mismatch"?
    "El registro de "+c?.id+" no muestra esta falla. ¿Podrías confirmar el número del informe y la hora en que lo intentaste?":
    out.category==="demora"?"El informe "+c?.id+" tardó "+c?.seconds+" segundos y superó el plazo de dos minutos. El siguiente paso es revisar con el proveedor dónde ocurrió la demora.":
    "El registro confirma un error al descargar "+c?.id+". El equipo técnico puede revisar la descarga con este número de informe."
  return <div className="reply">
    <div className="over"><MessageCircle/> Respuesta sugerida · Borrador</div>
    <p>{response}</p>
    <button className="link" onClick={async()=>{try{await navigator.clipboard.writeText(response);say(true)}catch{saveFile("PRISM-respuesta.txt","text/plain",response)}}}>{copied?"Copiado":"Copiar respuesta"}</button>
  </div>
}
export function Duel({first,second}:{first:{id:string,seconds:number},second:CheckLike}){
  const max=Math.max(first.seconds,second.seconds,120)
  return <div className="duel">
    <h3><Clock3/>Mismo mensaje, dos registros</h3>
    {[first,second].map(c=><div key={c.id} className={c.seconds<=120?"fast":""}>
      <div className="row between"><b>{c.id} · {c.seconds>120?"Tarde":"A tiempo"}</b><strong>{c.seconds} s</strong></div>
      <div className="beamBar"><i style={{width:c.seconds/max*100+"%"}}/><u style={{left:120/max*100+"%"}}/></div>
    </div>)}
    <p>La línea marca 120 segundos. La IA detecta la misma queja. Solo {first.id} superó el plazo.</p>
  </div>
}
type CheckLike={id:string,seconds:number}

