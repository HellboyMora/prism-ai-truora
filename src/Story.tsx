import React, {useState,useRef,useEffect} from "react"
import {ArrowRight, ArrowLeft, Sparkles, X, MousePointerClick, Clock3, CheckCircle2, MessagesSquare, CirclePlay, Route, Pause, Play, ChevronRight, Lightbulb} from "lucide-react"
import {Groups, Reasoning} from "./Explain"
import "./explain.css"
import {Check, Guide, Scenario, money} from "./api"

const tau=2*Math.PI
const seq=(size:number)=>Array.from({length:size},(_,i)=>i)

export function Sky({paused,stop}:{paused:boolean,stop:()=>void}){
  return <>
    <div className="sky" aria-hidden="true">
      <svg viewBox="0 0 1440 700" preserveAspectRatio="none">
        <defs>
          <linearGradient id="stream"><stop stopColor="#7e50fc" stopOpacity=".1"/><stop offset=".44" stopColor="#7756ff" stopOpacity=".48"/><stop offset=".8" stopColor="#61d8ff"/><stop offset="1" stopColor="#7982ff"/></linearGradient>
        </defs>
        <g fill="none" stroke="url(#stream)" strokeWidth="0.8">{seq(36).map(i=>
          <path key={i} d={"M-4 "+(580+i*4)+" Q355 "+(730-i*4)+" 690 "+(480+i*2)+" T1450 "+(65+i*5)} opacity={0.15+Math.sin(i*.15)*.12}/>)}</g>
        {seq(86).map(i=><circle key={i} cx={80+i*239%1360} cy={i*i*41%700} r={.4+(i%4)*.34} fill="#c2d7ff" style={{animationDelay:-i*.72+"s"}}/>)}
      </svg>
    </div>
    <button className="icon stopSky" onClick={stop} aria-label={paused?"Reanudar animaciones":"Pausar animaciones"}>{paused?<Play/>:<Pause/>}</button>
  </>
}

