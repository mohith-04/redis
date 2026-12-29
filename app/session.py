import threading
from app.rest import Parser


class Session:
    def __init__(self, connection, client_address):
        self._connection = connection
        self._client_address = client_address
        self._stop_event = threading.Event()
        self._thread = None
        self._recv_size = 1024

    def run(self):
        self._thread = threading.Thread(target=self._listen)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._thread.join()

    def write_bin(self, value):
        self._connection.sendall(value.encode("ascii"))

    def _listen(self):
        while not self._stop_event.is_set():
            data = self._connection.recv(self._recv_size)

            if not data:
                break

            parser = Parser()

            rest = parser.parse(data)

            if len(rest) > 0:
                if rest[0] == "PING":
                    self.write_bin(Parser.to_string("PONG"))
                elif rest[0] == "ECHO" and len(rest) == 2:
                    self.write_bin(Parser.to_bulk_string(rest[1]))
                else:
                    raise Exception(f"Unexpected command '{rest[0]}' ({rest})")
            else:
                pass