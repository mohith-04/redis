import asyncio

from app.parser import RESPParser
from app.serialiser import serialise

store: dict[bytes, bytes] = {}


async def redis_connection(
    reader: asyncio.StreamReader, writer: asyncio.StreamWriter
) -> None:
    while data := await reader.read(1024):
        parsed = RESPParser(data).parse()
        match parsed[0].upper():
            case b"ECHO":
                writer.write(serialise(parsed[1]))
            case b"PING":
                writer.write(serialise("PONG"))
            case b"SET":
                store[parsed[1]] = parsed[2]
                writer.write(serialise("OK"))
            case b"GET":
                writer.write(serialise(store.get(parsed[1])))


async def main() -> None:
    server_socket = await asyncio.start_server(redis_connection, "localhost", 6379)
    async with server_socket:
        await server_socket.serve_forever()


if __name__ == "__main__":
    asyncio.new_event_loop().run_until_complete(main())