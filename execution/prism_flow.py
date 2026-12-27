"""Orquestación de PRISM. La IA clasifica, el motor mide, el analista decide."""
import json
import time
import os
import re
import urllib.request
from collections import Counter
from threading import Lock
from datetime import date, timedelta, datetime, timezone
from .prism_ai import classify_batch, second_opinion
from .prism_engine import dataset, simulate_live
from .prism_store import Store

LIMIT = 120


def analyze(payload):
    data = dataset()
    checks = {c["id"]: c for c in data["checks"]}
    if payload.get("guided") is True:
        messages = data["messages"]
        predictions = classify_batch([m["text"] for m in messages])
        labeled = [{**m, **p} for m, p in zip(messages, predictions, strict=True)]
        late = {c["id"] for c in checks.values() if c["seconds"] > LIMIT}
        reported = {m["checkId"] for m in labeled if m["category"] == "demora"}
        download = {m["checkId"] for m in labeled if m["category"] == "descarga"
                    and checks[m["checkId"]]["downloadIssue"]}
        pathways = Counter((checks[k]["provider"], checks[k]["source"]) for k in late)
        (provider, source), count = pathways.most_common(1)[0] if pathways else (("", ""), 0)
        exposures = sum(c["provider"] == provider and c["source"] == source for c in checks.values())
        priority = "demora" if len(late) > len(download) else "descarga" if len(download) > len(late) else "revisar"
        outputs = dict(messages=labeled, late=sorted(late), silent=sorted(late - reported),
                       downloads=sorted(download), model=predictions[0]["model"],
                       finding=dict(provider=provider, source=source, count=count,
                                    exposures=exposures, priority=priority))
        uid = Store().save("guided", data, outputs)
        return {**outputs, "runId": uid}

    text, check = validate_comment(payload, checks)
    return investigate(payload, text, check)


def validate_comment(payload, checks=None):
    if checks is None:
        checks = {c["id"]: c for c in dataset()["checks"]}
    text = payload.get("text")
    ref = payload.get("checkId", "")
    if not isinstance(text, str) or not 5 <= len(text.strip()) <= 600:
        raise ValueError("Escribe un comentario de 5 a 600 caracteres.")
    if not isinstance(ref, str) or (ref and ref not in checks):
        raise ValueError("Selecciona una verificación válida.")
    # Solo enlazar si el identificador es inequívoco.
    refs = set(re.findall(r"\bV-\d{3}\b", text.upper()))
    if ref:
        refs.add(ref)
    if len(refs) > 1 or not refs.issubset(checks):
        raise ValueError("Usa una sola referencia válida entre V-001 y V-200.")
    return text, checks.get(next(iter(refs), ""))


def investigate(payload, text, check):
    pred = classify_batch([text.strip()])[0]
    category = pred["category"]
    status = "review"
    if category in ("incierto", "otro"):
        reason = "No hay un único problema de descarga o demora identificable."
        action = "Pide una descripción del paso que falló y el resultado esperado."
    elif not check:
        reason = "Falta una referencia para contrastar el mensaje con los registros."
        action = "Selecciona una verificación de prueba y vuelve a analizar."
    else:
        if category == "demora":
            match = check["seconds"] > LIMIT
            reason = f'El informe tardó {check["seconds"]} s. El plazo del ejercicio es {LIMIT} s.'
            action = "Pide al proveedor las horas de recepción y respuesta. Compáralas con la hora de entrega para saber dónde se demoró el informe."
        else:
            match = check["downloadIssue"]
            reason = ("Hay un error al descargar el archivo." if match
                      else "La descarga del archivo se registró sin errores.")
            action = "Intenta descargar el archivo de nuevo y comparte el número del informe con Ingeniería para que revise el error."
        status = "match" if match else "mismatch"
        if not match:
            action = "Confirma la referencia y la hora con el cliente. El registro no respalda el reclamo."
    result = {**pred, "status": status, "check": check, "reason": reason, "action": action}
    if payload.get("compareGemini") is True:
        result["review"] = second_opinion(text.strip())
        opinion = result["review"]
        if opinion["available"] and opinion["category"] != category:
            result.update(status="review",
                          reason=reason,
                          action="Pregunta si la demora ocurrió al generar o al descargar el informe.")
    uid = Store().save("experiment", {"text": text, "check": check}, result)
    return {**result, "runId": uid}


