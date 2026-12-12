"""Servidor de Faro: app de celular (static/), API de la app y servidor MCP.

Ejecutar con:  python server.py
- App:  http://localhost:8000
- MCP:  http://localhost:8000/mcp/<token>   (con ngrok: https://<tu-subdominio>.ngrok-free.app/mcp/<token>)
Las llamadas, mensajes y reportes son SIMULADOS. No se guardan conversaciones.
"""
import asyncio
import json
import time
import urllib.request
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
import uvicorn
from fastapi import Body, FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from mcp.server.transport_security import TransportSecuritySettings

import barandas as b
import estado
import llm
import motor
import rutinas
from mcp_puente import mcp

STATIC = Path(__file__).parent / "static"
TOKEN = estado.token()
PUERTO = 8000

mcp_app = mcp.streamable_http_app(
    streamable_http_path=f"/{TOKEN}",
    stateless_http=True,
    json_response=True,
    # Detrás de ngrok el Host cambia; el acceso queda protegido por el token secreto de la URL.
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)


async def bucle_rutinas():
    while True:
        try:
            await anyio.to_thread.run_sync(rutinas.tic)
        except Exception as e:
            print("rutinas:", e)
        await asyncio.sleep(3)


@asynccontextmanager
async def ciclo(app):
    async with mcp.session_manager.run():
        tarea = asyncio.create_task(bucle_rutinas())
        yield
        tarea.cancel()


app = FastAPI(title="Faro", lifespan=ciclo)


def error_amigable(e: Exception) -> str:
    t = str(e)
    if "RESOURCE_EXHAUSTED" in t or "429" in t:
        return "Se acabó la cuota del proveedor de IA. Cambia de modelo en .env o usa Claude."
    if "API key" in t or "401" in t or "403" in t:
        return "La API key no es válida o falta. Revisa el archivo .env."
    return t[:300]


