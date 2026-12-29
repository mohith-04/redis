import socket
from app.session import Session

def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)
    sessions = []

    while True:
        print(f"Waiting for client connection")
        connection, client_address = server_socket.accept() # wait for client
        print(f"Received connection from '{client_address}'")
        s = Session(connection, client_address)
        s.run()
        sessions.append(s)   

if __name__ == "__main__":
    main()