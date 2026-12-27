const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const BASE = "http://127.0.0.1:" + (process.env.PRISM_TEST_PORT || 8744);
async function run() {
  const browser = await chromium.launch({
    channel: process.env.PRISM_BROWSER || "chrome",
    headless: true,
  });
  let errors = [];
  try {
    fs.mkdirSync(".tmp", { recursive: true });
    for (const width of [1440, 390, 768, 320, 1366]) {
      const context = await browser.newContext({
        viewport: {
          width,
          height: width === 1440 ? 900 : width === 1366 ? 768 : 844,
        },
        reducedMotion: width === 1440 ? "no-preference" : "reduce",
      });
      const p = await context.newPage();
      p.setDefaultTimeout(13000);
      p.context().setDefaultTimeout(15000);
      p.on("pageerror", (e) => errors.push(e.message));
      const visible = (str) =>
        p.getByText(str, { exact: true }).first().waitFor();
      const click = (str) =>
        p.getByRole("button", { name: str, exact: true }).click();
      const snap = async (name) => {
        await p.evaluate(() => document.fonts.ready);
        await p.waitForTimeout(360);
        assert(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= window.innerWidth,
          ),
          name + " overflow " + width,
        );
        await p.screenshot({
          path: ".tmp/prism-" + width + "-" + name + ".png",
          fullPage: true,
        });
      };
      await p.goto(BASE);
      await visible("Analizar el caso")
      await snap("entrada")
      assert(await p.locator(".invitation canvas").evaluate(el =>
        el.getContext("2d").getImageData(0,0,el.width,el.height).data.some(v=>v>30)
      ),"El prisma debe verse también sin animación")
      let requests=0
      p.on("request",r=>{if(r.url().endsWith("/api/resolve"))requests++})
      await click("Analizar el caso")
      assert.equal(await p.locator(".working").count(),0)
      await visible("sin reclamo.")
      await p.locator(".receipt").filter({hasText:"Análisis completado en"}).waitFor()
      await click("Ver resultado final")
      await visible("27,1 %")
      await click("Caso")
      assert.equal(await p.locator(".signal").count(),48)
      assert.equal(await p.locator(".reported").count(),3)
      assert.equal(await p.getByRole("slider").count(),0)
      await snap("informe")
      for(const selector of [".reportedHit",".lightHit:not(.reportedHit)"]){
        const dot=p.locator(selector).first()
        const id=(await dot.getAttribute("aria-label")).split(" ")[2]
        await dot.click()
        await visible("Informe "+id)
        await visible("Mensajes asociados")
        await click("Cerrar")
      }
      await click("45 sin reclamo")
      await visible("45")
      await click("3 con reclamo")
      assert.equal(await p.locator(".core strong").innerText(),"3")
      await click("Abrir un ejemplo del grupo seleccionado")
      await visible("Mensajes asociados")
      await click("Cerrar")
      await click("Todos")
      await click("Guíame aquí")
      await visible("¿Qué descubrió PRISM?")
      await click("Siguiente")
      await visible("¿Qué significan las luces?")
      await snap("ayuda")
      await click("Siguiente")
      await click("Siguiente")
      await click("Entendido")
      await click("Ver las pruebas")
      await visible("¿Por qué priorizar las demoras?")
      await click("Guíame aquí")
      await visible("Lo que vio soporte")
      await p.locator(".compareTrack strong").first().filter({hasText:"20"}).waitFor()
      await click("Siguiente")
      await visible("Lo que muestran los registros")
      await p.locator(".compareTrack strong").last().filter({hasText:"48"}).waitFor()
      await click("Atrás")
      await visible("Lo que vio soporte")
      await click("Cerrar guía")
      assert.equal(await p.locator(".compareTrack strong").first().innerText(),"4")
      await p.locator(".compareTrack .link").first().click()
      assert.equal(await p.locator("dialog blockquote").count(),5)
      await click("Cerrar")
      await click("Contar mensajes")
      assert.equal(await p.locator(".compareTrack strong").first().innerText(),"20")
      await click("Contar informes")
      assert.equal(await p.locator(".compareTrack strong").first().innerText(),"4")
      await snap("evidencia")
      await click("Ver cómo se agrupan los mensajes")
      assert.equal(await p.locator(".groupVisual path.thread").count(),20)
      assert.equal(await p.locator(".targetGroup button").count(),4)
      if(width===1440)await p.waitForTimeout(2800)
      await snap("grupos")
      await p.locator(".targetGroup button").first().click()
      await visible("Mensajes asociados")
      assert.equal(await p.locator("dialog blockquote").count(),5)
      await click("Cerrar")
      await click("Volver a comparar")
      await click("Explorar los 200 informes")
      assert(await p.locator(".map canvas").evaluate(el=>el.clientHeight>150))
      await click("Ampliar")
      await click("Reducir")
      await click("Ver este informe")
      await p.getByRole("dialog",{name:/Informe V-/}).waitFor()
      await click("Cerrar")
      await click("Ver las 45 demoras sin reclamo")
      assert.equal(await p.locator(".log").count(),45)
      await p.locator(".log").first().click()
      await click("Cerrar")
      await click("Leer mensajes")
      assert.equal(await p.locator("dialog .msg").count(),23)
      await click("Cerrar")
      await snap("pruebas")
      await p.locator("footer button").last().click()
      await visible("Evidencia de esta ejecución")
      const evidence=p.waitForEvent("download")
      await click("Descargar análisis con evidencias")
      assert.equal(JSON.parse(fs.readFileSync(await (await evidence).path(),"utf8")).silent.length,45)
      await click("Cerrar")
      await click("Ver la solución")
      await click("Cómo llegó PRISM a la solución")
      await visible("23 mensajes")
      await click("Siguiente etapa")
      await visible("45 sin reclamo")
      await click("Siguiente etapa")
      await visible("13 mejoras")
      await snap("proceso")
      await click("Siguiente etapa")
      await visible("277 COP")
      await click("Volver a los tiempos")
      await click("Repetir")
      await snap("solucion")
      await click("Probar otro presupuesto")
      await click("Guíame con el presupuesto")
      await visible("Prueba sin gastar dinero")
      await click("Cerrar guía")
      const numbers=p.locator("#cost .delta strong").last()
      const total=async n=>{await numbers.getByText(String(n),{exact:true}).or(p.locator("#cost .delta strong").last().filter({hasText:String(n)})).first().waitFor()}
      await total(165)
      await click("Sin respaldo")
      await total(152)
      const slider=p.getByRole("slider")
      await slider.press("End")
      await total(192)
      await slider.press("Home")
      await total(152)
      await click("Restaurar ejemplo")
      await total(165)
      await click("200 COP")
      await p.locator(".advice").filter({hasText:"investigar con Andes"}).waitFor()
      await click("300 COP")
      await p.locator(".advice").filter({hasText:"probar a Litoral"}).waitFor()
      await snap("respaldo")
      await click("Ver cómo se calculó")
      await click("Ver recuperadas")
      assert.equal(await p.locator(".log").count(),13)
      await click("Cerrar")
      await click("Ver propuesta inicial")
      await visible("Ya tenías esta propuesta. Recuperamos su seguimiento.")
      assert.equal(await p.locator(".planList button").count(),0)
      await click("Probar otro presupuesto")
      await click("1.800 COP")
      await total(158)
      await click("Guardar y ver propuesta")
      await p.locator(".planList [aria-pressed=true]").filter({hasText:"158 a tiempo"}).waitFor()
      assert.equal(await p.locator(".planList button").count(),2)
      await snap("alternativa")
      await p.locator(".planList button").filter({hasText:"3.600 COP"}).click()
      await click("Caso")
      await click("Ver seguimiento")
      await visible("Ver evidencia y recomendación")
      await snap("seguimiento")
      await click("¿De dónde sale el 27,1 %? Ver ejemplo")
      await click("Hoy")
      await visible("48 tarde")
      await click("Con ayuda")
      await visible("35 tarde")
      assert.equal(await p.locator(".rescued").count(),13)
      await snap("impacto")
      await click("Ocultar ejemplo")
      await visible("27,1 %")
      const executive=p.waitForEvent("download")
      await click("Descargar informe ejecutivo")
      const report=fs.readFileSync(await (await executive).path(),"utf8")
      assert(report.includes("Esteban Castañeda Morales")&&report.includes("27,1 %")&&report.includes("152 → 165"))
      await click("Gestionar seguimiento")
      await p.waitForFunction(()=>document.querySelector(".tracking input[type=date]")?.value)
      await click("Cerrar")
      await click("Gestionar seguimiento")
      await visible("Criterio de cierre");
      await p.locator("input[type=date]").fill("2027-01-12")
      await p.locator(".tracking select").selectOption("Cerrado")
      await p.locator(".tracking textarea").fill("Muestra ficticia analizada")
      await snap("tarea")
      await click("Guardar seguimiento")
      await visible("Seguimiento guardado")
      await visible("Evaluar a Litoral como respaldo de Andes");
      await click("Cerrar");
      const saved = p.waitForEvent("download");
      await p.getByRole("button", { name: "Descargar ficha" }).first().click();
      assert(
        fs
          .readFileSync(await (await saved).path(), "utf8")
          .includes("152 → 165"),
      );
      const other=await p.context().newPage()
      await other.goto(BASE)
      await other.getByRole("button",{name:"Ver propuestas guardadas"}).click()
      await other.getByText("27,1 %",{exact:true}).first().waitFor()
      await other.close()
      await p.reload();
      await click("Ver propuestas guardadas");
      await visible("27,1 %")
      await click("Consultar evidencia")
      assert(await p.locator("details.meaning[open]").count()>0)
      await p.locator(".checkIn").filter({hasText:"Muestra ficticia analizada"}).waitFor();
      await visible("Resultado registrado · Muestra ficticia analizada")
      await click("Probar mensaje");
      await click("Guíame")
      await visible("¿Qué dijo la persona?")
      await click("Cerrar guía")

      await click("Analizar comentario");
      await click("Comparar con el informe V-001");
      await visible("Mismo mensaje, dos registros");
      await visible("Copiar respuesta")
      await snap("duelo")
      await click("Archivo CSV")
      await click("Guíame")
      await visible("Descarga una muestra")
      await click("Cerrar guía")
      const upload=p.locator('input[type=file]')
      await upload.setInputFiles({name:"privado.csv",mimeType:"text/csv",buffer:Buffer.from("comentario\ncorreo@example.invalid")})
      await click("Clasificar archivo")
      await visible("Quita los posibles datos personales o enlaces antes de analizar.")
      await upload.setInputFiles("public/prism-ejemplo.csv")
      await click("Clasificar archivo")
      await visible("6 comentarios clasificados")
      assert.equal(await p.locator(".batchRows p").count(),6)
      await snap("csv")
      await p.locator(".batchBars button").first().click()
      assert.equal(await p.locator(".batchRows p").count(),3)
      const csv=p.waitForEvent("download")
      await click("Descargar clasificación")
      assert(fs.readFileSync(await (await csv).path(),"utf8").includes("Demora"))
      await click("Un mensaje")
      for (const [key, out] of [
        ["Demora", "El registro coincide"],
        ["Descarga", "El registro coincide"],
        ["Contradicción", "El registro no coincide"],
        ["Sin referencia", "Falta evidencia"],
      ]) {
        await click(key);
        await click("Analizar comentario");
        await visible(out);
        if (key === "Demora") await snap("experimento");
      }
      assert.equal(requests,1);await context.close();
      console.log(width, "OK");
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});

