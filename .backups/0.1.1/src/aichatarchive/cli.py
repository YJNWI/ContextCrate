from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError, sync_playwright

from .archive import ArchiveBuilder
from .browser import BrowserSession
from .providers import detect_provider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aichatarchive",
        description=(
            "Exporta una conversación de IA como HTML offline, PDF, imágenes, adjuntos y ZIP."
        ),
    )
    parser.add_argument("url", nargs="?", help="Enlace público o privado de la conversación")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("exports"),
        help="Carpeta en la que guardar las exportaciones (por defecto: ./exports)",
    )
    parser.add_argument(
        "--mode",
        choices=("share", "complete"),
        default=None,
        help="share: paquete para leer/compartir; complete: añade JSON, Markdown y TXT",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="No mostrar el navegador. El modo visible suele ser más compatible.",
    )
    parser.add_argument(
        "--login",
        action="store_true",
        help="Abrir el navegador y esperar a que inicies sesión manualmente.",
    )
    parser.add_argument(
        "--profile",
        type=Path,
        default=Path(".browser-profile"),
        help="Perfil local de Chromium para conservar la sesión (no lo subas a GitHub).",
    )
    parser.add_argument("--no-pdf", action="store_true", help="No generar PDF")
    parser.add_argument("--no-zip", action="store_true", help="No generar ZIP")
    parser.add_argument(
        "--no-single-file",
        action="store_true",
        help="No generar el HTML autocontenido de un solo archivo.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Guardar captura y HTML original para diagnosticar extractores.",
    )
    parser.add_argument(
        "--slow-mo",
        type=int,
        default=0,
        metavar="MS",
        help="Ralentizar las acciones del navegador para depuración.",
    )
    return parser


def choose_mode() -> str:
    print("\n¿Qué quieres generar?")
    print("  1. Paquete para compartir: HTML offline + HTML de un archivo + PDF + multimedia + ZIP")
    print("  2. Archivo completo: todo lo anterior + JSON + Markdown + TXT")
    choice = input("Elige 1 o 2 [2]: ").strip()
    return "share" if choice == "1" else "complete"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    url = (args.url or "").strip()
    if not url:
        url = input("Pega el enlace de la conversación: ").strip()
    if not url:
        print("Error: no has indicado ningún enlace.", file=sys.stderr)
        return 2
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    mode = args.mode or (choose_mode() if sys.stdin.isatty() else "complete")
    args.output.mkdir(parents=True, exist_ok=True)
    args.profile.mkdir(parents=True, exist_ok=True)

    initial_provider = detect_provider(url)
    print(f"\nProveedor inicial: {initial_provider.label}")
    print("Abriendo el navegador y cargando la conversación…")

    try:
        with sync_playwright() as playwright:
            browser = BrowserSession(
                playwright=playwright,
                profile_dir=args.profile,
                headed=not args.headless,
                slow_mo=args.slow_mo,
            )
            try:
                final_url = browser.open(url, login=args.login)
                provider = detect_provider(final_url)
                if provider.key == "generic":
                    provider = initial_provider
                print(f"Proveedor detectado: {provider.label}")

                conversation = browser.extract(source_url=url, spec=provider)
                print(f"Mensajes encontrados: {len(conversation.messages)}")

                if not conversation.messages:
                    print(
                        "Aviso: no se encontraron mensajes. Repite con --login o --debug. "
                        "La web puede haber cambiado sus selectores.",
                        file=sys.stderr,
                    )

                builder = ArchiveBuilder(
                    playwright=playwright,
                    browser=browser,
                    output_root=args.output,
                    mode=mode,
                    create_pdf=not args.no_pdf,
                    create_zip=not args.no_zip,
                    self_contained=not args.no_single_file,
                    debug=args.debug,
                )
                export_dir, zip_path = builder.build(conversation)
            finally:
                browser.close()

    except PlaywrightError as exc:
        print(f"\nError de Playwright: {exc}", file=sys.stderr)
        print(
            "Comprueba que has ejecutado: python -m playwright install chromium",
            file=sys.stderr,
        )
        return 1
    except KeyboardInterrupt:
        print("\nOperación cancelada.")
        return 130
    except Exception as exc:  # noqa: BLE001 - CLI: muestra un error legible.
        print(f"\nError: {exc}", file=sys.stderr)
        print("Prueba de nuevo con --login --debug.", file=sys.stderr)
        return 1

    print("\nExportación terminada.")
    print(f"Carpeta: {export_dir.resolve()}")
    if zip_path:
        print(f"ZIP:     {zip_path.resolve()}")
    print(f"Abrir:   {(export_dir / 'ABRIR_CONVERSACION.html').resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
