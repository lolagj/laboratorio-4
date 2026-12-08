"""El contrato de la aplicación: el "idioma propio" entre la aplicación,
el cliente y los adaptadores. Aquí no aparece ningún proveedor.

PETICIÓN
    cliente.pedir(modelo, mensajes, sistema=None, max_tokens=500, timeout=30)
    - modelo:   modelo LÓGICO de config.json ("rapido", "potente"...)
    - mensajes: lista creada con crear_mensaje()
    - sistema:  instrucciones generales (opcional)

RESPUESTA  (la crean los adaptadores con crear_respuesta)
    {"texto", "motivo", "tokens_entrada", "tokens_salida", "modelo", "destino"}

ERROR DE UN DESTINO  (lo crean los adaptadores con crear_error)
    {"error", "pasajero"}
"""

# Valores permitidos
ROLES = ("usuario", "asistente")
MOTIVOS = ("completo", "cortado", "otro")


def crear_mensaje(rol, texto):
    """Un mensaje de la conversación."""
    if rol not in ROLES:
        raise ValueError(f"rol no válido: {rol} (debe ser uno de {ROLES})")
    return {"rol": rol, "texto": texto}


def crear_respuesta(texto, motivo, tokens_entrada, tokens_salida, modelo, destino=None):
    """La respuesta que recibe la aplicación, venga del proveedor que venga.

    `destino` lo rellena el cliente, porque el adaptador no lo conoce.
    """
    if motivo not in MOTIVOS:
        raise ValueError(f"motivo no válido: {motivo} (debe ser uno de {MOTIVOS})")
    return {
        "texto": texto,
        "motivo": motivo,
        "tokens_entrada": tokens_entrada,
        "tokens_salida": tokens_salida,
        "modelo": modelo,
        "destino": destino,
    }


def crear_error(detalle, pasajero):
    """Lo que devuelve un adaptador cuando su destino falla.

    pasajero=True  -> 429, 5xx, timeout o conexión: el cliente prueba el siguiente destino.
    pasajero=False -> 400, 401, 403, 404...: el cliente se para.
    """
    return {"error": detalle, "pasajero": pasajero}


def es_error(resultado):
    """¿Lo que ha devuelto el adaptador es un error?"""
    return "error" in resultado
