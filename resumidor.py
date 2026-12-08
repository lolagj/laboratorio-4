"""Resume un texto en tres puntos clave.

Solo usa cliente.py y contrato.py: no sabe nada de OpenAI ni de Anthropic.

Uso:
    python3 resumidor.py "texto a resumir"
    python3 resumidor.py --modelo potente "texto"
    cat texto.txt | python3 resumidor.py
"""

import argparse
import sys

import cliente
import contrato

parser = argparse.ArgumentParser(description="Resume un texto en tres puntos clave.")
parser.add_argument("texto", nargs="*", help="texto a resumir (o por la entrada estándar)")
parser.add_argument("--modelo", default="rapido", help="modelo lógico de config.json")
parser.add_argument("--max-tokens", type=int, default=500)
parser.add_argument("--timeout", type=float, default=30)
args = parser.parse_args()

if args.texto:
    texto = " ".join(args.texto).strip()
elif not sys.stdin.isatty():
    texto = sys.stdin.read().strip()
else:
    texto = ""

if not texto:
    print("Error: no hay texto que resumir.", file=sys.stderr)
    sys.exit(2)

try:
    r = cliente.pedir(
        modelo=args.modelo,
        sistema="Resume el texto en tres puntos clave.",
        mensajes=[contrato.crear_mensaje("usuario", texto)],
        max_tokens=args.max_tokens,
        timeout=args.timeout,
    )
except RuntimeError as error:
    print(f"Error: {error}", file=sys.stderr)
    sys.exit(1)

if r["motivo"] == "cortado":
    print(f"[aviso] la respuesta se cortó por el tope de {args.max_tokens} tokens.",
          file=sys.stderr)

print(r["texto"] or "(respuesta vacía)")
print(f"\n[respondió] destino={r['destino']} modelo={r['modelo']} motivo={r['motivo']}")
print(f"[tokens] entrada={r['tokens_entrada']} salida={r['tokens_salida']}")
