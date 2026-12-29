from typing import Any


def serialise(data: Any) -> bytearray:
    buffer = bytearray()
    _serialise(data, buffer)
    return buffer


def _serialise(data: Any, buffer: bytearray) -> None:
    match data:
        case list():
            buffer.extend(f"*{len(data)}\r\n".encode())
            for elem in data:
                _serialise(elem, buffer)
        case bytes():
            buffer.extend(f"${len(data)}\r\n".encode())
            buffer.extend(data)
            buffer.extend(b"\r\n")
        case str():
            buffer.extend(f"+{data}\r\n".encode())
        case None:
            buffer.extend(b"$-1\r\n")
        case _ as other:
            raise TypeError(
                f"Serialisation not implemented for given type {type(other).__name__}."
            )