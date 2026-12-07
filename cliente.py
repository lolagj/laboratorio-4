"""Cliente propio: la aplicación solo habla con este archivo.

CONTRATO
--------
Petición:  pedir(modelo, mensajes, sistema=None, max_tokens=500, timeout=30)
    modelo    -> modelo LÓGICO de la aplicación ("rapido", "potente"...)
    mensajes  -> lista de {"rol": "usuario" | "asistente", "texto": "..."}
    sistema   -> instrucciones generales (opcional)

Respuesta: siempre un diccionario con estas claves, venga de donde venga:
    "texto"           -> lo que ha contestado el modelo
    "motivo"          -> "completo", "cortado" (tope de tokens) u "otro"
    "tokens_entrada"  -> tokens de la petición
    "tokens_salida"   -> tokens de la respuesta
    "modelo"          -> modelo real que respondió
    "destino"         -> destino de config.json que respondió

Si nada funciona, lanza RuntimeError con un mensaje de una línea.
"""

import json
import os
import sys

from dotenv import load_dotenv

import adaptador_anthropic
import adaptador_openai

load_dotenv()

# Qué adaptador usar para cada formato de config.json.
ADAPTADORES = {
    "openai": adaptador_openai.llamar,
    "anthropic": adaptador_anthropic.llamar,
}

RUTA_CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def cargar_config():
    with open(RUTA_CONFIG, encoding="utf-8") as f:
        return json.load(f)


def pedir(modelo, mensajes, sistema=None, max_tokens=500, timeout=30):
    config = cargar_config()

    if modelo not in config["logical_models"]:
        raise RuntimeError(f"el modelo '{modelo}' no está en config.json")

    plan = config["logical_models"][modelo]   # lista de destinos, en orden

    for i, paso in enumerate(plan, start=1):
        nombre_destino = paso["destination"]
        modelo_real = paso["model"]
        destino = config["destinations"][nombre_destino]

        llamar = ADAPTADORES.get(destino["format"])
        if llamar is None:
            raise RuntimeError(f"no hay adaptador para el formato '{destino['format']}'")

        print(f"[intento {i}/{len(plan)}] {nombre_destino} / {modelo_real}", file=sys.stderr)

        r = llamar(
            url=os.getenv(destino["base_url_env"]),
            clave=os.getenv(destino["api_key_env"]),
            modelo=modelo_real,
            sistema=sistema,
            mensajes=mensajes,
            max_tokens=max_tokens,
            timeout=timeout,
        )

        # Éxito: añadimos el destino y devolvemos la respuesta del contrato.
        if "error" not in r:
            r["destino"] = nombre_destino
            return r

        # Error de la petición (400, 401...): fallaría igual en cualquier destino.
        if not r["pasajero"]:
            raise RuntimeError(
                f"{nombre_destino}/{modelo_real} rechazó la petición ({r['error']}); "
                "no se prueban más destinos"
            )

        # Error pasajero (429, 5xx, timeout): probamos el siguiente destino.
        print(f"[fallback] {nombre_destino}/{modelo_real} falló ({r['error']})", file=sys.stderr)

    raise RuntimeError(f"todos los destinos de '{modelo}' fallaron ({len(plan)} probados)")
