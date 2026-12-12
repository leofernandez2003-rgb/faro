"""Estado de Faro en un archivo JSON local (data/puente.json).

Guarda SOLO: el setup, los contactos, los avisos y marcas de uso (fecha y hora, sin texto).
Nunca guarda conversaciones.
"""
import json
import os
import secrets
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path

ARCHIVO = Path(__file__).parent / "data" / "puente.json"
_lock = threading.RLock()

ESPERA_RESPUESTA_SEG = int(os.getenv("ESPERA_RESPUESTA_SEG", "30"))  # demo: 30 s; en la vida real, minutos

VACIO = {
    "perfil": None,
    "contactos": [],
    "eventos": [],
    "alerta": None,
    "uso": {"mensajes": [], "ayuda": 0},
    "mensaje_hoy": None,
    "ultimo_contacto_ia": None,
    "token": None,
}


def _cargar() -> dict:
    if ARCHIVO.exists():
        try:
            datos = json.loads(ARCHIVO.read_text(encoding="utf-8"))
            return {**json.loads(json.dumps(VACIO)), **datos}
        except Exception:
            pass
    return json.loads(json.dumps(VACIO))


def _guardar(d: dict):
    ARCHIVO.parent.mkdir(exist_ok=True)
    tmp = ARCHIVO.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(ARCHIVO)


def leer() -> dict:
    with _lock:
        return _cargar()


def modificar(fn):
    """Aplica fn(datos) y guarda. Devuelve lo que devuelva fn."""
    with _lock:
        d = _cargar()
        r = fn(d)
        _guardar(d)
        return r


def token() -> str:
    t = os.getenv("PUENTE_TOKEN", "").strip()
    if t:
        return t

    def fn(d):
        if not d.get("token"):
            d["token"] = secrets.token_urlsafe(12)
        return d["token"]

    return modificar(fn)


def ahora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def nombre_contacto(c: dict | None) -> str:
    if not c:
        return "su persona de confianza"
    return " ".join(x for x in (c.get("relacion"), c.get("nombre")) if x) or "su persona de confianza"


def evento(d: dict, tipo: str, titulo: str, detalle: str = "", **extra) -> dict:
    e = {"id": uuid.uuid4().hex[:8], "ts": ahora(), "tipo": tipo, "titulo": titulo, "detalle": detalle, **extra}
    d["eventos"].insert(0, e)
    del d["eventos"][200:]
    try:  # notificación push real (no bloquea; los avisos de ayuda no muestran el motivo)
        import notificar
        notificar.por_evento(e)
    except Exception as err:
        print("push:", err)
    return e


# ---------------------------------------------------------------------------
# Escalamiento de avisos: contacto 1 -> si no responde -> contacto 2 -> ...
# ---------------------------------------------------------------------------

def _guion_llamada(d: dict) -> str:
    apodo = (d.get("perfil") or {}).get("apodo") or "Ella"
    return (f"Hola, te llamamos de Faro. {apodo} te eligió como su persona de confianza y hoy necesita apoyo. "
            "Por favor llámala o búscala ahora, con calma. No compartimos sus conversaciones. "
            "Si hay peligro inmediato: SAMU 131. Línea *4141, gratis 24 h.")


def _llamar(d: dict, i: int):
    a = d["alerta"]
    c = d["contactos"][i]
    a["indice"] = i
    a["intentos"].append({"contacto_id": c["id"], "nombre": nombre_contacto(c), "telefono": c.get("telefono", ""),
                          "inicio": time.time(), "estado": "llamando"})
    evento(d, "llamada", f"Llamando a {nombre_contacto(c)}", _guion_llamada(d),
           telefono=c.get("telefono", ""), simulado=True)


def iniciar_alerta(motivo: str, origen: str) -> dict:
    """Comienza el escalamiento si no hay una alerta activa. Devuelve la alerta."""
    def fn(d):
        if d["alerta"] and d["alerta"]["estado"] == "activa":
            return d["alerta"]
        d["uso"]["ayuda"] += 1
        d["alerta"] = {"id": uuid.uuid4().hex[:8], "inicio": ahora(), "motivo": motivo, "origen": origen,
                       "estado": "activa", "intentos": [], "indice": -1}
        evento(d, "alerta", "Modo ayuda activado", f"{motivo} · origen: {origen}")
        if d["contactos"]:
            _llamar(d, 0)
        else:
            d["alerta"]["estado"] = "sin_contactos"
            evento(d, "alerta", "No hay contactos guardados", "Se le recomendó llamar al *4141.")
        return d["alerta"]
    return modificar(fn)


def avanzar_alertas():
    """Llamado periódicamente: si el contacto actual no respondió a tiempo, pasa al siguiente."""
    def fn(d):
        a = d.get("alerta")
        if not a or a["estado"] != "activa" or not a["intentos"]:
            return
        actual = a["intentos"][-1]
        if actual["estado"] != "llamando" or time.time() - actual["inicio"] < ESPERA_RESPUESTA_SEG:
            return
        actual["estado"] = "sin_respuesta"
        evento(d, "llamada", f"{actual['nombre']} no respondió", "Pasamos al siguiente contacto.")
        siguiente = a["indice"] + 1
        if siguiente < len(d["contactos"]):
            _llamar(d, siguiente)
        else:
            a["estado"] = "nadie_respondio"
            evento(d, "alerta", "Ningún contacto respondió",
                   "Se le muestra el *4141 y el 131 para que llame ella.")
    modificar(fn)


def contacto_respondio(alerta_id: str):
    def fn(d):
        a = d.get("alerta")
        if not a or a["id"] != alerta_id or not a["intentos"]:
            return
        actual = a["intentos"][-1]
        actual["estado"] = "respondio"
        a["estado"] = "atendida"
        evento(d, "alerta", f"{actual['nombre']} respondió", "Ya va en camino o la está llamando.")
    modificar(fn)


def cerrar_alerta():
    def fn(d):
        if d.get("alerta"):
            d["alerta"]["estado"] = "cerrada"
    modificar(fn)


# ---------------------------------------------------------------------------
# Uso (solo marcas de tiempo, sin texto) para el resumen semanal
# ---------------------------------------------------------------------------

def registrar_uso(tarde: bool, modo: str | None = None, senal: str = ""):
    def fn(d):
        d["ultimo_contacto_ia"] = ahora()
        if modo:
            d["ultimo_modo"] = {"modo": modo, "senal": senal, "ts": ahora()}
        d["uso"]["mensajes"].append({"ts": ahora(), "tarde": tarde})
        del d["uso"]["mensajes"][:-2000]
    modificar(fn)


def marcar_conexion():
    """La IA de ella llamó a alguna herramienta de Faro (para el check de 'conectada')."""
    modificar(lambda d: d.__setitem__("ultimo_contacto_ia", ahora()))
