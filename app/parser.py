from typing import Any


class RESPParser:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.offset = 0

    def parse(self) -> Any:
        prefix = self.data[self.offset : self.offset + 1]
        self.offset += 1

        match prefix:
            case b"$":
                return self._parse_bulk_string()
            case b"*":
                return self._parse_array()

    def _read_to_crlf(self) -> bytes:
        i = self.data.find(b"\r\n", self.offset)
        if i == -1:
            raise ValueError("No CRLF found.")
        line = self.data[self.offset : i]
        self.offset = i + 2
        return line

    def _parse_bulk_string(self) -> bytes:
        length = int(self._read_to_crlf())
        string = self.data[self.offset : self.offset + length]
        self.offset += length + 2
        return string

    def _parse_array(self) -> list[Any]:
        length = int(self._read_to_crlf())
        return [self.parse() for _ in range(length)]