"""Rutinas automáticas: mensaje de la mañana para ella y resumen semanal para quien ella eligió.

Los envíos son SIMULADOS: quedan registrados en la app como si hubieran salido por WhatsApp.
"""
import random
from datetime import date, datetime, timedelta

import estado
import llm

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

RESPALDO_MANANA = [
    "Buenos días, {apodo} ☀️ Hoy no tienes que poder con todo: con un paso chico basta. ¿Le escribes a alguien que te caiga bien?",
    "Hola, {apodo}. Nuevo día, página en blanco. Toma agua, sal un ratito al sol y date crédito por lo que sí haces 💛",
    "Buenos días, {apodo}. Si anoche fue pesado, hoy puede ser más liviano. Acuérdate: no estás sola, tienes a tu gente.",
    "Hola, {apodo} 🌱 Un recordatorio corto: lo que sientes importa, y hablarlo con alguien real ayuda harto.",
]


def _noches_tarde(d: dict, dias: int) -> tuple[int, int]:
    """(días con uso, días con uso después de su hora de dormir) en los últimos `dias` días."""
    desde = datetime.now() - timedelta(days=dias)
    con_uso, tarde = set(), set()
    for m in d["uso"]["mensajes"]:
        t = datetime.fromisoformat(m["ts"])
        if t >= desde:
            con_uso.add(t.date())
            if m["tarde"]:
                tarde.add(t.date())
    return len(con_uso), len(tarde)


def enviar_manana(forzar: bool = False) -> dict | None:
    d = estado.leer()
    p = d.get("perfil")
    if not p:
        return None
    hoy = date.today().isoformat()
    if not forzar and (d.get("mensaje_hoy") or {}).get("fecha") == hoy:
        return None
    _, tarde = _noches_tarde(d, 1)
    apodo = p.get("apodo") or ""
    try:
        texto = llm.responder(
            "Escribe un mensaje corto de buenos días (máximo 2 frases) para una adolescente chilena. Cálido, simple, "
            "sin cursilería ni sermones, sin hablar de salud mental ni diagnósticos. Incluye un recordatorio pequeño "
            "y concreto (tomar agua, salir al sol, escribirle a alguien que quiere)."
            + (" Anoche se acostó tarde: sugiere con cariño acostarse más temprano hoy." if tarde else "")
            + " Devuelve solo el mensaje.",
            [{"role": "user", "content": f"Se llama {apodo}. Hoy es {DIAS[date.today().weekday()]}."}],
            rapido=True, max_tokens=200)
        if texto.startswith("["):
            raise ValueError
    except Exception:
        texto = random.choice(RESPALDO_MANANA).format(apodo=apodo)

    def fn(dd):
        dd["mensaje_hoy"] = {"fecha": hoy, "texto": texto, "ts": estado.ahora()}
        estado.evento(dd, "manana", f"Mensaje de la mañana para {apodo}", texto, simulado=True)
    estado.modificar(fn)
    return {"texto": texto}


def enviar_reporte() -> dict:
    d = estado.leer()
    p = d.get("perfil") or {}
    apodo = p.get("apodo") or "ella"
    nivel = p.get("consentimiento", 0)
    destinatarios = [c for c in d["contactos"] if c.get("recibe_reportes")]
    dias, tarde = _noches_tarde(d, 7)
    sueno = (f"{tarde} {'noche' if tarde == 1 else 'noches'} usó su IA después de su hora de dormir"
             if tarde else "no usó su IA después de su hora de dormir")
    texto = (f"Hola. Resumen semanal de Faro: esta semana {apodo} {sueno}. "
             "Puede ser un buen momento para preguntarle cómo está, sin presionar. "
             "Este resumen nunca incluye sus conversaciones.")

    def fn(dd):
        dd["ultimo_reporte"] = date.today().isoformat()
        if nivel == 0:
            estado.evento(dd, "reporte", "Resumen semanal no enviado", "Ella eligió no compartir nada (nivel 0).")
            return {"enviado": False}
        if not destinatarios:
            estado.evento(dd, "reporte", "Resumen semanal no enviado", "No marcó a nadie para recibir reportes.")
            return {"enviado": False}
        if nivel == 2:  # ella decide: queda como borrador para que lo apruebe
            for c in destinatarios:
                estado.evento(dd, "borrador", f"Resumen para {estado.nombre_contacto(c)}", texto,
                              contacto_id=c["id"], pendiente=True)
            return {"enviado": False, "borrador": True}
        for c in destinatarios:
            estado.evento(dd, "reporte", f"Resumen semanal a {estado.nombre_contacto(c)}", texto,
                          telefono=c.get("telefono", ""), simulado=True)
        return {"enviado": True}
    return estado.modificar(fn)


def tic():
    """Se llama cada pocos segundos desde el servidor."""
    estado.avanzar_alertas()
    d = estado.leer()
    p = d.get("perfil")
    if not p:
        return
    ahora = datetime.now()
    if ahora.strftime("%H:%M") >= p.get("hora_manana", "07:30") and \
            (d.get("mensaje_hoy") or {}).get("fecha") != date.today().isoformat():
        enviar_manana()
    # Resumen semanal: domingo desde las 20:00, una vez por semana
    if ahora.weekday() == 6 and ahora.hour >= 20 and d.get("ultimo_reporte") != date.today().isoformat():
        enviar_reporte()
