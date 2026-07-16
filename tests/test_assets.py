from pathlib import Path

from contextcrate.assets import AssetDownloader


class DummyBrowser:
    pass


def test_data_uri_with_charset(tmp_path: Path) -> None:
    downloader = AssetDownloader(DummyBrowser(), tmp_path)
    payload, mime = downloader._fetch(
        "data:text/plain;charset=utf-8,archivo%20de%20prueba%20offline"
    )
    assert payload == b"archivo de prueba offline"
    assert mime == "text/plain"


def test_base64_data_uri_with_parameters(tmp_path: Path) -> None:
    downloader = AssetDownloader(DummyBrowser(), tmp_path)
    payload, mime = downloader._fetch(
        "data:text/plain;charset=utf-8;base64,aG9sYQ=="
    )
    assert payload == b"hola"
    assert mime == "text/plain"
