from math import asin, cos, radians, sin, sqrt

# Valores de prueba en USD.
ARRANQUE = 1.00
POR_KM = 0.50
MINIMO = 1.50


def cotizar(origen, destino):
    lat1, lat2 = radians(origen["latitude"]), radians(destino["latitude"])
    delta_lon = radians(destino["longitude"] - origen["longitude"])
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    km = 2 * 6371.0088 * asin(sqrt(min(1, a)))
    return round(km, 2), round(max(MINIMO, ARRANQUE + POR_KM * km), 2)
