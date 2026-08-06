import sys
from pathlib import Path
from rich.console import Console
from rich.syntax import Syntax
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from rich.theme import Theme
from rich.text import Text
from analyzer import explicar_codigo

custom_theme = Theme(
    {
        "info": "cyan",
        "success": "bold green",
        "error": "bold red",
        "warning": "bold yellow",
        "line.range": "bold magenta",
    }
)
console = Console(theme=custom_theme)


def detectar_lenguaje(ruta: Path) -> str:
    extensiones = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".sql": "sql",
        ".sh": "bash",
        ".bash": "bash",
        ".html": "html",
        ".css": "css",
        ".java": "java",
        ".go": "go",
        ".rs": "rust",
        ".c": "c",
        ".cpp": "cpp",
        ".h": "c",
        ".rb": "ruby",
        ".php": "php",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".toml": "toml",
        ".md": "markdown",
        ".xml": "xml",
    }
    return extensiones.get(ruta.suffix.lower(), "text")


def mostrar_codigo(ruta: Path) -> list[str]:
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    lenguaje = detectar_lenguaje(ruta)

    console.print()
    console.print(
        Panel(
            f"[info]{ruta.name}[/info] — {len(lineas)} lineas —{lenguaje}",
            title="Archivo",
            border_style="cyan",
        )
    )
    console.print()

    codigo = "\n".join(
        f"{i + 1:>4} │ {linea}" for i, linea in enumerate(lineas)
    )
    syntax = Syntax(codigo, "text", line_numbers=False, word_wrap=True)
    console.print(syntax)
    console.print()

    return lineas


def pedir_rango(total_lineas: int) -> tuple[int, int]:
    console.print(
        "[info]Indica las lineas que quieres explicar.[/info]"
    )
    console.print(
        f"  Ejemplos: [line.range]15[/line.range]  |  "
        f"[line.range]15-22[/line.range]  |  "
        f"[line.range]15 22[/line.range]"
    )
    console.print()

    while True:
        entrada = Prompt.ask("[bold]Lineas[/bold]")
        entrada = entrada.strip().replace(",", " ").replace("-", " ")
        partes = entrada.split()

        if len(partes) == 1:
            try:
                n = int(partes[0])
                if 1 <= n <= total_lineas:
                    return n, n
                console.print(
                    f"[error]Fuera de rango (1-{total_lineas})[/error]"
                )
            except ValueError:
                console.print("[error]Formato no valido[/error]")

        elif len(partes) == 2:
            try:
                a, b = int(partes[0]), int(partes[1])
                if 1 <= a <= total_lineas and 1 <= b <= total_lineas and a <= b:
                    return a, b
                console.print(
                    f"[error]Rango invalido (1-{total_lineas})[/error]"
                )
            except ValueError:
                console.print("[error]Formato no valido[/error]")
        else:
            console.print("[error]Usa: 15  o  15-22  o  15 22[/error]")


def main():
    console.print()
    console.print(
        Panel(
            "[bold]Asistente de Codigo con IA[/bold]\n"
            "Explica cualquier fragmento de codigo usando Gemini.",
            border_style="bright_blue",
            padding=(1, 2),
        )
    )
    console.print()

    if len(sys.argv) < 2:
        ruta_str = Prompt.ask("[bold]Ruta del archivo[/bold]")
    else:
        ruta_str = sys.argv[1]

    ruta = Path(ruta_str)
    if not ruta.exists():
        console.print(f"[error]Archivo no encontrado: {ruta}[/error]")
        sys.exit(1)

    try:
        lineas = mostrar_codigo(ruta)
    except Exception as e:
        console.print(f"[error]Error al leer: {e}[/error]")
        sys.exit(1)

    inicio, fin = pedir_rango(len(lineas))

    if inicio == fin:
        consola_rango = f"linea {inicio}"
    else:
        consola_rango = f"lineas {inicio}-{fin}"

    console.print()
    with console.status(
        f"[info]Analizando {consola_rango} con Gemini...[/info]",
        spinner="dots",
    ):
        try:
            respuesta = explicar_codigo(str(ruta), inicio, fin)
        except Exception as e:
            console.print(f"[error]Error de la IA: {e}[/error]")
            sys.exit(1)

    console.print()
    console.print(
        Panel(
            Markdown(respuesta),
            title="[bold]Explicacion[/bold]",
            subtitle=f"{consola_rango} de {ruta.name}",
            border_style="green",
            padding=(1, 2),
            width=min(console.width, 90),
        )
    )
    console.print()


if __name__ == "__main__":
    main()
