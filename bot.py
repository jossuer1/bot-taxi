from whatsapp import enviar_botones


def generar_respuesta(texto):
    texto = texto.lower().strip()

    if texto in ["hola", "buenas", "inicio"]:
        return "¡Bienvenido a boy TAXIS¡ \n\n" "Escribe TAXI para solicitar un Viaje."

    elif "taxi" in texto:
        return (
            "Perfecto vamos a solicitar un taxi. \n\n"
            "Por favor, comparte tu ubicacion actual."
        )

    else:
        return "Escribe HOLA para iniciar una conversacion."


def enviar_menu(numero):
    texto = (
        "¡Bienvenido a Bot Taxis! 🚕\n\n"
        "Estamos listos para llevarte a tu destino.\n\n"
        "¿Qué deseas hacer?"
    )

    botones = [
        {
            "type": "reply",
            "reply": {"id": "solicitar_taxi", "title": " Solicitar taxi"},
        },
        {"type": "reply", "reply": {"id": "cancelar", "title": "Cancelar"}},
    ]

    return enviar_botones(numero, texto, botones)
