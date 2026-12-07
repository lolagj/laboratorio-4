# Laboratorio 4: cliente multiproveedor con fallbacks

La aplicación (`resumidor.py`) pide un **modelo lógico** (`rapido`, `potente`) a
`cliente.py`, que decide con `config.json` a qué destino y modelo real llamar. Si un
destino falla con un error pasajero, prueba el siguiente.

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install openai anthropic python-dotenv
```

Archivo `.env`:

```ini
OPENAI_API_KEY=<tu clave del curso>
OPENAI_BASE_URL=https://ai.commitacademy.io/v1
ANTHROPIC_API_KEY=<tu clave del curso>
ANTHROPIC_BASE_URL=https://ai.commitacademy.io
```

## Uso

```bash
python3 resumidor.py "texto a resumir"                     # modelo lógico "rapido"
python3 resumidor.py --modelo potente "texto a resumir"    # chaos y, si falla, Anthropic
```

## Estructura

| Archivo | Qué hace |
|---|---|
| `resumidor.py` | La aplicación. Solo usa `cliente.py` |
| `cliente.py` | El contrato y el plan de fallbacks |
| `adaptador_openai.py` | Traduce entre el contrato y la API de OpenAI |
| `adaptador_anthropic.py` | Traduce entre el contrato y la API de Anthropic |
| `config.json` | Qué modelo real hay detrás de cada modelo lógico, en orden |

## El contrato

**Petición:** `cliente.pedir(modelo, mensajes, sistema=None, max_tokens=500, timeout=30)`

- `modelo`: modelo lógico de `config.json` (`"rapido"`, `"potente"`…).
- `mensajes`: lista de `{"rol": "usuario" | "asistente", "texto": "..."}`.
- `sistema`: instrucciones generales (opcional).

**Respuesta:** siempre el mismo diccionario, venga del proveedor que venga:

| Clave | Contenido |
|---|---|
| `texto` | Lo que ha contestado el modelo |
| `motivo` | `"completo"`, `"cortado"` (tope de tokens) u `"otro"` |
| `tokens_entrada` | Tokens de la petición |
| `tokens_salida` | Tokens de la respuesta |
| `modelo` | Modelo real que respondió |
| `destino` | Destino de `config.json` que respondió |

**Errores:** si ningún destino responde, o la petición es incorrecta, `pedir` lanza
`RuntimeError` con un mensaje de una línea.

**Plan de fallbacks:**

- Error pasajero (429, 5xx, timeout o conexión): se prueba el siguiente destino de la lista.
- Error de la petición (400, 401, 403, 404): se para. Fallaría igual en cualquier destino.

## Cómo añadir un destino nuevo

**Si su formato ya existe** (`openai` o `anthropic`), solo hay que tocar la configuración:

1. Añadir su clave y su dirección al `.env`, por ejemplo `OTRO_API_KEY` y `OTRO_BASE_URL`.
2. Añadirlo en `destinations` de `config.json`:
   ```json
   "otro": { "format": "openai", "base_url_env": "OTRO_BASE_URL", "api_key_env": "OTRO_API_KEY" }
   ```
3. Usarlo en la lista de un modelo lógico, en la posición que quieras:
   ```json
   "rapido": [{ "destination": "curso", "model": "fast" }, { "destination": "otro", "model": "modelo-x" }]
   ```

**Si su formato es nuevo:**

1. Crear `adaptador_<formato>.py` con una función
   `llamar(url, clave, modelo, sistema, mensajes, max_tokens, timeout)`. Debe devolver
   el diccionario del contrato (sin `destino`) o `{"error": "...", "pasajero": True/False}`.
2. Registrarlo en `ADAPTADORES` de `cliente.py` (una línea).
3. Seguir los pasos anteriores con `"format": "<formato>"`.

`resumidor.py` no cambia en ningún caso.