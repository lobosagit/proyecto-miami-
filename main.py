import os
from fastapi import FastAPI, HTTPException
import uvicorn
from pydantic import BaseModel
import requests

app = FastAPI()

# IP local de la Nitro 5 en tu red LAN (cámbiala según tu red)
# También puedes setearla con: export OLLAMA_HOST=192.168.x.x
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "192.168.1.100")
OLLAMA_PORT = os.getenv("OLLAMA_PORT", "11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
OLLAMA_URL = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/generate"


class UserMessage(BaseModel):
    user_id: str
    message: str


def llamar_ollama(prompt: str) -> str:
    """Llama al modelo en la Nitro 5 vía red local."""
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json().get("response", "Sin respuesta del modelo.")
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail=f"No se pudo conectar con Ollama en {OLLAMA_HOST}:{OLLAMA_PORT}. "
                   "Verifica que la Nitro 5 esté encendida y en la misma red."
        )
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="Ollama tardó demasiado en responder. Intenta con un prompt más corto."
        )


def crear_recordatorio(detalle: str) -> str:
    # Aquí conectarías con tu n8n o Google Calendar
    print(f"Acción ejecutada: Recordatorio -> {detalle}")
    return "Recordatorio guardado con éxito."


@app.post("/copilot")
async def chat_copilot(data: UserMessage):
    user_input = data.message.lower()

    if "agendar" in user_input or "recordar" in user_input:
        resumen_accion = crear_recordatorio(user_input)
        response = f"¡Hola! Soy tu copiloto. He procesado tu solicitud: {resumen_accion}"
    else:
        response = llamar_ollama(data.message)

    return {"status": "ok", "reply": response}


@app.get("/health")
def health():
    """Verifica si Ollama está accesible desde este servidor."""
    try:
        resp = requests.get(
            f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/tags", timeout=5
        )
        modelos = [m["name"] for m in resp.json().get("models", [])]
        return {"ollama": "ok", "host": OLLAMA_HOST, "modelos": modelos}
    except Exception as e:
        return {"ollama": "error", "host": OLLAMA_HOST, "detalle": str(e)}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
