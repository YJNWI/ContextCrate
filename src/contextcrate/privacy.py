from __future__ import annotations

import secrets
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

T = TypeVar("T")


@dataclass(slots=True)
class ProtectedURL:
    """Mantiene una URL protegida con una clave aleatoria mientras se ejecuta.

    Se usa una clave aleatoria del mismo tamaño que el texto y se combina byte a
    byte. La URL se reconstruye solo dentro de :meth:`use`. No se guarda ni la
    clave ni el texto en los archivos exportados.

    Esto reduce exposiciones accidentales, pero no promete borrado forense: el
    intérprete de Python, Playwright y Chromium pueden crear copias internas
    temporales que no están bajo el control del programa.
    """

    _ciphertext: bytearray
    _key: bytearray

    @classmethod
    def from_plaintext(cls, value: str) -> "ProtectedURL":
        raw = value.encode("utf-8")
        key = bytearray(secrets.token_bytes(len(raw)))
        ciphertext = bytearray(byte ^ key[index] for index, byte in enumerate(raw))
        return cls(
            _ciphertext=ciphertext,
            _key=key,
        )

    def use(self, callback: Callable[[str], T]) -> T:
        plaintext_bytes = bytearray(
            byte ^ self._key[index] for index, byte in enumerate(self._ciphertext)
        )
        plaintext = plaintext_bytes.decode("utf-8")
        try:
            return callback(plaintext)
        finally:
            plaintext = ""
            for index in range(len(plaintext_bytes)):
                plaintext_bytes[index] = 0

    def redact(self, value: str, replacement: str = "[ENLACE DE ORIGEN OCULTO]") -> str:
        if not value:
            return value
        return self.use(lambda plaintext: value.replace(plaintext, replacement))

    def appears_in_text(self, value: str) -> bool:
        if not value:
            return False
        return self.use(lambda plaintext: plaintext in value)

    def appears_in_bytes(self, value: bytes) -> bool:
        if not value:
            return False
        return self.use(lambda plaintext: plaintext.encode("utf-8") in value)

    def appears_in_files(self, paths: Iterable[Path]) -> list[Path]:
        matches: list[Path] = []
        for path in paths:
            if not path.is_file():
                continue
            try:
                payload = path.read_bytes()
            except OSError:
                continue
            if self.appears_in_bytes(payload):
                matches.append(path)
        return matches

    def clear(self) -> None:
        for buffer in (self._ciphertext, self._key):
            for index in range(len(buffer)):
                buffer[index] = 0
