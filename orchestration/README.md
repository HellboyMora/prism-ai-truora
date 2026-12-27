# Cómo se conecta PRISM con n8n

## Leer el flujo de izquierda a derecha

1. **Recibir caso** escucha una petición POST en `/webhook/prism`. El servidor añade una credencial de cabecera. El navegador del evaluador nunca la recibe.
2. **¿Es el caso guiado?** comprueba si `guided` vale `true`. Solo se ejecuta una rama.
3. **Investigar los 23 mensajes** pide a Python que clasifique el lote y cuente verificaciones únicas.
4. **Contrastar un comentario** entrega a Python el texto, la referencia y la opción de consultar a Gemini. La cuenta del asistente del editor de n8n es independiente.
5. **Devolver análisis** devuelve el resultado a la página que hizo la petición.

Para comprobarlo utiliza el botón de la aplicación. No hace falta pulsar «Execute workflow». El flujo descarta los datos de las ejecuciones al terminar. En Supabase, abre la tabla `prism_runs` y ordena por `created_at` de mayor a menor. Para la demo, muestra solo `kind` y el resultado. Omite las claves y los identificadores de sesión.

## Despliegue privado de demostración

Docker empaqueta los programas y sus dependencias para que arranquen en otro equipo. El Dockerfile de la raíz sirve la interfaz compilada y el servidor Python. El de esta carpeta inicia n8n y reconstruye el flujo desde prism.json en cada arranque. Los cambios del editor local no se sincronizan automáticamente. Los resultados de negocio se conservan en Supabase.

El servicio público `prism` requiere HTTPS y autenticación de demostración. El servicio `n8n` solo tiene red interna. La dirección interna del flujo es `http://n8n.railway.internal:5678/webhook/prism`. El análisis vuelve a `http://prism.railway.internal:8080/api/internal/analyze` con una credencial diferente a la contraseña de acceso.

En una réplica, configura en ambos servicios un secreto aleatorio compartido de al menos 32 caracteres `PRISM_N8N_TOKEN`. Define solo en n8n `N8N_ENCRYPTION_KEY`. En prism configura `PORT=8080`, `PRISM_N8N_URL`, `PRISM_DEMO_PASSWORD` de al menos 20 caracteres, `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `GEMINI_API_KEY` y `PRISM_GEMINI_MODEL`. La pantalla de acceso pide solo el código de demostración. No subas .env, credenciales ni bases locales a las imágenes. Al publicar el flujo usa como contexto solo Dockerfile, bootstrap.cjs y prism.json de esta carpeta.

**El flujo decide qué tarea ejecutar.** La aplicación local recibe un caso y envía una petición al webhook. El nodo de decisión separa el caso guiado del comentario libre. Las dos ramas devuelven un resultado al mismo botón de la aplicación.

- **Caso guiado.** n8n solicita el lote de 23 mensajes. El servidor Python los clasifica, cruza las referencias con 200 registros y guarda los resultados.
- **Laboratorio.** n8n transmite el texto, el identificador opcional y la elección de comparar con Gemini. El servidor contrasta el tema con el registro. Gemini solo recibe el comentario de prueba sin el identificador de formato V-000.
- **Otras rutas.** El CSV, la simulación, la recomendación y el historial pasan directamente por el servidor de PRISM. El identificador de sesión separa los historiales.

## En el equipo de Esteban

Abre **Iniciar demo completa.cmd** en la raíz del proyecto. Si los servicios ya están encendidos, visita [PRISM](http://127.0.0.1:8743) o [el editor de n8n](http://127.0.0.1:5679). La primera carga del editor puede pedirte crear el propietario de la instancia local. No se necesita un plan Cloud. El entrevistador solo necesita la interfaz de PRISM.

La configuración de n8n reside en la carpeta privada .prism-local. El ejecutable está en .tmp/n8n-app. La configuración de la aplicación está en .env. No compartas esas carpetas ni el archivo.

Si la conexión local al puerto se rechaza antes de enviar la solicitud, Python ejecuta la tarea con el mismo análisis. Si la respuesta se pierde o tarda demasiado, no se repite la escritura de forma automática. Revisa el servicio antes de reintentar.

## Reproducir en una instalación nueva

El ZIP funciona sin servicios externos. Para la orquestación visual opcional se requiere Node.js 22.12 o 24 y npm moderno. Usa una carpeta nueva y sin credenciales ajenas.

1. Desde la raíz instala la versión usada en la demo con `npm install --prefix .tmp/n8n-app --legacy-peer-deps n8n@2.50.20`.
2. Ejecuta `python execution/setup_n8n.py`. El instalador usa la CLI de n8n para preparar una credencial propia y publicar el flujo únicamente en la instancia local de PRISM.
3. En Windows ejecuta `.\iniciar-demo.ps1`. Cuando termine la carga, prueba ambas ramas.
4. Con Supabase conectado, ejecuta `python execution/verify_stack.py --n8n --supabase`. Esta prueba guarda una decisión de ejemplo en una sesión aislada. No consume Gemini. Si utilizas SQLite omite `--supabase`.

## Importación manual en otro servidor

Importa [prism.json](prism.json) sin activarlo todavía. Crea una credencial **Header Auth** llamada PRISM con cabecera `X-Prism-Token` y un secreto largo y exclusivo. Selecciona esa credencial en el webhook y en los dos nodos HTTP. Reemplaza el dominio de ejemplo de ambos nodos por el origen HTTPS del servidor, conservando `/api/internal/analyze`.

Publica y define en el servidor las variables `PRISM_N8N_URL` con el webhook de producción y `PRISM_N8N_TOKEN` con el secreto. Reinicia el servidor. Una aplicación publicada en internet no alcanza el n8n del computador. Para esa versión la alternativa más simple es dejar ambas variables sin configurar y usar el orquestador Python.

[Guía oficial de instalación con npm](https://docs.n8n.io/hosting/installation/npm/) · [Comandos de n8n](https://docs.n8n.io/hosting/cli-commands/)
