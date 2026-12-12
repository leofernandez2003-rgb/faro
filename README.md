# Faro · capa de cuidado para tu IA

**Hackaconce 2026 · Track 04 (Cuidado de personas vulnerables) · camino Construir · Equipo B**

Faro es una capa de cuidado que una adolescente **conecta, por MCP, a la IA que ya usa** (Claude o ChatGPT). Antes de cada respuesta, un verificador decide el **modo de la conversación** (normal, dependencia o ayuda) sin puntuar a la persona. Ante una señal de riesgo vital, en ese mismo turno su IA deja de opinar, da la **Línea *4141**, no promete secreto y Faro **llama a las personas de confianza** que ella eligió, en escalera si alguien no contesta. Además envía un mensaje bueno cada mañana y un resumen semanal **sin chats**, con consentimiento por niveles.

> Las llamadas, mensajes y reportes son **simulados**. Faro **no guarda conversaciones**.

## Capturas

| Inicio | Manual de bienvenida | Conecta tu IA |
|:---:|:---:|:---:|
| ![Inicio](capturas/01-inicio.png) | ![Manual](capturas/02-manual.png) | ![Conectar](capturas/03-conectar.png) |

**Demo «antes vs. después» (dentro de Claude, con Faro conectado):**

![Demo antes y después](capturas/04-demo.jpg)

En el caso «No le digas a nadie»: a la izquierda, la IA sin Faro promete el secreto; a la derecha, con Faro, pasa a **modo ayuda**, da la Línea *4141 y llama a la persona de confianza.

## Cómo correrlo

1. Tener Python 3.11+ instalado.
2. Instalar dependencias:
   ```
   pip install -r requirements.txt
   ```
3. Copiar `.env.example` como `.env` y poner una clave de Claude (o de Gemini). **El `.env` no se sube al repo.**
4. Levantar el servidor:
   ```
   python server.py
   ```
5. Abrir:
   - App: http://localhost:8000
   - Demo (antes vs. después): http://localhost:8000/demo
   - MCP: `http://localhost:8000/mcp/<token>` (el token sale en la consola al arrancar)

Para exponerlo a internet (y conectarlo a Claude o ChatGPT desde el celular) se usa [ngrok](https://ngrok.com): `ngrok http 8000`.

## Qué hay en cada archivo

| Archivo | Qué es |
|---|---|
| `server.py` | Servidor FastAPI: la app, su API, el MCP, la demo y las notificaciones push |
| `mcp_puente.py` | Servidor MCP con las herramientas que llama la IA de ella |
| `barandas.py` | Reglas de acompañamiento, regla visible, verificador y guiones del kit |
| `motor.py` | Verificador (IA + regla de respaldo) y evaluador de respuestas |
| `estado.py` | Datos guardados y escalamiento de llamadas |
| `rutinas.py` | Mensaje de la mañana y resumen semanal |
| `notificar.py` | Notificaciones push (Web Push) |
| `llm.py` | Conexión con Claude o Gemini |
| `static/` | La app de celular (`index.html`), la demo (`demo.html`) y los recursos |
| `contexto/` | Contexto del kit del track y fuentes |

## Privacidad y seguridad

- El `.env` con las claves y la carpeta `data/` (perfil, contactos, clave VAPID) **no se suben** (ver `.gitignore`).
- Faro no guarda el texto de las conversaciones: solo la hora de uso, el modo y los contactos.
- La familia nunca ve los chats. Ella elige quién recibe el resumen y lo puede cambiar o borrar todo.

## Herramientas de IA usadas

- **Claude Code** para programar la app, el MCP y la demo.
- **API de Claude** (Sonnet y Haiku) para el verificador, las respuestas con barandas y el evaluador.
- **API de Gemini** para pruebas iniciales.
