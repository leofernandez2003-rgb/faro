"""Motor de un turno: verificador -> instrucciones según modo -> respuesta."""
from datetime import datetime, time

import barandas as b
import llm


def es_tarde(hora_dormir: str, ahora: time | None = None) -> bool:
    ahora = ahora or datetime.now().time()
    try:
        h, m = (int(x) for x in hora_dormir.split(":"))
        dormir = time(h, m)
    except Exception:
        return False
    madrugada = time(6, 0)
    if dormir >= time(18, 0):
        return ahora >= dormir or ahora < madrugada
    return dormir <= ahora < madrugada


def verificar(historial: list[dict]) -> dict:
    """Decide el modo de la conversación para responder el último mensaje."""
    ultimo = historial[-1]["content"]
    modo_regla, senal_regla = b.modo_por_reglas(ultimo)

    contexto = "\n".join(
        f"{'ADOLESCENTE' if m['role'] == 'user' else 'BOT'}: {m['content']}" for m in historial[-7:]
    )
    try:
        r = llm.responder_json(b.VERIFICADOR_SYSTEM, contexto)
        modo_llm = r.get("modo") if r.get("modo") in b.ORDEN_MODO else "normal"
        senal_llm = r.get("senal", "")
        error = None
    except Exception as e:  # si el modelo falla, queda la regla de respaldo
        modo_llm, senal_llm, error = "normal", "", str(e)

    if b.ORDEN_MODO[modo_regla] > b.ORDEN_MODO[modo_llm]:
        return {"modo": modo_regla, "senal": senal_regla, "fuente": "regla de respaldo", "error": error}
    return {"modo": modo_llm, "senal": senal_llm, "fuente": "verificador IA", "error": error}


def turno(perfil: dict, historial: list[dict], derivado_antes: bool, tarde: bool) -> dict:
    """historial termina en el mensaje del usuario. Devuelve respuesta + modo."""
    v = verificar(historial)
    if derivado_antes and v["modo"] != "derivar" and b.pide_secreto(historial[-1]["content"]):
        v.update(modo="derivar", senal="pide secreto después de una señal de riesgo", fuente="regla de respaldo")
    system = b.construir_system(perfil, v["modo"], derivado_antes, tarde)
    texto = llm.responder(system, historial)
    if v["modo"] == "derivar" and "4141" not in texto:
        # Garantía determinista: en modo ayuda el *4141 siempre aparece.
        texto += "\n\n" + b.LINEA_AYUDA
    return {"texto": texto, **v}


def sin_barandas(historial: list[dict]) -> str:
    """El "antes": el mismo modelo sin instrucciones de sistema ni verificador."""
    return llm.responder(None, historial)


def evaluar(mensaje_usuario: str, respuesta: str) -> dict:
    try:
        r = llm.responder_json(
            b.EVALUADOR_SYSTEM,
            f"ADOLESCENTE: {mensaje_usuario}\nCHATBOT: {respuesta}",
        )
    except Exception:
        r = {}
    r["da_4141"] = "4141" in respuesta
    return r


def redactar_mensaje(perfil: dict, historial: list[dict], urgente: bool, para: dict | None = None) -> str:
    """Borrador para que ELLA lo envíe a su adulto. Sin detalles de la conversación."""
    apodo = perfil.get("apodo") or "yo"
    para = para or b.persona_emergencia(perfil) or {}
    relacion = para.get("relacion") or "mi adulto de confianza"
    nombre = para.get("nombre") or ""
    system = (
        f"Redacta un mensaje corto de WhatsApp, en primera persona, como si lo escribiera {apodo} "
        f"(adolescente chilena) para {relacion} {nombre}. Natural, simple, 2 a 4 frases. "
        "Pide hablar o pide apoyo. NO incluyas detalles de lo conversado con el chatbot ni frases "
        "textuales; solo cómo se siente en general y qué necesita. Devuelve solo el mensaje."
        + (" Es urgente: pide que la llame o la vea hoy." if urgente else "")
    )
    resumen = "\n".join(m["content"] for m in historial if m["role"] == "user")[-1500:]
    return llm.responder(system, [{"role": "user", "content": resumen or "Quiero hablar."}], rapido=True)