def route(payload):
    url = os.getenv("PRISM_N8N_URL")
    if not url:
        return analyze(payload)
    token = os.getenv("PRISM_N8N_TOKEN")
    if not token or not (url.startswith("https://") or url in (
            "http://127.0.0.1:5679/webhook/prism", "http://n8n.railway.internal:5678/webhook/prism")):
        raise RuntimeError("Revisa el webhook HTTPS y su credencial.")
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "X-Prism-Token": token})
        with urllib.request.urlopen(req, timeout=28) as res:
            result = json.load(res)
        if not isinstance(result, dict) or not result.get("runId"):
            raise ValueError
        return result
    except urllib.error.URLError as exc:
        # Un puerto local cerrado no pudo recibir la petición. No repetir ante timeouts.
        if url == "http://127.0.0.1:5679/webhook/prism" and isinstance(exc.reason, ConnectionRefusedError):
            return {**analyze(payload), "flow": "Python (n8n local apagado)"}
        raise RuntimeError("n8n no confirmó el análisis. Revisa la ejecución antes de repetir.") from exc
    except (OSError, ValueError) as exc:
        raise RuntimeError("n8n no confirmó el análisis. Revisa la ejecución antes de repetir.") from exc


def simulate(payload):
    budget = payload.get("budget", 3600)
    if type(budget) is not int or not 0 <= budget <= 20000 or budget % 100:
        raise ValueError("Usa múltiplos de 100 COP dentro del rango.")
    return simulate_live(budget)


# Un proceso por servicio. La agrupación también cubre copias de versiones anteriores.
_locks = [Lock() for _ in range(32)]


def _rows(db, sid, kind):
    offset = 0
    while True:
        rows = db.history(100, session=sid, kind=kind, offset=offset)
        yield from rows
        if len(rows) < 100:
            break
        offset += len(rows)


def _key(inputs):
    return tuple(inputs.get(k) for k in ("sample","limit","budget","ceiling","choice"))


def proposals(db, sid):
    # Agrupar antes de mostrar el historial. Los registros originales siguen en la base.
    groups = {}
    for row in _rows(db,sid,"decision"):
        groups.setdefault(_key(row["inputs"]), []).append(row)
    if not groups:
        return []
    tasks = {}
    for log in _rows(db,sid,"follow"):
        tasks.setdefault(log["inputs"]["parent"],log)
    result = []
    for items in groups.values():
        row = next((r for r in items if "audit" in r["inputs"]),items[0])
        versions = [tasks[r["id"]] for r in items if r["id"] in tasks]
        def priority(log):
            v=log["outputs"]
            # Las versiones antiguas usaban la fecha local del servidor y marcas UTC.
            default_day=datetime.fromisoformat(log["created_at"]).astimezone().date()+timedelta(days=7)
            changed_day=v["date"]!=default_day.isoformat()
            edited=(v["status"]!="Pendiente" or bool(v["result"])
                    or v["owner"] not in ("Producto e Ingeniería","Equipo de proveedores"))
            manual=log["inputs"].get("manual",edited)
            return (2 if manual else 1 if changed_day and "manual" not in log["inputs"] else 0),log["created_at"]
        versions.sort(key=priority,reverse=True)
        row["task"]=versions[0]["outputs"] if versions else None
        row["previous"]=[log["outputs"] for log in versions[1:] if priority(log)[0] and log["outputs"]!=row["task"]]
        result.append(row)
    return result


