from __future__ import annotations

import hashlib
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass(slots=True)
class ProtectedURL:
    """Mantiene un enlace ofuscado con una clave aleatoria durante la ejecución.

    La clave y el texto cifrado solo viven en memoria y nunca se guardan en la
    exportación. El enlace se reconstruye únicamente dentro de ``use`` y la
    copia temporal en bytes se sobrescribe al terminar.

    Nota: Python y el navegador pueden conservar copias internas temporales; no
    existe una garantía de borrado forense de memoria. Este mecanismo reduce la
    exposición accidental y evita que el enlace quede en salidas o perfiles de
    navegador cuando se usa junto al modo privado.
    """

    _ciphertext: bytearray
    _key: bytearray
    fingerprint: str

    @classmethod
    def from_plaintext(cls, value: str) -> "ProtectedURL":
        raw = value.encode("utf-8")
        key = bytearray(secrets.token_bytes(len(raw)))
        ciphertext = bytearray(byte ^ key[index] for index, byte in enumerate(raw))
        return cls(
            _ciphertext=ciphertext,
            _key=key,
            fingerprint=hashlib.sha256(raw).hexdigest(),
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

    def clear(self) -> None:
        for buffer in (self._ciphertext, self._key):
            for index in range(len(buffer)):
                buffer[index] = 0