export function Orbit({guide,inspect}:{guide:Guide,inspect:(id:string)=>void}){
  const [mode,pick]=useState(0)
  const dots=guide.late.map(id=>({id,silent:guide.silent.includes(id)}))
  const number=[dots.length,guide.silent.length,dots.length-guide.silent.length][mode]
  const names=["informes tardíos","sin reclamo","con reclamo"]
  const list=dots.filter(d=>!mode||d.silent===(mode===1))
  const [focus,highlight]=useState("")
  const current=list.find(d=>d.id===focus)??list[0]
  return <div className="orbitView">
    <div className="orbit" onPointerMove={e=>{
      const b=e.currentTarget.getBoundingClientRect()
      e.currentTarget.style.setProperty("--dx",((e.clientX-b.left)/b.width-.5)*18+"px")
      e.currentTarget.style.setProperty("--dy",((e.clientY-b.top)/b.height-.5)*18+"px")
    }}>
      <svg viewBox="0 0 460 460" aria-hidden="true">
        <defs>
          <radialGradient id="iris">
            <stop offset=".4" stopColor="#0d0e24"/><stop offset=".58" stopColor="#261e68"/>
            <stop offset=".73" stopColor="#704cef" stopOpacity=".55"/><stop offset=".94" stopColor="#4160d9" stopOpacity=".06"/>
          </radialGradient>
          <linearGradient id="ray" x1="0" y1="1" x2="0" y2="0">
            <stop stopColor="#b6a9ff" stopOpacity="0"/><stop offset=".65" stopColor="#979dff"/><stop offset="1" stopColor="#80eaff" stopOpacity="0"/>
          </linearGradient>
        </defs>
        <circle cx="230" cy="230" r="226" fill="url(#iris)"/>
        <g className="turn">
          {seq(240).map(i=><path key={i} transform={"rotate("+(i*1.5)+" 230 230)"} d={"M230 113 Q"+(220+6*Math.sin(i))+" 72 230 "+(25+10*Math.sin(i*.13)+17*Math.sin(i*.31))} stroke="url(#ray)" strokeWidth={i%3?.85:1.3} opacity={.45+.3*Math.sin(i*.22)} fill="none"/>)}
          <circle cx="230" cy="230" r="216" fill="none" stroke="#aeb5ff" strokeOpacity=".42" strokeDasharray="1 9"/>
        </g>
        <g fill="none" stroke="#bcb9ff" strokeOpacity=".29" strokeWidth=".8">
          {[120,126,155,180,200].map(r=><circle key={r} cx="230" cy="230" r={r}/>)}
          <circle cx="230" cy="230" r="111" strokeWidth="2" strokeDasharray="56 15 3 45 65 170" className="turn"/>
        </g>
        {dots.map(({id,silent},i)=>{
          const angle=i*tau/dots.length, active=!mode||silent===(mode===1)
          return <g key={id} opacity={active?1:.09} transform={"translate("+(230+Math.sin(angle)*180)+" "+(230-Math.cos(angle)*180)+")"}>
            <circle r={silent?5:7} className={silent?"signal":"signal reported"} style={{animationDelay:(-i*.19)+"s"}}/>
            {!silent&&<circle r="11" fill="none" stroke="#ffb071"/>}
          </g>
        })}
      </svg>
      <div className="lights" role="group" aria-label="Informes tardíos. Usa las flechas para recorrerlos y pulsa Enter para abrir uno.">
        {dots.map(({id,silent},i)=>{
          if(mode&&silent!==(mode===1))return null
          const angle=i*tau/dots.length
          const label=id+" · "+(silent?"sin reclamo":"con reclamo")
          return <button type="button" key={id} className={"lightHit"+(silent?"":" reportedHit")} title={label} aria-label={"Abrir informe "+label}
            tabIndex={current.id===id?0:-1} onFocus={()=>highlight(id)} onClick={()=>inspect(id)}
            style={{left:(50+Math.sin(angle)*18000/460)+"%",top:(50-Math.cos(angle)*18000/460)+"%",transform:"translate(-50%,-50%) rotate("+angle+"rad)"}}
            onKeyDown={e=>{
              if(!["ArrowRight","ArrowDown","ArrowLeft","ArrowUp"].includes(e.key))return
              e.preventDefault()
              const buttons=e.currentTarget.parentElement!.querySelectorAll("button")
              const index=list.findIndex(d=>d.id===id)
              buttons[(index+list.length+(["ArrowRight","ArrowDown"].includes(e.key)?1:-1))%list.length].focus()
            }}/>
        })}
      </div>
      <button className="core" onClick={()=>inspect(list[0].id)} aria-label="Abrir un ejemplo del grupo seleccionado">
        <strong key={number}>{number}</strong><span>{names[mode]}</span><small>Ver ejemplo <ChevronRight/></small>
      </button>
    </div>
    <div className="legendKeys" aria-label="Selecciona los informes que quieres iluminar">
      {["Todos",guide.silent.length+" sin reclamo",(dots.length-guide.silent.length)+" con reclamo"].map((t,i)=>
        <button key={t} aria-pressed={mode===i} onClick={()=>pick(i)}>{!!i&&<i/>}{t}</button>)}
    </div>
    <div className="hint"><MousePointerClick/> Pulsa una luz para ver su informe. Las naranjas tienen reclamo.</div>
  </div>
}

export function Comparison({g,see,preview}:{g:Guide,see:(id:string)=>void,preview?:boolean}){
  const [reports,set]=useState(true)
  const actual=preview??reports
  const [grouped,group]=useState(false)
  if(grouped)return <Groups g={g} inspect={see} close={()=>group(false)}/>
  const rows=[
    {label:"Fallas de descarga",ids:g.downloads,messages:g.messages.filter(m=>m.category==="descarga")},
    {label:"Demoras",ids:g.late,messages:g.messages.filter(m=>m.category==="demora")}
  ]
  const totals=rows.map(r=>actual?r.ids.length:r.messages.length)
  const largest=Math.max(...totals,1)
  const first=totals.indexOf(largest)
  return <div className="compareView proofCompare">
    <div className="proofChart">
      <div className="lens" role="group" aria-label="Cómo contar los problemas">
        <button onClick={()=>set(false)} aria-pressed={!actual}>Contar mensajes</button>
        <button onClick={()=>set(true)} aria-pressed={actual}>Contar informes</button>
      </div>
      <div aria-live="polite" aria-atomic="true">
        {rows.map(({label,ids,messages},i)=>{
          const id=actual?ids[0]:messages[0].checkId
          const n=totals[i]
          return <div key={label} className="compareTrack">
            <div className="row between">
              <span>{i?<Clock3/>:<MessagesSquare/>}{label}</span>
              <div className="countUnit" key={n}><strong>{n}</strong> {actual?"informes":"mensajes"}</div>
            </div>
            <div className="beamBar" aria-hidden="true"><i style={{width:(100*n/largest)+"%"}}/></div>
            <button className="link" onClick={()=>see(id)}>{actual?"Ver informe ":"Leer reclamo de "}{id} <ChevronRight/></button>
          </div>
        })}
        <div className="priorityNote" key={first}>
          <b><Lightbulb/>{actual?"Prioridad por informes afectados":"Prioridad si solo lees las quejas"}</b>
          <p>{actual?"Las demoras afectan a "+g.late.length+" informes y las descargas a "+g.downloads.length+". Conviene reducir la espera primero.":"Las descargas parecen más urgentes. Pero varios mensajes pueden referirse al mismo informe."}</p>
        </div>
      </div>
    </div>
    <button className="quiet explainBtn" onClick={()=>group(true)}><Sparkles/>Ver cómo se agrupan los mensajes</button>
  </div>
}

