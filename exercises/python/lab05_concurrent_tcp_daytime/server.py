"""
Lab 05 – Concurrent TCP Day-Time Server
- Accepts multiple clients simultaneously using threads
- Each client can request 'date', 'time', or 'datetime'
- Server responds with the current date/time without blocking other clients
"""

import socket
import threading
import datetime

HOST = '127.0.0.1'
PORT = 5002


def handle_client(conn, addr):
    """Handle a single client in its own thread."""
    print(f"[Server] New connection from {addr}")
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                print(f"[Server] Client {addr} disconnected.")
                break

            request = data.decode().strip().lower()
            print(f"[Server] [{addr}] Request: {request}")

            if request == 'date':
                response = str(datetime.date.today())
            elif request == 'time':
                response = str(datetime.datetime.now().strftime("%H:%M:%S"))
            elif request == 'datetime':
                response = str(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            elif request == 'quit':
                conn.sendall("Goodbye!".encode())
                break
            else:
                response = "Invalid request. Use: date | time | datetime | quit"

            conn.sendall(response.encode())
    except ConnectionResetError:
        print(f"[Server] Client {addr} forcibly closed the connection.")
    finally:
        conn.close()
        print(f"[Server] Connection with {addr} closed.")


def main():
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(5)
    print(f"[Concurrent Day-Time Server] Listening on {HOST}:{PORT} ...")
    print("[Server] Accepts: date | time | datetime | quit")

    try:
        while True:
            conn, addr = server_sock.accept()
            # Spawn a new thread for each client — this is what makes it concurrent
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()
            print(f"[Server] Active connections: {threading.active_count() - 1}")
    except KeyboardInterrupt:
        print("\n[Server] Shutting down.")
    finally:
        server_sock.close()


if __name__ == '__main__':
    main()
