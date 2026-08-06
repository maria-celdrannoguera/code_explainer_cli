import os
from pathlib import Path
from dotenv import load_dotenv
import ollama

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "codellama:7b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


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

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.4, "num_ctx": 4096}
        )
        return response["message"]["content"]
    except Exception as e:
        raise Exception(
            f"Error al conectar con Ollama: {e}. "
            f"Verifica que Ollama este ejecutandose y el modelo {OLLAMA_MODEL} este descargado."
        )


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
    except (FileNotFoundError, ValueError, Exception) as e:
        print(f"Error: {e}")
        sys.exit(1)