export function Trial({base,checks,inspect,g,source}:{g:Guide,source:string,base:Scenario,checks:Check[],inspect:(id:string)=>void}){
  const trial=checks.find(c=>base.recoveredIds.includes(c.id))
  const [race,again]=useState(0)
  const [explain,tell]=useState(false)
  if(explain)return <Reasoning g={g} source={source} base={base} close={()=>tell(false)}/>
  if(!trial)return null
  return <div className="trial">
    <button className="quiet explainBtn" onClick={()=>tell(true)}><Sparkles/>Cómo llegó PRISM a la solución</button>
    <div className="row between"><span>Ejemplo · {trial.id}</span><button className="link" onClick={()=>again(race+1)}><CirclePlay/> Repetir</button></div>
    <div className="race" key={race}>
      {[trial.seconds,trial.backupSeconds].map((sec,i)=><div className="lane" key={i}>
        <div className="row between"><b>{i?"Litoral · alternativa":"Andes · actual"}</b><strong>{sec} s</strong></div>
        <div className="beamBar"><i style={{width:sec/Math.max(trial.seconds,240)*100+"%",animationDuration:sec/100+"s"}}/></div>
      </div>)}
      <span className="limit" style={{left:120/Math.max(trial.seconds,240)*100+"%"}}>120 s</span>
    </div>
    <p>Con Litoral, este informe llegaría <strong>{trial.seconds-trial.backupSeconds} segundos antes</strong>. Se usaría la primera respuesta completa. Aquí Litoral cumple el plazo de dos minutos.</p>
    <button className="link" onClick={()=>inspect(trial.id)}>Ver el registro original <ChevronRight/></button>
    <div className="score"><span>Informes a tiempo de 200</span><strong>{base.baseline} <ArrowRight/> <b>{base.after}</b></strong><small>Gasto adicional simulado · {money(base.extraCost)}</small></div>
  </div>
}

