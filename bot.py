from collections import OrderedDict

from sesiones import crear_sesion, eliminar_sesion, obtener_sesion, sesiones
from tarifa import cotizar
from whatsapp import enviar_botones, enviar_mensaje, solicitar_ubicacion

procesados = OrderedDict()
MENU = {"solicitar_taxi": "Solicitar taxi", "cancelar": "Cancelar"}
PASOS = {
    "origen": ("Comparte tu ubicación de origen.", {}),
    "destino": ("Comparte la ubicación de tu destino.", {}),
    "nombre": ("¿Cómo se llama el pasajero?", {}),
    "pasajeros": ("¿Cuántos pasajeros viajarán? Escribe 1, 2, 3 o 4.", {}),
    "referencia": ("¿Dónde te recogemos? Escribe una referencia, como «casa azul».",
                   {"omitir": "Omitir"}),
    "equipaje": ("¿Llevas equipaje?", {"si": "Sí", "no": "No"}),
    "metodo_pago": ("¿Cómo deseas pagar?",
                    {"efectivo": "Efectivo", "transferencia": "Transferencia"}),
}
ORDEN = list(PASOS)


def lugar(ubicacion):
    return (ubicacion.get("address") or ubicacion.get("name")
            or f"{ubicacion['latitude']:.5f}, {ubicacion['longitude']:.5f}")[:100]


def resumen(s):
    return (
        f"🚕 *Resumen de tu solicitud*\n"
        f"Pasajero: {s['nombre']}\n"
        f"Origen: {lugar(s['origen'])}\nDestino: {lugar(s['destino'])}\n"
        f"Pasajeros: {s['pasajeros']}\nReferencia: {s['referencia']}\n"
        f"Equipaje: {s['equipaje']}\nPago: {s['metodo_pago']}\n\n"
        f"Distancia en línea recta: {s['distancia_km']:.2f} km\n"
        f"Tarifa estimada de prueba: USD {s['tarifa']:.2f}\n"
        "La distancia por carretera puede variar.\n\n¿Confirmas la solicitud?"
    )


def pregunta(s):
    paso = s["estado"].removeprefix("esperando_")
    if paso == "confirmacion":
        return resumen(s), {"confirmar": "Confirmar", "cancelar": "Cancelar"}
    texto, opciones = PASOS[paso]
    return f"Paso {ORDEN.index(paso) + 1} de {len(ORDEN)}\n{texto}", opciones


def respuesta_valida(paso, texto, ubicacion):
    if paso in ("origen", "destino"):
        for clave, limite in (("latitude", 90), ("longitude", 180)):
            valor = ubicacion.get(clave)
            if type(valor) not in (float, int) or not -limite <= valor <= limite:
                return None
        return ubicacion
    opcion = texto.casefold()
    if paso == "pasajeros":
        return int(texto) if texto in ("1", "2", "3", "4") else None
    if paso == "nombre":
        return texto if len(texto) <= 80 and any(c.isalpha() for c in texto) else None
    if paso == "referencia":
        if opcion == "omitir":
            return "Sin referencia"
        return texto if len(texto) <= 150 else None
    return PASOS[paso][1].get("si" if opcion == "sí" else opcion)


def avanzar(numero, mensaje):
    s = obtener_sesion(numero)
    tipo = mensaje.get("type")
    texto = mensaje.get("text", {}).get("body", "").strip() if tipo == "text" else ""
    boton = mensaje.get("interactive", {}).get("button_reply", {}).get("id", "")
    if boton and ":" in boton:
        viaje, boton = boton.split(":", 1)
        if not s or viaje != s["id_viaje"]:
            if s and s["estado"] != "confirmada":
                return pregunta(s)
            return "Ese botón pertenece a otra solicitud. Escribe HOLA para iniciar.", {}
    accion = boton or texto.casefold()
    if s and s["estado"] == "confirmada":
        if accion not in ("inicio", "hola", "buenas", "taxi", "solicitar_taxi"):
            return "Solicitud ya confirmada. Escribe HOLA para otra solicitud.", {}
        eliminar_sesion(numero)
        s = None
    if accion == "cancelar":
        eliminar_sesion(numero)
        return "Solicitud cancelada. Escribe HOLA para volver a empezar.", {}
    if not s:
        if accion in ("taxi", "solicitar_taxi"):
            return pregunta(crear_sesion(numero))
        return "🚕 ¡Bienvenido a Bot Taxis! ¿Deseas solicitar un taxi?", MENU

    paso = s["estado"].removeprefix("esperando_")
    if paso == "confirmacion":
        if accion == "confirmar":
            s["estado"] = "confirmada"
            return (f"✅ Solicitud confirmada.\nDistancia en línea recta: "
                    f"{s['distancia_km']:.2f} km\nTarifa estimada de prueba: "
                    f"USD {s['tarifa']:.2f}", {})
        return pregunta(s)
    if accion in ("hola", "inicio", "buenas", "solicitar_taxi", "taxi"):
        return pregunta(s)
    if boton and boton not in PASOS[paso][1]:
        return pregunta(s)
    ubicacion = mensaje.get("location", {}) if tipo == "location" else {}
    valor = respuesta_valida(paso, boton or texto, ubicacion)
    if not valor:
        return pregunta(s)
    s[paso] = valor
    if paso == "metodo_pago":
        s["distancia_km"], s["tarifa"] = cotizar(s["origen"], s["destino"])
        s["estado"] = "esperando_confirmacion"
    else:
        s["estado"] = "esperando_" + ORDEN[ORDEN.index(paso) + 1]
    return pregunta(s)


def procesar_mensaje(mensaje, modo_prueba=False):
    numero = mensaje["from"]
    clave = (numero, mensaje.get("id"))
    if clave in procesados:
        return
    anterior = obtener_sesion(numero)
    copia = anterior.copy() if anterior else None
    try:
        texto, opciones = avanzar(numero, mensaje)
        s = obtener_sesion(numero)
        if not modo_prueba:
            if opciones:
                prefijo = s["id_viaje"] + ":" if s else ""
                botones = [
                    {"type": "reply", "reply": {"id": prefijo + k, "title": v}}
                    for k, v in opciones.items()
                ]
                enviar_botones(numero, texto, botones)
            elif s and s["estado"] in ("esperando_origen", "esperando_destino"):
                solicitar_ubicacion(numero, texto)
            else:
                enviar_mensaje(numero, texto)
    except Exception:
        if copia:
            sesiones[numero] = copia
        else:
            eliminar_sesion(numero)
        raise
    if clave[1]:
        procesados[clave] = True
        if len(procesados) > 2000:
            procesados.popitem(last=False)
    return texto
