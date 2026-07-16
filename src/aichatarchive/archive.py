from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from playwright.sync_api import Playwright

from .assets import AssetDownloader
from .browser import BrowserSession
from .models import Conversation
from .render import render_html, render_markdown, render_text, write_json
from .util import sha256_file, slugify


class ArchiveBuilder:
    def __init__(
        self,
        playwright: Playwright,
        browser: BrowserSession,
        output_root: Path,
        mode: str = "complete",
        create_pdf: bool = True,
        create_zip: bool = True,
        self_contained: bool = True,
        debug: bool = False,
    ) -> None:
        self.playwright = playwright
        self.browser = browser
        self.output_root = output_root
        self.mode = mode
        self.create_pdf = create_pdf
        self.create_zip = create_zip
        self.self_contained = self_contained
        self.debug = debug

    def build(self, conversation: Conversation) -> tuple[Path, Path | None]:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        folder_name = f"{slugify(conversation.provider)}_{slugify(conversation.title)}_{timestamp}"
        export_dir = self.output_root / folder_name
        export_dir.mkdir(parents=True, exist_ok=False)

        AssetDownloader(self.browser, export_dir).download_all(conversation)

        offline_path = export_dir / "ABRIR_CONVERSACION.html"
        offline_path.write_text(render_html(conversation, self_contained=False), encoding="utf-8")

        self_contained_path = export_dir / "CONVERSACION_UN_SOLO_ARCHIVO.html"
        if self.self_contained:
            self_contained_path.write_text(
                render_html(conversation, self_contained=True), encoding="utf-8"
            )

        if self.mode == "complete":
            (export_dir / "conversacion.md").write_text(
                render_markdown(conversation), encoding="utf-8"
            )
            (export_dir / "conversacion.txt").write_text(
                render_text(conversation), encoding="utf-8"
            )
            write_json(conversation, export_dir / "conversacion.json")

        if self.create_pdf:
            pdf_source = self_contained_path if self.self_contained else offline_path
            self._create_pdf(pdf_source, export_dir / "conversacion.pdf")

        if self.debug:
            debug_dir = export_dir / "diagnostico"
            debug_dir.mkdir(exist_ok=True)
            self.browser.screenshot(debug_dir / "pagina_completa.png")
            (debug_dir / "pagina_renderizada.html").write_text(
                self.browser.page.content(), encoding="utf-8"
            )

        self._write_checksums(export_dir)

        zip_path: Path | None = None
        if self.create_zip:
            archive_base = self.output_root / folder_name
            zip_path = Path(shutil.make_archive(str(archive_base), "zip", root_dir=export_dir))

        return export_dir, zip_path

    def _create_pdf(self, html_path: Path, pdf_path: Path) -> None:
        browser = self.playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(html_path.resolve().as_uri(), wait_until="load")
            page.emulate_media(media="screen")
            page.pdf(
                path=str(pdf_path),
                format="A4",
                print_background=True,
                margin={"top": "12mm", "right": "10mm", "bottom": "12mm", "left": "10mm"},
            )
        finally:
            browser.close()

    @staticmethod
    def _write_checksums(export_dir: Path) -> None:
        checksum_path = export_dir / "SHA256SUMS.txt"
        lines: list[str] = []
        for path in sorted(export_dir.rglob("*")):
            if path.is_file() and path != checksum_path:
                relative = path.relative_to(export_dir).as_posix()
                lines.append(f"{sha256_file(path)}  {relative}")
        checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
