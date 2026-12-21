sesiones = {}


def crear_sesion(numero):

    sesiones[numero] = {
        "estado": "esperando_origen",
        "origen": None,
        "destino": None,
        "nombre": None,
        "pasajeros": None,
        "referencia": None,
        "metodo_pago": None,
    }

    return sesiones[numero]


def obtener_sesion(numero):

    return sesiones.get(numero)


def actualizar_estado(numero, estado):

    if numero in sesiones:
        sesiones[numero]["estado"] = estado


def guardar_dato(numero, campo, valor):

    if numero in sesiones:
        sesiones[numero][campo] = valor


def eliminar_sesion(numero):

    sesiones.pop(numero, None)
