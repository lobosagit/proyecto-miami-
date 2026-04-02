from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel
import requests

app = FastAPI()

# Clase para recibir el mensaje del usuario
class UserMessage(BaseModel):
    user_id: str
    message: str

# Simulación de una "Acción" tipo Zapier
def crear_recordatorio(detalle):
    # Aquí conectarías con tu n8n o Google Calendar
    print(f"Acción ejecutada: Recordatorio -> {detalle}")
    return "Recordatorio guardado con éxito."

@app.post("/copilot")
async def chat_copilot(data: UserMessage):
    user_input = data.message.lower()

    # Lógica de "Copiloto": ¿Es una pregunta o una acción?
    if "agendar" in user_input or "recordar" in user_input:
        resumen_accion = crear_recordatorio(user_input)
        response = f"¡Hola! Soy tu copiloto. He procesado tu solicitud: {resumen_accion}"
    else:
        # Aquí conectas con tu modelo local (Ollama)
        # response = llamar_ollama_local(user_input)
        response = "Recibido. Estoy analizando cómo ayudarte con esa información."

    return {"status": "ok", "reply": response}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
