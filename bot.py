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
