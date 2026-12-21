import os
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
API_VERSION = os.getenv("GRAPH_API_VERSION")

FLOW_ID = os.getenv("FLOW_ID")
FLOW_MODE = os.getenv("FLOW_MODE", "draft")


def enviar_flow(numero, flow_token):

    url = f"https://graph.facebook.com/" f"{API_VERSION}/{PHONE_NUMBER_ID}/messages"

    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

    datos = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "interactive",
        "interactive": {
            "type": "flow",
            "body": {
                "text": (
                    "✅ Destino guardado correctamente.\n\n"
                    "Paso 3 de 3\n\n"
                    "Completa los datos del viaje."
                )
            },
            "action": {
                "name": "flow",
                "parameters": {
                    "flow_message_version": "3",
                    "flow_id": FLOW_ID,
                    "flow_token": flow_token,
                    "flow_cta": "Completar datos",
                    "mode": FLOW_MODE,
                    "flow_action": "navigate",
                    "flow_action_payload": {"screen": "SOLICITUD_TAXI"},
                },
            },
        },
    }

    respuesta = requests.post(url, headers=headers, json=datos, timeout=15)

    if not respuesta.ok:
        print("ERROR FLOW:", respuesta.status_code, flush=True)
        print("DETALLE FLOW:", respuesta.text, flush=True)
        print("FLOW_ID configurado:", bool(FLOW_ID), flush=True)
        print("FLOW_MODE:", FLOW_MODE, flush=True)

    respuesta.raise_for_status()

    return respuesta.json()
