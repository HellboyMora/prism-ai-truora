import React,{useState} from "react"
import {ArrowLeft,ArrowRight,RotateCcw,Sparkles} from "lucide-react"
import {Guide,Scenario,money} from "./api"

export function Groups({g,inspect,close}:{g:Guide,inspect:(id:string)=>void,close:()=>void}){
  const [run,replay]=useState(0)
  const [focus,highlight]=useState("")
  const rows=g.messages.filter(m=>m.category==="descarga")
  const colors=["#af98ff","#77dfff","#fdba81","#66efc6"]
  return <section className="compareView">
    <div className="row between"><button className="link" onClick={close}><ArrowLeft/>Volver a comparar</button>
      <button className="link" onClick={()=>replay(n=>n+1)}><RotateCcw/> Repetir</button></div>
    <div className="groupVisual">
      <div className="row between"><b>{rows.length} mensajes</b><b>{g.downloads.length} informes</b></div>
      <div className="groupCanvas">
        <svg key={run} viewBox="0 0 320 280" preserveAspectRatio="none" aria-hidden="true">
          {rows.map((m,i)=>{
            const j=g.downloads.indexOf(m.checkId), y=(i+.5)*280/rows.length, end=(j+.5)*280/g.downloads.length
            return <g key={m.id} opacity={focus&&focus!==m.checkId?0.12:1}>
              <circle cx="9" cy={y} r="3.5" fill={colors[j]}/>
              <path d={"M17 "+y+" C120 "+y+" 180 "+end+" 316 "+end} pathLength="1" className="thread" stroke={colors[j]} style={{animationDelay:i*.075+"s"}}/>
            </g>
          })}
        </svg>
        <div className="targetGroup">{g.downloads.map((id,i)=>
          <button key={id} style={{color:colors[i]}} onMouseEnter={()=>highlight(id)} onMouseLeave={()=>highlight("")} onFocus={()=>highlight(id)} onBlur={()=>highlight("")} onClick={()=>inspect(id)}>
            <strong>{id}</strong><small>{rows.filter(m=>m.checkId===id).length} mensajes</small>
          </button>)}</div>
      </div>
    </div>
    <p className="lensSummary">Cada línea une un mensaje con su informe. Por ejemplo, los {rows.filter(m=>m.checkId===g.downloads[0]).length} mensajes de {g.downloads[0]} cuentan como una sola falla. Pulsa el número para leerlos.</p>
  </section>
}

export function Reasoning({g,base,source,close}:{g:Guide,base:Scenario,source:string,close:()=>void}){
  const [i,go]=useState(0)
  const count=g.messages.filter(m=>m.category==="descarga").length
  const cost=money(base.extraCost/base.recovered)
  const steps=[
    ["Agrupar",g.messages.length+" mensajes","La IA local separó dos temas","De los "+g.messages.length+" mensajes, "+count+" mencionaban problemas de descarga y "+(g.messages.length-count)+" hablaban de esperas. PRISM comprobó a qué informe se refería cada uno."],
    ["Verificar",g.silent.length+" sin reclamo","El reloj reveló el problema","PRISM revisó los tiempos de los 200 informes. "+g.late.length+" tardaron más de dos minutos y solo "+(g.late.length-g.silent.length)+" tenían una queja por demora. Los mensajes de descarga se referían a "+g.downloads.length+" informes."],
    ["Simular",base.recovered+" mejoras","Una segunda respuesta a tiempo","PRISM simuló enviar las primeras "+base.attempts+" solicitudes a Andes y Litoral al mismo tiempo. Los informes a tiempo pasaron de "+base.baseline+" a "+base.after+". Se cobran todos los intentos, incluso si Andes llega primero."],
    ["Proponer",cost,"Vale la pena hacer una prueba","Dividir "+money(base.extraCost)+" entre "+base.recovered+" mejoras da unos "+cost+" por informe adicional a tiempo. El límite ficticio es 300 COP. "+(source==="Gemini"?"Gemini explicó la decisión calculada por PRISM.":"PRISM usó su explicación local.")+" Falta validar la calidad."]
  ]
  return <section className="trial reasoning">
    <button className="link" onClick={close}><ArrowLeft/>Volver a los tiempos</button>
    <div className="choiceRow">{steps.map(([name],k)=><button key={name} onClick={()=>go(k)} aria-pressed={i===k}><span>{k+1}</span>{name}</button>)}</div>
    <div className="rationale" aria-live="polite" key={i}>
      <div className="over"><Sparkles/> Análisis guardado · {i+1} de 4</div>
      <strong>{steps[i][1]}</strong><h3>{steps[i][2]}</h3>
      <p>{steps[i][3]}</p>
    </div>
    <div className="row between"><button className="link" onClick={()=>go(Math.max(0,i-1))} disabled={!i}><ArrowLeft/>Atrás</button>
      <button className="quiet" onClick={()=>go((i+1)%steps.length)}>{i===3?"Ver desde el inicio":"Siguiente etapa"} <ArrowRight/></button>
    </div>
  </section>
}