def _ensure_task(db,row,sid):
    if row.get("task"):
        return row["task"]
    task={"owner":"Producto e Ingeniería" if row["inputs"]["choice"]=="pilot" else "Equipo de proveedores",
          "date":(date.today()+timedelta(days=7)).isoformat(),"status":"Pendiente","result":""}
    db.save("follow",{"parent":row["id"],"session":sid,"manual":False},task)
    return task


def decide(payload, *, session=None, evidence=None):
    choice = payload.get("choice")
    if choice not in ("pilot", "review"):
        raise ValueError("Falta elegir el siguiente paso.")
    scenario = simulate(payload)
    if choice == "pilot" and not scenario["recovered"]:
        raise ValueError("No hay mejora que justifique el piloto.")
    record = {"choice": choice, "budget": payload.get("budget", 3600),
              "limit": LIMIT, "sample": "mensajeros-v1"}
    if "ceiling" in payload:
        record["ceiling"]=ceiling(payload)
    if session is not None:
        record["session"] = session
    if evidence:
        record["audit"]=evidence
    db=Store()
    if session is None:
        return {"id":db.save("decision",record,scenario)}
    if record.get("ceiling") is not None:
        expected="pilot" if scenario["recovered"] and scenario["extraCost"]<=record["ceiling"]*scenario["recovered"] else "review"
        if choice!=expected:
            raise ValueError("La acción no coincide con el límite por mejora.")
    with _locks[hash(session)%len(_locks)]:
        previous=next((r for r in proposals(db,session) if _key(r["inputs"])==_key(record)),None)
        reused=bool(previous and (not evidence or previous["inputs"].get("audit")))
        if reused:
            row=previous
        else:
            stamp=datetime.now(timezone.utc).isoformat(timespec='microseconds')
            row=dict(id=db.save("decision",record,scenario,created_at=stamp),inputs=record,
                     created_at=stamp,task=previous and previous.get("task"))
        try:
            task=_ensure_task(db,row,session)
        except RuntimeError:
            task=None
        return dict(id=row["id"],reused=reused,created_at=row["created_at"],task=task)



def ceiling(body):
    value=body.get("ceiling")
    if value is not None and (type(value) is not int or not 0<=value<=1000000):
        raise ValueError("Indica un máximo entero entre 0 y 1.000.000 COP.")
    return value


def recommendation(body, *, external=True):
    import re
    scenario=simulate(body)
    cap=ceiling(body)
    n=scenario["recovered"]
    cost=scenario["extraCost"]
    action="review" if not n or (cap is not None and cost>cap*n) else "pilot" if cap is not None else "price"
    fallback={"pilot":"Prueba el respaldo con una muestra nueva y compara calidad y costo.",
              "review":"Pide a Andes los tiempos de cada etapa antes de gastar más.",
              "price":"Solicita a Producto el valor de recuperar un informe antes de aprobar el gasto."}[action]
    local={"source":"Reglas locales","action":action,"advice":fallback}
    key=os.getenv("GEMINI_API_KEY","").strip()
    model=os.getenv("PRISM_GEMINI_MODEL","").strip()
    if not external or not key or not re.fullmatch("gemini-[a-z0-9.-]+",model):
        return local
    facts={"a_tiempo":scenario["baseline"],"simulados":scenario["after"],"recuperados":n,
           "costo_COP":cost,"tope_por_recuperado":cap,"accion":action,"total":200,"plazo_segundos":120}
    prompt="""Eres analista de proveedores. En este caso ficticio Andes entrega informes y Litoral es el respaldo.
Explica en español al equipo por qué conviene la acción calculada y qué evidencia específica pedir antes de actuar.
pilot significa piloto limitado con control de calidad, review investigar con Andes sin gastar más,
price averiguar cuánto vale recuperar un informe. Distingue simulación de resultados reales.
No atribuyas culpa ni inventes datos. Usa dos frases breves sin números porque se muestran aparte."""
    data={"systemInstruction":{"parts":[{"text":prompt}]},"contents":[{"role":"user","parts":[{"text":json.dumps(facts)}]}],
          "generationConfig":{"temperature":0,"responseMimeType":"application/json","responseSchema":{
          "type":"OBJECT","properties":{"action":{"type":"STRING","enum":[action]},"advice":{"type":"STRING"}},"required":["action","advice"]}}}
    try:
        req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            data=json.dumps(data).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key})
        with urllib.request.urlopen(req,timeout=18) as r:
            candidate=json.load(r)["candidates"][0]
        row=json.loads(candidate["content"]["parts"][0]["text"])
        advice=row["advice"].strip()
        if candidate["finishReason"]=="STOP" and row["action"]==action and 20<=len(advice)<=650 and not re.search(r"\d",advice):
            return {"source":"Gemini","action":action,"advice":advice}
    except (OSError,ValueError,KeyError,IndexError,TypeError,AttributeError):
        pass
    return local


