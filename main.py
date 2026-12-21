import os

from bot import procesar_mensaje
from seguridad import validar_firma
from fastapi import HTTPException

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Bot Taxis")

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

MODO_PRUEBA = os.getenv("MODO_PRUEBA", "false").lower() == "true"


@app.get("/")
def inicio():
    return {"mensaje": "Bot de taxis funcionando", "estado": "activo"}


# Verificar conexion con meta
@app.get("/webhook")
def verificar_webhook(request: Request):

    mode = request.query_params.get("hub.mode")  # indica el tipo de verificacion
    token = request.query_params.get("hub.verify_token")  # token de meta
    challenge = request.query_params.get("hub.challenge")  # codigo de verificacion

    if (
        mode == "subscribe"
        and VERIFY_TOKEN
        and token == VERIFY_TOKEN
        and challenge is not None
    ):
        return PlainTextResponse(content=challenge)

    return PlainTextResponse(content="Token incorrecto", status_code=403)


# recibir eventos desde whatsapp
@app.post("/webhook")
async def recibir_mensaje(request: Request):

    cuerpo = await request.body()
    firma = request.headers.get("X-Hub-Signature-256")

    if not MODO_PRUEBA:
        if not validar_firma(cuerpo, firma):
            raise HTTPException(status_code=403, detail="Firma no valida")

    datos = await request.json()

    for entrada in datos.get("entry", []):
        for cambio in entrada.get("changes", []):
            for mensaje in cambio.get("value", {}).get("messages", []):
                if mensaje.get("from"):
                    procesar_mensaje(mensaje, modo_prueba=MODO_PRUEBA)

    return {"status": "ok"}
