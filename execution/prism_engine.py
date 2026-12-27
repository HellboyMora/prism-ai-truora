"""Escenario ficticio de PRISM. Tiempos en segundos y costos en pesos colombianos."""

_COSTO_RESPALDO = 100

# Muestra fija para repetir el ejercicio con las mismas verificaciones.
_DEMORAS = {
    3, 9, 10, 18, 20, 22, 27, 28, 31, 32, 42, 45, 48, 50, 51, 56,
    61, 63, 67, 70, 73, 74, 76, 77, 78, 81, 84, 86, 93, 100, 103, 107,
    108, 110, 111, 130, 131, 138, 142, 146, 149, 163, 165, 168, 174, 188, 189, 194,
}
_DESCARGAS_FALLIDAS = {2, 54, 99, 161}
_RESPALDO_TARDIO = {10, 28, 56, 67, 86, 110, 146, 188}

_MENSAJES = (
    (2, "No puedo descargar el informe en PDF."),
    (54, "La descarga del archivo se corta a la mitad."),
    (99, "Al descargar el reporte me abre una pestaña en blanco."),
    (161, "El botón de descarga del informe está desactivado."),
    (2, "Intenté descargar el PDF otra vez y sale un error."),
    (18, "La verificación ya pasó de dos minutos y sigo esperando el resultado."),
    (54, "Repetí la descarga y el archivo sigue incompleto."),
    (99, "Ahora al guardar el PDF me descarga un archivo vacío."),
    (2, "El informe se ve en la pantalla pero falla al descargarlo."),
    (161, "Actualicé la página y el botón para descargar sigue gris."),
    (54, "¿Cómo puedo bajar el informe completo en PDF?"),
    (42, "El registro lleva demasiado tiempo en proceso. ¿Cuánto falta?"),
    (99, "La opción de descargar el documento sigue sin funcionar."),
    (161, "Necesito descargar el reporte y no se habilita la opción."),
    (54, "La descarga del reporte falla también en otro navegador."),
    (2, "Todavía no me deja bajar el archivo PDF."),
    (99, "Volví a descargar el informe y el PDF pesa cero bytes."),
    (161, "¿Me pueden habilitar la descarga del documento?"),
    (107, "Se demoró mucho en llegar el resultado de la consulta."),
    (54, "Sigue fallando la descarga del informe."),
    (2, "¿Hay otra manera de descargar mi reporte?"),
    (161, "Sigo sin poder hacer clic en descargar PDF."),
    (99, "El archivo descargado sigue vacío. ¿Pueden revisar el enlace?"),
)


def dataset() -> dict:
    """Devuelve datos nuevos en cada llamada para aislar las sesiones de la demo."""
    checks = []
    for n in range(1, 201):
        tardia = n in _DEMORAS
        vial = tardia or n % 2 == 0
        checks.append({
            "id": f"V-{n:03d}",
            "seconds": 131 + n * 37 % 200 if tardia else 25 + n * 23 % 96,
            "provider": "Andes" if vial else "Brisa",
            "source": "Registro vial" if vial else "Registro mercantil",
            "downloadIssue": n in _DESCARGAS_FALLIDAS,
            "backupSeconds": 138 + n % 67 if n in _RESPALDO_TARDIO else 30 + n * 41 % 89,
            "cost": 150 if vial else 125,
        })
    messages = [
        {"id": f"M-{i:03d}", "checkId": f"V-{n:03d}", "text": text}
        for i, (n, text) in enumerate(_MENSAJES, start=1)
    ]
    return {"checks": checks, "messages": messages}


def _cupo(presupuesto: int) -> int:
    if type(presupuesto) is not int or presupuesto < 0:
        raise ValueError("El presupuesto debe ser un número entero de pesos no negativo.")
    return presupuesto // _COSTO_RESPALDO


def simulate(threshold: int = 120, budget: int = 3600) -> dict:
    """Repite el lote histórico suponiendo un respaldo paralelo de igual cobertura.

    Litoral empieza en el instante cero y se paga por cada intento, incluso si
    también llega tarde. Se conoce de antemano qué casos fallaron en la muestra.
    El resultado es un escenario retrospectivo, no una predicción de ahorro.
    """
    if type(threshold) is not int or threshold <= 0:
        raise ValueError("El plazo debe ser un número entero positivo de segundos.")
    checks = dataset()["checks"]
    candidatas = [c for c in checks if c["seconds"] > threshold]
    return _resultado(checks, candidatas[:_cupo(budget)], threshold)


def simulate_live(budget: int = 3600) -> dict:
    """Simula la activación de Litoral al iniciar las primeras consultas de Andes.

    El orden de los identificadores representa el orden de llegada. Al decidir
    solo se conocen el proveedor y el presupuesto, sin consultar tiempos futuros.
    También se cobran los respaldos de consultas que Andes completó a tiempo.
    """
    checks = dataset()["checks"]
    elegibles = sorted((c for c in checks if c["provider"] == "Andes"), key=lambda c: c["id"])
    intentos = elegibles[:_cupo(budget)]
    return {**_resultado(checks, intentos, 120), "eligible": len(elegibles)}


def _resultado(checks: list, intentos: list, plazo: int) -> dict:
    tardias = [c for c in checks if c["seconds"] > plazo]
    recuperadas = [c for c in intentos if c["backupSeconds"] <= plazo < c["seconds"]]
    a_tiempo = len(checks) - len(tardias)
    return {
        "baseline": a_tiempo,
        "after": a_tiempo + len(recuperadas),
        "attempts": len(intentos),
        "recovered": len(recuperadas),
        "extraCost": len(intentos) * _COSTO_RESPALDO,
        "remaining": len(tardias) - len(recuperadas),
        "lateIds": [c["id"] for c in tardias],
        "recoveredIds": [c["id"] for c in recuperadas],
        "attemptedIds": [c["id"] for c in intentos],
    }
