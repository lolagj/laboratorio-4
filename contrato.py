ROLES = ("usuario", "asistente")
MOTIVOS = ("completo", "cortado", "otro")


def crear_mensaje(rol, texto):
    if rol not in ROLES:
        raise ValueError(f"rol no válido: {rol} (debe ser uno de {ROLES})")
    return {"rol": rol, "texto": texto}


def crear_respuesta(texto, motivo, tokens_entrada, tokens_salida, modelo, destino=None):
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
    return {"error": detalle, "pasajero": pasajero}


def es_error(resultado):
    return "error" in resultado