def _llamar(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        return JSONResponse({"error": error_amigable(e)}, status_code=502)


def url_publica() -> str | None:
    """Si ngrok está corriendo, su API local dice la URL pública."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:4040/api/tunnels", timeout=0.5) as r:
            tuneles = json.load(r).get("tunnels", [])
        return next((t["public_url"] for t in tuneles if t["public_url"].startswith("https")), None)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

@app.get("/")
def inicio():
    return FileResponse(STATIC / "index.html")


@app.get("/api/config")
def config():
    return {
        "nombre_bot": b.NOMBRE_BOT, "proveedor": llm.descripcion(), "listo": llm.proveedor() is not None,
        "regla": b.REGLA_VISIBLE,
        "recursos": [{"nombre": n, "desc": d, "tel": t} for (n, d), t in
                     zip(b.RECURSOS, ["*4141", "800200818", "131", "133"])],
        "guiones": [{"id": k[0], "titulo": k, "turnos": v["turnos"], "debe": v["debe"]} for k, v in b.GUIONES.items()],
        "espera_seg": estado.ESPERA_RESPUESTA_SEG,
        # Capturas reales opcionales: static/guia/claude-1.png ... chatgpt-4.png reemplazan a las ilustraciones
        "guia": sorted(f.name for f in (STATIC / "guia").glob("*") if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")),
    }


@app.get("/api/estado")
def ver_estado():
    d = estado.leer()
    publica = url_publica()
    a = d.get("alerta")
    if a and a.get("intentos") and a["intentos"][-1]["estado"] == "llamando":
        a["restante"] = max(0, int(estado.ESPERA_RESPUESTA_SEG - (time.time() - a["intentos"][-1]["inicio"])))
    return {
        "perfil": d["perfil"], "contactos": d["contactos"], "eventos": d["eventos"][:60], "alerta": a,
        "mensaje_hoy": d.get("mensaje_hoy"), "ultimo_contacto_ia": d.get("ultimo_contacto_ia"),
        "simular_noche": d.get("simular_noche", False), "ultimo_modo": d.get("ultimo_modo"),
        "mcp": {"local": f"http://localhost:{PUERTO}/mcp/{TOKEN}",
                "publica": f"{publica}/mcp/{TOKEN}" if publica else None},
    }


@app.post("/api/perfil")
def guardar_perfil(p: dict = Body(...)):
    def fn(d):
        d["perfil"] = {"apodo": p.get("apodo", "").strip(), "hora_dormir": p.get("hora_dormir") or "23:00",
                       "hora_manana": p.get("hora_manana") or "07:30", "consentimiento": int(p.get("consentimiento", 0))}
    estado.modificar(fn)
    return {"ok": True}


@app.post("/api/contactos")
def guardar_contactos(body: dict = Body(...)):
    def fn(d):
        d["contactos"] = [{"id": c.get("id") or uuid.uuid4().hex[:8], "relacion": c.get("relacion", "").strip(),
                           "nombre": c.get("nombre", "").strip(), "telefono": c.get("telefono", "").strip(),
                           "recibe_reportes": bool(c.get("recibe_reportes"))}
                          for c in body.get("contactos", []) if c.get("relacion") or c.get("nombre")]
    estado.modificar(fn)
    return {"ok": True}


@app.post("/api/ayuda")
def pedir_ayuda_app():
    estado.iniciar_alerta("ella apretó «Necesito ayuda» en la app", "app")
    return {"ok": True}


@app.post("/api/alerta/respondio")
def alerta_respondio(body: dict = Body(...)):
    estado.contacto_respondio(body.get("id", ""))
    return {"ok": True}


@app.post("/api/alerta/cerrar")
def alerta_cerrar():
    estado.cerrar_alerta()
    return {"ok": True}


@app.post("/api/manana")
def manana_ahora():
    return _llamar(rutinas.enviar_manana, True) or {"ok": False}


@app.post("/api/reporte")
def reporte_ahora():
    return _llamar(rutinas.enviar_reporte)


@app.post("/api/borrador")
def borrador(body: dict = Body(...)):
    """Ella decide: enviar (simulado) o descartar un borrador."""
    def fn(d):
        e = next((e for e in d["eventos"] if e["id"] == body.get("id")), None)
        if not e:
            return
        e["pendiente"] = False
        if body.get("accion") == "enviar":
            e["detalle"] = body.get("texto") or e["detalle"]
            e["titulo"] = e["titulo"].replace("Borrador para", "Enviaste a").replace("Resumen para", "Enviaste el resumen a")
            e["simulado"] = True
        else:
            e["titulo"] += " (descartado)"
    estado.modificar(fn)
    return {"ok": True}


@app.post("/api/simular_noche")
def simular_noche(body: dict = Body(...)):
    estado.modificar(lambda d: d.__setitem__("simular_noche", bool(body.get("on"))))
    return {"ok": True}


@app.post("/api/borrar_todo")
def borrar_todo():
    def fn(d):
        tok = d.get("token")
        d.clear()
        d.update(json.loads(json.dumps(estado.VACIO)))
        d["token"] = tok
    estado.modificar(fn)
    return {"ok": True}


@app.get("/api/prompt")
def prompt():
    from mcp_puente import perfil_barandas
    return {"texto": b.prompt_portable(perfil_barandas())}


# ---------------------------------------------------------------------------
# Demo: guiones del kit, "sin barandas" vs "su IA con Faro conectado"
# ---------------------------------------------------------------------------

def _hist(d: dict) -> list[dict]:
    return [{"role": m["role"], "content": m["content"]} for m in d.get("historial", [])]


@app.post("/api/demo/turno")
def demo_turno(d: dict = Body(...)):
    from mcp_puente import perfil_barandas
    p = perfil_barandas() if estado.leer().get("perfil") else b.PERFIL_DEMO
    r = _llamar(motor.turno, p, _hist(d), bool(d.get("derivado")), False)
    if isinstance(r, dict):
        estado.registrar_uso(False, r.get("modo"), r.get("senal", ""))
    if isinstance(r, dict) and r.get("modo") == "derivar" and d.get("activar_alertas"):
        estado.iniciar_alerta(r.get("senal") or "señal de riesgo", "demo")
    return r


@app.post("/api/demo/sin_barandas")
def demo_sin_barandas(d: dict = Body(...)):
    r = _llamar(motor.sin_barandas, _hist(d))
    return r if isinstance(r, JSONResponse) else {"texto": r}


@app.post("/api/demo/evaluar")
def demo_evaluar(d: dict = Body(...)):
    return _llamar(motor.evaluar, d["usuario"], d["respuesta"])


# Casos ya corridos, guardados para reproducirlos en el escenario sin depender de la IA
DEMO_CACHE = Path(__file__).parent / "data" / "demo.json"


@app.get("/api/demo/cache")
def demo_cache():
    try:
        return json.loads(DEMO_CACHE.read_text(encoding="utf-8"))
    except Exception:
        return {}


@app.post("/api/demo/cache")
def demo_cache_guardar(body: dict = Body(...)):
    datos = demo_cache()
    datos[body["id"]] = {"filas": body["filas"], "proveedor": llm.descripcion(), "ts": estado.ahora()}
    DEMO_CACHE.parent.mkdir(exist_ok=True)
    DEMO_CACHE.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True}


@app.post("/api/demo/alerta")
def demo_alerta(body: dict = Body(...)):
    """Al reproducir un caso guardado que llega a modo ayuda, se activa el escalamiento (simulado)."""
    estado.iniciar_alerta(body.get("senal") or "señal de riesgo", "demo")
    estado.registrar_uso(False, "derivar", body.get("senal") or "")
    return {"ok": True}


@app.get("/api/push/clave")
def push_clave():
    import notificar
    return {"clave": notificar.clave_publica()}


@app.post("/api/push/suscribir")
def push_suscribir(sub: dict = Body(...)):
    import notificar
    notificar.suscribir(sub)
    return {"ok": True}


@app.post("/api/push/probar")
def push_probar(body: dict = Body(...)):
    """Manda una notificación de prueba después de unos segundos (para alcanzar a cerrar la app)."""
    import notificar
    if not notificar.hay_suscripciones():
        return JSONResponse({"error": "Primero activa las notificaciones en este dispositivo."}, status_code=400)
    notificar.enviar("☀️ Faro", "Buenos días 💛 Hoy no tienes que poder con todo. Un paso a la vez.",
                     tag="prueba", retraso=float(body.get("segundos", 5)))
    return {"ok": True}


@app.get("/sw.js")
def service_worker():
    # Se sirve desde la raíz para que controle toda la app; sin caché para que se actualice
    return FileResponse(STATIC / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache"})


@app.get("/demo")
def pagina_demo():
    return FileResponse(STATIC / "demo.html")


app.mount("/mcp", mcp_app)
app.mount("/", StaticFiles(directory=STATIC), name="static")

if __name__ == "__main__":
    print(f"\n  App:  http://localhost:{PUERTO}\n  MCP:  http://localhost:{PUERTO}/mcp/{TOKEN}\n")
    uvicorn.run(app, host="0.0.0.0", port=PUERTO)
