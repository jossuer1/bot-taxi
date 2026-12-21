import os, hmac, hashlib

from dotenv import load_dotenv

load_dotenv()


APP_SECRET = os.getenv("APP_SECRET")  # Utilizamos la app secret de META


def validar_firma(cuerpo, firma):
    if not APP_SECRET or not firma:
        return False
    # Meta envía una firma en la cabecera HTTP X-Hub-Signature-256
    firma_esperada = (
        "sha256=" + hmac.new(APP_SECRET.encode(), cuerpo, hashlib.sha256).hexdigest()
    )

    return hmac.compare_digest(firma_esperada, firma)
