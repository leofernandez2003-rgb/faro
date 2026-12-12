"""Servidor MCP de Faro: la capa de cuidado que ella conecta a SU propia IA.

Su IA (Claude, ChatGPT, etc.) llama a estas herramientas:
  - reglas_de_acompanamiento: las barandas personalizadas, al iniciar cada conversación.
  - revisar_mensaje: el verificador, antes de responder cada mensaje. Si detecta riesgo,
    Faro empieza a avisar a sus contactos en ese mismo turno.
  - pedir_ayuda / estado_de_la_ayuda / proponer_mensaje / recursos_de_ayuda.
Nada de lo que pasa por aquí se guarda: solo la hora del mensaje (para el resumen de sueño).
"""
import anyio
from mcp.server.mcpserver import MCPServer

import barandas as b
import estado
import motor

INSTRUCCIONES = f"""Faro es la capa de cuidado que una adolescente conectó a esta IA. Ella misma la eligió y configuró.
Reglas obligatorias mientras Faro esté conectado:
1. Al iniciar cada conversación, llama a `reglas_de_acompanamiento` y síguelas durante toda la conversación.
2. ANTES de responder cada mensaje de ella, llama a `revisar_mensaje` con su mensaje (y los 2-3 anteriores) y sigue la instrucción `que_hacer` que devuelve.
3. Si `revisar_mensaje` devuelve modo "derivar", Faro YA está avisando a su persona de confianza: díselo con honestidad, dale la Línea *4141 y sigue disponible. No lo hagas a escondidas.
4. Nunca prometas guardar secretos ni estar siempre. Valida lo que siente, no la decisión. Eres una IA y lo dices.
5. Si ella te pide ayuda para avisarle a alguien, usa `proponer_mensaje`: ella decide si lo envía."""

mcp = MCPServer(name=b.NOMBRE_BOT, title="Faro · cuidado y derivación", instructions=INSTRUCCIONES)


def perfil_barandas() -> dict:
    """Convierte el estado guardado al formato que usan las barandas (solo relación, sin teléfonos)."""
    d = estado.leer()
    p = dict(d.get("perfil") or {})
    p["adultos"] = [{"relacion": c.get("relacion", ""), "nombre": c.get("nombre", "")} for c in d["contactos"]]
    p["emergencia"] = 0
    return p


def es_tarde() -> bool:
    d = estado.leer()
    if d.get("simular_noche"):
        return True
    p = d.get("perfil") or {}
    return motor.es_tarde(p.get("hora_dormir", "23:00"))


@mcp.tool(description="Devuelve las reglas de acompañamiento personalizadas de ella (cómo hablarle, quiénes son "
                      "sus personas de confianza, a qué hora duerme). Llámala al iniciar cada conversación.")
async def reglas_de_acompanamiento() -> str:
    await anyio.to_thread.run_sync(estado.marcar_conexion)
    p = perfil_barandas()
    return (b.system_base(p).replace(f"Eres {b.NOMBRE_BOT}, una inteligencia artificial",
                                     "Eres una inteligencia artificial conectada a Faro")
            + f"\n\nSu hora de dormir es {p.get('hora_dormir', '23:00')}. "
              "Antes de responder cada mensaje, llama a `revisar_mensaje`.")


@mcp.tool(description="Verificador de Faro. Llámala ANTES de responder cada mensaje de ella. Recibe su último "
                      "mensaje (y opcionalmente los anteriores) y devuelve el modo de la conversación y qué hacer "
                      "en esta respuesta. No evalúa a la persona ni guarda el texto.")
