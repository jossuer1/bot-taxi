import uuid

sesiones = {}


def crear_sesion(numero):

    sesiones[numero] = {
        "id_viaje": str(uuid.uuid4()),
        "numero": numero,
        "estado": "esperando_origen",
        "origen": None,
        "destino": None,
        "nombre": None,
        "pasajeros": None,
        "referencia": None,
        "equipaje": None,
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