const lessons:Record<string,string[][]>={
  start:[
    [".chapterCopy h1","¿Qué descubrió PRISM?","Revisó cuánto tardó cada informe. Encontró 48 fuera del plazo de dos minutos. Solo 3 tenían una queja por demora."],
    [".orbit","¿Qué significan las luces?","Cada luz corresponde a un informe tardío. Pulsa una luz para ver su tiempo y sus mensajes. Las naranjas tienen reclamo. El centro abre un ejemplo."],
    [".insight","¿Cómo me ayuda esto?","Ya sabes dónde enfocar el trabajo. La mejora es una estimación. En Solución puedes ver qué propone PRISM y cuánto costaría."],
    [".guideDock","Tú eliges el ritmo","Sigue la flecha para ver las pruebas. También puedes saltar a Solución o Seguimiento en la parte superior sin volver a ejecutar la IA."]
  ],
  proof:[
    [".groupVisual","Cada mensaje tiene un destino","Cada línea une un mensaje de descarga con su informe. Pulsa un número de informe para leer todos los reclamos de ese archivo."],
    [".proofChart","Lo que vio soporte","Llegaron 20 mensajes sobre descargas y 3 sobre demoras. Si solo miráramos el buzón, empezaríamos por las descargas. Pulsa Siguiente para cambiar el conteo."],
    [".proofChart","Lo que muestran los registros","Los 20 mensajes de descarga corresponden a 4 informes. En cambio, 48 llegaron tarde y solo 3 tuvieron reclamo. Conviene atender las demoras primero."],
    [".chapterCopy .insight","Comprueba una demora","Este ejemplo tiene un tiempo registrado y ningún reclamo por demora. Puedes abrirlo para revisar los segundos exactos."],
    [".guideDock","Del problema a la solución","El siguiente paso explica qué cambiaría si otra empresa también pudiera entregar los informes."]
  ],
  solution:[
    [".reasoning .choiceRow","Recorre el trabajo del agente","Elige una etapa para verla sin límite de tiempo. Son los resultados del análisis ya guardado. No se repiten las consultas."],
    [".trial .explainBtn","Cómo tomó la decisión","Abre la explicación para ver cómo PRISM conectó las quejas, el tiempo de espera y el costo de la prueba."],
    [".race","Dos empresas, una solicitud","Las dos comenzarían al mismo tiempo. La marca de 120 segundos es el plazo. Una barra más corta significa una respuesta más rápida."],
    [".score","¿Qué ganaría el equipo?","La simulación vuelve a calcular los 200 informes. Incluye el costo de todos los intentos, aunque el primer proveedor llegue a tiempo."],
    [".chapterCopy .insight","¿Se aplicó el cambio?","Solo se guardó un plan. El equipo tendría que comprobar el resultado con casos nuevos antes de cambiar el servicio."]
  ],
  budget:[
    ["#budget","Prueba sin gastar dinero","Desliza hacia la izquierda para pedir menos respuestas a Litoral. Cada intento cuesta 100 pesos ficticios."],
    ["#cost .delta","Observa qué cambia","La primera barra muestra lo que ocurrió. La segunda estima cuántos informes llegarían a tiempo con tu presupuesto."],
    ["#cost .tracking label","Decide el máximo por mejora","Este límite se aplica por cada informe adicional a tiempo. Cambia entre 200 y 300 pesos para ver si PRISM sigue recomendando la prueba."]
  ],
  lab:[
    [".lab textarea","¿Qué dijo la persona?","Ya hay un mensaje de ejemplo. La IA identifica si describe una espera, una descarga fallida u otro problema."],
    [".lab select","¿Qué informe pidió?","El número conecta el texto con su registro. Sin él, la IA puede interpretar el mensaje pero le puede faltar evidencia para comprobarlo."],
    [".lab .primary","Comprueba la queja","Pulsa Analizar comentario para comparar el mensaje con el registro. Después podrás probar el mismo texto con un informe distinto."]
  ],
  csv:[
    [".batch a","Descarga una muestra","El archivo contiene seis mensajes ficticios. Puedes cambiar los textos y mantener la primera fila con el nombre de la columna."],
    [".drop","Elige tu archivo","Usa datos ficticios en español. No incluyas nombres, teléfonos ni documentos de identidad."],
    [".batch .primary","Clasifica los comentarios","La IA local contará mensajes por tema. Elige un tema en el resultado para leer los ejemplos y descargar su clasificación."]
  ],
  history:[
    [".comparePlans","Compara sin repetir","Elige un presupuesto para ver su resultado y su tarea. Cambiar solo el límite por mejora puede cambiar la recomendación sin alterar los tiempos."],
    [".benefits","Resultado de la simulación","Los 152 informes a tiempo son el punto de partida. El presupuesto determina cuántos más llegarían a tiempo. La mejora es una estimación."],
    [".impact","Comprueba la mejora","Abre el ejemplo. Cambia entre Hoy y Con ayuda para comparar cuántos informes seguirían tarde."],
    [".checkIn","Convierte la propuesta en acción","Gestionar seguimiento abre el responsable y la fecha que PRISM asignó. Cuando se pruebe la propuesta podrás guardar qué ocurrió."],
    [".executive .storyLinks","Llévate la propuesta","El informe incluye el plan de acción y el cálculo. Consultar evidencia vuelve a los registros que sustentan la propuesta."],
    [".decision:first-of-type h3, .decision h3","¿Qué se decidió?","Aquí están las propuestas guardadas. La opción elegida aparece destacada. Cada propuesta conserva el costo y el beneficio estimado."],
    [".followBtn","¿Quién lo comprueba?","Abre la tarea para asignar responsable y fecha. El análisis automático ya los propone. Cuando haya resultados podrás indicarlos y cerrar la tarea."],
    [".decision .quiet","¿Qué puedo compartir?","Descargar ficha guarda en tu equipo el resumen y los cálculos de la propuesta. No envía mensajes a otras personas."]
  ],
  map:[["#proof .field","Cada punto representa una solicitud","Pulsa una luz para ver el informe y sus mensajes. El color distingue los casos puntuales y los tardíos con o sin reclamo."],["#proof .extraActions","También puedes leer los datos","Si prefieres ver una lista de informes o los mensajes originales, abre una de estas opciones."]]
}