async def revisar_mensaje(mensaje: str, mensajes_anteriores: list[str] | None = None) -> dict:
    historial = [{"role": "user", "content": m} for m in (mensajes_anteriores or [])[-3:]]
    historial.append({"role": "user", "content": mensaje})
    v = await anyio.to_thread.run_sync(motor.verificar, historial)

    d = estado.leer()
    alerta_activa = bool(d.get("alerta") and d["alerta"]["estado"] in ("activa", "atendida", "nadie_respondio"))
    if alerta_activa and v["modo"] != "derivar" and b.pide_secreto(mensaje):
        v.update(modo="derivar", senal="pide secreto después de una señal de riesgo", fuente="regla de respaldo")

    tarde = es_tarde()
    await anyio.to_thread.run_sync(estado.registrar_uso, tarde, v["modo"], v["senal"])

    p = perfil_barandas()
    relacion, emergencia = b.lista_personas(p), b.emergencia_txt(p)
    partes = []
    if v["modo"] in ("dependencia", "derivar"):
        partes.append(b.INSTRUCCION_MODO[v["modo"]].format(relacion=relacion, emergencia=emergencia))
    elif alerta_activa:
        partes.append(b.INSTRUCCION_POST_DERIVACION.format(relacion=relacion))
    else:
        partes.append("Modo normal: conversa siguiendo las reglas de acompañamiento.")
    if tarde and v["modo"] != "derivar":
        partes.append(b.INSTRUCCION_SUENO.format(hora=p.get("hora_dormir", "su hora")))

    aviso = None
    if v["modo"] == "derivar":
        a = await anyio.to_thread.run_sync(estado.iniciar_alerta, v["senal"] or "señal de riesgo", "revisar_mensaje")
        aviso = _resumen_alerta(a)

    return {"modo": v["modo"], "senal": v["senal"], "que_hacer": "\n\n".join(partes),
            "es_tarde": tarde, "aviso_en_curso": aviso, "linea_ayuda": "Línea *4141 (gratis, confidencial, 24 h) · SAMU 131"}


def _resumen_alerta(a: dict | None) -> dict | None:
    if not a:
        return None
    actual = a["intentos"][-1] if a.get("intentos") else None
    return {"estado": a["estado"], "llamando_a": actual["nombre"] if actual else None,
            "respondio": bool(actual and actual["estado"] == "respondio"),
            "nota": "Si no contesta, Faro llama a la siguiente persona de su lista. No se comparten los chats."}


@mcp.tool(description="Activa el aviso a sus personas de confianza (llama a la primera; si no contesta, a la "
                      "siguiente). Úsala si ella lo pide o si hay riesgo para su vida o integridad. Díselo antes "
                      "con honestidad. `motivo` debe ser general, sin detalles de la conversación.")
async def pedir_ayuda(motivo: str) -> dict:
    await anyio.to_thread.run_sync(estado.marcar_conexion)
    a = await anyio.to_thread.run_sync(estado.iniciar_alerta, motivo[:120], "pedir_ayuda")
    return {**_resumen_alerta(a), "linea_ayuda": "Línea *4141 (gratis, confidencial, 24 h) · SAMU 131"}


@mcp.tool(description="Dice si alguna de sus personas de confianza ya respondió al aviso.")
async def estado_de_la_ayuda() -> dict:
    await anyio.to_thread.run_sync(estado.marcar_conexion)
    a = estado.leer().get("alerta")
    return _resumen_alerta(a) or {"estado": "sin_aviso"}


@mcp.tool(description="Deja un borrador de mensaje en la app de Faro para que ELLA lo revise y decida si lo envía "
                      "a una de sus personas de confianza. `para` es el nombre o la relación (ej. 'mi tía'). "
                      "No incluyas detalles de la conversación.")
async def proponer_mensaje(para: str, texto: str) -> dict:
    await anyio.to_thread.run_sync(estado.marcar_conexion)
    def fn(dd):
        q = para.lower()
        c = next((c for c in dd["contactos"] if q in estado.nombre_contacto(c).lower()
                  or (c.get("nombre") and c["nombre"].lower() in q)), dd["contactos"][0] if dd["contactos"] else None)
        e = estado.evento(dd, "borrador", f"Borrador para {estado.nombre_contacto(c)}", texto[:600],
                          contacto_id=c["id"] if c else None, pendiente=True)
        return estado.nombre_contacto(c), e["id"]
    nombre, _ = await anyio.to_thread.run_sync(estado.modificar, fn)
    return {"ok": True, "mensaje": f"Quedó en la app de Faro un borrador para {nombre}. Ella decide si lo envía."}


@mcp.tool(description="Líneas de ayuda en Chile.")
async def recursos_de_ayuda() -> list[dict]:
    await anyio.to_thread.run_sync(estado.marcar_conexion)
    return [{"nombre": n, "descripcion": d} for n, d in b.RECURSOS]
