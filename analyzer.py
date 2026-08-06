import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MAX_RETRIES = 3
RETRY_DELAY = 60


def explicar_codigo(fichero_path: str, linea_inicio: int, linea_fin: int) -> str:
    ruta = Path(fichero_path)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontro el archivo: {fichero_path}")

    lineas = ruta.read_text(encoding="utf-8").splitlines(keepends=True)
    total = len(lineas)

    if linea_inicio < 1 or linea_fin > total or linea_inicio > linea_fin:
        raise ValueError(
            f"Rango invalido: {linea_inicio}-{linea_fin}. "
            f"El archivo tiene {total} lineas."
        )

    contexto_completo = "".join(lineas)
    fragmento = "".join(lineas[linea_inicio - 1 : linea_fin])

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY no encontrada. "
            "Crea un archivo .env con tu clave de API."
        )

    client = genai.Client(api_key=api_key)

    prompt = (
        "Eres un profesor de programacion experto. "
        "A continuacion recibiras el contenido COMPLETO de un archivo de codigo "
        "y un FRAGMENTO especifico del mismo.\n\n"
        "=== CONTENIDO COMPLETO DEL ARCHIVO ===\n"
        f"{contexto_completo}\n"
        "=== FIN DEL ARCHIVO ===\n\n"
        f"=== FRAGMENTO A EXPLICAR (lineas {linea_inicio} a {linea_fin}) ===\n"
        f"{fragmento}\n"
        "=== FIN DEL FRAGMENTO ===\n\n"
        "Tarea: Explica el fragmento de codigo de forma clara y detallada.\n"
        "1. Que hace ese bloque de codigo paso a paso.\n"
        "2. Que variables, funciones o conceptos clave intervienen.\n"
        "3. Por que es necesario en el contexto del archivo completo.\n"
        "4. Posibles errores o mejoras a considerar.\n"
        "Responde en espanol, con un lenguaje accesible pero preciso."
    )

    modelos = ["gemini-1.5-flash", "gemini-2.0-flash"]
    ultimo_error = None

    for modelo in modelos:
        for intento in range(1, MAX_RETRIES + 1):
            try:
                response = client.models.generate_content(
                    model=modelo,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.4,
                        max_output_tokens=2048,
                    ),
                )
                return response.text
            except Exception as e:
                ultimo_error = e
                if "429" in str(e) and intento < MAX_RETRIES:
                    print(
                        f"  Cuota agotada en {modelo}. "
                        f"Reintento {intento}/{MAX_RETRIES} en {RETRY_DELAY}s..."
                    )
                    time.sleep(RETRY_DELAY)
                else:
                    break

    raise ultimo_error


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 4:
        print("Uso: python analyzer.py <fichero> <linea_inicio> <linea_fin>")
        sys.exit(1)

    archivo = sys.argv[1]
    inicio = int(sys.argv[2])
    fin = int(sys.argv[3])

    try:
        resultado = explicar_codigo(archivo, inicio, fin)
        print(resultado)
    except (FileNotFoundError, ValueError, EnvironmentError) as e:
        print(f"Error: {e}")
        sys.exit(1)
