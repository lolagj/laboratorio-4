"""Adaptador para destinos con formato Anthropic.

Traduce entre el contrato propio (ver contrato.py) y la API de Anthropic.
Es el ÚNICO archivo que conoce la librería `anthropic`.
"""

import anthropic
from anthropic import Anthropic
import contrato

# Motivos de parada de Anthropic -> motivos del contrato
MOTIVOS = {"end_turn": "completo", "stop_sequence": "completo", "max_tokens": "cortado"}


def llamar(url, clave, modelo, sistema, mensajes, max_tokens, timeout):
    # 1. Traducir los mensajes del contrato al formato de Anthropic.
    #    En Anthropic, las instrucciones de sistema NO van en la lista:
    #    se pasan aparte, en el parámetro `system`.
    mensajes_anthropic = []
    for m in mensajes:
        rol = "user" if m["rol"] == "usuario" else "assistant"
        mensajes_anthropic.append({"role": rol, "content": m["texto"]})

    parametros = {
        "model": modelo,
        "max_tokens": max_tokens,
        "messages": mensajes_anthropic,
    }
    if sistema:
        parametros["system"] = sistema

    # 2. Llamar. max_retries=0: los fallos los gestiona el cliente.
    client = Anthropic(api_key=clave, base_url=url, max_retries=0, timeout=timeout)
    try:
        r = client.messages.create(**parametros)
    except anthropic.APIConnectionError as e:       # incluye los timeouts
        tipo = "timeout" if isinstance(e, anthropic.APITimeoutError) else "error de conexión"
        return contrato.crear_error(tipo, pasajero=True)
    except anthropic.APIStatusError as e:
        pasajero = e.status_code == 429 or e.status_code >= 500
        return contrato.crear_error(f"HTTP {e.status_code}", pasajero)

    # 3. Traducir la respuesta de Anthropic al contrato.
    #    El texto viene repartido en bloques: juntamos los de tipo "text".
    texto = "".join(b.text for b in r.content if b.type == "text")
    return contrato.crear_respuesta(
        texto=texto,
        motivo=MOTIVOS.get(r.stop_reason, "otro"),
        tokens_entrada=r.usage.input_tokens,
        tokens_salida=r.usage.output_tokens,
        modelo=r.model or modelo,
    )
