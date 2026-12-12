"""Notificaciones push reales (Web Push): llegan al celular o al computador aunque la app esté cerrada.

- La app pide permiso y se suscribe (service worker static/sw.js).
- Cada evento de Faro (mensaje de la mañana, llamada, resumen...) se manda como notificación.
- Los textos de los avisos de ayuda son DISCRETOS: en la pantalla bloqueada no se ve el motivo,
  porque otras personas pueden ver su celular.
"""
import base64
import json
import threading
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from py_vapid import Vapid01
from pywebpush import WebPushException, webpush

DATA = Path(__file__).parent / "data"
CLAVE_PEM = DATA / "vapid.pem"
SUSCRIPCIONES = DATA / "push.json"
CLAIMS = {"sub": "mailto:demo@faro.app"}
_lock = threading.Lock()


def _vapid() -> Vapid01:
    DATA.mkdir(exist_ok=True)
    if not CLAVE_PEM.exists():
        v = Vapid01()
        v.generate_keys()
        v.save_key(str(CLAVE_PEM))
    return Vapid01.from_file(str(CLAVE_PEM))


def clave_publica() -> str:
    crudo = _vapid().public_key.public_bytes(serialization.Encoding.X962,
                                             serialization.PublicFormat.UncompressedPoint)
    return base64.urlsafe_b64encode(crudo).decode().rstrip("=")


def _leer() -> list[dict]:
    try:
        return json.loads(SUSCRIPCIONES.read_text(encoding="utf-8"))
    except Exception:
        return []


def _guardar(subs: list[dict]):
    DATA.mkdir(exist_ok=True)
    SUSCRIPCIONES.write_text(json.dumps(subs, indent=1), encoding="utf-8")


def suscribir(sub: dict):
    with _lock:
        subs = [s for s in _leer() if s.get("endpoint") != sub.get("endpoint")]
        subs.append(sub)
        _guardar(subs)


def hay_suscripciones() -> bool:
    return bool(_leer())


def _enviar_ya(datos: dict):
    _vapid()  # asegura que la clave exista
    vencidas = []
    for s in _leer():
        try:
            webpush(subscription_info=s, data=json.dumps(datos, ensure_ascii=False),
                    vapid_private_key=str(CLAVE_PEM), vapid_claims=dict(CLAIMS), ttl=600)
        except WebPushException as e:
            if e.response is not None and e.response.status_code in (404, 410):
                vencidas.append(s.get("endpoint"))
            else:
                print("push:", e)
        except Exception as e:
            print("push:", e)
    if vencidas:
        with _lock:
            _guardar([s for s in _leer() if s.get("endpoint") not in vencidas])


def enviar(titulo: str, cuerpo: str, tag: str = "faro", urgente: bool = False, retraso: float = 0):
    """No bloquea: se manda en otro hilo (opcionalmente después de `retraso` segundos)."""
    datos = {"titulo": titulo, "cuerpo": cuerpo[:180], "tag": tag, "urgente": urgente, "url": "/"}
    t = threading.Timer(retraso, _enviar_ya, args=(datos,))
    t.daemon = True
    t.start()


def por_evento(e: dict):
    """Traduce un evento de Faro a una notificación. Los de ayuda no muestran el motivo."""
    tipo, titulo, det = e.get("tipo"), e.get("titulo", ""), e.get("detalle", "")
    if tipo == "manana":
        enviar("☀️ Faro", det, tag="manana")
    elif tipo == "llamada":
        if titulo.startswith("Llamando a"):
            enviar("📞 Faro", f"{titulo}. Si no contesta, llamamos a la siguiente persona.", tag="ayuda", urgente=True)
        else:
            enviar("📞 Faro", f"{titulo}. {det}", tag="ayuda", urgente=True)
    elif tipo == "alerta":
        if titulo == "Modo ayuda activado":
            enviar("Faro", "Estamos avisando a tus personas. Si lo necesitas: Línea *4141, gratis 24 h.",
                   tag="ayuda", urgente=True)
        else:
            enviar("Faro", f"{titulo}. {det}", tag="ayuda", urgente=True)
    elif tipo == "borrador":
        enviar("✉️ Faro", f"Tu IA te dejó un borrador ({titulo.lower()}). Tú decides si se envía.", tag="borrador")
    elif tipo == "reporte":
        enviar("📊 Faro", titulo, tag="reporte")
