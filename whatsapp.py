import os, requests

from dotenv import load_dotenv

load_dotenv()


TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
API_VERSION = os.getenv("GRAPH_API_VERSION")


def enviar_mensaje(numero, texto):

    url = {f"https://graph.facebook.com/" f"{API_VERSION}/{PHONE_NUMBER_ID}/messages"}

    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

    datos = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "texto": {"body": texto},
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
