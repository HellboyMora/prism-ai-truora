import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowRight,
  ArrowLeft,
  Check as Tick,
  CircleHelp,
  Download,
  History,
  FlaskConical,
  Layers3,
  ClipboardList,
  ScanSearch,
  X,
  RotateCcw,
  ChevronRight,
  Search,
  Sparkles,
  Database,
  Workflow,
  LoaderCircle,
  MessagesSquare,
  CheckCircle2,
  TriangleAlert,
  BookOpen,
} from "lucide-react";
import {
  api,
  Check,
  Decision,
  Guide,
  Sample,
  Scenario,
  Result,
  label,
  money,
  pct,
  download,
} from "./api";
import Field from "./Field";
import "./style.css";
import {Story, Trail, Sky, Spotlight} from "./Story"
import "./story.css"
import {CsvLab, Duel, Executive, Receipt, Reply, Resolution, Tracking} from "./Work"
import "./work.css"
import "./credit.css"

const topics = [
  ["descarga", "Falla la descarga"],
  ["demora", "El informe tarda más de 2 min"],
];
const names = ["Caso", "Probar mensaje", "Seguimiento"];
function Fail({ text }: { text: string }) {
  return text ? (
    <div role="alert" className="fail">
      <TriangleAlert />
      {text}
    </div>
  ) : null;
}
function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: React.ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    ref.current?.showModal();
  }, []);
  return (
    <dialog
      ref={ref}
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
      aria-label={title}
    >
      <section>
        <div className="row between dialogHead">
          <h2>{title}</h2>
          <button onClick={close} aria-label="Cerrar" className="icon">
            <X />
          </button>
        </div>
        {children}
      </section>
    </dialog>
  );
}
function Trace({ c }: { c: Check }) {
  return (
    <div className="trace">
      <div className="row between">
        <b>{c.id}</b>
        <span className={c.seconds > 120 ? "orange" : "teal"}>
          {c.seconds > 120 ? "Fuera de plazo" : "A tiempo"} · {c.seconds} s
        </span>
      </div>
      <p>
        {c.provider} · {c.source} · {money(c.cost)}
      </p>
      <div className="bar">
        <span
          style={{
            width: Math.min(100, c.seconds / 3.4) + "%",
            background: c.seconds > 120 ? "#ffb472" : "#54dcbf",
          }}
        />
        <i />
      </div>
      <div className="row between small">
        <span>0 s</span>
        <span>Plazo de 120 s</span>
        <span>340 s</span>
      </div>
      <p>
        Descarga ·{" "}
        {c.downloadIssue
          ? "Error al obtener el archivo"
          : "Sin error registrado"}
      </p>
    </div>
  );
}
function Examples({ sample, back }: { sample: Sample; back:()=>void }) {
  const result=useRef<HTMLElement>(null)
  const [first,remember]=useState<{id:string,text:string,seconds:number}>()
  const [compare, setCompare] = useState(false);
  const [text, write] = useState("La consulta sigue en proceso. Llevo varios minutos esperando."),
    [id, link] = useState("V-003"),
    [out, set] = useState<Result>(),
    [busy, wait] = useState(false),
    [error, fail] = useState("");
  function clear() {
    set(undefined);
    fail("");
  }
  async function run(reference=id,withGemini=compare) {
    wait(true);
    clear();
    try {
      const resultData=await api<Result>("analyze", {
          text,
          checkId: reference,
          compareGemini: withGemini && sample.external,
        })
      set(resultData)
      if(resultData.check && resultData.status==="match" && resultData.category==="demora")
        remember({id:resultData.check.id,text,seconds:resultData.check.seconds})
      requestAnimationFrame(()=>{
        result.current?.focus({preventScroll:true})
        result.current?.scrollIntoView({block:"nearest"})
      })
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <div className="layout lab" data-focus={!text?"load":!out?"run":"read"}>
      <section className="box">
        <div className="over">1 · Elige un mensaje</div><h2>Prueba con este mensaje</h2>
        <p>Pulsa <b>Analizar comentario</b> para probar este ejemplo. También puedes escribir una queja inventada y elegir su informe. Evita datos personales.</p>
        <label>
          Comentario
          <textarea
            maxLength={600}
            value={text}
            placeholder="Llevo varios minutos esperando el informe…"
            disabled={busy}
            onChange={(e) => {
              remember(undefined);write(e.target.value);
              clear();
            }}
          />
        </label>
        <label>
          Número del informe · Une la queja con su registro
          <select
            value={id}
            disabled={busy}
            onChange={(e) => {
              remember(undefined);link(e.target.value);
              clear();
            }}
          >
            <option value="">Sin referencia</option>
            {sample.checks.map((c) => (
              <option key={c.id} value={c.id}>
                {c.id} · {c.provider}
              </option>
            ))}
          </select>
        </label>
        <div className="small">Otros ejemplos</div>
        <div className="examples">
          {[
            [
              "Demora",
              "V-003",
              "La consulta sigue en proceso. Llevo varios minutos esperando.",
            ],
            ["Descarga", "V-002", "No puedo descargar el informe en PDF."],
            [
              "Contradicción",
              "V-001",
              "Llevo cinco minutos esperando el resultado.",
            ],
            ["Sin referencia", "", "No me deja descargar el archivo."],
            [
              "Mensaje ambiguo",
              "",
              "Ya terminé el registro, pero el archivo nunca llegó.",
            ],
          ].map(([caption, v, m]) => (
            <button
              key={caption}
              disabled={busy}
              onClick={() => {
                remember(undefined);write(m);
                link(v);
                clear();
              }}
            >
              {caption}
            </button>
          ))}
        </div>
        <details className="second">
          <summary>
            Segunda opinión de Gemini ·{" "}
            {sample.external ? "Opcional" : "Sin conectar"}
          </summary>
          <p>
            Contrasta la interpretación local con otra lectura del mensaje.
            Gemini puede sugerir una pregunta para aclarar la queja. El
            resultado técnico depende de los registros.
          </p>
          {sample.external ? (
            <label>
              <input
                type="checkbox"
                disabled={busy}
                checked={compare}
                onChange={(e) => {
                  setCompare(e.target.checked);
                  clear();
                }}
              />
              Enviar este comentario ficticio a Gemini al analizar
            </label>
          ) : (
            <small>
              Para activarla se necesita una clave de Google AI Studio
              configurada en el servidor. El modo local funciona sin ella.
            </small>
          )}
        </details>
        <button
          className="primary"
          disabled={busy || text.trim().length < 5}
          onClick={()=>run()}
        >
          {busy ? <LoaderCircle className="spin" /> : <Sparkles />}Analizar
          comentario
        </button>
        <Fail text={error} />
      </section>
      <section ref={result} tabIndex={-1} className="box result" aria-live="polite">
        {out ? (
          <>
            <div className="over">
              <ScanSearch /> 2 · {label[out.category]}
            </div>
            <h2>
              {
                {
                  review: "Falta evidencia",
                  match: "El registro coincide",
                  mismatch: "El registro no coincide",
                }[out.status]
              }
            </h2>
            {first&&first.text===text&&out.check&&first.id!==out.check.id&&out.category==="demora"&&out.status==="mismatch"&&<Duel first={first} second={out.check}/>}
            <div className="small">Palabras que usó la IA</div>
            <blockquote>«{out.evidence}»</blockquote>
            <p>{out.reason}</p>
            {out.check&&(!first||first.id===out.check.id||out.status!=="mismatch")&&<Trace c={out.check}/>}
            {first&&first.text===text&&out.check&&out.category==="demora"&&!/V-\d{3}/i.test(text)&&(
              <div className="labStart">
                {first.id===out.check.id?<><b>¿Y si cambiamos solo el informe?</b>
                  <p>Conserva el mensaje y prueba otro registro. Observa si la recomendación cambia.</p>
                  <button className="quiet exampleStart" disabled={busy} onClick={()=>{link("V-001");setCompare(false);run("V-001",false)}}>Comparar con el informe V-001</button>
                </>:<button className="link" onClick={()=>{link(first.id);run(first.id,false)}}>Volver a {first.id} <ArrowRight/></button>}
              </div>
            )}
            <h3>3 · Próximo paso</h3>
            <p>{out.action}</p>
            <Reply out={out}/>
            <button className="link" onClick={()=>{back();window.scrollTo(0,0)}}><ArrowLeft/> Volver al inicio</button>
            <small>Modelo · {out.model}</small>
            {out.review && (
              <div className="trace">
                <b>Segunda opinión · Gemini</b>
                {out.review.available ? (
                  <>
                    <p>
                      {label[out.review.category || "incierto"]} ·{" "}
                      {out.review.category === out.category
                        ? "Coincide con la IA local"
                        : "Interpretaciones distintas. Revisar antes de decidir."}
                    </p>
                    <blockquote>«{out.review.evidence}»</blockquote>
                    {out.review.question && <p>{out.review.question}</p>}
                    <small>{out.review.model}</small>
                  </>
                ) : (
                  <p>
                    Gemini no devolvió una respuesta válida. Se conserva el
                    resultado local.
                  </p>
                )}
              </div>
            )}
          </>
        ) : (
          <div className="empty">
            <ScanSearch />
            <div className="listening" aria-hidden="true">{Array.from({length:29},(_,i)=><i key={i} style={{animationDelay:-i*.18+"s",height:12+38*Math.sin(i*.33)**2}}/>)}</div>
            <h2>{busy?"Comprobando el mensaje…":"Así llega la queja"}</h2>
            <div className="previewMsg"><small>{id?"Informe "+id:"Sin número de informe"}</small><p>{text||"Escribe un mensaje ficticio para empezar."}</p></div>
            <p>{busy?"La IA interpreta el texto y PRISM busca el registro asociado.":"Pulsa Analizar comentario para ver la evidencia, la acción recomendada y un borrador de respuesta."}</p>
          </div>
        )}
      </section>
    </div>
  );
}

function followLines(v?:Tracking){
  return v?.date ? ["Seguimiento · "+v.status,"Responsable: "+v.owner,"Revisar el "+v.date,"Resultado observado: "+(v.result||"Pendiente")] : []
}
function auditLines(d:Decision){
  const a=d.inputs.audit
  return a?["Análisis "+a.runId+" · "+a.model,"Demoras: "+a.late+" · Sin reclamo: "+a.silent+" · Descargas con error: "+a.downloads,"Ejemplo sin reclamo: "+a.reference,a.source+" · "+a.advice]:[]
}
function report(d: Decision) {
  const s = d.outputs;
  return [
    "PRISM AI · Diseñado y desarrollado por Esteban Castañeda Morales · Ingeniero de Sistemas · © 2026",
    ...auditLines(d),
    "Máximo por informe recuperado: "+(d.inputs.ceiling==null?"Por definir":money(d.inputs.ceiling)),
    "Costo por recuperación: "+(s.recovered?money(s.extraCost/s.recovered):"Sin recuperaciones"),
    "Caso ficticio · Registro de mensajeros en Colombia",
    new Date(d.created_at).toLocaleString("es-CO"),
    "Propuesta de PRISM: " +
      (d.inputs.choice === "pilot"
        ? "Recomendar un piloto con Litoral"
        : "Investigar con Andes antes de cambiar"),
    "Objetivo: completar los informes en 120 segundos sin perder cobertura.",
    "Se observaron " +
      s.lateIds.length +
      " verificaciones tardías de 200. El retraso no demuestra abandono ni responsabilidad de un proveedor.",
    "Simulación: respaldo simultáneo en las primeras " +
      s.attempts +
      " consultas de Andes por orden de llegada, 100 COP por intento. Cobertura equivalente supuesta.",
    "A tiempo: " +
      s.baseline +
      " → " +
      s.after +
      ". Recuperadas: " +
      s.recovered +
      ". Aún tarde: " +
      s.remaining +
      ". Costo extra: " +
      money(s.extraCost) +
      ".",
    "Referencias recuperadas: " +
      (s.recoveredIds.join(", ") || "ninguna") +
      ".",
    d.inputs.choice==="pilot"?"Producto e Ingeniería deben comprobar la calidad, el costo y los tiempos en una muestra nueva.":"Pide a Andes el tiempo de cada etapa y compara una solicitud puntual con otra tardía para localizar la demora.",
    "No se ejecutaron cambios sobre proveedores reales.",
  ].join("\n\n");
}
function taskText(d: Decision) {
  const s=d.outputs, pilot=d.inputs.choice==="pilot";
  return [
    pilot ? "Evaluar a Litoral como respaldo de Andes" : "Investigar tiempos de respuesta con Andes",
    "Caso simulado · Registro vial · Colombia · " + d.id.slice(0,8),
    "Evidencia",
    s.lateIds.length+" de 200 verificaciones superaron los 120 segundos. La causa sigue pendiente de confirmación.",
    "Responsable propuesto",
    pilot ? "Producto con apoyo de Ingeniería y Proveedores" : "Analista de proveedores con apoyo de Ingeniería",
    "Trabajo solicitado",
    pilot ? "Comparar con un grupo sin respaldo. Validar cobertura y calidad antes de probar en paralelo. El escenario de "+s.attempts+" consultas cuesta "+money(s.extraCost)+" y recupera "+s.recovered+" informes. El costo estimado por informe recuperado es "+money(s.extraCost/s.recovered)+"." :
    "Pedir a Andes los tiempos por etapa de "+s.lateIds.slice(0,3).join(", ")+". Contrastar hora de envío, respuesta de la fuente y entrega del informe. Comparar con un caso a tiempo.",
    "Criterio de cierre",
    pilot ? "Comparar con el "+pct(s.baseline)+" inicial. Documentar el porcentaje a tiempo, costo por recuperación y discrepancias. Pausar si la calidad empeora." :
    "Documentar en qué etapa se concentra la demora, acordar una acción y repetir la medición en una muestra nueva. Si faltan datos, registrar qué evidencia queda pendiente."
  ];
}

function TrackingForm({d,updated}:{d:Decision,updated:(v:Tracking)=>void}){
  const pilot=d.inputs.choice==="pilot"
  const [v,set]=useState<Tracking>(d.task??{owner:pilot?"Producto e Ingeniería":"Equipo de proveedores",date:"",status:"Pendiente",result:""})
  const [busy,wait]=useState(false),[message,tell]=useState(""),[error,fail]=useState("")
  const dirty=!d.task||(["date","owner","status","result"] as const).some(k=>d.task?.[k]!==v[k])
  const lines=taskText(d)
  const needsResult=v.status==="Cerrado"&&!v.result.trim()
  return <form className="tracking taskForm" onSubmit={async e=>{
    e.preventDefault()
    if(!dirty||needsResult||busy)return
    wait(true);tell("");fail("")
    try{const data=await api<Tracking>("follow",{id:d.id,...v});set(data);updated(data);tell("Seguimiento guardado")}
    catch(e){fail((e as Error).message)}finally{wait(false)}
  }}>
    <div className="over">{money(d.outputs.extraCost)} · {d.outputs.after} de 200 a tiempo en la simulación</div>
    <h3>{lines[0]}</h3>
    <p>{pilot?"Compara los tiempos con y sin Litoral. Comprueba que los informes sigan completos.":"Pide a Andes los tiempos de cada etapa y averigua dónde se acumula la espera."}</p>
    <details className="meaning"><summary>Criterio de cierre</summary><p>{lines[7]}</p><p>{lines[9]}</p></details>
    <fieldset disabled={busy} onChange={()=>{tell("");fail("")}}>
      <label>Estado<select value={v.status} onChange={e=>set({...v,status:e.target.value})}>{["Pendiente","En curso","Cerrado"].map(t=><option key={t}>{t}</option>)}</select></label>
      <small>{v.status==="Pendiente"?"Si la prueba aún no empezó, deja la tarea pendiente. Cuando comience, elige En curso y guarda.":v.status==="En curso"?"La revisión está en marcha. Puedes anotar avances y volver después.":"Registra qué ocurrió al comprobar la propuesta. Usa un ejemplo ficticio en esta demo."}</small>
      <div className="taskFields">
        <label>Responsable o área<input required maxLength={80} value={v.owner} onChange={e=>set({...v,owner:e.target.value})}/></label>
        <label>Fecha de revisión<input required type="date" value={v.date} onChange={e=>set({...v,date:e.target.value})}/></label>
      </div>
      <label>Resultado observado {v.status==="Cerrado"?"(obligatorio)":"(opcional)"}<textarea required={v.status==="Cerrado"} maxLength={900} value={v.result} placeholder={pilot?"Ejemplo ficticio · La espera bajó, pero faltaban datos. Pausamos la prueba.":"Ejemplo ficticio · Andes encontró la demora y acordamos repetir la medición."} onChange={e=>set({...v,result:e.target.value})}/></label>
    </fieldset>
    <div className="taskSave">
      <Fail text={error}/>
      <button className="primary" disabled={busy||!dirty||needsResult}>{busy?"Guardando…":"Guardar seguimiento"}</button>
      <div role="status">{message&&<strong>{message}</strong>}<small>{needsResult?"Anota un resultado para cerrar.":dirty?"Guarda los cambios en esta propuesta para poder retomarlos.":"Guardado en Seguimiento · "+v.status+". Puedes cerrar esta ventana."}</small></div>
    </div>
    <button className="quiet" disabled={busy||dirty} type="button" onClick={async()=>{
      const content=[...lines.slice(0,4),"Escenario simulado · "+money(d.outputs.extraCost)+" · "+d.outputs.after+" de 200 a tiempo"+(d.inputs.ceiling!=null?" · Límite por mejora "+money(d.inputs.ceiling):""),...lines.slice(6),...followLines(v)].join("\n\n")
      try{await navigator.clipboard.writeText(content);tell("Tarea copiada. Pégala en tu correo o chat.")}
      catch{download("Tarea-PRISM.txt",content);tell("Tarea descargada para compartir.")}}}>Copiar tarea</button>
    <small>Copia el plan y el último seguimiento guardado para pegarlos en un correo o chat. PRISM no envía mensajes ni programa avisos.</small>
  </form>
}
type SavedProps={result?:Resolution;proof:()=>void;back:()=>void;onUpdate:(id:string,v:Tracking)=>void;
 selected?:string;pick:(id:string)=>void;notice:string;edit:(d:Decision)=>void;editor:React.ReactNode}
function Saved({back,onUpdate,result,proof,selected,pick,notice,edit,editor}:SavedProps) {
  const [task,openTask]=useState(false)
  const [rows,set]=useState<Decision[]>(),[error,fail]=useState("")
  useEffect(()=>{
    let mounted=true
    api<Decision[]>("history").then(list=>{if(mounted)set(list)}).catch(e=>{if(mounted)fail(e.message)})
    return ()=>{mounted=false}
  },[])
  useEffect(()=>{
    if(!rows)return
    const tab=document.querySelector<HTMLElement>(".planList [aria-pressed=true]")
    const box=tab?.parentElement
    if(tab&&box)box.scrollLeft+=tab.getBoundingClientRect().left-box.getBoundingClientRect().left-(box.clientWidth-tab.offsetWidth)/2
  },[rows,selected])
  if(!rows)return error?<Fail text={error}/>:<p role="status">Consultando propuestas…</p>
  if(!rows.length)return <div className="empty"><h2>Aún no hay propuestas</h2><p>Pulsa Analizar el caso en la bienvenida.</p><button className="primary" onClick={back}>Volver al inicio</button></div>
  const base=rows.find(r=>r.inputs.audit)
  const d=rows.find(r=>r.id===selected)??base??rows[0]
  const v=d.task,s=d.outputs
  const audit=d.id===result?.id?result.inputs.audit:d.inputs.audit
  const current={...d,inputs:{...d.inputs,audit}}
  const alternatives=[...rows].sort((a,b)=>a.outputs.extraCost-b.outputs.extraCost||(a.inputs.ceiling??0)-(b.inputs.ceiling??0))
  function evidence(){
    if(result){proof();return}
    const detail=document.getElementById("evidence-"+d.id) as HTMLDetailsElement|null
    if(detail){detail.open=true;detail.scrollIntoView({block:"center"});detail.querySelector("summary")?.focus({preventScroll:true})}
  }
  return <div className="box">
    <div className="comparePlans">
      <div className="row between"><div className="over"><History/> Propuestas guardadas · {rows.length}</div>
        <button className="quiet" onClick={()=>edit(d)}>{editor?"Cerrar simulador":"Probar otro presupuesto"}</button>
      </div>
      <p>De 200 informes, {s.baseline} llegaron a tiempo. {rows.length===1?"La misma prueba se guarda una sola vez. Prueba otro presupuesto para comparar.":"Elige una propuesta para ver su plan y su tarea. El gasto cambia la simulación y el límite cambia qué conviene hacer."}</p>
      {editor}
      {notice&&<p className="savedNotice" role="status">{notice}</p>}
      {rows.length>1&&<div className="planList" aria-label="Comparar propuestas">{alternatives.map(r=>
        <button key={r.id} aria-pressed={d.id===r.id} onClick={()=>pick(r.id)}>
          <b>{money(r.outputs.extraCost)}</b>
          <span>{r.outputs.after} a tiempo · +{r.outputs.recovered}</span>
          <small>{r.inputs.ceiling!=null?"Límite "+money(r.inputs.ceiling):"Sin límite definido"} · {r.inputs.choice==="pilot"?"Probar Litoral":"Investigar"}</small>
          <small>{r.task?.status||"Por asignar"}{r.inputs.audit?" · Inicial":""}</small>
        </button>)}</div>}
      <small>{d.inputs.audit?"Caso inicial · guardado automáticamente al analizar el caso":"Alternativa guardada desde el simulador"} · {new Date(d.created_at).toLocaleString("es-CO")}</small>
    </div>
    <Executive key={d.id} d={current} tracking={v} task={()=>openTask(true)} proof={evidence}/>
    <details id={"evidence-"+d.id} className="meaning"><summary>Ver evidencia y recomendación</summary>
      <h3>{d.inputs.choice==="pilot"?"Proponer un piloto con Litoral":"Investigar con Andes"}</h3>
      {audit?auditLines(current).map(x=><p key={x}>{x}</p>):<p>PRISM simuló {s.attempts} consultas a 100 COP por intento. Con {money(s.extraCost)} se recuperarían {s.recovered} informes. {s.recovered?"Costo por mejora de "+money(s.extraCost/s.recovered)+".":"Sin mejoras, conviene investigar."}</p>}
      <p>Informes que pasarían a tiempo · {s.recoveredIds.join(", ")||"Ninguno"}</p>
    </details>
    {!!d.previous?.length&&<details className="meaning"><summary>Seguimientos de copias anteriores</summary>{d.previous.map((old,i)=><p key={i}>{followLines(old).join(" · ")}</p>)}</details>}
    <div className="storyLinks">
      <button className="quiet" onClick={()=>download("PRISM-"+d.id.slice(0,8)+".txt",[report(current),...followLines(v)].join("\n\n"))}><Download/>Descargar ficha</button>
      <button className="link" onClick={back}>Volver al inicio <ArrowRight/></button>
    </div>
    {task&&<Modal title="Tarea de seguimiento" close={()=>openTask(false)}>
      <TrackingForm d={current} updated={value=>{onUpdate(d.id,value);set(rows.map(r=>r.id===d.id?{...r,task:value}:r))}}/>
    </Modal>}
  </div>
}


function App({sample,initial,home}:{sample:Sample,initial?:Resolution,home:()=>void}) {
  const [data,setData]=useState(initial)
  const [tab,setTab]=useState(initial?0:2)
  const [modal,show]=useState(""),[filter,filterBy]=useState(""),[query,search]=useState("")
  const [budget,change]=useState(3600),[cap,setCap]=useState("300")
  const [selected,pickPlan]=useState(initial?.id),[notice,notify]=useState(""),[version,reload]=useState(0)
  const [scenario,setScenario]=useState(data?.outputs)
  const [error,fail]=useState(""),[busy,wait]=useState(false)
  const [opinion,advise]=useState<{source:string,advice:string}>()
  const [panel,expand]=useState("")
  const [batch,setBatch]=useState(false)
  const [stage,setStage]=useState(0)
  const [proofPreview,preview]=useState<boolean>()
  const [guideOn,guide]=useState(false)
  const [paused,pause]=useState(()=>matchMedia("(prefers-reduced-motion: reduce)").matches||sessionStorage.getItem("paused")==="yes")
  function move(index:number){
    if(index===3){open(2);return}
    setStage(index);open(0)
  }
  function help(){guide(true)}
  const lesson=panel==="cost"?"budget":tab===1?(batch?"csv":"lab"):tab===2?"history":panel==="proof"?"map":["start","proof","solution"][stage]
  const g=data?.analysis, a=data?.inputs.audit, base=data?.outputs, s=scenario
  const ceiling=cap===""?null:Number(cap)
  const valid=ceiling!==null && Number.isInteger(ceiling)&&ceiling>=0&&ceiling<=1000000
  const pilot=!!(s && s.recovered && ceiling!==null && s.extraCost<=ceiling*s.recovered)
  const pending=s?.extraCost!==budget
  const c=sample.checks.find(item=>item.id===modal)
  const example=sample.checks.find(item=>item.id===a?.reference)
  const messages=g?.messages || sample.messages
  function open(n:number){
    if(n===0&&!data){home();return}
    if(n===2){if(tab===0)pickPlan(data?.id);notify("")}
    expand("");setTab(n);window.scrollTo(0,0)
  }
  function view(mode:string,group=""){show(mode);filterBy(group);search("")}
  function toggle(id:string){
    expand(panel===id?"":id)
    if(panel!==id)requestAnimationFrame(()=>document.getElementById(id)?.scrollIntoView({block:"start"}))
  }
  useEffect(()=>{
    if(!pending)return
    let live=true
    const timer=setTimeout(()=>api<Scenario>("simulate",{budget})
      .then(value=>{if(live)setScenario(value)})
      .catch(e=>{if(live)fail(e.message)}),120)
    return ()=>{live=false;clearTimeout(timer)}
  },[budget,pending])
  function adjust(amount:number,limit:string){
    change(amount);setCap(limit);advise(undefined);fail("")
  }
  async function tryPlan(save:boolean){
    if(!s||!valid||pending||busy)return
    wait(true);fail("")
    try{
      if(save){
        const saved=await api<{id:string,reused:boolean}>("decision",{budget,ceiling,choice:pilot?"pilot":"review"})
        open(2)
        pickPlan(saved.id);reload(v=>v+1)
        notify(saved.reused?"Ya tenías esta propuesta. Recuperamos su seguimiento.":"Propuesta guardada. Revisa el resultado y la tarea que preparó PRISM.")
      }else advise(await api<{source:string,advice:string}>("recommend",{budget,ceiling}))
    }catch(e){fail((e as Error).message)}finally{wait(false)}
  }
  const editor=s&&(
          <div className="box">
            <button className="guideChip" onClick={help}><CircleHelp/> Guíame con el presupuesto</button>
            <h2>¿Y si cambia el presupuesto?</h2>
            <p>Por cada 100 pesos colombianos (COP), Litoral revisaría una solicitud más al mismo tiempo que Andes. Se paga el intento incluso si Andes llega primero.</p>
            <div className="slider">
              <label htmlFor="budget" className="row between">1 · Gasto adicional <b>{money(budget)}</b></label>
              <input type="range" id="budget" step="100" min="0" max={s.eligible*100} value={budget} disabled={busy} onChange={e=>adjust(+e.target.value,cap)}/>
              <div className="row between small"><span>0 COP</span><span>{budget/100} consultas a Litoral</span></div>
            </div>
            <div className="caps">
              <button className="quiet" disabled={busy} onClick={()=>adjust(0,cap)}>Sin respaldo</button>
              {[1800,6000].map(n=><button className="quiet" key={n} aria-pressed={budget===n} disabled={busy} onClick={()=>adjust(n,cap)}>{money(n)}</button>)}
              <button className="quiet" disabled={busy} onClick={()=>adjust(3600,"300")}>Restaurar ejemplo</button>
            </div>
            <div aria-live="polite">{pending?<p>{error?"Falta recalcular el resultado.":"Calculando…"}</p>:<>
              <Playback at={s.baseline} after={s.after}/>
              <p>{s.recovered?s.recovered+" informes que llegaban tarde llegarían a tiempo. Cada mejora costaría unos "+money(s.extraCost/s.recovered)+".":"Ningún informe adicional llegaría a tiempo."} {s.remaining} seguirían tarde.</p>
              {data&&<button className="link" onClick={()=>show("calc")}>Ver cómo se calculó <CircleHelp/></button>}
            </>}</div>
            <div className="tracking">
              <label>2 · Límite por cada informe adicional a tiempo (COP)
                <input type="number" min="0" max="1000000" step="1" disabled={busy} value={cap} onChange={e=>adjust(budget,e.target.value)}/>
              </label>
              <small>Este límite cambia la recomendación. Para cambiar cuántos llegan a tiempo, mueve el gasto de arriba.</small>
              <div className="caps">{["200","300"].map(v=><button className="quiet" key={v} aria-pressed={cap===v} disabled={busy} onClick={()=>adjust(budget,v)}>{v} COP</button>)}</div>
              {!pending&&<p className="advice" role="status">{!valid?"Escribe un límite entero entre 0 y 1.000.000 COP.":pilot?"PRISM recomienda probar a Litoral. El costo por mejora cabe en tu límite.":!s.recovered?"PRISM recomienda investigar con Andes. No hay mejora en este escenario.":"PRISM recomienda investigar con Andes. El costo por mejora supera tu límite."}</p>}
              {sample.external&&<button className="quiet" disabled={!valid||busy||pending} onClick={()=>tryPlan(false)}><Sparkles/>Pedir recomendación a Gemini</button>}
              {opinion&&<p role="status">{opinion.source} · {opinion.advice}</p>}
              <Fail text={error}/>
              <button className="primary" disabled={busy||pending||!valid} onClick={()=>tryPlan(true)}>{busy?<LoaderCircle className="spin"/>:<ClipboardList/>}{budget===3600&&ceiling===300?"Ver propuesta inicial":"Guardar y ver propuesta"}</button>
              <small>Los importes son simulados. Si la propuesta ya existe, se abre su tarea sin crear una copia.</small>
            </div>
          </div>
  )
  return <>
    <div className={"studio"+(paused?" still":"")}>
    <header>
      <div className="wrap row between">
        <button className="brand" onClick={home} aria-label="Volver a la bienvenida"><img alt="" src="/prism.svg"/>PRISM <span>AI</span></button>
        <nav aria-label="Secciones">
          {[Layers3,FlaskConical,History].map((Icon,i)=><button key={i} aria-current={tab===i?"page":undefined} onClick={()=>open(i)}><Icon/>{!data&&i===0?"Inicio":names[i]}</button>)}
        </nav>
        <div className="row status">
          <button className="guideChip" onClick={help}><CircleHelp/> Guíame</button>
          <Sky paused={paused} stop={()=>{sessionStorage.setItem("paused",paused?"no":"yes");pause(!paused)}}/>
        </div>
      </div>
    </header>
    <main className="wrap">
      {tab===0&&data&&g&&base&&s&&a&&<div className="brief">
        <Trail active={stage} move={move}/>
        {stage===0&&<Receipt result={data} show={()=>open(2)}/>}
        <Story preview={proofPreview} stage={stage} move={move} g={g} source={a.source} checks={sample.checks} base={base} inspect={show} help={help}
          toggle={toggle} lab={()=>{setBatch(false);open(1)}} downloadPlan={()=>download("PRISM-caso.txt",[report(data),...followLines(data.task)].join("\n\n"))}/>
        {panel==="proof"&&<section id="proof" className="layout expansion">
          <div className="box">
            <button className="guideChip" onClick={help}><CircleHelp/> Entender el mapa</button>
            <h2>¿Cómo detectó PRISM las demoras?</h2>
            <p>Cada informe tiene un número. PRISM buscó ese número en los reclamos y revisó si la entrega superó los dos minutos acordados.</p>
            {example&&<div className="coach"><b>Ejemplo de la muestra · {example.id}</b>
              <p>El informe tardó {example.seconds} segundos. Superó el plazo de 120 segundos y nadie reclamó por la demora. El tiempo registrado permite detectarla.</p>
              <button className="link" onClick={()=>show(example.id)}>Revisar segundos y mensajes <ArrowRight/></button></div>}
            <p>{g.finding.count} de {g.finding.exposures} consultas de {g.finding.provider} a {g.finding.source} llegaron tarde. Para saber dónde se perdió tiempo hay que revisar cada etapa con el proveedor.</p>
            <div className="extraActions">
              <button className="quiet" onClick={()=>view("logs","silent")}>Ver las {a.silent} demoras sin reclamo</button>
              <button className="quiet" onClick={()=>view("msg")}>Leer mensajes</button>
              <button className="quiet" onClick={()=>view("logs")}>Ver registros</button>
            </div>
          </div>
          <div className="left"><Field checks={sample.checks} guide={g} onSelect={show}/></div>
        </section>}
        {panel==="cost"&&<section id="cost" className="layout expansion">
          {editor}
          <div className="left">
            <div className="coach"><b>Por qué PRISM eligió la prueba inicial</b>
              <p>Las primeras {base.attempts} consultas costarían {money(base.extraCost)}. Al dividir ese gasto entre {base.recovered} informes adicionales a tiempo, cada mejora costaría unos {money(base.extraCost/base.recovered)}. El límite del ejemplo es {money(data.inputs.ceiling!)}.</p>
              <p><b>{a.source}</b> · {a.advice}</p>
            </div>
            {!pending&&<Field checks={sample.checks} guide={g} scenario={s} onSelect={show}/>}
          </div>
        </section>}
        {panel&&<button className="link returnTop" onClick={()=>{expand("");window.scrollTo(0,0)}}><ArrowLeft/> Volver al resultado</button>}
      </div>}
      {tab===2&&data&&<Trail active={3} move={move}/>}
      {tab!==0&&<div className="hero"><div>
        <div className="over">{tab===1?"Laboratorio de IA · Prueba libre":data?"Paso 4 de 4 · Seguimiento":"Seguimiento"}</div>
        <h1>{tab===1?(batch?"¿Qué temas se repiten?":"¿Los datos confirman la queja?"):"Resultado y seguimiento"}</h1>
        <p>{tab===1?(batch?"Clasifica tus propios ejemplos sin cambiar el caso de los mensajeros.":"Mantén la misma queja y cambia el informe para ver cuándo conviene investigar."):"La IA agrupó las quejas. PRISM calculó el costo y preparó un plan. Aquí puedes comparar opciones y anotar si la prueba funcionó."}</p>
      </div></div>}
      {tab===1&&<><div className="lens labChoice">
        <button aria-pressed={!batch} onClick={()=>setBatch(false)}><MessagesSquare/>Un mensaje</button>
        <button aria-pressed={batch} onClick={()=>setBatch(true)}><Database/>Archivo CSV</button>
      </div>
      <div hidden={batch}><Examples sample={sample} back={()=>open(0)}/></div>
      <div hidden={!batch}><CsvLab/></div></>}
      {tab===2&&<Saved key={version} selected={selected} pick={id=>{pickPlan(id);notify("");expand("")}} notice={notice}
        edit={d=>{if(panel==="cost"){expand("");return}
          setScenario(d.outputs);adjust(d.outputs.extraCost,String(d.inputs.ceiling??300));notify("");toggle("cost")
        }} editor={panel==="cost"?<div className="brief inlineCost" id="cost">{editor}</div>:null} result={data} proof={()=>move(1)} back={()=>open(0)} onUpdate={(id,v)=>{if(data?.id===id)setData({...data,task:v})}}/>}

        <footer>
          <button className="link" onClick={home}><RotateCcw/> Volver a la bienvenida</button>
          <Signature/>
          <button className="link" onClick={() => show("info")}>
            <Workflow />
            Cómo funciona PRISM
          </button>
        </footer>
      </main>
      {guideOn&&<Spotlight page={lesson} preview={preview} close={()=>{preview(undefined);guide(false)}}/>}
      </div>
      {modal && (
        <Modal
          title={
            c
              ? "Informe "+c.id
              : modal === "info"
                ? "Cómo funciona PRISM"
                : modal === "msg"
                  ? "Mensajes de clientes"
                  : modal === "logs"
                    ? "Registros de verificación"
                    : "Cálculo del respaldo"
          }
          close={() => show("")}
        >
          {c && (
            <>
              <Trace c={c} />
              {g?.late.includes(c.id)&&!g.silent.includes(c.id)&&<p>El informe superó los dos minutos y hubo un reclamo por demora.</p>}
              {g?.silent.includes(c.id)&&<p>Este informe tardó más de dos minutos sin que nadie reclamara por la demora.</p>}
              {panel==="cost"&&s?.attemptedIds.includes(c.id)&&<p>En la simulación, Litoral respondería en {c.backupSeconds} segundos. {s.recoveredIds.includes(c.id)?"El informe llegaría a tiempo.":"Se pagaría el intento sin ganar otro informe a tiempo."}</p>}
              <h3>Mensajes asociados</h3>
              {messages
                .filter((m) => m.checkId === c.id)
                .map((m) => (
                  <blockquote key={m.id}>{m.text}</blockquote>
                ))}
              {!messages.some((m) => m.checkId === c.id) && (
                <p>Sin mensajes asociados a esta verificación.</p>
              )}
              <button className="quiet" onClick={() => view("logs")}>
                <Database /> Consultar todos
              </button>
            </>
          )}
          {modal === "info" && (
            <>
              <h3>¿Para qué sirve PRISM?</h3>
              <p>Ayuda al equipo de producto a decidir qué problema investigar con sus proveedores. Compara lo que cuentan los usuarios con lo que ocurrió, estima el costo de una mejora y deja una tarea para comprobarla.</p>
              <h3>Qué se ejecutó en esta sesión</h3>
              <div className="techSteps">
                <p><b>Aplicación web · React y TypeScript</b> Recoge el caso y muestra los registros que respaldan el resultado.</p>
                <p><b>{sample.flow}</b> Coordina el análisis de los mensajes del caso o de una queja individual.</p>
                <p><b>IA local y Python</b> La IA clasifica los mensajes. Python cuenta informes distintos, compara tiempos y aplica el límite de costo.</p>
                {data?.inputs.audit&&<p><b>{data.inputs.audit.source} · Explicación del caso</b> {data.inputs.audit.advice}</p>}
                <p><b>{sample.store==="sqlite"?"SQLite local":"Supabase"}</b> Guarda las propuestas y el seguimiento para consultarlos después.</p>
              </div>
              <h3>Autoría y herramientas</h3><Signature/>
              <p>Usé Codex para construir la interfaz, automatizar el flujo y probar ejemplos ficticios. Docker empaqueta los servicios que se publican en Railway. Composio ayudó a gestionar el despliegue. En la aplicación, la IA local interpreta mensajes y Gemini ofrece otra lectura o explica una recomendación. Python calcula los tiempos y costos. En el modo automático PRISM elige la acción aplicando las reglas de costo y crea una tarea. Puedes cambiar el presupuesto para comprobar si la propuesta sigue siendo conveniente.</p>
              <p>
                Encuentra problemas que el número de reclamos oculta. Los
                nombres, tiempos, mensajes y costos son ficticios.
              </p>
              <h3>
                <MessagesSquare /> 1. Interpretar las quejas
              </h3>
              <p>
                {g
                  ? "Última clasificación del caso: " + g.model + "."
                  : "El modelo local aprende de 111 mensajes etiquetados y compara el vocabulario de cada queja con ejemplos similares."}{" "}
                Puedes probar otros ejemplos en Probar mensaje.
              </p>
              <h3>
                <Database /> 2. Comprobar el alcance
              </h3>
              <p>
                Se cuenta una vez cada referencia. El plazo es 120 segundos. Una
                demora sin reclamo no demuestra que alguien haya abandonado el
                registro.
              </p>
              <h3>
                <Workflow /> 3. Decidir con evidencia
              </h3>
              <p>
                PRISM recomienda probar otra empresa si hay una mejora dentro del límite de costo. La simulación no modifica servicios reales.
              </p>
              <p className="tagline">
                {sample.flow} ·{" "}
                {sample.store === "sqlite" ? "SQLite local" : "Supabase"} · Caso
                sintético
              </p>
              {g && (
                <>
                  <h3>
                    <BookOpen /> Evidencia de esta ejecución
                  </h3>
                  {topics.map(([key, name]) => {
                    const rows = g.messages.filter((m) => m.category === key),
                      first = rows[0];
                    return first ? (
                      <div className="msg" key={key}>
                        <b>{name}</b>
                        <p>
                          {rows.length} mensajes ·{" "}
                          {new Set(rows.map((m) => m.checkId)).size} referencias
                          únicas
                        </p>
                        <blockquote>
                          «{first.evidence}»
                          <small>
                            {first.id} → {first.checkId}
                          </small>
                        </blockquote>
                      </div>
                    ) : null;
                  })}
                  <button
                    className="quiet"
                    onClick={() =>
                      download(
                        "PRISM-evidencia.json",
                        JSON.stringify(g, null, 2),
                      )
                    }
                  >
                    <Download /> Descargar análisis con evidencias
                  </button>
                </>
              )}
            </>
          )}
          {modal === "calc" && s && (
            <>
              <p>
                Seleccionamos por orden de llegada las primeras {s.attempts}{" "}
                consultas de Andes, de {s.eligible} posibles. El respaldo se
                inicia al mismo tiempo, incluso si Andes habría llegado a
                tiempo.
              </p>
              <h3>
                {s.attempts} intentos × 100 COP = {money(s.extraCost)}
              </h3>
              <p>
                Una recuperación exige que Andes tarde más de 120 s y Litoral
                tarde 120 s o menos. Se supone cobertura equivalente y se
                conservan todos los controles.
              </p>
              <p>
                {s.recovered} recuperaciones · {s.remaining} siguen fuera de
                plazo. Es una simulación sobre la muestra, no una predicción.
              </p>
              <button
                className="quiet"
                onClick={() => view("logs", "recovered")}
              >
                Ver recuperadas <ArrowRight />
              </button>
            </>
          )}
          {modal === "msg" && (
            <>
              <p>
                Mensajes ficticios ·{" "}
                {g
                  ? "Clasificación de " + g.model
                  : "Ejecuta la investigación para ver las etiquetas del modelo."}
              </p>
              {messages.map((m, i) => (
                <div key={m.id} className="msg">
                  <small>
                    {m.id} · {m.checkId}{" "}
                    {g ? " · " + label[g.messages[i].category] : ""}
                  </small>
                  <p>{m.text}</p>
                </div>
              ))}
            </>
          )}
          {modal === "logs" && (
            <>
              <div className="filters">
                <label className="row">
                  <Search />
                  <input
                    aria-label="Buscar verificación"
                    autoFocus
                    placeholder="Buscar V-003…"
                    value={query}
                    onChange={(e) => search(e.target.value)}
                  />
                </label>
                <select
                  aria-label="Tipo de incidencia"
                  value={filter}
                  onChange={(e) => filterBy(e.target.value)}
                >
                  <option value="">Todas</option>
                  <option value="demora">Demoras</option>
                  <option value="descarga">Descargas fallidas</option>
                  {g && <option value="silent">Demoras sin reclamo</option>}
                  {s && <option value="recovered">Recuperadas</option>}
                </select>
              </div>
              {sample.checks
                .filter(
                  (c) =>
                    (!filter ||
                      (
                        {
                          demora: c.seconds > 120,
                          descarga: c.downloadIssue,
                          silent: g?.silent.includes(c.id),
                          recovered: s?.recoveredIds.includes(c.id),
                        } as Record<string, unknown>
                      )[filter]) &&
                    c.id.includes(query.toUpperCase()),
                )
                .map((c) => (
                  <button className="log" key={c.id} onClick={()=>show(c.id)}>
                    <b>{c.id}</b>
                    <span>{c.provider}</span>
                    <span className={c.seconds > 120 ? "orange" : ""}>
                      {c.seconds} s
                    </span>
                    <ChevronRight />
                  </button>
                ))}
              <p className="noRows">No hay coincidencias.</p>
            </>
          )}
        </Modal>
      )}
    </>
}
function Playback({at,after}:{at:number;after:number}){
  return <div className="delta">
    <b>Informes a tiempo de un total de 200</b>
    {([[at,"Situación actual"],[after,"Simulación"]] as const).map(([n,label])=><div key={label}>
      <div className="row between"><span>{label}</span><strong>{n}</strong></div>
      <div className="barTrack"><i style={{width:at/2+"%"}}/>{label==="Simulación"&&<i style={{width:(after-at)/2+"%"}}/>}</div>
    </div>)}
  </div>
}
function Signature(){
  return <div className="signature">
    <div className="seal" aria-hidden="true"><span>ECM</span></div>
    <div>Diseñado y desarrollado por <strong>Esteban Castañeda Morales</strong>
    <small>Ingeniero de Sistemas · © 2026 · Proyecto independiente para Truora</small></div>
  </div>
}

function Welcome(){

  const [plain,reveal]=useState(false)
  const [musicless,pauseMotion]=useState(()=>matchMedia("(prefers-reduced-motion: reduce)").matches||sessionStorage.getItem("paused")==="yes")

  const [sample,setSample]=useState<Sample>()
  const [result,setResult]=useState<Resolution>()
  const [ready,setReady]=useState(false)
  const [recovering,setRecovering]=useState(false)
  const [returning,canReturn]=useState(()=>{
    try{return localStorage.getItem("prismHasHistory")==="yes"||sessionStorage.getItem("prismStarted")==="1"}
    catch{return false}
  })
  const [checking,check]=useState(true)
  const [busy,setBusy]=useState(false)
  async function load(){
    check(true);setError("")
    try{
      const r=await fetch("/api/sample")
      if(r.status===401){lock(true);setSample(undefined);return}
      if(!r.ok)throw Error()
      setSample(await r.json());lock(false)
    }catch{setError("No se pudo cargar el caso. Revisa tu conexión.")}
    finally{check(false)}
  }
  useEffect(()=>{load()},[])
  const [locked,lock]=useState<boolean>()
  const [error,setError]=useState("")
  const canvas=useRef<HTMLCanvasElement>(null)
  useEffect(()=>{
    if(ready)return
    const el=canvas.current!, ctx=el.getContext("2d")!
    const still=musicless
    let frame=0, w=0,h=0,cx=0,cy=0,size=0,x=0,y=0,tx=0,ty=0,pulse=-5000
    const hero=el.closest(".welcome") as HTMLElement
    function resize(){
      const scale=Math.min(2,devicePixelRatio)
      w=hero.clientWidth
      h=hero.clientHeight
      if(!w||!h)return
      el.width=w*scale
      el.height=h*scale
      ctx.setTransform(scale,0,0,scale,0,0)
      const mobile=w<=760
      size=mobile?Math.min(w*.31,143):Math.min(w*.163,h*.30)
      cx=w*(mobile?.48:.729)
      cy=mobile?65+size:h*.47
      if(still)draw(0)
    }
    function draw(time:number){
      const t=still?0:time/1000
      x+=(tx-x)*.065
      y+=(ty-y)*.065
      const wave=Math.max(0,1-(time-pulse)/1650)
      ctx.clearRect(0,0,w,h)
      ctx.save()
      ctx.translate(cx,cy)
      ctx.scale(size,size)
      ctx.globalCompositeOperation="lighter"
      const glow=ctx.createRadialGradient(0,0,0,0,0,2.2)
      glow.addColorStop(0,"#5326bb99")
      glow.addColorStop(.55,"#32228e50")
      glow.addColorStop(1,"#12114500")
      ctx.fillStyle=glow
      ctx.fillRect(-2.2,-2.2,4.4,4.4)
      const left=-cx/size-.1,right=(w-cx)/size+.1
      const hit=-.14+y*.17, exit=hit-.07+x*.08
      const colors=["#61e7ff","#648dff","#9672ff","#db74ff","#ff83b5","#ffbc72"]
      for(let i=0;i<168;i++){
        const k=(i-83.5)/84
        const hue=colors[Math.floor(i/28)]
        const bend=Math.sin(i*13.7+t*.65)*.065
        const start=k*.47+Math.cos(t*.75+k)*.22
        const end=k*(1.36+wave*.6)+y*.55+.12*Math.sin(t*.7+i*.04)
        const color=ctx.createLinearGradient(left,0,right,0)
        color.addColorStop(0,"#80bfff00")
        color.addColorStop(.32,"#94cfff20")
        color.addColorStop(.62,hue+"86")
        color.addColorStop(1,hue+"25")
        ctx.strokeStyle=color
        ctx.lineWidth=(i%7===0?1.25:.48)/size
        ctx.beginPath()
        ctx.moveTo(left,start)
        ctx.bezierCurveTo(left*.64,start+bend,-1.1,hit+k*.11,-.52,hit+k*.019)
        ctx.lineTo(.47,exit+k*.05)
        ctx.bezierCurveTo(.94,exit+k*.2,1.25,end*.65+bend,right,end)
        ctx.stroke()
        const f=(i*.618+t*(.12+.04*(i%4)))%1
        const incoming=i%3===0
        const u=1-f
        const px=incoming?left*u**3+3*u*u*f*left*.64-3*u*f*f*1.1-.52*f**3:.47*u**3+3*u*u*f*.94+3*u*f*f*1.25+right*f**3
        const py=incoming?start*u**3+3*u*u*f*(start+bend)+3*u*f*f*(hit+k*.11)+(hit+k*.019)*f**3:(exit+k*.05)*u**3+3*u*u*f*(exit+k*.2)+3*u*f*f*(end*.65+bend)+end*f**3
        ctx.fillStyle=incoming?"#adccff":hue
        ctx.globalAlpha=Math.sin(f*Math.PI)*.96
        ctx.beginPath();ctx.arc(px,py,(1+i%3*.55)/size,0,7);ctx.fill()
        ctx.globalAlpha=1
      }
      ctx.rotate(-.09+x*.19+Math.sin(t*.68)*.052)
      const top=[.04+x*.18,-1.02],a=[-.96,.69],b=[.97,.68],c=[-.19+x*.38,.29+y*.28]
      for(const [v,z,tint] of [[a,b,"#5a3aff"],[top,a,"#996aff"],[b,top,"#407eff"]] as const){
        const g=ctx.createLinearGradient(v[0],v[1],z[0],z[1])
        g.addColorStop(0,"#eafaff");g.addColorStop(.09,tint+"cb");g.addColorStop(.45,tint+"17");g.addColorStop(.88,tint+"70");g.addColorStop(1,"#d4ceff")
        ctx.beginPath();ctx.moveTo(v[0],v[1]);ctx.lineTo(z[0],z[1]);ctx.lineTo(c[0],c[1]);ctx.closePath()
        ctx.fillStyle=g;ctx.fill()
        ctx.strokeStyle="#d8deff";ctx.lineWidth=1.35/size;ctx.shadowColor=tint;ctx.shadowBlur=16;ctx.stroke()
        ctx.shadowBlur=0
        for(let j=1;j<9;j++){
          const f=j/120
          ctx.strokeStyle=tint+"56"
          ctx.lineWidth=.7/size
          ctx.beginPath();ctx.moveTo(v[0]*(1-f)+c[0]*f,v[1]*(1-f)+c[1]*f);ctx.lineTo(z[0]*(1-f)+c[0]*f,z[1]*(1-f)+c[1]*f);ctx.stroke()
        }
      }
      ctx.restore()
      if(!still)frame=requestAnimationFrame(draw)
    }
    function steer(e:PointerEvent){
      const r=el.getBoundingClientRect()
      tx=Math.tanh((e.clientX-r.left-cx)/size)
      ty=Math.tanh((e.clientY-r.top-cy)/size)
      if(e.type==="pointerdown")pulse=performance.now()
    }
    const observer=new ResizeObserver(resize)
    observer.observe(hero)
    resize()
    if(!still){
      draw(0)
      hero.addEventListener("pointermove",steer)
      hero.addEventListener("pointerdown",steer)
    }
    return ()=>{cancelAnimationFrame(frame);observer.disconnect();hero.removeEventListener("pointermove",steer);hero.removeEventListener("pointerdown",steer)}
  },[ready,musicless])
  async function enter(e:React.FormEvent<HTMLFormElement>){
    e.preventDefault()
    if(busy)return
    const returningToList=(e.nativeEvent as SubmitEvent).submitter?.getAttribute("value")==="history"
    setRecovering(returningToList);setBusy(true);setError("")
    try{
      if(locked){
        const login=await fetch("/api/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(new FormData(e.currentTarget).get("code"))})
        if(!login.ok)throw Error((await login.json()).error||"Revisa el código de acceso.")
        lock(false)
      }
      if(!sample)setSample(await api<Sample>("sample"))
      if(returningToList){
        setResult(undefined)
      }else{
        const response=await api<Resolution>("resolve",{guided:true})
        setResult(response)
        canReturn(true)
        try{localStorage.setItem("prismHasHistory","yes")}catch{/* La sesión funciona aunque no se conserve el indicador. */}
      }
      setReady(true)
      window.scrollTo(0,0)
    }catch(e){setError((e as Error).message||"Comprueba tu conexión e intenta otra vez.")}
    finally{setBusy(false)}
  }
  if(ready&&sample)return <App sample={sample} initial={result} home={()=>{pauseMotion(sessionStorage.getItem("paused")==="yes"||matchMedia("(prefers-reduced-motion: reduce)").matches);setReady(false);setResult(undefined);window.scrollTo(0,0)}}/>

  return <div className="welcome">
    <div className="row between"><div className="brand"><img alt="" src="/prism.svg"/> PRISM <span>AI</span></div>
      <button className="link motionBtn" aria-pressed={musicless} onClick={()=>{sessionStorage.setItem("paused",musicless?"no":"yes");pauseMotion(!musicless)}}>{musicless?"Reanudar movimiento":"Pausar movimiento"}</button></div>
    <div className="invitation">
      <canvas ref={canvas} width="800" height="700" aria-label="Prisma interactivo que separa un haz de luz en varios colores"/>
      <form onSubmit={enter}>
        <div className="over">PRISM AI · Análisis de proveedores</div>
        <h1>Descubre lo que <em>nadie reclama.</em></h1>
        <p>PRISM ayuda al equipo de producto a decidir <b>qué falla resolver primero</b>. Compara las quejas con lo que ocurrió, propone una solución y estima cuánto costaría.</p>
        <div className="storyIntro">
          <b>Caso interactivo · Datos ficticios</b>
          <p>Sara quiere repartir pedidos. Antes de empezar, debe esperar un informe que confirma sus datos. A veces el informe llega tarde. Otras veces llega a tiempo, pero falla la descarga.</p>
          <p>¿Qué problema se repite en más informes? PRISM comparará <strong>23 mensajes con 200 informes</strong> para averiguarlo.</p>
        </div>
        {locked && <label>Código de acceso del evaluador<small className="whereCode">Usa el código de la invitación. No necesitas crear una cuenta.</small><div className="codeWrap"><input name="code" required type={plain?"text":"password"} autoComplete="current-password" placeholder="Pega el código de invitación"/><button type="button" onClick={()=>reveal(!plain)}>{plain?"Ocultar":"Mostrar"}</button></div></label>}
        <Fail text={error}/>
        {locked===undefined&&!checking?<button type="button" className="primary" onClick={load}>Volver a conectar</button>:<button className="primary" disabled={busy||checking} aria-live="polite">{busy?<><LoaderCircle className="spin"/>{recovering?"Buscando propuestas…":"Analizando el caso…"}</>:<>Analizar el caso <ArrowRight/></>}</button>}
        <small>Recibirás una propuesta y una tarea de seguimiento. Puedes explorar cada paso con la guía.</small>
        {returning&&<button className="link past" type="submit" value="history" disabled={busy||checking}><History/> Ver propuestas guardadas</button>}
      </form>
    </div>
    <Signature/>
  </div>
}
createRoot(document.getElementById("root")!).render(<Welcome />);

