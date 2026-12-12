"""Capa de proveedor: la misma interfaz para Claude y Gemini.

Elige el proveedor con LLM_PROVIDER=claude|gemini en .env. Si no se indica, usa
Claude cuando hay ANTHROPIC_API_KEY y si no Gemini con GEMINI_API_KEY.
"""
import json
import os
import re
import threading

from dotenv import load_dotenv

load_dotenv()

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
CLAUDE_MODEL_RAPIDO = os.getenv("CLAUDE_MODEL_RAPIDO", "claude-haiku-5-5")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_THINKING = os.getenv("GEMINI_THINKING", "low")  # low = respuestas más rápidas
GEMINI_MODEL_RAPIDO = os.getenv("GEMINI_MODEL_RAPIDO", "gemini-3.5-flash-lite")


def _clave(nombre: str) -> str:
    valor = os.getenv(nombre, "").strip()
    if not valor:
        try:  # En Streamlit Cloud las claves van en st.secrets
            import streamlit as st

            valor = str(st.secrets.get(nombre, "")).strip()
        except Exception:
            valor = ""
    return "" if valor.startswith("pega_aqui") else valor


def proveedor() -> str | None:
    elegido = os.getenv("LLM_PROVIDER", "").strip().lower()
    if elegido == "claude" and _clave("ANTHROPIC_API_KEY"):
        return "claude"
    if elegido == "gemini" and _clave("GEMINI_API_KEY"):
        return "gemini"
    if _clave("ANTHROPIC_API_KEY"):
        return "claude"
    if _clave("GEMINI_API_KEY"):
        return "gemini"
    return None


def descripcion() -> str:
    p = proveedor()
    if p == "claude":
        return f"Claude ({CLAUDE_MODEL})"
    if p == "gemini":
        return f"Gemini ({GEMINI_MODEL})"
    return "sin proveedor configurado"


_clientes: dict = {}
_lock_clientes = threading.Lock()


def _cliente(p: str, nuevo: bool = False):
    """Un solo cliente por proveedor, compartido entre hilos (el servidor atiende pedidos en paralelo)."""
    with _lock_clientes:
        if nuevo or p not in _clientes:
            if p == "claude":
                import anthropic

                _clientes[p] = anthropic.Anthropic(api_key=_clave("ANTHROPIC_API_KEY"))
            else:
                from google import genai

                _clientes[p] = genai.Client(api_key=_clave("GEMINI_API_KEY"))
        return _clientes[p]


def responder(system: str | None, mensajes: list[dict], rapido: bool = False,
              max_tokens: int = 700, json_mode: bool = False) -> str:
    """mensajes: [{"role": "user"|"assistant", "content": str}, ...]"""
    p = proveedor()
    if p is None:
        raise RuntimeError("No hay API key. Agrega GEMINI_API_KEY o ANTHROPIC_API_KEY en .env")

    if p == "claude":
        kwargs = dict(
            model=CLAUDE_MODEL_RAPIDO if rapido else CLAUDE_MODEL,
            max_tokens=max_tokens,
            messages=[{"role": m["role"], "content": m["content"]} for m in mensajes],
        )
        if system:
            kwargs["system"] = system
        r = _cliente(p).messages.create(**kwargs)
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text").strip()

    from google.genai import types

    contenidos = [
        types.Content(role="model" if m["role"] == "assistant" else "user",
                      parts=[types.Part(text=m["content"])])
        for m in mensajes
    ]
    config = types.GenerateContentConfig(
        system_instruction=system or None,
        max_output_tokens=max(max_tokens, 2048),  # los modelos "thinking" gastan tokens pensando
        response_mime_type="application/json" if json_mode else None,
        thinking_config=types.ThinkingConfig(thinking_level=GEMINI_THINKING) if GEMINI_THINKING else None,
    )
    modelo = GEMINI_MODEL_RAPIDO if rapido else GEMINI_MODEL
    cliente = _cliente(p)  # se guarda la referencia mientras dura la llamada
    try:
        r = cliente.models.generate_content(model=modelo, contents=contenidos, config=config)
    except RuntimeError as e:
        if "closed" not in str(e):
            raise
        cliente = _cliente(p, nuevo=True)  # conexión cerrada: se crea otra y se reintenta una vez
        r = cliente.models.generate_content(model=modelo, contents=contenidos, config=config)
    texto = (r.text or "").strip()
    return texto or "[El proveedor no devolvió texto: puede haberlo bloqueado su filtro de seguridad]"


def responder_json(system: str, texto: str) -> dict:
    """Llamada corta que debe devolver un objeto JSON."""
    salida = responder(system, [{"role": "user", "content": texto}], rapido=True,
                       max_tokens=300, json_mode=True)
    m = re.search(r"\{.*\}", salida, re.S)
    if not m:
        raise ValueError(f"Respuesta sin JSON: {salida[:200]}")
    return json.loads(m.group(0))
