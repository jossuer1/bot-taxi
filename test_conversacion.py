import unittest
from unittest.mock import patch

import bot
from sesiones import sesiones
from tarifa import cotizar


class Conversacion(unittest.TestCase):
    def setUp(self):
        sesiones.clear()
        bot.procesados.clear()
        for nombre in ("enviar_mensaje", "enviar_botones", "solicitar_ubicacion"):
            mock = patch.object(bot, nombre)
            setattr(self, nombre, mock.start())
            self.addCleanup(mock.stop)

    def enviar(self, valor, **extra):
        mensaje = {"from": "test", **extra}
        if isinstance(valor, dict):
            mensaje.update(type="location", location=valor)
        elif valor.startswith("#"):
            mensaje.update(type="interactive", interactive={
                "type": "button_reply", "button_reply": {"id": valor[1:]}})
        else:
            mensaje.update(type="text", text={"body": valor})
        return bot.procesar_mensaje(mensaje)

    def pulsar(self, indice):
        opciones = self.enviar_botones.call_args.args[2]
        return self.enviar("#" + opciones[indice]["reply"]["id"])

    def recorrido(self):
        self.enviar("hola")
        self.pulsar(0)
        self.enviar({"latitude": 0, "longitude": 0}, id="origen")
        self.enviar({"latitude": 0, "longitude": 0}, id="origen")
        self.assertIn("Paso 2", self.enviar({"latitude": 100, "longitude": 0}))
        self.enviar({"latitude": 0, "longitude": 0.1})
        self.enviar("María")
        self.assertIn("Paso 4", self.enviar("5"))
        self.enviar("2")
        self.pulsar(0)
        self.pulsar(1)
        return self.pulsar(1)

    def test_confirmar(self):
        resumen = self.recorrido()
        for dato in ("María", "Sin referencia", "Transferencia", "11.12 km", "USD 6.56"):
            self.assertIn(dato, resumen)
        botones = self.enviar_botones.call_args.args[2]
        self.assertEqual([b["reply"]["title"] for b in botones], ["Confirmar", "Cancelar"])
        self.pulsar(0)
        self.assertEqual(sesiones["test"]["estado"], "confirmada")

    def test_cancelar(self):
        self.recorrido()
        self.pulsar(1)
        self.assertNotIn("test", sesiones)
        self.enviar("taxi")
        self.enviar("cancelar")
        self.assertNotIn("test", sesiones)

    def test_fallo_y_reintento(self):
        self.enviar("taxi")
        self.solicitar_ubicacion.side_effect = RuntimeError
        with self.assertRaises(RuntimeError):
            self.enviar({"latitude": 1, "longitude": 2}, id="a")
        self.assertIsNone(sesiones["test"]["origen"])
        self.solicitar_ubicacion.side_effect = None
        self.assertIn("Paso 2", self.enviar({"latitude": 1, "longitude": 2}, id="a"))

    def test_minimo(self):
        punto = {"latitude": 0, "longitude": 0}
        self.assertEqual(cotizar(punto, punto), (0, 1.5))

    def test_modo_prueba(self):
        bot.procesar_mensaje({"from": "test", "type": "text", "text": {"body": "taxi"}},
                             modo_prueba=True)
        self.solicitar_ubicacion.assert_not_called()
        self.assertEqual(sesiones["test"]["estado"], "esperando_origen")
