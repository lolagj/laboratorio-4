"""Adaptador para destinos con formato OpenAI.

Traduce entre el contrato propio (ver contrato.py) y la API de OpenAI.
Es el ÚNICO archivo que conoce la librería `openai`.
"""

import openai
from openai import OpenAI
import contrato

# Motivos de parada de OpenAI -> motivos del contrato
MOTIVOS = {"stop": "completo", "length": "cortado"}


def llamar(url, clave, modelo, sistema, mensajes, max_tokens, timeout):
    # 1. Traducir los mensajes del contrato al formato de OpenAI.
    #    En OpenAI, las instrucciones de sistema van como un mensaje más.
    mensajes_openai = []
    if sistema:
        mensajes_openai.append({"role": "system", "content": sistema})
    for m in mensajes:
        rol = "user" if m["rol"] == "usuario" else "assistant"
        mensajes_openai.append({"role": rol, "content": m["texto"]})

    # 2. Llamar. max_retries=0: los fallos los gestiona el cliente.
    client = OpenAI(api_key=clave, base_url=url, max_retries=0, timeout=timeout)
    try:
        r = client.chat.completions.create(
            model=modelo,
            max_completion_tokens=max_tokens,
            messages=mensajes_openai,
        )
    except openai.APIConnectionError as e:          # incluye los timeouts
        tipo = "timeout" if isinstance(e, openai.APITimeoutError) else "error de conexión"
        return contrato.crear_error(tipo, pasajero=True)
    except openai.APIStatusError as e:
        pasajero = e.status_code == 429 or e.status_code >= 500
        return contrato.crear_error(f"HTTP {e.status_code}", pasajero)

    # 3. Traducir la respuesta de OpenAI al contrato.
    eleccion = r.choices[0]
    return contrato.crear_respuesta(
        texto=eleccion.message.content or "",
        motivo=MOTIVOS.get(eleccion.finish_reason, "otro"),
        tokens_entrada=r.usage.prompt_tokens if r.usage else 0,
        tokens_salida=r.usage.completion_tokens if r.usage else 0,
        modelo=r.model or modelo,
    )
