import os

from flows import enviar_flow

from whatsapp import enviar_mensaje, solicitar_ubicacion
from bot import generar_respuesta, enviar_menu

from seguridad import validar_firma
from fastapi import HTTPException

from sesiones import (
    crear_sesion,
    obtener_sesion,
    actualizar_estado,
    guardar_dato,
    eliminar_sesion,
)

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
    print("JSON recibido:", datos, flush=True)

    for entrada in datos.get("entry", []):
        for cambio in entrada.get("changes", []):

            valor = cambio.get("value", {})
            mensajes = valor.get("messages", [])

            for mensaje in mensajes:
                numero = mensaje.get("from")
                tipo = mensaje.get("type")
                if tipo == "text":

                    texto = mensaje.get("text", {}).get("body", "")
                    texto = texto.lower().strip()

                    print(f"Mensaje: {texto}", flush=True)

                    if texto in ["hola", "buenas", "inicio"]:

                        if not MODO_PRUEBA:
                            enviar_menu(numero)

                    else:

                        respuesta = generar_respuesta(texto)

                        if not MODO_PRUEBA:
                            enviar_mensaje(numero, respuesta)

                elif tipo == "interactive":

                    interactivo = mensaje.get("interactive", {})

                    if interactivo.get("type") == "button_reply":

                        boton = interactivo.get("button_reply", {})
                        boton_id = boton.get("id")

                        print(f"Boton seleccionado: {boton_id}", flush=True)

                        if boton_id == "solicitar_taxi":

                            crear_sesion(numero)

                            respuesta = (
                                "¡Perfecto! 🚕\n\n"
                                "Paso 1 de 3\n"
                                "Comparte tu ubicación de origen."
                                "debemos recogerte"
                            )

                            if not MODO_PRUEBA:
                                solicitar_ubicacion(numero, respuesta)

                        elif boton_id == "cancelar":

                            eliminar_sesion(numero)

                            respuesta = "Solicitud cancelada."
                            if not MODO_PRUEBA:
                                enviar_mensaje(numero, "Solicitud cancelada.")

                        else:
                            if not MODO_PRUEBA:
                                enviar_mensaje(numero, "Opción no reconocida.")

                elif tipo == "location":

                    ubicacion = mensaje.get("location", {})

                    latitude = ubicacion.get("latitude")
                    longitude = ubicacion.get("longitude")

                    sesion = obtener_sesion(numero)

                    if latitude is None or longitude is None:

                        respuesta = "No se pudo obtener tu ubicación."

                    elif sesion is None:

                        respuesta = (
                            "Primero debes solicitar un taxi. "
                            "Escribe HOLA para iniciar."
                        )

                    elif sesion["estado"] == "esperando_origen":

                        guardar_dato(numero, "origen", ubicacion)

                        actualizar_estado(numero, "esperando_destino")

                        respuesta = (
                            "✅ Origen guardado correctamente.\n\n"
                            "Paso 2 de 3\n"
                            "Ahora comparte la ubicación de tu destino."
                        )
                        if not MODO_PRUEBA:
                            solicitar_ubicacion(numero, respuesta)
                        continue

                    elif sesion["estado"] == "esperando_destino":

                        guardar_dato(numero, "destino", ubicacion)

                        if not MODO_PRUEBA:
                            enviar_flow(numero, sesion["id_viaje"])

                        actualizar_estado(numero, "esperando_formulario")
                        if not MODO_PRUEBA:
                            continue

                        respuesta = (
                            "✅ Destino guardado correctamente.\n\n"
                            "Paso 3 de 3\n"
                            "Ahora completaremos los datos del viaje."
                        )

                    else:

                        respuesta = "Ya tenemos las ubicaciones de tu viaje."

                    if not MODO_PRUEBA:
                        enviar_mensaje(numero, respuesta)

    return {"status": "ok"}