def follow(body,sid):
    from datetime import date
    import re
    uid=body.get("id")
    if not isinstance(uid,str) or not re.fullmatch("[a-f0-9-]{36}",uid):
        raise ValueError("Elige una propuesta guardada.")
    db=Store()
    proposal=next((r for r in proposals(db,sid) if r["id"]==uid),None)
    if not proposal:
        raise ValueError("Esta propuesta no pertenece a la sesión.")
    if body.get("read") is True:
        return proposal["task"] or {}
    fields={k:body.get(k,"") for k in ("owner","date","status","result")}
    if any(not isinstance(v,str) for v in fields.values()) or not 1<=len(fields["owner"].strip())<=80 or len(fields["result"])>900 or fields["status"] not in ("Pendiente","En curso","Cerrado"):
        raise ValueError("Revisa responsable, estado y resultado.")
    date.fromisoformat(fields["date"])
    if fields["status"]=="Cerrado" and not fields["result"].strip():
        raise ValueError("Anota el resultado antes de cerrar.")
    fields["owner"]=fields["owner"].strip()
    fields["result"]=fields["result"].strip()
    if fields!=proposal["task"]:
        db.save("follow",{"parent":uid,"session":sid,"manual":True},fields)
    return fields


def resolve_case(sid, *, external=False, progress=None):
    started = time.monotonic()
    def mark(stage):
        if progress:
            progress(stage)
    mark("classify")
    analysis=route({"guided":True})
    mark("verify")
    # Comprobar el cruce devuelto por el flujo frente a las fuentes originales.
    sample = dataset()
    late = {c["id"] for c in sample["checks"] if c["seconds"] > LIMIT}
    reported = {m["checkId"] for m in analysis["messages"] if m["category"] == "demora"}
    if set(analysis["late"]) != late or len(analysis["messages"]) != len(sample["messages"]):
        raise ValueError("El análisis no coincide con los registros de la muestra.")
    mark("detect")
    if late - reported != set(analysis["silent"]):
        raise ValueError("No se pudieron confirmar las demoras sin reclamo.")
    if len(analysis["late"])!=48 or len(analysis["downloads"])!=4 or len(analysis["silent"])!=45:
        raise ValueError("La muestra cambió. Revisa los registros antes de ejecutar la prueba.")
    # Escenario predefinido. Las consultas se eligen por orden de entrada.
    settings={"budget":3600,"ceiling":300}
    mark("simulate")
    sim=simulate(settings)
    mark("recommend")
    answer=recommendation(settings, external=external)
    pilot=answer["action"]=="pilot" and analysis["finding"]["priority"]=="demora"
    choice="pilot" if pilot else "review"
    audit=dict(source=answer["source"],advice=answer["advice"],runId=analysis["runId"],
               late=len(analysis["late"]),silent=len(analysis["silent"]),downloads=len(analysis["downloads"]),
               reference=analysis["silent"][0],model=analysis["model"])
    mark("save")
    saved=decide({**settings,"choice":choice},session=sid,evidence=audit)
    return dict(**saved,outputs=sim,analysis=analysis,elapsedMs=round((time.monotonic()-started)*1000),
                inputs=dict(**settings,choice=choice,audit=audit))
