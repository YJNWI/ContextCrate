from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError, sync_playwright

from . import __version__
from .archive import ArchiveBuilder
from .browser import BrowserSession
from .privacy import ProtectedURL
from .providers import detect_provider
from .quality import assess_extraction


class PrivateModeError(RuntimeError):
    """Error deliberadamente genérico para no revelar una URL privada."""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="contextcrate",
        description=(
            "Private AI Chat Archive & Context Transfer. "
            "Local processing, offline archives and portable context."
        ),
    )
    parser.add_argument("url", nargs="?", help="Enlace público o privado de la conversación")
    parser.add_argument("--version", action="version", version=f"ContextCrate {__version__}")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("exports"),
        help="Carpeta en la que guardar las exportaciones (por defecto: ./exports)",
    )
    parser.add_argument(
        "--mode",
        choices=("share", "complete", "context"),
        default=None,
        help=(
            "share: lectura y envío; complete: añade JSON/Markdown/TXT; "
            "context: añade un paquete listo para entregar a otra IA"
        ),
    )
    parser.add_argument(
        "--context-pack",
        action="store_true",
        help="Añadir PAQUETE_CONTEXTO_IA aunque se use otro modo.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Cancelar si la comprobación detecta un problema crítico de extracción.",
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
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument(
        "--show-source-link",
        action="store_true",
        help="Mostrar el enlace original dentro de los archivos exportados.",
    )
    source_group.add_argument(
        "--hide-source-link",
        action="store_true",
        help=(
            "Ocultar el enlace original, mantenerlo protegido en memoria y usar "
            "un navegador efímero sin historial persistente."
        ),
    )
    parser.add_argument("--no-pdf", action="store_true", help="No generar PDF")
    parser.add_argument("--no-zip", action="store_true", help="No generar ZIP")
    parser.add_argument(
        "--no-single-file",
        action="store_true",
        help="No generar el HTML autocontenido de un solo archivo.",
    )
    debug_group = parser.add_mutually_exclusive_group()
    debug_group.add_argument(
        "--debug",
        action="store_true",
        help="Guardar captura y HTML originales. Puede contener datos sensibles.",
    )
    debug_group.add_argument(
        "--debug-safe",
        action="store_true",
        help=(
            "Guardar una estructura DOM sin texto, capturas, formularios ni URLs completas. "
            "Compatible con el modo privado."
        ),
    )
    parser.add_argument(
        "--slow-mo",
        type=int,
        default=0,
        metavar="MS",
        help="Ralentizar las acciones del navegador para depuración.",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        help="Abrir automáticamente el HTML exportado al terminar (macOS).",
    )
    return parser


def choose_mode() -> str:
    print("\n¿Qué quieres generar?")
    print("  1. Paquete para compartir: HTML offline + HTML único + PDF + multimedia + ZIP")
    print("  2. Archivo completo: todo lo anterior + JSON + Markdown + TXT")
    print("  3. Paquete para otra IA: archivo completo + instrucciones + manifest + recursos")
    choice = input("Elige 1, 2 o 3 [3]: ").strip()
    if choice == "1":
        return "share"
    if choice == "2":
        return "complete"
    return "context"


def choose_source_visibility(args: argparse.Namespace) -> bool:
    if args.show_source_link:
        return True
    if args.hide_source_link:
        return False
    if not sys.stdin.isatty():
        return False

    answer = input(
        "¿Quieres que aparezca el enlace original en los archivos exportados? [S/n]: "
    ).strip().casefold()
    return answer not in {"n", "no"}


def _private_guard(protected_urls: tuple[ProtectedURL, ...]):
    def verify(export_dir: Path) -> None:
        files = [path for path in export_dir.rglob("*") if path.is_file()]
        leaked: list[Path] = []
        for protected in protected_urls:
            leaked.extend(protected.appears_in_files(files))
        if leaked:
            raise PrivateModeError(
                "La comprobación de privacidad detectó el enlace de origen en la exportación."
            )

        (export_dir / "PRIVACIDAD.txt").write_text(
            "ContextCrate — comprobación de privacidad\n"
            "\n"
            "El enlace original y la URL final redirigida no aparecen literalmente "
            "en los archivos exportados.\n"
            "El navegador usado para esta ejecución fue efímero y se elimina al cerrar.\n"
            "No se ha guardado una huella del enlace.\n"
            "\n"
            "Esta comprobación evita exposiciones en los archivos creados, pero no promete "
            "borrado forense de copias temporales internas de Python, Playwright o Chromium.\n",
            encoding="utf-8",
        )

    return verify


def _open_on_macos(path: Path) -> None:
    try:
        subprocess.run(["open", str(path)], check=False)
    except OSError:
        pass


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

    show_source_url = choose_source_visibility(args)
    protected_original: ProtectedURL | None = None
    protected_final: ProtectedURL | None = None

    if show_source_url:
        initial_provider = detect_provider(url)
    else:
        protected_original = ProtectedURL.from_plaintext(url)
        initial_provider = protected_original.use(detect_provider)
        url = ""

    mode = args.mode or (choose_mode() if sys.stdin.isatty() else "context")
    create_context_pack = args.context_pack or mode == "context"
    args.output.mkdir(parents=True, exist_ok=True)
    if show_source_url:
        args.profile.mkdir(parents=True, exist_ok=True)

    diagnostics = "none"
    if args.debug_safe:
        diagnostics = "safe"
    elif args.debug:
        diagnostics = "raw"

    if not show_source_url and diagnostics == "raw":
        print(
            "Aviso: --debug se ha desactivado porque la captura o el HTML original "
            "podrían revelar el enlace. Usa --debug-safe.",
            file=sys.stderr,
        )
        diagnostics = "none"

    print(f"\nProveedor inicial: {initial_provider.label}")
    if show_source_url:
        print("El enlace original se incluirá en la exportación.")
    else:
        print(
            "Modo privado: el enlace se oculta, el navegador es efímero y la exportación "
            "se revisa antes de crear el ZIP."
        )
    print("Abriendo el navegador y cargando la conversación…")
    print("La ventana del navegador se cerrará automáticamente cuando termine.")

    export_dir: Path | None = None
    zip_path: Path | None = None

    try:
        with sync_playwright() as playwright:
            browser = BrowserSession(
                playwright=playwright,
                profile_dir=args.profile,
                headed=not args.headless,
                slow_mo=args.slow_mo,
                private=not show_source_url,
            )
            try:
                if show_source_url:
                    final_url = browser.open(url, login=args.login)
                    provider = detect_provider(final_url)
                    sensitive_urls: tuple[ProtectedURL, ...] = ()
                else:
                    assert protected_original is not None
                    try:
                        protected_final = browser.open_protected(
                            protected_original, login=args.login
                        )
                    except Exception as exc:  # noqa: BLE001
                        raise PrivateModeError(
                            "No se pudo abrir la conversación en modo privado."
                        ) from exc
                    provider = protected_final.use(detect_provider)
                    sensitive_urls = (protected_original, protected_final)

                if provider.key == "generic":
                    provider = initial_provider
                print(f"Proveedor detectado: {provider.label}")

                conversation = browser.extract(
                    source_url=url if show_source_url else "",
                    spec=provider,
                    show_source_url=show_source_url,
                    sensitive_urls=sensitive_urls,
                )
                print(f"Mensajes encontrados: {len(conversation.messages)}")

                report = assess_extraction(conversation)
                for warning in report.critical + report.warnings:
                    print(f"Aviso de extracción: {warning}", file=sys.stderr)
                if args.strict and not report.ok:
                    raise RuntimeError(
                        "La extracción no superó el modo estricto. Repite con --login o "
                        "--debug-safe."
                    )

                builder = ArchiveBuilder(
                    playwright=playwright,
                    browser=browser,
                    output_root=args.output,
                    mode=mode,
                    create_pdf=not args.no_pdf,
                    create_zip=not args.no_zip,
                    self_contained=not args.no_single_file,
                    diagnostics=diagnostics,
                    create_context_pack=create_context_pack,
                    extraction_report=report,
                    before_finalize=(
                        _private_guard(sensitive_urls) if not show_source_url else None
                    ),
                )
                export_dir, zip_path = builder.build(conversation)
            finally:
                browser.close()

    except PrivateModeError as exc:
        print(f"\nError de privacidad: {exc}", file=sys.stderr)
        print(
            "No se ha conservado ninguna exportación parcial. Prueba de nuevo o usa "
            "--show-source-link si aceptas que el enlace figure en la copia.",
            file=sys.stderr,
        )
        return 1
    except PlaywrightError as exc:
        if show_source_url:
            print(f"\nError de Playwright: {exc}", file=sys.stderr)
        else:
            print("\nError de Playwright durante la exportación privada.", file=sys.stderr)
        print(
            "Comprueba que has ejecutado: python -m playwright install chromium",
            file=sys.stderr,
        )
        return 1
    except KeyboardInterrupt:
        print("\nOperación cancelada.")
        return 130
    except Exception as exc:  # noqa: BLE001
        if show_source_url:
            print(f"\nError: {exc}", file=sys.stderr)
            print("Prueba de nuevo con --login --debug-safe.", file=sys.stderr)
        else:
            print("\nError durante la exportación privada.", file=sys.stderr)
            print("Prueba de nuevo con --login --debug-safe.", file=sys.stderr)
        return 1
    finally:
        if protected_final is not None:
            protected_final.clear()
        if protected_original is not None:
            protected_original.clear()

    assert export_dir is not None
    print("\nExportación terminada.")
    print(f"Carpeta: {export_dir.resolve()}")
    if zip_path:
        print(f"ZIP:     {zip_path.resolve()}")
    open_path = export_dir / "ABRIR_CONVERSACION.html"
    print(f"Abrir:   {open_path.resolve()}")
    if create_context_pack:
        print(f"Contexto: {(export_dir / 'PAQUETE_CONTEXTO_IA').resolve()}")
    if not show_source_url:
        print("Privacidad: comprobada; el enlace no aparece en los archivos exportados.")
    if args.open:
        _open_on_macos(open_path.resolve())
    return 0


def legacy_main(argv: list[str] | None = None) -> int:
    print(
        "Aviso: AIChatArchive se llama ahora ContextCrate. "
        "El comando antiguo seguirá funcionando temporalmente; usa 'contextcrate'.",
        file=sys.stderr,
    )
    return main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