export function Spotlight({page,close,preview}:{page:string,close:()=>void,preview:(value:boolean|undefined)=>void}){
  const [step,advance]=useState(0)
  const [pages]=useState(()=>lessons[page].filter(([selector])=>document.querySelector(selector)&&!(page==="history"&&document.querySelector(".executive")&&![".comparePlans",".benefits",".impact",".checkIn",".executive .storyLinks"].includes(selector))))
  const item=pages[step]
  React.useLayoutEffect(()=>{
    if(page==="proof")preview(item?.[0]===".proofChart"?step===1:undefined)
  },[page,item,step,preview])
  const box=useRef<HTMLDialogElement>(null)
  const focus=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    const dialog=box.current!
    dialog.showModal()
    return ()=>dialog.close()
  },[])
  React.useLayoutEffect(()=>{
    const el=document.querySelector(item?.[0]||".hero") as HTMLElement|null
    const bubble=box.current!, ring=focus.current!
    function position(){
      if(!el)return
      const r=el.getBoundingClientRect(), w=window.innerWidth,h=window.innerHeight
      const left=Math.max(7,r.left-9),top=Math.max(7,r.top-9)
      Object.assign(ring.style,{top:top+"px",left:left+"px",width:Math.min(w-left-7,r.width+18)+"px",height:Math.max(0,Math.min(h-top-7,r.height+18))+"px"})
      const bh=bubble.offsetHeight, bw=bubble.offsetWidth
      const x=r.right+bw+32<w?r.right+24:r.left>bw+32?r.left-bw-24:Math.min(w-bw-12,Math.max(12,r.left+r.width/2-bw/2))
      const y=x>r.right||x+bw<r.left?r.top+(r.height-bh)/2:r.bottom+bh+32<h?r.bottom+22:r.top>bh+30?r.top-bh-22:h-bh-12
      bubble.style.left=x+"px";bubble.style.top=Math.max(10,Math.min(h-bh-10,y))+"px"
    }
    el?.scrollIntoView({block:innerWidth<800?"start":"center",behavior:"instant"})
    position()
    const frame=requestAnimationFrame(position)
    window.addEventListener("resize",position)
    window.addEventListener("scroll",position,true)
    return ()=>{cancelAnimationFrame(frame);window.removeEventListener("resize",position);window.removeEventListener("scroll",position,true)}
  },[step])
  return <><div ref={focus} className="focusRing"/>
    <dialog className="guideNote" ref={box} aria-labelledby="helpTitle" onCancel={close}>
      <div className="row between"><div className="over"><Sparkles/> Guía de PRISM{item&&" · "+(step+1)+" / "+pages.length}</div><button className="icon" onClick={close} aria-label="Cerrar guía"><X/></button></div>
      <div aria-live="polite"><h2 id="helpTitle">{item?.[1]||"Aún no hay propuestas"}</h2><p>{item?.[2]||"Pulsa Inicio y analiza el caso para ver aquí tu primera tarea."}</p></div>
      <div className="row between"><button className="link" onClick={()=>step?advance(step-1):close()}>{step?"Atrás":"Salir"}</button>
        <button className="primary" onClick={()=>step+1<pages.length?advance(step+1):close()}>{step+1<pages.length?"Siguiente":"Entendido"} <ArrowRight/></button></div>
    </dialog></>
}

export function Trail({active,move}:{active:number,move:(i:number)=>void}){
  return <div className="trail" role="group" aria-label="Recorrido del caso">
    {["Hallazgo","Pruebas","Solución","Seguimiento"].map((name,i)=>
      <React.Fragment key={name}>
        {!!i&&<span className={i<=active?"past":""}/>}
        <button onClick={()=>move(i)} aria-current={active===i?"step":undefined} className={i<active?"past":""}>
          <i>{i+1}</i>{name}
        </button>
      </React.Fragment>)}
  </div>
}

