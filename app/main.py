import socket  # noqa: F401
import threading

def handle_coonnection(conn):
    try:
        while True:
            data=conn.recv(1024)
            if not data:
                break
            conn.sendall(b"+PONG\r\n")
    except(ConnectionResetError, BrokenPipeError):
        pass
    finally:
        conn.close()

def main():
    with socket.create_server(("localhost",6379),reuse_port=True) as server:
        while True:
            conn,_=server.accept()
            threading.Thread(target=handle_coonnection,args=(conn,)).start()
    
    
        

if __name__ == "__main__":
    main()
