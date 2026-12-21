import os, requests

from dotenv import load_dotenv

load_dotenv()


TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
API_VERSION = os.getenv("GRAPH_API_VERSION")


def enviar_mensaje(numero, texto):

    url = f"https://graph.facebook.com/" f"{API_VERSION}/{PHONE_NUMBER_ID}/messages"

    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

    datos = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": texto},
    }

    respuesta = requests.post(url, headers=headers, json=datos, timeout=15)

    respuesta.raise_for_status()  # Detecta errores HTTP

    return respuesta.json()


def enviar_botones(numero, texto, botones):
    url = f"https://graph.facebook.com/" f"{API_VERSION}/{PHONE_NUMBER_ID}/messages"

    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

    datos = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": texto},
            "action": {"buttons": botones},
        },
    }

    respuesta = requests.post(url, headers=headers, json=datos, timeout=15)

    respuesta.raise_for_status()

    return respuesta.json()


def solicitar_ubicacion(numero, texto):

    url = f"https://graph.facebook.com/" f"{API_VERSION}/{PHONE_NUMBER_ID}/messages"

    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

    datos = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": numero,
        "type": "interactive",
        "interactive": {
            "type": "location_request_message",
            "body": {"type": "text", "text": texto},
            "action": {"name": "send_location"},
        },
    }
    respuesta = requests.post(url, headers=headers, json=datos, timeout=15)
    if not respuesta.ok:
        print("ERROR DE WHATSAPP:", respuesta.status_code, flush=True)
        print("DETALLE DEL ERROR:", respuesta.text, flush=True)
    respuesta.raise_for_status()
    return respuesta.json()