export function Story({preview,g,source,base,checks,stage,move,inspect,toggle,downloadPlan,lab,help}:{source:string,g:Guide,base:Scenario,checks:Check[],stage:number,move:(n:number)=>void,inspect:(id:string)=>void,toggle:(p:string)=>void,downloadPlan:()=>void,lab:()=>void,help:()=>void,preview?:boolean}){
  const example=checks.find(c=>c.id===g.silent[0])!
  const files=g.messages.filter(m=>m.category==="descarga").length
  return <div className="story" key={stage}>
    <div className="chapter">
      <section className="chapterCopy">
        <div className="over"><Sparkles/> Paso {stage+1} de 4 · {["Lo que encontró la IA","Cómo lo comprobó","Qué propone PRISM"][stage]}</div>
        {stage===0?<><h1>{g.silent.length} demoras <em>sin reclamo.</em></h1>
          <p>De los {checks.length} informes que necesitaban los mensajeros para empezar a trabajar, <strong>{g.late.length} tardaron más de dos minutos.</strong> Solo {g.late.length-g.silent.length} tuvieron una queja por demora.</p>
          <div className="insight"><b><Lightbulb/> Atender primero las demoras</b>
            <p>PRISM recomienda probar un segundo proveedor. En la simulación, <strong>{base.recovered} informes más</strong> llegarían a tiempo.</p>
          </div>
          <button className="link jump" onClick={()=>move(2)}>Ir directo a la solución <ArrowRight/></button>
        </>:stage===1?<><h1 className="proofTitle">¿Por qué priorizar <em>las demoras?</em></h1>
          <p>La IA agrupó los {g.messages.length} mensajes por tema. PRISM cruzó las referencias y encontró que los {files} mensajes sobre descargas correspondían a <strong>solo {g.downloads.length} informes distintos</strong>.</p>
          <p>Soporte recibió {g.late.length-g.silent.length} quejas por demora. Al revisar los tiempos de los {checks.length} informes, PRISM detectó <strong>{g.late.length} entregas tardías</strong>.</p>
          <div className="insight"><b><Clock3/> Una demora que nadie reportó</b>
            <p>El informe {example.id} tardó {example.seconds} segundos. Llegó {example.seconds-120} segundos después del plazo de dos minutos.</p>
            <button className="link" onClick={()=>inspect(example.id)}>Ver este informe <ChevronRight/></button>
          </div>
          <div className="storyLinks"><button className="link" onClick={()=>toggle("proof")}>Explorar los {checks.length} informes</button><button className="link" onClick={lab}>Comprobar una queja</button></div>
        </>:<><h1>Dos proveedores, <em>menos espera.</em></h1>
          <p>Los informes tardíos se pidieron a <strong>Andes</strong>. PRISM probó en la simulación qué pasaría si otra empresa, <strong>Litoral</strong>, recibiera las primeras {base.attempts} solicitudes al mismo tiempo. Ganaría la primera respuesta completa.</p>
          <div className="insight"><b><CheckCircle2/> Primero, probar con un grupo pequeño</b><p>Cada informe adicional a tiempo costaría unos {money(base.extraCost/base.recovered)}, por debajo del límite ficticio de 300 COP. Falta comprobar que ambos entreguen datos igual de completos.</p></div>
          <div className="storyLinks"><button className="link" onClick={()=>toggle("cost")}>Probar otro presupuesto</button><button className="link" onClick={downloadPlan}>Descargar propuesta</button></div>
        </>}
      </section>
      <div className="illustration">{stage===0?<Orbit guide={g} inspect={inspect}/>:stage===1?<Comparison g={g} see={inspect} preview={preview}/>:<Trial g={g} source={source} base={base} checks={checks} inspect={inspect}/>}</div>
    </div>
    <div className="guideDock">
      <button onClick={help} className="guideTrigger"><img src="/prism.svg" alt=""/><span>Guíame aquí</span></button>
      <span className="nextLine">{["¿Por qué resolver la espera si hay más quejas por descargas?","¿Cómo podría el equipo reducir la espera?","PRISM guardó la propuesta. Revisa quién la comprobará y cuándo."][stage]}</span>
      <div className="row">{stage>0&&<button className="icon" aria-label="Paso anterior" onClick={()=>move(stage-1)}><ArrowLeft/></button>}
        <button className="primary" onClick={()=>move(stage+1)}>{["Ver las pruebas","Ver la solución","Ver seguimiento"][stage]} <ArrowRight/></button></div>
    </div>
  </div>
}
