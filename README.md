# PRISM AI · Los que no se quejan

**Diseñado y desarrollado por Esteban Castañeda Morales · Ingeniero de Sistemas · © 2026**  
Propuesta independiente para el reto AI First de Truora. Todos los datos, los plazos, las empresas del ejercicio y los costos son ficticios.

## Empieza aquí

1. Abre [la demo publicada](https://prism-production-c6b3f6d7.up.railway.app/) y usa el código compartido por separado. Si prefieres probarla sin acceso a internet, sigue las instrucciones de la copia local.
2. Pulsa **Analizar el caso** una vez. Al aparecer **Hallazgo** ya se ha calculado la propuesta. **Ver resultado final** abre el resumen. **Guíame** explica los controles de la pantalla actual.
3. Consulta las [notas del reto](entrega/PRISM-Notas.pdf) para conocer el problema, las decisiones y los obstáculos. El [manual ilustrado](entrega/PRISM-Manual.pdf) incluye la guía para usuarios en las páginas 1 a 11 y la explicación técnica en las páginas 12 a 17. También puedes abrir [la portada interactiva](entrega/00-Empezar.html).

4. Para retomar un análisis abre **Ver propuestas guardadas** en el mismo navegador. **Caso** vuelve al recorrido cuando tienes un caso activo. Cambiar de navegador o borrar las cookies puede impedir recuperar el historial.

## Recorrido sugerido

| Pantalla | Qué probar | Qué comprobar |
|---|---|---|
| Hallazgo | Selecciona las luces con y sin reclamo. | 48 informes tardíos, de los cuales 45 no tuvieron queja por demora. |
| Pruebas | Alterna los dos conteos y pulsa **Ver cómo se agrupan los mensajes**. | Cinco mensajes corresponden a cada uno de cuatro archivos. Abre V-002 para leerlos. |
| Solución | Abre **Cómo llegó PRISM a la solución** y elige cada etapa a tu ritmo. | El respaldo simulado mejora 13 entregas. **Volver a los tiempos** muestra la carrera del ejemplo. |
| Presupuesto | En Solución abre **Probar otro presupuesto** y alterna el límite de 200 y 300 COP. | Con 3.600 COP de gasto adicional, la recomendación cambia de investigar a probar el respaldo. |
| Seguimiento | Descarga el informe ejecutivo y revisa la tarea. | El HTML se abre localmente. Para cerrar la tarea registra antes un resultado ficticio. |
| Probar mensaje | Analiza el comentario cargado y compáralo con V-001. | El mismo mensaje pasa de demora confirmada en V-003 a registro a tiempo en V-001. |
| Archivo CSV | En Probar mensaje elige Archivo CSV, descarga el ejemplo y clasifícalo. | Seis mensajes repartidos entre demora, descarga y otro tema. El archivo no modifica el caso fijo. |

Se compara el impacto sobre informes diferentes. El total de mensajes por sí solo no demuestra cuántos usuarios se vieron afectados. La simulación tampoco demuestra que un proveedor haya causado el retraso. No se producen gastos en proveedores ni se envían respuestas a terceros.

## Copia local sin credenciales

Extrae el ZIP completo. Dentro de PRISM-AI está la interfaz compilada. Solo se necesita Python 3.12. Ningún archivo incluye la contraseña de la demo o las claves del servidor.

- En Windows, haz doble clic en **Abrir PRISM.cmd** y conserva la ventana abierta. Si es necesario, abre [el servidor local](http://127.0.0.1:8743).
- En macOS o Linux, abre una terminal en la carpeta extraída y ejecuta `python3 server.py --offline --open`.
- En Windows también puedes ejecutar `python server.py --offline --open`. Si el puerto está ocupado añade `--port 8750`. Detén el servidor con Ctrl+C.

La copia sin configurar utiliza Python, el clasificador local y SQLite. La opción `--offline` omite las integraciones aunque estén configuradas. Los datos se guardan en `.tmp/prism.sqlite3`. La demo en Railway utiliza n8n, Supabase y, cuando está disponible, Gemini. El acceso a la web publicada y las sesiones locales son independientes.

Usa exclusivamente datos ficticios. El comentario individual se registra y puede enviarse a Gemini si marcas la segunda opinión. El lote CSV se clasifica en memoria en el servidor, sin guardarlo ni enviarlo a Gemini. El filtro de datos personales es limitado.

## Diseño y desarrollo

[Arquitectura, criterios y límites](docs/arquitectura.md) · [Conexión de n8n](orchestration/README.md) · [Esquema de Supabase](supabase/schema.sql)

La aplicación usa React, TypeScript, Canvas y Python. Guarda los resultados en SQLite o en Supabase según la configuración. Un clasificador supervisado local reconoce demoras, problemas de descarga y otros temas. Puede abstenerse. Los cálculos de tiempos, costos y referencias únicas son deterministas. Una demora no demuestra que alguien abandonó el proceso.

Si partes del código sin `dist`, instala Node.js 22.12 o posterior y npm moderno. Desde la raíz ejecuta:

```sh
npm ci
npm run build
python server.py
```

Para trabajar con recarga automática, inicia el servidor anterior y ejecuta `npm run dev` en otra terminal. La interfaz de desarrollo dirige /api al puerto 8743. En Windows, con las dependencias instaladas, `.\iniciar.ps1 -Build` recompila y sirve la web.

## Verificación reproducible

- Ejecuta `python -m unittest discover -s tests -v` para probar clasificación, deduplicación, reglas, almacenamiento y conectores simulados.
- En una copia sin credenciales externas, ejecuta `python server.py --offline --port 8744` con la variable PRISM_DB_PATH apuntando a una base de prueba. En otra terminal, con Chrome instalado y las dependencias de desarrollo disponibles, ejecuta `npm run test:ui`. La prueba genera decisiones de ejemplo y capturas dentro de `.tmp/`.
- Las integraciones externas son opcionales y necesitan sus propias credenciales. Mantén `.env` fuera del repositorio. El historial se separa por navegador. El servidor limita las solicitudes a Gemini, incluido el caso automático, a cinco consultas por sesión y veinte en total en las últimas 24 horas del proceso. El contador se reinicia al apagar el servidor. Antes de abrir el servicio a usuarios reales, configura límites compartidos persistentes, un control de acceso y credenciales exclusivas de la demo en el alojamiento.

La distribución incluye avisos de terceros en [THIRD-PARTY.txt](public/THIRD-PARTY.txt).


## Regenerar documentación y paquete

La aplicación no necesita ReportLab para ejecutarse. Para generar los documentos instala `reportlab` en tu entorno de desarrollo. Las capturas de referencia están en `docs/`. Para actualizar las diez capturas tras cambiar la interfaz, compila la web y ejecuta en una copia de ensayo con Chrome instalado y las dependencias de npm disponibles `python server.py --offline --port 8762`. En otra terminal ejecuta `node tests/capturas.cjs`. Esta prueba genera una propuesta local de ejemplo y reemplaza las imágenes JPG de la guía. Revisa los PDF antes de empaquetar.

1. Compila con `npm run build`.
2. Ejecuta `python execution/brief.py` para reconstruir ambas publicaciones con los prompts del código.
3. Ejecuta `python execution/package_demo.py` para crear `entrega/PRISM-AI.zip`. Verifica que el contenido se pueda abrir en una carpeta nueva sin `.env`.
